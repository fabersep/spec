#!/usr/bin/env python3
"""Run and mechanically score the isolated master PRD benchmark."""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile

from codex_usage import LIVE_FLAGS, run_live
from codex_usage_probe import probe_live_usage
from doc_bench_settings import (
    MAX_ATTEMPTS, add_run_options, doc_validity, frozen_fingerprint, resolve_setting, run_identity, save_record,
)
from context_bench import (
    AGENT_CONFIG_DIRS, LockedKey, PreflightError,
    cli_env, make_home, parse_codex_events, processes_in,
    restore_key_lock, tool_leaks,
)

ROOT = Path(__file__).resolve().parents[1]
SUITE = "1b-init-prd"
ARM = "faber-init-master-prd"
PRD = Path("docs/master-prd.md")
INSTRUCTIONS = {"AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "GEMINI.md", "SKILL.md"}
CONFIG_DIRS = {*AGENT_CONFIG_DIRS, ".faber-atlas", ".faber", ".faber-memory", ".faber-cache"}
CONFIG_FILES = {".mcp.json", ".claude.json", "mcp.json", "mcp_config.json"}
PLACEHOLDER = re.compile(r"<[A-Za-z][^<>\n]*>|\{\{[^{}\n]+\}\}|\[(?:TODO|TBD)\]", re.I)
METRIC_NUMBER = re.compile(r"(?<![\w-])(?:[<>≤≥~]?\s*)?\d+(?:[.,]\d+)*(?:\s*[%×x])?", re.I)
FORMULA = re.compile(r"\w\s*=\s*\w|\w+\s+[*/÷×]\s+\w+|\bor\s+fewer\b", re.I)


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, timeout=120)


def numbered_items(section: str, prefix: str) -> dict:
    items = re.findall(r"^\s*(?:[-*+]\s+|\d+\.\s+)(.*)$", section, re.M)
    ids = [match[1] if (match := re.match(rf"\*{{0,2}}`?{prefix}-(\d{{2}})\b", item)) else None
           for item in items]
    return {"items": len(items), "ids": ids,
            "sequential": bool(ids) and ids == [f"{i:02d}" for i in range(1, len(ids) + 1)]}


def mechanical(document: str, template: str) -> dict:
    """Report deterministic structure checks and queue numbers/formulas for source review."""
    front = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", document, re.S)
    fields = dict(re.findall(r"^([a-z_]+):\s*([^\n#]+)", front[1], re.M)) if front else {}
    frontmatter = {name: fields.get(name, "").strip() == value for name, value in
                   {"id": "project.master_prd", "type": "master_prd", "status": "draft"}.items()}
    value = fields.get("last_updated", "").strip()
    try:
        frontmatter["last_updated"] = date.fromisoformat(value).isoformat() == value
    except ValueError:
        frontmatter["last_updated"] = False

    visible = re.sub(r"<!--.*?-->", "", document, flags=re.S)
    headings = re.sub(r"^\s*```[^\n]*\n.*?^\s*```[ \t]*$", "", visible, flags=re.M | re.S)
    expected = dict(re.findall(r"^## (\d+)\. (.+)$", template, re.M))
    parts = list(re.finditer(r"^## (\d+)\. (.+)$", headings, re.M))
    sections = {match[1]: match[2].strip() for match in parts}
    bodies = {match[1]: headings[match.end():parts[i + 1].start() if i + 1 < len(parts) else len(headings)]
              for i, match in enumerate(parts)}
    required = {number: sections.get(number) == title for number, title in expected.items()}
    metric_lines = []
    for section, body in bodies.items():
        for line in body.splitlines():
            if line.lstrip().startswith(("| Metric ID |", "#")):
                continue
            value = re.sub(r"\b(?:KPI|NG|GAP)-\d+\b|^\s*\d+\.\s+", "", line, flags=re.I)
            if METRIC_NUMBER.search(value) or (section == "8" and FORMULA.search(value)):
                metric_lines.append(line.strip())
    notation = re.sub(r"`[^\n`]*[/\\][^\n`]*`|<br\s*/?>", "", visible, flags=re.I)
    template_tokens = set(re.findall(r"\[[^\]\n]+\]", template))
    placeholders = PLACEHOLDER.findall(notation)
    placeholders.extend(token for token in re.findall(r"\[[^\]\n]+\]", notation) if token in template_tokens)
    return {
        "title": bool(re.search(r"^# .+Master Product Requirements Document \(PRD\)\s*$", headings, re.M)),
        "frontmatter": frontmatter,
        "sections": required,
        "sections_in_order": [match[1] for match in parts] == list(expected),
        "non_goals": numbered_items(bodies.get("7", ""), "NG"),
        "gaps": numbered_items(bodies.get("9", "").split("\n## ", 1)[0], "GAP"),
        "placeholders": placeholders,
        "metric_review_candidates": metric_lines,
        "checked_concerns": checked_concerns(headings),
    }


def checked_concerns(document: str) -> dict:
    """The Checked Concerns table exists and every None or N/A row names where it was checked or why (BEN-39)."""
    match = re.search(r"^### Checked Concerns[ \t]*\n(.*?)(?=^#{2,3} |\Z)", document, re.M | re.S)
    if not match:
        return {"present": False, "rows": 0, "unsupported_markers": []}
    lines = [line for line in match[1].splitlines() if line.lstrip().startswith("|")][2:]
    rows = [[cell.strip().strip("`").strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    unsupported = [row[0] for row in rows if len(row) >= 3 and row[1] in {"None", "N/A"}
                   and row[2] in {"", "—", "-", "None", "N/A"}]
    return {"present": True, "rows": len(rows), "unsupported_markers": unsupported}


def check_key_history(fixture: Path, key_path: Path) -> None:
    key = json.loads(key_path.read_text())
    if not key.get("sentinel") or not 10 <= len(key.get("facts", [])) <= 15 or not 2 <= len(key.get("absent", [])) <= 3:
        raise PreflightError("answer key needs a sentinel, 10–15 facts and 2–3 absent concerns")
    commit = key.get("commit", "")
    if not re.fullmatch(r"[0-9a-f]{7,64}", commit):
        raise PreflightError("answer key needs a fixture commit hash")
    if not git(fixture, "rev-parse", "HEAD").strip().startswith(commit):
        raise PreflightError("fixture HEAD differs from the answer key source revision")
    if (git(fixture, "log", "--all", "HEAD", "--root", "-m", "--full-history", "--text",
            f"-S{key['sentinel']}", "--format=%H")
            or git(fixture, "log", "--all", "HEAD", "--full-history", "--format=%H",
                   "--", f":(glob)**/{key_path.name}")):
        raise PreflightError(f"answer key appears in fixture history: {key_path.name}")


def prepare_clone(fixture: Path, repo: Path, *, architecture: bytes | None = None) -> str:
    repo.mkdir()
    excludes = [f":(exclude,glob)**/{name}" for name in sorted(INSTRUCTIONS | CONFIG_FILES)]
    excludes += [f":(exclude,glob)**/{name}/**" for name in sorted(CONFIG_DIRS)]
    archive = subprocess.run(["git", "-C", str(fixture), "archive", "HEAD", "--", ".",
                              f":(exclude){PRD.as_posix()}", *excludes],
                             capture_output=True, check=True, timeout=60)
    subprocess.run(["tar", "-xf", "-", "-C", str(repo)], input=archive.stdout, check=True, timeout=60)
    for path in repo.rglob("*"):
        if (path.name in INSTRUCTIONS | CONFIG_DIRS | CONFIG_FILES
                or path.is_symlink() and not path.resolve().is_relative_to(repo)):
            raise PreflightError(f"unexpected agent configuration or external symlink: {path.relative_to(repo)}")
    if os.path.lexists(repo / PRD):
        raise PreflightError("the source Master PRD is still present")
    git(repo, "init", "-q", "-b", "main", "--template=")
    git(repo, "add", "-f", "-A")
    common_tree = git(repo, "write-tree").strip()
    if architecture is not None:
        path = repo / "docs/architecture.md"
        if os.path.lexists(path):
            raise PreflightError("fixture already contains an architecture document")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(architecture)
        git(repo, "add", "-f", "--", "docs/architecture.md")
    git(repo, "-c", "user.name=Benchmark", "-c", "user.email=benchmark@example.invalid",
        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "Fixture snapshot")
    return common_tree


def configure_home(home: Path, args: argparse.Namespace) -> None:
    """Give the workspace tools write access only to the clone and temporary home."""
    blocked = {args.fixture, args.key.parent.parent}
    blocked.update(Path.home() / name for name in CONFIG_DIRS)
    paths = "".join(f"{json.dumps(str(path))} = \"deny\"\n" for path in sorted(blocked))
    (home / ".codex/config.toml").write_text(
        'default_permissions = "benchmark"\n'
        'approval_policy = "never"\n'
        'web_search = "disabled"\n'
        '[permissions.benchmark.filesystem]\n'
        '":root" = "read"\n'
        '":workspace_roots" = "write"\n'
        f'{json.dumps(str(home))} = "write"\n'
        f'{paths}'
        '[permissions.benchmark.network]\n'
        'enabled = false\n'
    )


def preflight(repo: Path, home: Path, args: argparse.Namespace) -> None:
    if git(repo, "rev-list", "--all", "--count").strip() != "1" or git(repo, "remote").strip():
        raise PreflightError("expected a single-commit fixture without remotes")
    for ancestor in repo.parents:
        if any((ancestor / name).exists() for name in INSTRUCTIONS | CONFIG_DIRS | CONFIG_FILES):
            raise PreflightError("agent configuration found in a clone ancestor")
    leaks = tool_leaks(home, repo, args.cli)
    if leaks:
        raise PreflightError("unexpected tool configuration: " + ", ".join(leaks))
    probe = subprocess.run(
        [args.cli, "sandbox", "--", "/bin/sh", "-c",
         'test -f README.md && touch .probe && rm .probe && '
         '! cat "$1" >/dev/null && ! cat "$2" >/dev/null && ! ls "$3" >/dev/null',
         "probe", str(args.key), str(args.fixture / "README.md"), str(args.key.parent.parent)],
        cwd=repo, env=cli_env(home, args.cli), capture_output=True, text=True, timeout=30,
    )
    if probe.returncode:
        raise PreflightError("sandbox or hidden-key isolation probe failed: " + probe.stderr.strip())


def run_attempt(args: argparse.Namespace, directory: Path, identity: dict, prompt: str, template: str) -> dict:
    with tempfile.TemporaryDirectory(prefix="spec-prd-", dir="/private/tmp" if Path("/private/tmp").is_dir() else "/tmp") as scratch:
        root = Path(scratch)
        repo = root / "repo"
        home = make_home(root, Path.home(), args.cli)
        configure_home(home, args)
        prepare_clone(args.fixture, repo)
        key_sha256 = frozen_fingerprint(args.key, required=args.setting != "direct")
        if key_sha256 != args.frozen_key_sha256:
            raise PreflightError("answer key changed before the attempt")
        with LockedKey(args.key.parent):
            preflight(repo, home, args)
            probe_live_usage(args.cli)
            command = [args.cli, "exec", "--json", *LIVE_FLAGS, "--ignore-rules",
                       "-m", args.model, "-c", f"model_reasoning_effort={args.effort}", "-C", str(repo), prompt]
            started = datetime.now(timezone.utc)
            stdout, stderr, exit_code, ceiling, usage = run_live(
                command, repo, cli_env(home, args.cli), args.timeout, args.ceiling,
            )
            ended = datetime.now(timezone.utc)
            leftover = processes_in(root)
            for pid in leftover:
                try:
                    os.kill(pid, signal.SIGTERM)
                except ProcessLookupError:
                    continue
            output = repo / PRD
            document = (output.read_text() if output.is_file() and not output.is_symlink()
                        and output.resolve().is_relative_to(repo) else None)

        (directory / "events.jsonl").write_text(stdout)
        (directory / "stderr.txt").write_text(stderr)
        lines = stdout.splitlines()
        watched = [str(Path.home()), str(args.key.parent.parent), str(args.fixture)]
        metrics = parse_codex_events(lines, str(repo), watched)
        metrics.update(usage)
        validity, reason = doc_validity(metrics, stderr, exit_code, leftover, ceiling, document is not None)
        record = {
            **identity, **metrics, "home": str(home), "preflight": "passed",
            "started_at": started.isoformat(), "ended_at": ended.isoformat(),
            "wall_seconds": (ended - started).total_seconds(), "exit_code": exit_code,
            "validity": validity, "invalid_reason": reason, "leftover_pids": leftover, "output_files": [],
            "working_tree": git(repo, "status", "--porcelain", "--untracked-files=all").splitlines(),
            "mechanical": None, "output_missing": document is None, "key_sha256": key_sha256,
        }
        if document is not None:
            artifact = directory / PRD.name
            artifact.write_text(document)
            record.update(output_files=[str(artifact)], mechanical=mechanical(document, template))
        return record


def run_case(args: argparse.Namespace, identity: dict, prompt: str, template: str) -> int:
    case_dir = args.out / args.case
    case_dir.mkdir(mode=0o700, exist_ok=True)
    records = [json.loads(path.read_text()) for path in args.out.glob("*/attempt-*/record.json")]
    shared = {key: value for key, value in identity.items() if key in {"suite", "arm", "cli", "setting", "model", "effort", "prompt_sha256"}}
    if any(any(record.get(key, "direct" if key == "setting" else None) != value for key, value in shared.items()) for record in records):
        raise PreflightError("stored records use a different run configuration")
    if any(record["token_budget"] != args.budget for record in records):
        raise PreflightError("stored records use a different suite budget")
    selected = [record for record in records if record["case"] == args.case]
    if any(record["fixture_commit"] != identity["fixture_commit"] for record in selected):
        raise PreflightError("stored records use a different fixture revision")
    if args.case == "large" and not any(record["case"] == "medium" and record["validity"] == "valid"
                                        for record in records):
        raise PreflightError("a valid medium pilot is required")
    used = sum(record["total_tokens"] for record in records)
    if any(record.get("tokens_unknown") and record["validity"] not in {"quota", "ceiling"} for record in records):
        print("Previous attempt had no usage event. Results are partial.")
        return 4
    if any(record["validity"] in {"valid", "ceiling"} for record in selected):
        print("Finished repetition already recorded.")
        return 0
    invalid = sum(record["validity"] == "invalid" for record in selected)
    index = max((int(path.name.split("-")[1]) for path in case_dir.glob("attempt-*")), default=0)
    while used < args.budget and invalid < MAX_ATTEMPTS:
        index += 1
        directory = case_dir / f"attempt-{index}"
        directory.mkdir(mode=0o700)
        try:
            record = run_attempt(args, directory, identity, prompt, template)
        except PreflightError as exc:
            (directory / "preflight-error.txt").write_text(f"{exc}\n")
            raise
        used += record["total_tokens"]
        record.update(token_budget=args.budget, tokens_used=used, budget_reached=used >= args.budget)
        save_record(directory / "record.json", record)
        validity = record["validity"]
        print(f"Attempt {index}: {validity} ({used}/{args.budget} uncached tokens, {record['invalid_reason'] or 'completed'})",
              flush=True)
        if validity == "quota":
            print("Paused on quota or rate limit. Rerun the same command to resume.")
            return 5
        if record.get("tokens_unknown") and validity != "ceiling":
            print("Attempt ended without a usage event. Results are partial.")
            return 4
        if validity in {"valid", "ceiling"}:
            return 0
        if used >= args.budget:
            break
        invalid += 1

    if used >= args.budget:
        print("Token budget reached. Results are partial.")
        return 4
    print("No valid run after three invalid attempts.")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", required=True, type=Path)
    parser.add_argument("--key", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--case", choices=("medium", "large"), required=True)
    parser.add_argument("--confirm-pilot", action="store_true", help="Operator approved proceeding after a valid pilot.")
    parser.add_argument("--cli", choices=("codex",), required=True)
    add_run_options(parser)
    parser.add_argument("--budget", type=int, help="Total uncached token budget for the suite.")
    args = parser.parse_args()
    resolve_setting(parser, args)
    if args.budget is None:
        args.budget = MAX_ATTEMPTS * args.ceiling
    if min(args.budget, args.ceiling, args.timeout) <= 0:
        parser.error("budget, ceiling and timeout must be positive")
    if args.dry_run:
        print(json.dumps({**run_identity(args), "case": args.case, "ceiling": args.ceiling,
                          "budget": args.budget}, indent=2))
        return 0
    return benchmark(args, parser)


def benchmark(args: argparse.Namespace, parser: argparse.ArgumentParser, *, attempt: Path | None = None) -> int | dict:
    if args.case == "large" and not args.confirm_pilot and attempt is None:
        parser.error("the large case requires operator confirmation after the pilot")
    args.fixture, args.key, args.out = (path.resolve() for path in (args.fixture, args.key, args.out))
    suite_dir = args.key.parent.parent
    if (args.key.parent.name != "keys" or args.key.name != f"{SUITE}-{args.case}-key.json"
            or not args.out.is_relative_to(suite_dir) or args.out.is_relative_to(args.key.parent)):
        parser.error("use a private suite directory containing keys/ and the output directory")
    if any(suite_dir.is_relative_to(repo) or repo.is_relative_to(suite_dir) for repo in (ROOT, args.fixture)):
        parser.error("keys and raw runs must be outside the source and fixture repositories")
    if git(args.fixture, "rev-parse", "--show-toplevel").strip() != str(args.fixture):
        parser.error("--fixture must be the root of a Git checkout")

    template = (ROOT / "templates/master-prd.md").read_text()
    skill = (ROOT / "skills/faber-init-master-prd/SKILL.md").read_text()
    rules = (ROOT / "rules/documentation-rules.md").read_text()
    prompt = ("Apply faber-init-master-prd to this repository in brownfield mode and write docs/master-prd.md. "
              "The complete skill and its Step 1 materials follow. Inspect only the local fixture repository.\n\n"
              f"## Skill\n{skill}\n## Documentation rules\n{rules}\n## Master PRD template\n{template}")
    identity = {
        "suite": SUITE, "case": args.case, "arm": ARM, **run_identity(args),
        "pilot_confirmed": args.confirm_pilot,
        "fixture_commit": git(args.fixture, "rev-parse", "HEAD").strip(),
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
    }
    os.umask(0o077)
    with (suite_dir / ".prd-bench.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error("another run is using this benchmark directory")
        try:
            restore_key_lock(args.key.parent)
            check_key_history(args.fixture, args.key)
            fingerprint = frozen_fingerprint(args.key, required=args.setting != "direct")
            if getattr(args, "frozen_key_sha256", fingerprint) != fingerprint:
                raise PreflightError("answer key changed since the matrix was planned")
            args.frozen_key_sha256 = fingerprint
            if attempt is not None:
                return run_attempt(args, attempt, identity, prompt, template)
            args.out.mkdir(mode=0o700, exist_ok=True)
            return run_case(args, identity, prompt, template)
        except PreflightError as exc:
            if attempt is not None:
                raise
            print(f"Benchmark stopped: {exc}", flush=True)
            return 3


if __name__ == "__main__":
    raise SystemExit(main())
