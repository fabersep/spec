#!/usr/bin/env python3
"""Run records for faber-discuss so runs across different author/reviewer pairs can be compared.

  discuss_log.py init <ledger> --topic T --scenario S --author-model M --author-effort E
                       --reviewer-cli CLI --reviewer-model R [--budget N] [--rounds N]
                       [--phase both|discuss|spec|review-fix] [--repo PATH ...]
                       the first write of a run: creates the owner-only ledger and run.json
  discuss_log.py new-ledger --repo CHECKOUT --target T [--fix]
                       print an unused review ledger path: ~/.faber/reviews/<repository>/<date>-<target>-<unique>
  discuss_log.py prepare <ledger> --kind pr-review [--continue | --run ID] [--target T --base SHA --head SHA]
                       create an owner-only review ledger before its first write and print its run ID; the
                       folder of another review is refused. --continue takes over the named review
  discuss_log.py take-over <ledger>
                       continue a review-and-fix run: prints the new run ID, the earlier run loses the ledger
  discuss_log.py owns <ledger> --run ID
                       exit 0 while this run owns the review, 3 after another run continued it
  discuss_log.py protect <ledger>
                       remove group and other access from the ledger without following links
  discuss_log.py rule <ledger> <round-tag> F-n --ruling ACCEPT|REJECT|PARTIAL|OWNER|SETTLED|STALEMATE
                       [--reason wrong-claim|out-of-scope|already-covered|owner-decides|valid] [--note TEXT]
                       [--decision CRITICAL|MUST|WORTH|SKIP --why TEXT] [--severity BLOCKER|MAJOR|MINOR] [--security]
                       [--lower-agreed-by reviewer|owner] [--skip-agreed-by reviewer|owner] [--family NAME]
                       ACCEPT and PARTIAL need a decision, its reason and the problem family; the final
                       severity defaults to the original one, and the family to the one already recorded.
                       Exit 2 when the decision breaks the rule, nothing is recorded
  discuss_log.py comment <ledger> --text TEXT|- [--about ID ...] [--family NAME] [--answers D-n ...]
                       save the owner's own words before acting on them; - reads them from standard input.
                       Prints the comment ID (C-n)
  discuss_log.py comment-result <ledger> C-n --changed TEXT
                       record what the comment changed, or why nothing changed
  discuss_log.py decision <ledger> --text TEXT|- --feature NAME [--project NAME] [--about ID ...]
                       [--settled [--answer C-n] | --assumption] [--replaces D-n]
                       save a decision before it is shown; prints its ID (D-n) and the masked text to show.
                       In a review ledger --settled needs the owner's recorded answer; a choice of the agent
                       is an --assumption
  discuss_log.py decision-close <ledger> D-n --why TEXT
  discuss_log.py decision-outcome <ledger> D-n --problem TEXT [--evidence TEXT] --missed-at STEP ...
                       a problem that appeared later and the step that let it through
  discuss_log.py check-records <ledger>
                       name every record the run should have and does not; exit 0 complete, 1 incomplete.
                       Decisions that wait for the owner are listed and are not a gap
  discuss_log.py end <ledger> --reason done|cap|budget|error|stalemate|zero-progress [--author-tokens N]
                       [--author-context N] [--plan-5h PCT]
  discuss_log.py outcome <ledger> F-n --was right|wrong [--note TEXT]
  discuss_log.py budget <ledger> [--budget N] [--estimate N] [--phase pN --phase-ceiling N]
                       exit 0 when the round fits, 1 when out of budget, 2 for an invalid estimate,
                       3 when the ledger or its usage cannot be established
  discuss_log.py reconcile <ledger> <tag> (--reserve N | --measured N) --source TEXT
                       record a reservation or a measured amount for an attempt with unknown usage
  discuss_log.py continue <ledger> --note TEXT [--add-budget N] [--add-rounds N --phase pN]
                       record a continuation and its explicit increments
  discuss_log.py cycle <ledger> <k> --open-before N --open-after N [--new-failing-checks N]
                       [--open-owner N] --max-cycles N
                       record one fix cycle and print the loop decision (continue|clean|zero-progress|cap)
  discuss_log.py snapshot <ledger> <phase-2-tag> <prd> <acceptance-criteria>
  discuss_log.py check-snapshot <ledger> <phase-2-tag>
  discuss_log.py redact <ledger>
                       mask known secret patterns in every text file of the ledger
  discuss_log.py stats <ledger>

Files in the ledger: run.json, rounds.jsonl, rulings.jsonl, owner-comments.jsonl, owner-decisions.jsonl, outcomes.jsonl,
cycles.jsonl, stats.md, transcript.md, usage.jsonl, continuations.jsonl, and per-round p<phase>-r<n>-prompt.md / -reply.json /
-reply.md / -attempt. Every helper validates and tightens the ledger before it reads or writes it; ledger and
helper errors exit 3 with a recovery step. Every command takes --run ID; once a review was continued by another
run, commands without the ID of that run are refused."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledger_safety import (  # noqa: E402
    NOFOLLOW, LedgerError, append_record, ledger_kind, ledger_lock, prepare, require_owner, secure_existing,
    take_over, write_record,
)
from review_ledger import new_ledger_path  # noqa: E402
from usage_ledger import (  # noqa: E402
    CONTINUATIONS, USAGE_RECORDS, AccountingError, attempt_usage, check_launch, markers, phase_cap, read_jsonl,
    phase_attempts, recorded_tags, report_lines, row_state, saved_limits,
)

RULINGS = ("ACCEPT", "REJECT", "PARTIAL", "OWNER", "SETTLED", "STALEMATE")
REASONS = ("valid", "wrong-claim", "out-of-scope", "already-covered", "owner-decides")
SEVERITIES = ("BLOCKER", "MAJOR", "MINOR")
DECISIONS = ("CRITICAL", "MUST", "WORTH", "SKIP")
ALLOWED_DECISIONS = {"BLOCKER": ("CRITICAL",), "MAJOR": ("MUST",), "MINOR": ("WORTH", "SKIP")}
VALID_RULINGS = ("ACCEPT", "PARTIAL")
# The problem families of ../faber-pr-review/review-questions.md.
FAMILIES = ("environment", "growth-cost", "interruption", "concurrency", "data-privacy", "permission-target",
            "version", "definition", "logic", "value")
AGREEING = ("reviewer", "owner")
OWNER_COMMENTS = "owner-comments.jsonl"
OWNER_DECISIONS = "owner-decisions.jsonl"
# The step that let a later problem through (../faber-pr-review/decision-summary.md).
MISSED_AT = ("models-missed", "summary-left-out", "shown-accepted", "not-knowable", "implementation-departed", "unknown")
LOOP_SKILLS = ("faber-new-feature", "faber-discuss", "faber-pr-review", "faber-pr-review-and-fix")
PHASES = ("both", "discuss", "spec", "review-fix")
END_REASONS = ("done", "cap", "budget", "error", "stalemate", "zero-progress")
TEXT_SUFFIXES = (".md", ".json", ".jsonl", ".txt", ".diff", ".patch", ".log")

# Known secret shapes, most specific first. Each match is replaced by [REDACTED:<kind>]; for
# assignments and bearer headers the key name stays readable and only the value is masked.
SECRET_PATTERNS: tuple[tuple[str, re.Pattern, int], ...] = (
    ("private-key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"), 0),
    ("aws-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), 0),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{22,})\b"), 0),
    ("slack-token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}"), 0),
    ("stripe-key", re.compile(r"\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}"), 0),
    ("api-key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}"), 0),
    ("google-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}"), 0),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"), 0),
    ("bearer", re.compile(r"(?i)(\bbearer\s+)(?!\[REDACTED)[A-Za-z0-9._~+/=-]{16,}"), 1),
    (
        "secret",
        re.compile(
            r"(?i)(\b[\w-]*(?:api[_-]?key|secret|token|passw(?:or)?d|pwd|access[_-]?key|private[_-]?key)"
            r"[\"']?\s*[:=]\s*[\"']?)(?!\[REDACTED)([^\s\"',;)]{8,})"
        ),
        1,
    ),
)


def redact_text(text: str) -> tuple[str, int]:
    """Mask every known secret shape; return the masked text and how many values were masked."""
    count = 0
    for kind, pattern, keep_group in SECRET_PATTERNS:
        def mask(match: re.Match, kind: str = kind, keep: int = keep_group) -> str:
            nonlocal count
            count += 1
            prefix = match.group(keep) if keep else ""
            return f"{prefix}[REDACTED:{kind}]"

        text = pattern.sub(mask, text)
    return text, count


def redact_ledger(ledger: Path) -> dict[str, int]:
    """Mask secrets in place in every text file under the ledger; return {relative path: masked values}."""
    changed: dict[str, int] = {}
    for path in sorted(ledger.rglob("*")):
        if path.is_symlink() or not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        original = path.read_text(errors="replace")
        masked, count = redact_text(original)
        if count and masked != original:
            write_record(path, masked.encode("utf-8"))
            changed[str(path.relative_to(ledger))] = count
    return changed
def snapshot_paths(ledger: Path, tag: str) -> tuple[Path, Path, Path]:
    if not re.fullmatch(r"p2-r[1-9][0-9]*", tag):
        raise ValueError("Expected an unused Phase 2 tag (p2-rN).")
    folder = ledger / "snapshots"
    if folder.is_symlink():
        raise ValueError("The snapshots directory must be inside the ledger.")
    return (folder / f"{tag}-prd.md", folder / f"{tag}-acceptance_criteria.md", folder / f"{tag}-seal.json")


def frozen_file_info(path: Path) -> dict:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o222:
        raise ValueError(f"{path.name} must be a read-only regular file.")
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "mtime_ns": info.st_mtime_ns}


def write_frozen(path: Path, contents: bytes) -> None:
    # The creating descriptor can write; later opens, including cp over this path, cannot.
    with open(path, "xb", opener=lambda name, flags: os.open(name, flags | NOFOLLOW, 0o400)) as output:
        output.write(contents)


def seal_snapshot(ledger: Path, tag: str, prd: Path, bdd: Path) -> None:
    prd_copy, bdd_copy, seal = snapshot_paths(ledger, tag)
    sources = []
    for source in (prd, bdd):
        source_text = source.read_bytes()
        if redact_text(source_text.decode("utf-8"))[1]:
            raise ValueError(f"{source.name} requires redaction before it can be snapshotted.")
        sources.append(source_text)
    for path in (prd_copy, bdd_copy, seal):
        if path.exists() or path.is_symlink():
            raise ValueError(f"{path.name} already exists; choose an unused round tag.")

    seal.parent.mkdir(mode=0o700, exist_ok=True)
    for path, contents in zip((prd_copy, bdd_copy), sources):
        write_frozen(path, contents)
    manifest = {path.name: frozen_file_info(path) for path in (prd_copy, bdd_copy)}
    write_frozen(seal, (json.dumps(manifest, indent=2) + "\n").encode("utf-8"))


def check_snapshot(ledger: Path, tag: str) -> None:
    prd, bdd, seal = snapshot_paths(ledger, tag)
    frozen_file_info(seal)
    expected = json.loads(seal.read_text(encoding="utf-8"))
    actual = {path.name: frozen_file_info(path) for path in (prd, bdd)}
    if expected != actual:
        raise ValueError(f"{tag} snapshots changed after sealing.")


def cmd_snapshot(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    try:
        if args.command == "snapshot":
            seal_snapshot(ledger, args.tag, Path(args.prd), Path(args.acceptance_criteria))
        else:
            check_snapshot(ledger, args.tag)
    except (OSError, ValueError) as error:
        print(f"Snapshot {args.tag}: {error}", file=sys.stderr)
        return 1
    for path in snapshot_paths(ledger, args.tag):
        print(path)
    return 0


FINDING = re.compile(r"\b(F-\d+)\b\W{0,6}\[?(BLOCKER|MAJOR|MINOR)\]?\W{0,6}\[?(OPEN|CLOSED)?\]?")
OWNER_Q = re.compile(r"\bOQ-\d+\b")


def parse_findings(text: str) -> list[dict]:
    """Findings as the reviewer wrote them: first mention of each ID with its severity and status."""
    seen: dict[str, dict] = {}
    for match in FINDING.finditer(text):
        fid, severity, status = match.groups()
        if fid not in seen:
            seen[fid] = {"id": fid, "severity": severity, "status": status or ""}
    return list(seen.values())


def _round_key(tag: str) -> tuple[int, int]:
    phase, rnd = tag.split("-")[:2]
    return int(phase[1:]), int(rnd[1:])


def _jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    # Only a newline ends a row: splitlines() would also cut at U+2028 and similar inside a text.
    return [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]


def _append(path: Path, row: dict) -> None:
    append_record(path, (json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8"))


def _commit(path: str) -> str:
    done = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
    return done.stdout.strip()


def skill_version() -> dict:
    """The package version plus a fingerprint of the loop skills, so records of a trial copy with an
    unchanged version number can be told apart. Works without Git, in every installed form."""
    root = Path(__file__).resolve().parents[2]
    # The tree for per-skill tools holds no manifest on purpose; the store beside it does.
    manifest = root.parent / "spec" if root.name == "spec-skills" else root
    try:
        version = json.loads((manifest / "plugin.json").read_text(encoding="utf-8")).get("version", "unknown")
    except (OSError, ValueError):
        version = "unknown"
    digest = hashlib.sha256()
    for name in LOOP_SKILLS:
        for path in sorted((root / "skills" / name).rglob("*")):
            if path.suffix in (".md", ".py") and path.is_file():
                digest.update(path.relative_to(root).as_posix().encode("utf-8") + b"\0" + path.read_bytes() + b"\0")
    return {"version": version, "fingerprint": digest.hexdigest()[:12]}


def cmd_init(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    owned = prepare(ledger, "review-fix" if args.phase == "review-fix" else "discuss", new_run=True)
    run = {
        "topic": args.topic,
        "scenario": args.scenario,
        "started_at": time.time(),
        "author": {"model": args.author_model, "effort": args.author_effort},
        "reviewer": {"cli": args.reviewer_cli, "model": args.reviewer_model},
        "budget": args.budget,
        "rounds_per_phase": args.rounds,
        "phase": args.phase,
        "skill": skill_version(),
        "repos": {repo: _commit(repo) for repo in args.repo},
    }
    if args.author_context is not None:
        run["author"]["context_start"] = args.author_context
    if args.plan_5h is not None:
        run["author"]["plan_5h_start"] = args.plan_5h
    write_record(ledger / "run.json", json.dumps(run, indent=2, ensure_ascii=False).encode("utf-8"), exclusive=True)
    print(f"run.json written: {ledger / 'run.json'}")
    if owned:
        print(f"run ID: {owned}")
    return 0


def is_lowered(row: dict) -> bool:
    original = row.get("original_severity")
    return original in SEVERITIES and SEVERITIES.index(row["severity"]) > SEVERITIES.index(original)


def decision_problem(row: dict, saved_before_families: bool = False, saved_before_critical: bool = False) -> str:
    """Why a finding decision breaks the shared rule (feature 03 FR-09), or an empty string.

    A record saved before problem families existed could lower a MAJOR alone, and one saved before CRITICAL
    existed decided a BLOCKER as MUST; both stay readable."""
    severity, decision = row.get("severity"), row.get("decision")
    if severity not in SEVERITIES:
        return f"final severity must be one of {', '.join(SEVERITIES)}"
    if decision not in DECISIONS:
        return f"a decision is required: {', '.join(DECISIONS)}"
    if not str(row.get("decision_reason") or "").strip():
        return "the decision needs a one-sentence reason"
    older_blocker = saved_before_critical and (severity, decision) == ("BLOCKER", "MUST")
    if decision not in ALLOWED_DECISIONS[severity] and not older_blocker:
        return f"{severity} cannot be {decision}: BLOCKER is CRITICAL, MAJOR is MUST, MINOR is WORTH or SKIP"
    for field in ("lower_agreed_by", "skip_agreed_by"):
        if row.get(field) and row[field] not in AGREEING and not saved_before_families:
            return f"{field} must be reviewer or owner"
    protected = row.get("security") or row.get("original_severity") == "BLOCKER"
    if is_lowered(row) and protected and not row.get("lower_agreed_by"):
        return "a BLOCKER or security finding is lowered only when the reviewer or the owner agreed"
    if is_lowered(row) and not row.get("lower_agreed_by") and not saved_before_families:
        return "a MAJOR is lowered only when the reviewer or the owner agreed; until then it keeps its severity"
    if decision == "SKIP" and row.get("security") and not row.get("skip_agreed_by"):
        return "a security finding is skipped only when the reviewer or the owner agreed to skip it"
    return ""


def family_problem(row: dict) -> str:
    if row.get("family") in FAMILIES:
        return ""
    return f"a problem family is required: {', '.join(FAMILIES)}"


def _present_severity(rounds: list[dict], ruled: list[dict], fid: str, verified: str | None = None) -> str | None:
    """The severity a finding has now: its last ruling that states one, else its verified severity, raised by
    any later round that lists the finding as open with a higher severity. Without either, every round counts."""
    row = latest_rulings([row for row in ruled if row.get("severity")]).get(fid)
    base = row["severity"] if row else verified
    # Phase 1 of a review holds raw suggestions; the verified record already replaced them.
    since = _round_key(row["round"]) if row else (1, sys.maxsize) if verified else (0, 0)
    later = [finding["severity"] for entry in rounds if _round_key(entry["tag"]) > since
             for finding in entry.get("findings", []) if finding["id"] == fid and finding.get("status") == "OPEN"]
    return min([base, *later] if base else later, key=SEVERITIES.index, default=None)


def _original_finding(ledger: Path, fid: str) -> dict:
    """Severity a finding was first reported with, the severity it has now, whether it is known to be a
    security finding, and the problem family already recorded for it."""
    ruled = [row for row in _jsonl(ledger / "rulings.jsonl") if row["id"] == fid]
    family = next((row["family"] for row in reversed(ruled) if row.get("family")), None)
    rounds = sorted(_jsonl(ledger / "rounds.jsonl"), key=lambda r: _round_key(r["tag"]))
    present = _present_severity(rounds, ruled, fid)
    record = ledger / "verified.json"
    if record.exists():
        for cand in json.loads(record.read_text())["candidates"]:
            if cand["id"] == fid:
                return {"severity": cand.get("original_severity", cand["severity"]),
                        "present": _present_severity(rounds, ruled, fid, cand["severity"]),
                        "security": cand["axis"] == "security", "family": family or cand.get("family")}
    for row in rounds:
        for finding in row.get("findings", []):
            if finding["id"] == fid:
                return {"severity": finding["severity"], "present": present, "security": False, "family": family}
    return {"severity": None, "present": present, "security": False, "family": family}


def _decision_row(args: argparse.Namespace, ledger: Path) -> dict:
    original = _original_finding(ledger, args.id)
    by_owner = "owner" if args.by == "owner" else None
    row = {
        "original_severity": original["severity"],
        "severity": args.severity or original["severity"],
        "decision": args.decision,
        "decision_reason": args.why,
        "security": args.security or original["security"],
        "lower_agreed_by": args.lower_agreed_by or by_owner,
        "skip_agreed_by": args.skip_agreed_by or by_owner,
        "family": args.family or original["family"],
    }
    # A finding raised after its first report is lowered from the raised severity, not from the first one.
    known = [severity for severity in (original["severity"], original["present"]) if severity in SEVERITIES]
    highest = min(known, key=SEVERITIES.index, default=None)
    problem = decision_problem({**row, "original_severity": highest}) or family_problem(row)
    if problem:
        raise ValueError(f"{args.id}: {problem}")
    return row


def cmd_rule(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    decided = {}
    try:
        if args.ruling in VALID_RULINGS:
            decided = _decision_row(args, ledger)
        elif args.decision:
            raise ValueError(f"{args.id}: only ACCEPT and PARTIAL take a decision, not {args.ruling}")
    except ValueError as error:
        print(f"Not recorded. {error}", file=sys.stderr)
        return 2
    row = {
        "at": time.time(),
        "round": args.round,
        "id": args.id,
        "by": args.by,
        "ruling": args.ruling,
        "reason": args.reason or ("owner-decides" if args.ruling == "OWNER" else ""),
        "note": args.note,
        **({"family": args.family} if args.family else {}),
        **decided,
    }
    _append(ledger / "rulings.jsonl", row)
    print(f"{args.id}: {args.ruling} {row['reason']} {row.get('decision', '')}".rstrip())
    return 0


def owner_comments(ledger: Path) -> dict[str, dict]:
    """Every owner comment by ID, with the latest recorded result under "changed"."""
    comments: dict[str, dict] = {}
    for row in _jsonl(ledger / OWNER_COMMENTS):
        comments.setdefault(row["id"], {}).update(row)
    return comments


def owner_decisions(ledger: Path) -> dict[str, dict]:
    """Every decision text by ID; an answer, a closing or a newer text ends its wait. Outcomes are collected in order."""
    decisions: dict[str, dict] = {}
    for row in _jsonl(ledger / OWNER_DECISIONS):
        if "text" in row:
            decisions[row["id"]] = {**row, "outcomes": []}
            if row.get("replaces") in decisions:
                decisions[row["replaces"]]["replaced_by"] = row["id"]
        elif "closed" in row:
            decisions[row["id"]]["closed"] = row["closed"]
        else:
            decisions[row["id"]]["outcomes"].append(row)
    for cid, comment in owner_comments(ledger).items():
        for did in comment.get("answers", []):
            if did in decisions:
                decisions[did].setdefault("answered_by", []).append(cid)
    return decisions


def waiting_decisions(ledger: Path) -> list[str]:
    ended = ("answered_by", "closed", "replaced_by")
    return [did for did, row in owner_decisions(ledger).items()
            if not row["settled"] and not row.get("assumption") and not any(row.get(key) for key in ended)]


def _tracked_by_git(path: Path) -> bool:
    """Whether Git could offer this file for a commit; an unclear answer, or no Git to ask, counts as yes."""
    try:
        done = subprocess.run(["git", "-C", str(path.parent), "check-ignore", "-q", path.name], check=False,
                              capture_output=True, text=True, env={**os.environ, "LC_ALL": "C"})
    except FileNotFoundError:
        return any((parent / ".git").exists() for parent in path.resolve().parents)
    return done.returncode != 0 and "not a git repository" not in done.stderr


def _private_text(args: argparse.Namespace, record: str, what: str) -> str | None:
    """The masked text for an owner-only record, or None (with the reason printed) when it must not be saved."""
    text = redact_text(sys.stdin.read() if args.text == "-" else args.text)[0]
    if not text.strip():
        print(f"Not recorded. {what} empty.", file=sys.stderr)
        return None
    if _tracked_by_git(Path(args.ledger) / record):
        print("Not recorded. This ledger is inside a repository and Git does not clearly ignore it, so the "
              "owner's words could be committed. Ignore the ledger folder, or use a ledger outside the repository.", file=sys.stderr)
        return None
    return text


def cmd_comment(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    text = _private_text(args, OWNER_COMMENTS, "The owner's words are")
    if text is None:
        return 2
    family = args.family or next(
        (known for fid in args.about if (known := _original_finding(ledger, fid)["family"])), None)
    with ledger_lock(ledger):
        cid = f"C-{len(owner_comments(ledger)) + 1}"
        row = {"id": cid, "at": time.time(), "text": text, "about": args.about, "family": family,
               **({"answers": args.answers} if args.answers else {}), "skill": skill_version()}
        _append(ledger / OWNER_COMMENTS, row)
    print(f"{cid} recorded; when you have acted on it, run: comment-result {ledger} {cid} --changed \"<what changed>\"")
    return 0


def cmd_comment_result(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    changed = redact_text(args.changed)[0].strip()
    with ledger_lock(ledger):
        known = owner_comments(ledger)
        if args.id not in known or not changed:
            why = f"{args.id} is not a recorded comment ({', '.join(known) or 'none yet'})" if changed else "--changed is empty"
            print(f"Not recorded. {why}.", file=sys.stderr)
            return 2
        _append(ledger / OWNER_COMMENTS, {"id": args.id, "changed_at": time.time(), "changed": changed})
    print(f"{args.id}: result recorded")
    return 0


def cmd_decision(args: argparse.Namespace) -> int:
    """Save one decision before it is shown, and print the text to show."""
    ledger = Path(args.ledger)
    text = _private_text(args, OWNER_DECISIONS, "The decision text is")
    if text is None:
        return 2
    if args.settled and ledger_kind(ledger) in ("pr-review", "review-fix"):
        answer = owner_comments(ledger).get(args.answer or "")
        if answer is None:
            print("Not recorded. Only an answer of the owner settles a decision: save it with comment and pass "
                  "--answer C-n, or use --assumption for a choice of your own.", file=sys.stderr)
            return 2
    with ledger_lock(ledger):
        known = owner_decisions(ledger)
        if args.replaces and args.replaces not in known:
            print(f"Not recorded. {args.replaces} is not a recorded decision ({', '.join(known) or 'none yet'}).", file=sys.stderr)
            return 2
        did = f"D-{len(known) + 1}"
        _append(ledger / OWNER_DECISIONS, {
            "id": did, "at": time.time(), "text": text, "settled": args.settled, "answer": args.answer, "assumption": args.assumption, "replaces": args.replaces,
            "project": args.project or ledger.resolve().parent.name, "feature": args.feature, "about": args.about,
            "skill": skill_version()})
    print(f"{did} recorded; show this text unchanged:\n{text}")
    return 0


def _known_decision(ledger: Path, did: str) -> bool:
    known = owner_decisions(ledger)
    if did not in known:
        print(f"Not recorded. {did} is not a recorded decision ({', '.join(known) or 'none yet'}).", file=sys.stderr)
    return did in known


def cmd_decision_close(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    with ledger_lock(ledger):
        if not _known_decision(ledger, args.id):
            return 2
        _append(ledger / OWNER_DECISIONS, {"id": args.id, "at": time.time(), "closed": redact_text(args.why)[0]})
    print(f"{args.id}: closed without an answer")
    return 0


def cmd_decision_outcome(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    if not args.evidence.strip() and args.missed_at != ["unknown"]:
        print("Not recorded. Without --evidence the step is unknown (--missed-at unknown).", file=sys.stderr)
        return 2
    with ledger_lock(ledger):
        if not _known_decision(ledger, args.id):
            return 2
        _append(ledger / OWNER_DECISIONS, {
            "id": args.id, "at": time.time(), "problem": redact_text(args.problem)[0],
            "evidence": redact_text(args.evidence)[0], "missed_at": args.missed_at})
    print(f"{args.id}: outcome recorded ({', '.join(args.missed_at)})")
    return 0


def latest_rulings(rulings: list[dict]) -> dict[str, dict]:
    """The last ruling of each finding; an author ruling never replaces the owner's."""
    last: dict[str, dict] = {}
    for row in rulings:
        if last.get(row["id"], {}).get("by") == "owner" and row.get("by", "author") != "owner":
            continue
        last[row["id"]] = row
    return last


def _undecided(where: str, row: dict) -> list[str]:
    missing = [name for name in ("decision", "family") if not row.get(name)]
    return [f"{where}: no {' and no '.join(missing)}"] if missing else []


def record_gaps(ledger: Path) -> list[str]:
    """Records this run should have by now and does not. It cannot see a comment nobody saved."""
    gaps = [f"{cid}: owner comment without a result" for cid, row in owner_comments(ledger).items()
            if not row.get("changed")]
    decisions = owner_decisions(ledger)
    gaps += [f"{cid}: answers the unknown decision {did}" for cid, row in owner_comments(ledger).items()
             for did in row.get("answers", []) if did not in decisions]
    rulings = _jsonl(ledger / "rulings.jsonl")
    last = latest_rulings(rulings)
    for fid, row in last.items():
        if row["ruling"] in VALID_RULINGS:
            gaps += _undecided(f"{fid} ({row['round']})", row)
    if (ledger / "run.json").exists():
        ended = json.loads((ledger / "run.json").read_text()).get("ended_at", 0)
        if ended <= max((row.get("at", 0) for row in _jsonl(ledger / CONTINUATIONS)), default=0):
            gaps.append("run.json: the run was not ended (discuss_log.py end)")
    if ledger_kind(ledger) == "discuss":
        rounds = sorted(_jsonl(ledger / "rounds.jsonl"), key=lambda r: _round_key(r["tag"]))
        if not rounds:
            gaps.append("rounds.jsonl: no reviewer round")
        raised: dict[str, str] = {}
        for row in rounds:
            for finding in row.get("findings", []):
                if finding["id"] not in raised or finding.get("status") == "OPEN":
                    raised[finding["id"]] = row["tag"]
        for fid, tag in sorted(raised.items(), key=lambda item: int(item[0][2:])):
            # Any later row answers the reviewer; an owner ruling stays the valid one (latest_rulings).
            if not any(row["id"] == fid and _round_key(row["round"]) >= _round_key(tag) for row in rulings):
                gaps.append(f"{fid}: no ruling on {tag}")
        return gaps
    record = ledger / "verified.json"
    if not record.exists():
        gaps.append("verified.json: no verified record (review_result.py record)")
    else:
        for cand in json.loads(record.read_text())["candidates"]:
            if cand["disposition"] in ("actionable", "minor") and cand["id"] not in last:
                gaps += _undecided(cand["id"], cand)
        known = {cand["id"] for cand in json.loads(record.read_text())["candidates"]} | set(last)
        gaps += [f"{fid}: regression without a ruling" for fid in _regressions(ledger) if fid not in known]
    if not (ledger / "result.json").exists():
        gaps.append("result.json: no handoff (review_result.py write)")
    return gaps


def _regressions(ledger: Path) -> list[str]:
    """Finding IDs that verification rounds or the final handoff name (the caller drops the reviewed ones)."""
    ids = {finding["id"] for row in _jsonl(ledger / "rounds.jsonl") if row["tag"].startswith("p3-")
           for finding in row.get("findings", [])}
    result = ledger / "result.json"
    if result.exists():
        listed = (json.loads(result.read_text()).get("post_fix") or {}).get("regressions")
        ids |= set(re.findall(r"\bF-\d+\b", json.dumps(listed)))
    return sorted(ids, key=lambda fid: int(fid[2:]))


def cmd_check_records(args: argparse.Namespace) -> int:
    gaps = record_gaps(Path(args.ledger))
    print("\n".join([f"{len(gaps)} missing record(s):", *(f"- {gap}" for gap in gaps)]) if gaps else "records complete")
    if waiting := waiting_decisions(Path(args.ledger)):
        print(f"waiting for the owner: {', '.join(waiting)}")
    return 1 if gaps else 0


def cmd_end(args: argparse.Namespace) -> int:
    path = Path(args.ledger) / "run.json"
    run = json.loads(path.read_text()) if path.exists() else {}
    run["ended_at"] = time.time()
    run["end_reason"] = args.reason
    author = run.setdefault("author", {})
    if args.author_tokens is not None:
        author["tokens"] = args.author_tokens
    if args.author_context is not None:
        author["context_end"] = args.author_context
    if args.plan_5h is not None:
        author["plan_5h_end"] = args.plan_5h
    write_record(path, json.dumps(run, indent=2, ensure_ascii=False).encode("utf-8"))
    print(f"run ended: {args.reason}")
    return 0


def _last_measured(ledger: Path) -> int:
    rows = read_jsonl(ledger / "rounds.jsonl")
    measured = [row for row in rows if row_state(row) == "measured"]
    return int((measured[-1].get("usage") or {}).get("total_tokens", 0) or 0) if measured else 0


def budget_check(ledger: Path, budget: int, estimate: int | None = None) -> tuple[bool, int, int]:
    """Check the next round against measured usage plus reservations for unknown attempts in every phase.

    When no estimate is supplied, use the most recent measured attempt."""
    usage = attempt_usage(ledger)
    spent = usage["measured"] + usage["reserved"]
    if estimate is None:
        estimate = _last_measured(ledger)
    return not check_launch(usage, budget, estimate, ""), spent, estimate


def cmd_budget(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    estimate = getattr(args, "estimate", None)
    if estimate is not None and estimate < 0:
        print("ERROR: --estimate must be non-negative", file=sys.stderr)
        return 2
    cap = None
    continuations: list[dict] = []
    if ledger_kind(ledger) == "discuss":
        allowance, cap, continuations = saved_limits(ledger)
        if args.budget is not None and args.budget != allowance:
            raise AccountingError(
                f"the saved allowance is {allowance}, not {args.budget}; record an increment with "
                "discuss_log.py continue --add-budget N"
            )
    elif args.budget is None:
        print("ERROR: --budget is required for a ledger without a discussion run record", file=sys.stderr)
        return 2
    else:
        allowance = args.budget
    usage = attempt_usage(ledger)
    if estimate is None:
        estimate = _last_measured(ledger)
    phase = getattr(args, "phase", None) or ""
    reason = check_launch(usage, allowance, estimate, phase, getattr(args, "phase_ceiling", None),
                          phase_cap(cap, continuations, phase) if phase else None)
    spent = usage["measured"] + usage["reserved"]
    state = "ok" if not reason else f"over ({reason}): do not send the round, stop with reason budget"
    print(f"spent {spent} of {allowance} uncached tokens; next round estimate {estimate}; {state}")
    for line in report_lines(usage, allowance):
        print(line)
    if phase:
        current = usage["phases"].get(phase, {"measured": 0, "reserved": 0, "attempts": 0})
        print(f"{phase}: measured {current['measured']}, reserved {current['reserved']} (estimate), "
              f"attempts {current['attempts']}")
    return 0 if not reason else 1


def cmd_reconcile(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    kind, amount = ("reserve", args.reserve) if args.reserve is not None else ("measured", args.measured)
    if amount < 0 or (kind == "reserve" and amount == 0):
        print("ERROR: a reservation must be positive and a measured amount non-negative", file=sys.stderr)
        return 2
    with ledger_lock(ledger):
        rows = {row.get("tag"): row for row in read_jsonl(ledger / "rounds.jsonl")}
        if args.tag not in recorded_tags(ledger):
            raise AccountingError(f"{args.tag} is not a recorded attempt in this ledger")
        covering = {tag: row["tag"] for row in rows.values() for tag in row.get("covers") or []}
        if args.tag in covering:
            raise AccountingError(
                f"{args.tag} is already included in the cumulative measurement of {covering[args.tag]}; "
                "nothing to record"
            )
        if args.tag in rows and row_state(rows[args.tag]) in ("measured", "not-dispatched"):
            raise AccountingError(f"{args.tag} already has recorded usage; nothing to record")
        _append(ledger / USAGE_RECORDS, {"at": time.time(), "tag": args.tag, "kind": kind, "amount": amount,
                                         "source": args.source})
    print(f"{args.tag}: {kind} {amount} recorded")
    return 0


def cmd_continue(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    for name, value in (("--add-budget", args.add_budget), ("--add-rounds", args.add_rounds)):
        if value < 0:
            print(f"ERROR: {name} must be non-negative", file=sys.stderr)
            return 2
    if args.add_rounds and not args.phase:
        print("ERROR: --add-rounds needs --phase", file=sys.stderr)
        return 2
    with ledger_lock(ledger):
        allowance, cap, _ = saved_limits(ledger)
        run = json.loads((ledger / "run.json").read_text())
        row = {
            "at": time.time(), "prior_end_reason": run.get("end_reason", ""), "note": args.note,
            "phase": args.phase or "", "budget_increment": args.add_budget, "rounds_increment": args.add_rounds,
        }
        if cap is None and args.add_rounds:
            # An uncapped run gets a cap for this continuation segment only.
            row["segment_start_attempts"] = phase_attempts(ledger, args.phase)
        _append(ledger / CONTINUATIONS, row)
    print(f"continuation recorded; allowance now {allowance + args.add_budget} uncached tokens")
    return 0


def cmd_prepare(args: argparse.Namespace) -> int:
    legacy = (args.target, args.base, args.head) if args.target else None
    if legacy and not (args.base and args.head):
        print("ERROR: --target needs --base and --head", file=sys.stderr)
        return 2
    owned = prepare(Path(args.ledger), args.kind, new_run=False, legacy=legacy, continuing=args.continuing, run=args.run)
    print(f"ledger ready: {args.ledger}\nrun ID: {owned}")
    return 0


def cmd_new_ledger(args: argparse.Namespace) -> int:
    print(new_ledger_path(Path(args.repo), args.target, fix=args.fix))
    return 0


def cmd_take_over(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    if ledger_kind(ledger) != "review-fix":
        raise LedgerError(f"{ledger} is not a review-and-fix ledger; continue a review with prepare --continue")
    print(f"run ID: {take_over(ledger)}")
    return 0


def cmd_owns(args: argparse.Namespace) -> int:
    print(f"this run owns {args.ledger}")  # main() already refused a run that does not.
    return 0


def cmd_protect(args: argparse.Namespace) -> int:
    print(f"ledger protected: {args.ledger}")
    return 0


def cycle_decision(open_before: int, open_after: int, new_failing: int, cycle: int, max_cycles: int) -> str:
    """Fix-loop stop rule. Open counts are settled technical BLOCKER/MAJOR findings, regressions included;
    a check that passed before the cycle and fails after it is one more open regression.
    Progress means the open count strictly decreased."""
    total_after = open_after + new_failing
    if total_after == 0:
        return "clean"
    if total_after >= open_before:
        return "zero-progress"
    if cycle >= max_cycles:
        return "cap"
    return "continue"


def cmd_cycle(args: argparse.Namespace) -> int:
    decision = cycle_decision(args.open_before, args.open_after, args.new_failing_checks, args.k, args.max_cycles)
    pr_clean = decision == "clean" and args.open_owner == 0
    _append(
        Path(args.ledger) / "cycles.jsonl",
        {
            "at": time.time(),
            "cycle": args.k,
            "open_before": args.open_before,
            "open_after": args.open_after,
            "new_failing_checks": args.new_failing_checks,
            "open_owner": args.open_owner,
            "max_cycles": args.max_cycles,
            "decision": decision,
            "pr_clean": pr_clean,
        },
    )
    print(f"cycle {args.k}: open {args.open_before} -> {args.open_after + args.new_failing_checks}; decision: {decision}")
    if decision == "clean" and not pr_clean:
        print(f"pr clean: no ({args.open_owner} owner question(s) or unconfirmed item(s) still open)")
    return 0


def cmd_redact(args: argparse.Namespace) -> int:
    changed = redact_ledger(Path(args.ledger))
    if not changed:
        print("no secrets found in the ledger")
    for name, count in changed.items():
        print(f"masked {count} value(s) in {name}")
    return 0


def cmd_outcome(args: argparse.Namespace) -> int:
    _append(
        Path(args.ledger) / "outcomes.jsonl",
        {"at": time.time(), "id": args.id, "was": args.was, "note": args.note},
    )
    print(f"{args.id}: was {args.was}")
    return 0


def decision_lines(rounds: list[dict], last: dict[str, dict]) -> list[str]:
    """Decision counts, and a table of the CRITICAL, MUST, WORTH and lowered findings (latest decision of each)."""
    valid = [row for row in last.values() if row["ruling"] in VALID_RULINGS]
    if not valid:
        return []
    decided = sorted((row for row in valid if row.get("decision")), key=lambda row: int(row["id"][2:]))
    counts = Counter(row["decision"] for row in decided)
    count_text = ", ".join(f"{name} {counts[name]}" for name in DECISIONS)
    lines = [f"- Decisions (latest per finding): {count_text}; not recorded {len(valid) - len(decided)}"]
    answered = [_round_key(row["tag"]) for row in rounds if row.get("verdict")]
    shown = [row for row in decided if row["decision"] != "SKIP" or is_lowered(row)]
    if shown:
        lines += ["", "| Finding | Original | Final | Decision | Reason |", "| :--- | :--- | :--- | :--- | :--- |"]
    for row in shown:
        reason = " ".join(row["decision_reason"].split()).replace("|", "\\|")
        seen = row.get("lower_agreed_by") or any(key > _round_key(row["round"]) for key in answered)
        if is_lowered(row) and not seen:
            reason += " (lower severity not checked by the reviewer)"
        lines.append(
            f"| {row['id']} | {row['original_severity'] or 'not recorded'} | {row['severity']} | "
            f"{row['decision']} | {reason} |"
        )
    return lines


def stats(ledger: Path) -> str:
    run = json.loads((ledger / "run.json").read_text()) if (ledger / "run.json").exists() else {}
    rounds = sorted(_jsonl(ledger / "rounds.jsonl"), key=lambda r: _round_key(r["tag"]))
    rulings = _jsonl(ledger / "rulings.jsonl")
    lines = [f"# Stats: {run.get('topic', ledger.name)}", ""]
    author, reviewer = run.get("author", {}), run.get("reviewer", {})
    reviewer_label = reviewer.get("model", "?")
    if reviewer.get("cli"):
        reviewer_label = f"{reviewer['cli']}/{reviewer_label}"
    lines.append(
        f"- Pair: author {author.get('model', '?')} ({author.get('effort', '?')}), "
        f"reviewer {reviewer_label}; scenario {run.get('scenario', '?')}"
    )
    if run.get("started_at") and run.get("ended_at"):
        lines.append(
            f"- Wall time: {round((run['ended_at'] - run['started_at']) / 60, 1)} min; "
            f"ended: {run.get('end_reason', '?')}"
        )
    if run.get("skill"):
        lines.append(f"- Skills: {run['skill']['version']} ({run['skill']['fingerprint']})")
    if "tokens" in author:
        lines.append(f"- Author tokens: {author['tokens']}")
    if "context_start" in author and "context_end" in author:
        lines.append(
            f"- Author context: {author['context_start']} -> {author['context_end']} "
            f"(+{author['context_end'] - author['context_start']})"
        )
    if "plan_5h_start" in author and "plan_5h_end" in author:
        lines.append(f"- Plan 5-hour use: {author['plan_5h_start']}% -> {author['plan_5h_end']}%")
    lines += [
        "",
        "| Round | CLI | Model | Gap min | Input | Cache read | Output | Uncached | New findings | Verdict |",
        "| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |",
    ]
    totals: Counter = Counter()
    raised: dict[str, dict] = {}
    for row in rounds:
        usage = row.get("usage", {})
        new = [f for f in row.get("findings", []) if f["id"] not in raised]
        for finding in new:
            raised[finding["id"]] = {**finding, "round": row["tag"]}
        for key in ("input_tokens", "cache_read_tokens", "output_tokens", "total_tokens"):
            totals[key] += usage.get(key, 0)
        gap_str = row.get("gap_minutes") if row.get("gap_minutes") is not None else "-"
        lines.append(
            f"| {row['tag']} | {row.get('cli', '')} | {row.get('model', '')} | {gap_str} | "
            f"{usage.get('input_tokens', 0)} | {usage.get('cache_read_tokens', 0)} | "
            f"{usage.get('output_tokens', 0)} | {usage.get('total_tokens', 0)} | {len(new)} | "
            f"{row.get('verdict', '')} |"
        )
    seen_input = totals["input_tokens"] + totals["cache_read_tokens"]
    ratio = f"{round(100 * totals['cache_read_tokens'] / seen_input)}%" if seen_input else "-"
    lines.append(
        f"| **Total** | | | | {totals['input_tokens']} | {totals['cache_read_tokens']} | "
        f"{totals['output_tokens']} | {totals['total_tokens']} | {len(raised)} | cache {ratio} |"
    )
    for row in rounds:
        if row.get("usage_fallback"):
            lines.append(f"\n- {row['tag']} used reported tokens ({row['usage_fallback']}).")
    last = latest_rulings(rulings)
    comments = owner_comments(ledger)
    families = Counter(row["family"] for row in last.values() if row.get("family"))
    by_owner = sum(1 for r in last.values() if r.get("by") == "owner")
    outcomes = {row["id"]: row["was"] for row in _jsonl(ledger / "outcomes.jsonl")}
    severity = Counter(f["severity"] for f in raised.values())
    ruling = Counter(r["ruling"] for r in last.values())
    reason = Counter(r["reason"] for r in last.values() if r["reason"])
    unruled = sorted(set(raised) - set(last), key=lambda i: int(i[2:]))
    owner_qs: set[str] = set()
    for path in ledger.glob("p*-r*-reply.md"):
        owner_qs |= set(OWNER_Q.findall(path.read_text()))
    cycles = _jsonl(ledger / "cycles.jsonl")
    if cycles:
        lines += [
            "",
            "| Fix cycle | Open before | Open after | New failing checks | Decision |",
            "| ---: | ---: | ---: | ---: | :--- |",
        ]
        lines += [
            f"| {c['cycle']} | {c['open_before']} | {c['open_after']} | {c['new_failing_checks']} | {c['decision']} |"
            for c in cycles
        ]
    lines += [
        "",
        f"- Findings: {len(raised)} ({', '.join(f'{k} {v}' for k, v in sorted(severity.items())) or 'none'})",
        f"- Rulings (last per finding): {', '.join(f'{k} {v}' for k, v in sorted(ruling.items())) or 'none'}",
        f"- Reasons: {', '.join(f'{k} {v}' for k, v in sorted(reason.items())) or 'none'}",
        f"- Problem families: {', '.join(f'{k} {v}' for k, v in families.most_common()) or 'not recorded'}",
        f"- Rulings set by the owner: {by_owner}",
        f"- Owner comments: {len(comments)}, without a result: "
        f"{', '.join(cid for cid, row in comments.items() if not row.get('changed')) or 'none'}",
        *([f"- Decisions shown or settled: {len(shown_decisions)}, waiting for the owner: "
           f"{', '.join(waiting_decisions(ledger)) or 'none'}"] if (shown_decisions := owner_decisions(ledger)) else []),
        f"- Later outcomes: right {sum(1 for v in outcomes.values() if v == 'right')}, "
        f"wrong {sum(1 for v in outcomes.values() if v == 'wrong')}",
        f"- Owner questions raised: {len(owner_qs)}",
        f"- Findings with no ruling: {', '.join(unruled) or 'none'}",
    ]
    try:
        allowance = saved_limits(ledger)[0] if ledger_kind(ledger) == "discuss" else None
        lines += [f"- {line[0].upper()}{line[1:]}" for line in report_lines(attempt_usage(ledger), allowance)]
    except LedgerError as error:
        lines.append(f"- Reviewer usage accounting unavailable: {error}")
    lines += decision_lines(rounds, last)
    return "\n".join(lines) + "\n"


def transcript(ledger: Path) -> str:
    tags = sorted({p.name.split("-prompt")[0] for p in ledger.glob("p*-r*-prompt.md")}, key=_round_key)
    parts = []
    for tag in tags:
        parts.append(f"# {tag}: author -> reviewer\n\n" + (ledger / f"{tag}-prompt.md").read_text())
        reply = ledger / f"{tag}-reply.md"
        if reply.exists():
            parts.append(f"# {tag}: reviewer -> author\n\n" + reply.read_text())
    return "\n\n---\n\n".join(parts) + "\n"


def cmd_stats(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    text = redact_text(stats(ledger))[0]
    write_record(ledger / "stats.md", text.encode("utf-8"))
    write_record(ledger / "transcript.md", redact_text(transcript(ledger))[0].encode("utf-8"))
    print(text)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("ledger")
    init.add_argument("--topic", required=True)
    init.add_argument("--scenario", default="")
    init.add_argument("--author-model", required=True)
    init.add_argument("--author-effort", default="")
    init.add_argument("--reviewer-cli", default="")
    init.add_argument("--reviewer-model", required=True)
    init.add_argument("--budget", type=int, default=500_000)
    init.add_argument("--rounds", type=int, help="explicit attempt cap per phase")
    init.add_argument("--phase", default="both", choices=PHASES)
    init.add_argument("--repo", action="append", default=[])
    init.add_argument("--author-context", type=int, help="the author session's context tokens at the start")
    init.add_argument("--plan-5h", type=int, help="the plan's 5-hour use in percent at the start")
    init.set_defaults(func=cmd_init)

    rule = sub.add_parser("rule")
    rule.add_argument("ledger")
    rule.add_argument("round")
    rule.add_argument("id")
    rule.add_argument("--ruling", required=True, choices=RULINGS)
    rule.add_argument("--reason", choices=REASONS)
    rule.add_argument("--note", default="")
    rule.add_argument("--by", default="author", choices=("author", "owner"))
    rule.add_argument("--decision", choices=DECISIONS, help="required for ACCEPT and PARTIAL")
    rule.add_argument("--why", default="", help="one-sentence reason of the decision")
    rule.add_argument("--severity", choices=SEVERITIES, help="final severity; default: the original one")
    rule.add_argument("--security", action="store_true", help="the finding is about security")
    rule.add_argument("--lower-agreed-by", choices=("reviewer", "owner"))
    rule.add_argument("--skip-agreed-by", choices=("reviewer", "owner"))
    rule.add_argument("--family", choices=FAMILIES, help="problem family; needed for ACCEPT and PARTIAL")
    rule.set_defaults(func=cmd_rule)

    com = sub.add_parser("comment")
    com.add_argument("ledger")
    com.add_argument("--text", required=True, help="the owner's own words, unchanged; - reads standard input")
    com.add_argument("--about", action="append", default=[], help="related F-n, OQ-n, FR-n or AC-n (repeatable)")
    com.add_argument("--family", choices=FAMILIES)
    com.add_argument("--answers", action="append", default=[], help="decision D-n this answers (repeatable; name each)")
    com.set_defaults(func=cmd_comment)

    res = sub.add_parser("comment-result")
    res.add_argument("ledger")
    res.add_argument("id")
    res.add_argument("--changed", required=True, help="what the comment changed, or why nothing changed")
    res.set_defaults(func=cmd_comment_result)

    dec = sub.add_parser("decision", help="save a decision text before it is shown to the owner")
    dec.add_argument("ledger")
    dec.add_argument("--text", required=True, help="the text as it will be shown; - reads standard input")
    dec.add_argument("--feature", required=True, help="feature folder or topic")
    dec.add_argument("--project", default="", help="default: the ledger's project folder")
    dec.add_argument("--about", action="append", default=[], help="related FR-n, F-n or OQ-n (repeatable)")
    kind = dec.add_mutually_exclusive_group()
    kind.add_argument("--settled", action="store_true",
                      help="needs no answer: settled in a discussion, or by the owner's --answer in a review")
    kind.add_argument("--assumption", action="store_true", help="a choice of the agent that needs no answer")
    dec.add_argument("--answer", default="", help="the recorded owner comment (C-n) that settled it")
    dec.add_argument("--replaces", default="", help="the earlier D-n whose text changed")
    dec.set_defaults(func=cmd_decision)

    dcl = sub.add_parser("decision-close", help="end the wait for a decision that no longer applies")
    dcl.add_argument("ledger")
    dcl.add_argument("id")
    dcl.add_argument("--why", required=True)
    dcl.set_defaults(func=cmd_decision_close)

    dout = sub.add_parser("decision-outcome", help="a problem that appeared after a decision")
    dout.add_argument("ledger")
    dout.add_argument("id")
    dout.add_argument("--problem", required=True)
    dout.add_argument("--evidence", default="")
    dout.add_argument("--missed-at", action="append", required=True, choices=MISSED_AT, help="repeatable")
    dout.set_defaults(func=cmd_decision_outcome)

    gap = sub.add_parser("check-records")
    gap.add_argument("ledger")
    gap.set_defaults(func=cmd_check_records)

    end = sub.add_parser("end")
    end.add_argument("ledger")
    end.add_argument("--reason", required=True, choices=END_REASONS)
    end.add_argument("--author-tokens", type=int, help="the author's tokens when known (a subagent's total)")
    end.add_argument("--author-context", type=int, help="the author session's context tokens at the end")
    end.add_argument("--plan-5h", type=int)
    end.set_defaults(func=cmd_end)

    out = sub.add_parser("outcome")
    out.add_argument("ledger")
    out.add_argument("id")
    out.add_argument("--was", required=True, choices=("right", "wrong"))
    out.add_argument("--note", default="")
    out.set_defaults(func=cmd_outcome)

    bud = sub.add_parser("budget")
    bud.add_argument("ledger")
    bud.add_argument("--budget", type=int, help="total allowance; must match the saved one for a discussion")
    bud.add_argument("--estimate", type=int, help="next reviewer round estimate in uncached tokens")
    bud.add_argument("--phase", help="phase of the next round (p1, p2) for its ceiling and attempt cap")
    bud.add_argument("--phase-ceiling", type=int, help="explicit token ceiling of that phase")
    bud.set_defaults(func=cmd_budget)

    rec = sub.add_parser("reconcile")
    rec.add_argument("ledger")
    rec.add_argument("tag")
    amount = rec.add_mutually_exclusive_group(required=True)
    amount.add_argument("--reserve", type=int, help="conservative estimate for an attempt with unknown usage")
    amount.add_argument("--measured", type=int, help="measured uncached tokens for the attempt")
    rec.add_argument("--source", required=True, help="where the amount comes from")
    rec.set_defaults(func=cmd_reconcile)

    cont = sub.add_parser("continue")
    cont.add_argument("ledger")
    cont.add_argument("--note", default="")
    cont.add_argument("--add-budget", type=int, default=0)
    cont.add_argument("--add-rounds", type=int, default=0)
    cont.add_argument("--phase", default="")
    cont.set_defaults(func=cmd_continue)

    prep = sub.add_parser("prepare")
    prep.add_argument("ledger")
    prep.add_argument("--kind", required=True, choices=("pr-review",))
    prep.add_argument("--target", help="continuing a review started before ledger markers: its target")
    prep.add_argument("--base", help="the pinned base commit of that review")
    prep.add_argument("--head", help="the pinned head commit of that review")
    prep.add_argument("--continue", dest="continuing", action="store_true",
                      help="the user explicitly continues the review in this ledger")
    prep.set_defaults(func=cmd_prepare)

    fresh = sub.add_parser("new-ledger")
    fresh.add_argument("--repo", required=True, help="the user's checkout")
    fresh.add_argument("--target", required=True, help="PR number or URL, branch, or working-tree")
    fresh.add_argument("--fix", action="store_true", help="for a review-and-fix run")
    fresh.set_defaults(func=cmd_new_ledger)

    taken = sub.add_parser("take-over")
    taken.add_argument("ledger")
    taken.set_defaults(func=cmd_take_over)

    owns = sub.add_parser("owns")
    owns.add_argument("ledger")
    owns.set_defaults(func=cmd_owns)

    prot = sub.add_parser("protect")
    prot.add_argument("ledger")
    prot.set_defaults(func=cmd_protect)

    cyc = sub.add_parser("cycle")
    cyc.add_argument("ledger")
    cyc.add_argument("k", type=int)
    cyc.add_argument("--open-before", type=int, required=True)
    cyc.add_argument("--open-after", type=int, required=True)
    cyc.add_argument("--new-failing-checks", type=int, default=0)
    cyc.add_argument("--open-owner", type=int, default=0, help="open OQ-n plus unconfirmed critical items")
    cyc.add_argument("--max-cycles", type=int, required=True)
    cyc.set_defaults(func=cmd_cycle)

    snapshot = sub.add_parser("snapshot")
    snapshot.add_argument("ledger")
    snapshot.add_argument("tag")
    snapshot.add_argument("prd")
    snapshot.add_argument("acceptance_criteria")
    snapshot.set_defaults(func=cmd_snapshot)

    check = sub.add_parser("check-snapshot")
    check.add_argument("ledger")
    check.add_argument("tag")
    check.set_defaults(func=cmd_snapshot)

    red = sub.add_parser("redact")
    red.add_argument("ledger")
    red.set_defaults(func=cmd_redact)

    stat = sub.add_parser("stats")
    stat.add_argument("ledger")
    stat.set_defaults(func=cmd_stats)

    for name, command in sub.choices.items():
        if name not in ("init", "new-ledger"):
            command.add_argument("--run", help="the run ID printed when the review ledger was prepared")

    args = parser.parse_args()
    try:
        if args.command not in ("init", "prepare", "new-ledger"):
            secure_existing(Path(args.ledger))
            if args.command != "take-over":
                require_owner(Path(args.ledger), args.run)
        return args.func(args)
    except LedgerError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
