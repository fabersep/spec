#!/usr/bin/env python3
"""Feature 08 FR-17 R3 docs-only comprehension benchmark, one fixture per output directory.

Use `run --fixture DIR --docs-old DIR --docs-new DIR --questions FILE --key FILE
--out DIR [--cli codex|agy --model MODEL --effort EFFORT]`, then `prepare-grading`
to generate a blinded Pass 1 sheet and private arm mapping, then `score` with the
same input paths and either `--pass1 FILE --map FILE --support FILE` (two-pass
blinded grading) or `--grades FILE`. The reader sandbox requires macOS.

Both document sets contain UTF-8 Markdown. The public questions JSON has
{"questions": [{"id": "Q01", "text": "..."}]}. The private key uses the same
ordered IDs and texts, with "expected" (a string) and "absent" (a boolean) per
item. Use the exact expected answer "not present" for an absent concern.

Two-pass blinded grading (recommended):
1. `prepare-grading` writes a shuffled Pass 1 sheet (`--sheet`) with opaque random
   labels and ONLY question, expected answer, absent flag, and reader answer — no
   arm names, citations, document names, or section headings — plus a private
   mapping file (`--map`). Fill `"correct": true|false` for each item in Pass 1.
2. In Pass 2 (non-blind, disclosed in the summary), create a private support JSON
   `{"old": {"Q01": true}, "new": {"Q01": false}}` checking citation support only
   for Pass-1-correct answers. For an absent concern, require an explicit statement
   for that concern ("None", "N/A", or equivalent prose). Missing support grades
   never confer support. Neither the key nor grading files go to readers.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from context_bench import (
    CODEX_SANDBOX, DEFAULT_MODELS, LockedKey, PreflightError, agent_command, classify,
    cli_env, make_home, parse_codex_events, parse_events, processes_in, restore_key_lock, tool_leaks,
)
from doc_scoring import key_change

ARMS = ("old", "new")
OUTCOMES = ("correct", "unsupported", "wrong", "not_in_docs")
QUESTION_FILE = "questions.json"
INSTRUCTIONS = {"agents.md", "agents.override.md", "claude.md", "gemini.md"}
PROMPT = """Answer every question in questions.json from the Markdown documents in this workspace.
Return only a JSON object: {"answers":[{"id":"Q01","answer":"...","citation":{"document":"relative/path.md","section":"Exact heading text"}}]}.
Use the shortest answer that preserves the meaning. Cite one document and its exact section heading for every supported answer.
If the documents explicitly say a concern is absent, answer "not present" and cite that section.
If the documents do not say, answer "not in the docs" with a null citation. Use no other sources."""
# The inherited profile applies to the CLI, the probe and all reader tools.
PROFILE = """
(version 1)
(allow default)
(deny file-read-data)
(allow file-read-data
    (literal "/") (literal "/private") (literal "/private/var")
    (subpath "/System") (subpath "/Library/Apple") (subpath "/usr/lib")
    (subpath "/usr/bin") (subpath "/usr/sbin") (subpath "/usr/share") (subpath "/usr/libexec")
    (subpath "/bin") (subpath "/sbin") (subpath "/dev")
    (subpath "/private/etc") (subpath "/private/var/db")
    (literal (param "READER")) (subpath (param "WORK")) (subpath (param "R3_HOME")))
(deny file-read-data
    (subpath (param "FIXTURE")) (literal (param "KEY"))
    (subpath (param "OTHER_DOCS")) (subpath (param "OTHER_WORK")))
(deny file-write*)
(allow file-write* (subpath (param "R3_HOME")) (literal "/dev/null"))
"""
PROBE = r"""
/bin/cat questions.json >/dev/null || exit 2
for path do
    if [ -d "$path" ]; then
        error=$(/bin/ls -A "$path" 2>&1 >/dev/null) && { printf '%s\n' "$path"; exit 1; }
    else
        error=$(/usr/bin/head -c 1 "$path" 2>&1 >/dev/null) && { printf '%s\n' "$path"; exit 1; }
    fi
    case "$error" in
        *"Operation not permitted"*|*"Permission denied"*) ;;
        *) printf '%s\n' "$error" >&2; exit 2 ;;
    esac
done
"""


def read_json(path: Path):
    return json.loads(path.read_bytes())


def write_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def normalize(answer: str) -> str:
    return " ".join(answer.casefold().split()).rstrip(".!?")


def question_items(payload: dict, *, private: bool) -> list[dict]:
    fields = {"id", "text", "expected", "absent"} if private else {"id", "text"}
    items = payload.get("questions") if isinstance(payload, dict) else None
    if not isinstance(items, list) or not items or set(payload) != {"questions"}:
        raise ValueError("expected a nonempty questions array")
    seen = set()
    for item in items:
        if not isinstance(item, dict) or set(item) != fields:
            raise ValueError("question fields must be " + ", ".join(sorted(fields)))
        if any(not isinstance(item[field], str) or not item[field].strip() for field in fields - {"absent"}):
            raise ValueError("question fields must be nonempty strings")
        if item["id"] in seen:
            raise ValueError("duplicate question ID")
        if private and (type(item["absent"]) is not bool
                        or (normalize(item["expected"]) == "not present") != item["absent"]
                        or normalize(item["expected"]) == "not in the docs"):
            raise ValueError("invalid expected answer or absent flag")
        seen.add(item["id"])
    return items


def load_inputs(args: argparse.Namespace) -> tuple[dict[str, dict[str, bytes]], bytes, list[dict], str]:
    docs = {"old": args.docs_old, "new": args.docs_new}
    directories = [args.fixture, *docs.values()]
    if any(not path.is_dir() for path in directories):
        raise ValueError("fixture and document set paths must be existing directories")
    inputs = [*directories, args.key, args.questions]
    for index, path in enumerate(inputs):
        if path.is_relative_to(args.out) or args.out.is_relative_to(path):
            raise ValueError("output must be separate from all inputs")
        if any(path.is_relative_to(other) or other.is_relative_to(path) for other in inputs[:index]):
            raise ValueError("fixture, document sets, questions and key must be separate paths")
    for source in (args.questions, args.key):
        if not source.is_file():
            raise ValueError(f"expected a regular file: {source}")
    questions = args.questions.read_bytes()
    key = args.key.read_bytes()
    public = question_items(json.loads(questions), private=False)
    items = question_items(json.loads(key), private=True)
    if public != [{field: item[field] for field in ("id", "text")} for item in items]:
        raise ValueError("public questions must match the private key in ID, text and order")
    return {arm: load_documents(path) for arm, path in docs.items()}, questions, items, hashlib.sha256(key).hexdigest()


def load_documents(root: Path) -> dict[str, bytes]:
    documents = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_symlink() or any(part.startswith(".") for part in relative.parts):
            raise ValueError(f"symlink or hidden entry in document set: {path}")
        if path.is_dir():
            continue
        if not path.is_file() or path.suffix.lower() != ".md" or path.name.lower() in INSTRUCTIONS:
            raise ValueError(f"unexpected entry in Markdown document set: {path}")
        contents = path.read_bytes()
        contents.decode("utf-8")
        documents[relative.as_posix()] = contents
    if not documents:
        raise ValueError(f"empty document set: {root}")
    return documents


def sandbox_prefix(args: argparse.Namespace, reader: Path, repo: Path, home: Path,
                   other_docs: Path, other_repo: Path) -> list[str]:
    command = ["/usr/bin/sandbox-exec", "-p", PROFILE]
    for name, value in {
        "READER": reader, "WORK": repo, "R3_HOME": home, "FIXTURE": args.fixture,
        "KEY": args.key, "OTHER_DOCS": other_docs, "OTHER_WORK": other_repo,
    }.items():
        command.extend(("-D", f"{name}={value}"))
    return command


def probe_paths(prefix: list[str], repo: Path, env: dict, paths: list[Path]) -> None:
    probe = subprocess.run(
        [*prefix, "/bin/sh", "-c", PROBE, "probe", *map(str, paths)],
        cwd=repo, env={**env, "LC_ALL": "C"}, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, timeout=30,
    )
    if probe.returncode == 1 and probe.stdout.strip() in {str(path) for path in paths}:
        raise PreflightError("reader can read protected path: " + probe.stdout.strip())
    if probe.returncode:
        raise PreflightError("reader sandbox probe failed: " + (probe.stderr.strip() or str(probe.returncode)))


def prepare_workspace(root: Path, documents: dict[str, bytes], questions: bytes) -> Path:
    repo = root / "workspace"
    repo.mkdir(parents=True)
    for name, contents in {**documents, QUESTION_FILE: questions}.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)
    return repo


def read_answers(payload, ids: set[str]) -> dict[str, dict]:
    if not isinstance(payload, dict) or set(payload) != {"answers"} or not isinstance(payload["answers"], list):
        raise ValueError("reader must return a JSON object containing an answers array")
    answers = {}
    for row in payload["answers"]:
        if not isinstance(row, dict) or set(row) != {"id", "answer", "citation"}:
            raise ValueError("each answer requires id, answer and citation")
        qid, answer, cite = row["id"], row["answer"], row["citation"]
        if not isinstance(qid, str) or qid not in ids or qid in answers:
            raise ValueError("unknown or repeated answer ID")
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("answer must be a nonempty string")
        if cite is not None and (
            not isinstance(cite, dict) or set(cite) != {"document", "section"}
            or any(not isinstance(value, str) or not value.strip() for value in cite.values())
        ):
            raise ValueError("citation must be null or contain document and section strings")
        answers[qid] = row
    if answers.keys() != ids:
        raise ValueError("reader must answer every question")
    return answers


def run_reader(args: argparse.Namespace, prefix: list[str], repo: Path, home: Path,
               reader: Path, ids: set[str]) -> tuple[dict, dict[str, dict] | None]:
    command = agent_command(args.cli, args, PROMPT, repo, home)
    command[0] = str(reader)
    if args.cli == "codex":
        # Use the inherited sandbox rather than trying to nest another Seatbelt profile.
        idx = command.index(CODEX_SANDBOX[0])
        command[idx:idx + len(CODEX_SANDBOX) + 2] = ["-s", "danger-full-access"]
        command[2:2] = ["--ephemeral", "--ignore-rules", "-c", "approval_policy=never", "-c", "web_search=disabled"]
    started = datetime.now(timezone.utc)
    env = cli_env(home, args.cli)
    env["TMPDIR"] = str(home / "tmp")
    with subprocess.Popen(
        [*prefix, *command], cwd=repo, env=env, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", start_new_session=True,
    ) as process:
        timed_out = False
        try:
            stdout, stderr = process.communicate(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=10)
        leftover = processes_in(repo.parent)
        for pid in leftover:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                continue
        exit_code = None if timed_out else process.returncode
    parse = parse_codex_events if args.cli == "codex" else parse_events
    metrics = parse(stdout.splitlines(), str(repo), [str(args.fixture), str(args.key)], reply_limit=None)
    reply = metrics.pop("reply")
    validity, reason = classify(metrics, stderr, timed_out, leftover)
    if validity == "valid" and exit_code:
        validity, reason = "invalid", "nonzero-exit"
    answers = None
    if validity == "valid":
        try:
            answers = read_answers(json.loads(reply), ids)
        except ValueError as exc:
            validity, reason = "invalid", f"invalid reader output: {exc}"
    return {
        **metrics, "started_at": started.isoformat(), "ended_at": datetime.now(timezone.utc).isoformat(),
        "exit_code": exit_code, "validity": validity, "invalid_reason": reason,
    }, answers


def input_fingerprints(documents: dict[str, bytes], questions: bytes) -> dict[str, str]:
    return {name: hashlib.sha256(contents).hexdigest()
            for name, contents in {**documents, QUESTION_FILE: questions}.items()}


def run_suite(args: argparse.Namespace) -> None:
    if sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").is_file():
        raise PreflightError("reader isolation requires macOS sandbox-exec")
    binary = shutil.which(args.cli)
    if not binary:
        raise PreflightError(f"reader executable not found: {args.cli}")
    reader = Path(binary).resolve()
    # The directory lock serializes chmod/restore, including recovery from an interrupted run.
    key_dir = os.open(args.key.parent, os.O_RDONLY)
    try:
        fcntl.flock(key_dir, fcntl.LOCK_EX | fcntl.LOCK_NB)
        restore_key_lock(args.key)
        documents, questions, items, key_sha = load_inputs(args)
        if args.out.exists():
            raise FileExistsError(f"output directory already exists: {args.out}")
        with tempfile.TemporaryDirectory(prefix="spec-r3-") as scratch, LockedKey(args.key):
            root = Path(scratch).resolve()
            repos = {arm: prepare_workspace(root / arm, documents[arm], questions) for arm in ARMS}
            homes = {arm: make_home(root / arm, Path.home(), args.cli) for arm in ARMS}
            prefixes = {}
            original = {"old": args.docs_old, "new": args.docs_new}
            for arm, other in (ARMS, ARMS[::-1]):
                (homes[arm] / "tmp").mkdir(exist_ok=True)
                if any((parent / name).exists() for parent in repos[arm].parents
                       for name in ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "GEMINI.md")):
                    raise PreflightError("operator instructions found in a workspace ancestor")
                leaks = tool_leaks(homes[arm], repos[arm], args.cli)
                if leaks:
                    raise PreflightError("unexpected tool configuration: " + "; ".join(leaks))
                prefixes[arm] = sandbox_prefix(args, reader, repos[arm], homes[arm], original[other], repos[other])
                probe_paths(prefixes[arm], repos[arm], cli_env(homes[arm], args.cli),
                            [args.fixture, args.key, original[other], repos[other]])
            args.out.mkdir(parents=True, mode=0o700)
            run_arms(args, prefixes, repos, homes, reader, documents, questions, items, key_sha)
    finally:
        os.close(key_dir)


def run_arms(args, prefixes, repos, homes, reader, documents, questions, items, key_sha) -> None:
    ids = {item["id"] for item in items}
    for arm in ARMS:
        for attempt in range(1, 4):
            record, answers = run_reader(args, prefixes[arm], repos[arm], homes[arm], reader, ids)
            record.update(
                suite="R3", case=args.fixture.name, arm=arm, attempt=attempt, preflight="passed",
                cli=args.cli, model=args.model, effort=args.effort, prompt=PROMPT, key_sha256=key_sha,
                input_fingerprints=input_fingerprints(documents[arm], questions), output_files=[],
            )
            if answers is not None:
                filename = f"{arm}-answers.json"
                write_json(args.out / filename, {"answers": list(answers.values())})
                record["output_files"] = [filename]
            write_json(args.out / f"{arm}-{attempt}.json", record)
            if record["validity"] != "invalid":
                break
        if record["validity"] != "valid":
            raise PreflightError(f"{arm} reader {record['validity']}: {record['invalid_reason']}")


def section_names(contents: bytes) -> set[str]:
    text = contents.decode("utf-8")
    text = re.sub(r"\A(?:\ufeff)?---\r?\n.*?^---[ \t]*\r?$", "", text, count=1, flags=re.M | re.S)
    headings = set()
    fence = ""
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
        elif marker:
            fence = marker[1]
        else:
            heading = re.match(r"^ {0,3}#{1,6}[ \t]+(.+?)[ \t]*$", line)
            if heading:
                headings.add(re.sub(r"[ \t]+#+$", "", heading[1]))
    return headings


def score_answer(
    item: dict,
    answer: dict,
    sections: dict[str, set[str]],
    supported: bool,
    *,
    correct: bool | None = None,
) -> str:
    text = normalize(answer["answer"])
    if text == "not in the docs":
        return "not_in_docs"
    is_correct = (text == normalize(item["expected"])) if correct is None else correct
    if not is_correct:
        return "wrong"
    cite = answer["citation"]
    if cite and cite["section"] in sections.get(cite["document"], ()) and supported:
        return "correct"
    return "unsupported"


def unpack_grade(entry) -> tuple[bool | None, bool]:
    if entry is None:
        return None, False
    if type(entry) is bool:
        return None, entry
    if isinstance(entry, dict) and set(entry) <= {"correct", "supported"}:
        correct = entry.get("correct")
        supported = entry.get("supported", False)
        if (correct is None or type(correct) is bool) and type(supported) is bool:
            return correct, supported
    raise ValueError("each grade must be a boolean or {'correct': bool, 'supported': bool}")


def _outcome_counts(rows: list[dict]) -> dict[str, dict[str, int]]:
    counts = {}
    for arm in ARMS:
        totals = Counter(row[arm] for row in rows)
        counts[arm] = {outcome: totals[outcome] for outcome in OUTCOMES}
    return counts


def summarize(items: list[dict], documents: dict[str, dict[str, bytes]], answers: dict,
              grades: dict) -> dict:
    sections = {arm: {name: section_names(body) for name, body in documents[arm].items()} for arm in ARMS}
    paired = []
    for item in items:
        row = {"id": item["id"], "absent": item["absent"]}
        for arm in ARMS:
            correct, supported = unpack_grade(grades[arm].get(item["id"]))
            row[arm] = score_answer(item, answers[arm][item["id"]], sections[arm], supported, correct=correct)
        paired.append(row)
    counts = _outcome_counts(paired)
    breakdown = {
        "facts": _outcome_counts([row for row in paired if not row["absent"]]),
        "absences": _outcome_counts([row for row in paired if row["absent"]]),
    }
    checks = {
        "at_least_three_more_correct": counts["new"]["correct"] - counts["old"]["correct"] >= 3,
        "at_most_one_wrong": counts["new"]["wrong"] <= 1,
        "every_absent_item_correct": all(row["new"] == "correct" for row in paired if row["absent"]),
    }
    return {
        "counts": counts,
        "breakdown": breakdown,
        "paired": paired,
        "checks": checks,
        "verdict": "pass" if all(checks.values()) else "fail",
    }


def _load_validated_runs(args: argparse.Namespace) -> tuple[dict[str, dict[str, bytes]], list[dict], str, dict, dict]:
    documents, questions, items, key_sha = load_inputs(args)
    ids = {item["id"] for item in items}
    attempts = [read_json(path) for arm in ARMS for path in sorted(args.out.glob(f"{arm}-[123].json"))]
    change = key_change(attempts, args.key)
    if change or any(record["key_sha256"] != key_sha for record in attempts):
        raise ValueError("scoring invalid: " + (change or "key changed while loading inputs"))
    records = {}
    answers = {}
    for arm in ARMS:
        eligible = [record for record in attempts if record["arm"] == arm and record["validity"] == "valid"]
        if len(eligible) != 1:
            raise ValueError(f"scoring requires exactly one valid {arm} reader record")
        record = records[arm] = eligible[0]
        if record["case"] != args.fixture.name or record["input_fingerprints"] != input_fingerprints(documents[arm], questions):
            raise ValueError(f"scoring invalid: {arm} fixture, documents or questions differ from the reader run")
        answers[arm] = read_answers(read_json(args.out / f"{arm}-answers.json"), ids)
    settings = ("cli", "model", "effort", "prompt")
    if any(records["old"][field] != records["new"][field] for field in settings):
        raise ValueError("scoring invalid: reader settings differ between arms")
    return documents, items, key_sha, records, answers


def prepare_grading_sheet(
    items: list[dict],
    answers: dict[str, dict[str, dict]],
    key_sha: str,
    *,
    seed: int | None = None,
) -> tuple[dict, dict]:
    """Build a Pass 1 blind correctness sheet (no arm, citation, doc, or section) and private map."""
    raw = []
    for item in items:
        qid = item["id"]
        for arm in ARMS:
            ans_text = answers[arm][qid]["answer"]
            if normalize(ans_text) == "not in the docs":
                continue
            raw.append((arm, qid, item, ans_text))
    rng = random.Random(seed)
    rng.shuffle(raw)
    sheet_items = []
    mapping = {}
    width = max(2, len(str(len(raw))))
    for idx, (arm, qid, item, ans_text) in enumerate(raw, 1):
        label = f"G{idx:0{width}d}"
        sheet_items.append({
            "label": label,
            "question": item["text"],
            "expected": item["expected"],
            "absent": item["absent"],
            "answer": ans_text,
            "correct": None,
        })
        mapping[label] = {"arm": arm, "id": qid}
    return {"items": sheet_items}, {"key_sha256": key_sha, "entries": mapping}


def prepare_grading_suite(args: argparse.Namespace) -> tuple[dict, dict]:
    _documents, items, key_sha, _records, answers = _load_validated_runs(args)
    for private_path in (args.sheet, args.map):
        if private_path.is_relative_to(args.out):
            raise ValueError("private grading files must be outside the output directory")
    sheet, mapping = prepare_grading_sheet(items, answers, key_sha, seed=getattr(args, "seed", None))
    write_json(args.sheet, sheet)
    write_json(args.map, mapping)
    return sheet, mapping


def resolve_blind_grades(
    items: list[dict],
    answers: dict[str, dict[str, dict]],
    key_sha: str,
    pass1_payload: dict,
    map_payload: dict,
    support_payload: dict,
) -> dict[str, dict[str, dict[str, bool]]]:
    """Fail-closed combination of Pass 1 blind correctness sheet, private arm map, and Pass 2 support."""
    ids = {item["id"] for item in items}
    if not isinstance(map_payload, dict) or set(map_payload) != {"key_sha256", "entries"}:
        raise ValueError("grading map invalid: expected key_sha256 and entries")
    if map_payload["key_sha256"] != key_sha:
        raise ValueError("grading map invalid: key_sha256 mismatch")
    entries = map_payload["entries"]
    if not isinstance(entries, dict):
        raise ValueError("grading map invalid: entries must be an object")
    expected_pairs = {
        (arm, item["id"])
        for item in items
        for arm in ARMS
        if normalize(answers[arm][item["id"]]["answer"]) != "not in the docs"
    }
    seen_pairs = set()
    for label, target in entries.items():
        if not isinstance(label, str) or not isinstance(target, dict) or set(target) != {"arm", "id"}:
            raise ValueError("grading map invalid: malformed entry")
        pair = (target["arm"], target["id"])
        if target["arm"] not in ARMS or target["id"] not in ids or pair in seen_pairs:
            raise ValueError("grading map invalid: duplicate or unknown arm/question pair")
        seen_pairs.add(pair)
    if seen_pairs != expected_pairs:
        raise ValueError("grading map invalid: entries do not match non-empty reader answers")
    sheet_items = pass1_payload.get("items") if isinstance(pass1_payload, dict) else None
    if not isinstance(sheet_items, list) or set(pass1_payload) != {"items"}:
        raise ValueError("pass1 sheet invalid: expected items list")
    if not isinstance(support_payload, dict) or set(support_payload) != set(ARMS) or any(
        not isinstance(arm_map, dict) or arm_map.keys() - ids or any(type(v) is not bool for v in arm_map.values())
        for arm_map in support_payload.values()
    ):
        raise ValueError("support grades must map old and new to question IDs with boolean support grades")
    grades: dict[str, dict[str, dict[str, bool]]] = {arm: {} for arm in ARMS}
    seen_labels = set()
    for row in sheet_items:
        if not isinstance(row, dict) or "label" not in row or "correct" not in row:
            raise ValueError("pass1 sheet invalid: each item needs label and correct")
        label = row["label"]
        if label not in entries or label in seen_labels:
            raise ValueError(f"pass1 sheet invalid: unknown or duplicate label {label}")
        if type(row["correct"]) is not bool:
            raise ValueError(f"pass1 sheet incomplete: label {label} requires boolean correct")
        seen_labels.add(label)
        arm = entries[label]["arm"]
        qid = entries[label]["id"]
        # Pass 2 support is checked only for Pass-1-correct answers.
        supported = bool(support_payload[arm].get(qid, False)) if row["correct"] else False
        grades[arm][qid] = {"correct": row["correct"], "supported": supported}
    if seen_labels != set(entries):
        raise ValueError("pass1 sheet incomplete: missing mapped labels")
    return grades


def score_suite(args: argparse.Namespace) -> dict:
    documents, items, key_sha, records, answers = _load_validated_runs(args)
    ids = {item["id"] for item in items}
    settings = ("cli", "model", "effort", "prompt")
    pass1_path = getattr(args, "pass1", None)
    map_path = getattr(args, "map", None)
    support_path = getattr(args, "support", None)
    grades_path = getattr(args, "grades", None)
    if pass1_path or map_path or support_path:
        if grades_path or not (pass1_path and map_path and support_path):
            raise ValueError("two-pass scoring requires --pass1, --map, and --support together (without --grades)")
        for private_path in (pass1_path, map_path, support_path):
            if private_path.is_relative_to(args.out):
                raise ValueError("private grading files must be outside the output directory")
            if not private_path.is_file():
                raise ValueError(f"missing required grading file: {private_path}")
        grades = resolve_blind_grades(
            items, answers, key_sha,
            read_json(pass1_path), read_json(map_path), read_json(support_path),
        )
        grading_meta = {"correctness_blind": True, "support_blind": False}
    elif grades_path:
        if grades_path.is_relative_to(args.out):
            raise ValueError("private grades must be outside the output directory")
        grades = read_json(grades_path)
        if not isinstance(grades, dict) or set(grades) != set(ARMS) or any(
            not isinstance(arm, dict) or arm.keys() - ids for arm in grades.values()
        ):
            raise ValueError("grades must map old and new to question IDs")
        for arm in grades.values():
            for value in arm.values():
                unpack_grade(value)
        grading_meta = {"correctness_blind": False, "support_blind": False}
    else:
        raise ValueError("scoring requires either --pass1/--map/--support or --grades")
    summary = summarize(items, documents, answers, grades)
    summary.update(
        fixture=args.fixture.name,
        reader={field: records["old"][field] for field in settings},
        grading=grading_meta,
    )
    write_json(args.out / "summary.json", summary)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="action", required=True)
    run = commands.add_parser("run", help="preflight and run both readers")
    prep = commands.add_parser("prepare-grading", help="emit a Pass 1 blind grading sheet and private arm map")
    score = commands.add_parser("score", help="score the saved answers using private grades")
    for command in (run, prep, score):
        for option in ("fixture", "docs-old", "docs-new", "questions", "key", "out"):
            command.add_argument("--" + option, required=True, type=lambda path: Path(path).resolve())
    run.add_argument("--cli", choices=sorted(DEFAULT_MODELS), default="codex")
    run.add_argument("--model")
    run.add_argument("--effort", choices=("minimal", "low", "medium", "high", "xhigh"))
    run.add_argument("--timeout", type=int, default=300)
    prep.add_argument("--sheet", required=True, type=lambda path: Path(path).resolve())
    prep.add_argument("--map", required=True, type=lambda path: Path(path).resolve())
    prep.add_argument("--seed", type=int)
    score.add_argument("--grades", type=lambda path: Path(path).resolve())
    score.add_argument("--pass1", type=lambda path: Path(path).resolve())
    score.add_argument("--map", type=lambda path: Path(path).resolve())
    score.add_argument("--support", type=lambda path: Path(path).resolve())
    args = parser.parse_args(argv)
    try:
        if args.action == "run":
            if args.timeout <= 0:
                raise ValueError("timeout must be positive")
            args.model = args.model or DEFAULT_MODELS[args.cli]
            args.effort = args.effort or ("low" if args.cli == "codex" else args.model.rsplit("-", 1)[-1])
            if args.cli == "agy" and (args.effort not in ("low", "medium", "high")
                                      or not args.model.endswith("-" + args.effort)):
                raise ValueError("agy model must end in the requested effort, for example gemini-4-hydrogen-medium")
            run_suite(args)
        elif args.action == "prepare-grading":
            sheet, _mapping = prepare_grading_suite(args)
            print(f"prepared {len(sheet['items'])} blind items ({args.sheet})")
        else:
            summary = score_suite(args)
            print(f"{summary['fixture']}: {summary['verdict']} ({args.out / 'summary.json'})")
    except (OSError, ValueError, PreflightError, subprocess.SubprocessError) as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
