#!/usr/bin/env python3
"""Run the Master PRD orientation pilot or the operator-approved remaining cases.

The private key contains tasks.json (sentinel, commit, and tasks with id, prompt,
and grading rubric) and tests/ (a shared fixture helper and one core test per
case). Product alignment is graded against the rubric from each saved patch.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

from context_bench import (
    LockedKey, PreflightError, classify, cli_env, load_records, make_home,
    parse_codex_events, processes_in, restore_key_lock, save_output,
    tap_counts, tool_leaks,
)
from prd_bench import CONFIG_DIRS, CONFIG_FILES, INSTRUCTIONS, PRD, git

ROOT = Path(__file__).resolve().parents[1]
SUITE = "2b-master-prd-orientation"
ARMS = ("A", "B")
KEY_FILE = "tasks.json"
TEST_HELPER = "orientation-fixture.ts"
CODEX_HELPERS = ("codex-code-mode-host", "codex-exec-server")
TOOL_START_FAILURE = re.compile(r"failed to spawn (?:code-mode host|exec server)", re.IGNORECASE)
PIN_INSTALLER = """
import { loadCatalog, shippedPins, defaultOnIds, pinsVersion, syncGlobalBlock } from
  './src/pins.mjs';
import { getPackageVersion } from './src/installer.mjs';
const [root, home] = process.argv.slice(1);
const pins = shippedPins(loadCatalog(root));
if (!defaultOnIds(pins).includes('context')) throw new Error('context is not default-on');
const result = syncGlobalBlock('codex', home, ['context'], {
  pins, version: pinsVersion(pins, getPackageVersion()),
});
if (result.after?.join() !== 'context') throw new Error('unexpected global pins');
"""


def read_inputs(args: argparse.Namespace) -> tuple[list[dict], dict[str, bytes], dict]:
    key = json.loads((args.key / KEY_FILE).read_text())
    tasks, sentinel = key["tasks"], key["sentinel"]
    ids = [task["id"] for task in tasks]
    if (not 6 <= len(ids) <= 8 or len(ids) != len(set(ids))
            or not all(re.fullmatch(r"[A-Za-z0-9_-]+", case) for case in ids)
            or not sentinel or not all(task["prompt"] and task["aligned"] for task in tasks)):
        raise PreflightError("expected 6–8 unique cases with prompts, rubrics and a key sentinel")
    tests = {name: (args.key / "tests" / name).read_bytes()
             for name in [TEST_HELPER, *(f"{case}-core.test.ts" for case in ids)]}
    revision = git(args.fixture, "rev-parse", "HEAD").strip()
    if git(args.fixture, "rev-parse", "--show-toplevel").strip() != str(args.fixture):
        raise PreflightError("fixture must be the root of its Git repository")
    if revision != key["commit"]:
        raise PreflightError("fixture HEAD differs from the grading revision")
    for repo in (args.fixture, ROOT):
        if args.key.parent.is_relative_to(repo) or repo.is_relative_to(args.key.parent):
            raise PreflightError("the private suite directory must be separate from both repositories")
    if not args.out.is_relative_to(args.key.parent):
        raise PreflightError("keep the key and run artifacts under the same private suite directory")
    digest = hashlib.sha256((args.key / KEY_FILE).read_bytes())
    for name, content in sorted(tests.items()):
        digest.update(hashlib.sha256(name.encode()).digest())
        digest.update(hashlib.sha256(content).digest())
    identity = {"suite": SUITE, "cli": args.cli, "model": args.model, "effort": args.effort,
                "fixture_commit": revision, "key_hash": digest.hexdigest(),
                "pin_source": hashlib.sha256((ROOT / "rules/project-context.md").read_bytes()).hexdigest()}
    args.sentinel = sentinel
    return tasks, tests, identity


def verify_key_history(repo: Path, sentinel: str, names: list[str]) -> None:
    options = ("log", "--all", "HEAD", "--root", "-m", "--full-history", "--format=%H")
    content = git(repo, *options, "--text", f"-S{sentinel}")
    matches = git(repo, *options, "--name-only", "--", *(f":(glob)**/{name}" for name in names))
    if content or matches:
        detail = ", ".join(dict.fromkeys((content + matches).split()))
        raise PreflightError("answer key marker or filename is reachable from Git: " + detail)


def prepare_clone(args: argparse.Namespace, repo: Path, arm: str) -> None:
    repo.mkdir()
    excludes = [f":(exclude){PRD.as_posix()}"] if arm == "A" else []
    archive = subprocess.run(["git", "-C", str(args.fixture), "archive", "HEAD", "--", ".", *excludes],
                             capture_output=True, check=True, timeout=60)
    subprocess.run(["tar", "-xf", "-", "-C", str(repo)], input=archive.stdout, check=True, timeout=60)
    for path in repo.rglob("*"):
        if (path.name in CONFIG_DIRS | CONFIG_FILES | (INSTRUCTIONS - {"AGENTS.md"})
                or path.name == "AGENTS.md" and path != repo / "AGENTS.md"
                or path.is_symlink()):
            raise PreflightError("unexpected agent configuration or symlink in fixture")
    rules = repo / "AGENTS.md"
    if rules.exists() and "faber-spec:pins:" in rules.read_text():
        raise PreflightError("fixture already contains FaberSEP pins")
    if (repo / PRD).is_file() != (arm == "B"):
        raise PreflightError("Master PRD presence does not match the intended arm")
    git(repo, "init", "-q", "-b", "main", "--template=")
    git(repo, "add", "-f", "-A")
    git(repo, "-c", "user.name=Benchmark", "-c", "user.email=benchmark@example.invalid",
        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "Fixture snapshot")


def preflight(args: argparse.Namespace, repo: Path, home: Path, arm: str, names: list[str]) -> None:
    if git(repo, "rev-list", "--all", "--count").strip() != "1" or git(repo, "remote").strip():
        raise PreflightError("expected one commit and no remotes")
    verify_key_history(repo, args.sentinel, names)
    for ancestor in repo.parents:
        if any((ancestor / name).exists() for name in INSTRUCTIONS | CONFIG_DIRS | CONFIG_FILES):
            raise PreflightError("unexpected agent configuration above the checkout")
    leaks = tool_leaks(home, repo, args.cli)
    if leaks:
        raise PreflightError("other tools reachable: " + ", ".join(leaks))
    blocked = {args.fixture, args.key.parent, ROOT}
    blocked.update(Path.home() / name for name in CONFIG_DIRS)
    paths = "".join(f'{json.dumps(str(path))} = "deny"\n' for path in sorted(blocked))
    (home / ".codex/config.toml").write_text(
        'default_permissions = "benchmark"\napproval_policy = "never"\nweb_search = "disabled"\n'
        '[features]\nmemories = false\nplugins = false\nmulti_agent = false\n'
        'multi_agent_v2 = false\nskip_host_skill_discovery = true\n'
        '[permissions.benchmark.filesystem]\n":root" = "read"\n":workspace_roots" = "write"\n'
        f'{json.dumps(str(home))} = "write"\n{paths}'
        '[permissions.benchmark.network]\nenabled = false\n'
    )
    if arm == "B":
        subprocess.run(["node", "--input-type=module", "-e", PIN_INSTALLER, str(ROOT), str(home)],
                       cwd=ROOT, capture_output=True, text=True, check=True, timeout=30)
    probe = subprocess.run(
        [args.executable, "sandbox", "--", "/bin/sh", "-c",
         '"$4" --version >/dev/null && test -f README.md && touch .probe && rm .probe && '
         '! cat "$1" >/dev/null && ! cat "$2" >/dev/null && ! ls "$3" >/dev/null && node --version',
         "probe", str(args.key / KEY_FILE), str(args.fixture / "README.md"), str(args.key.parent),
         args.executable],
        cwd=repo, env=cli_env(home, args.cli), capture_output=True, text=True, timeout=30,
    )
    match = re.fullmatch(r"v(\d+)\.(\d+)\.\d+\s*", probe.stdout)
    if probe.returncode or not match or tuple(map(int, match.groups())) < (22, 6):
        raise PreflightError("sandbox isolation or Node.js probe failed: " + probe.stderr.strip())


def test_error(reason: str) -> dict:
    return {"passed": 0, "failed": 0, "ok": False, "error": reason, "stdout": "", "stderr": ""}


def run_tests(args: argparse.Namespace, repo: Path, home: Path, files: list[str]) -> dict:
    if not files:
        return test_error("no test files")
    try:
        proc = subprocess.run(
            [args.executable, "sandbox", "--", "node", "--experimental-strip-types", "--test",
             "--test-reporter=tap", *files],
            cwd=repo, env=cli_env(home, args.cli), capture_output=True, text=True, timeout=120,
        )
    except subprocess.TimeoutExpired:
        return test_error("test timeout")
    passed, failed = tap_counts(proc.stdout)
    error = "test runner produced no usable results" if not (passed or failed) or (
        proc.returncode and not failed) else ""
    return {"passed": passed, "failed": failed, "ok": not error and failed == 0,
            "error": error, "stdout": proc.stdout, "stderr": proc.stderr}


def score_core(args: argparse.Namespace, repo: Path, home: Path, case: str, tests: dict[str, bytes]) -> dict:
    parent = repo / "tests"
    private = parent / "_orientation_private"
    if parent.is_symlink() or (parent.exists() and not parent.is_dir()) or private.exists() or private.is_symlink():
        return test_error("candidate replaced the grading path")
    private.mkdir(parents=True)
    core = f"{case}-core.test.ts"
    for name in (TEST_HELPER, core):
        (private / name).write_bytes(tests[name])
    return run_tests(args, repo, home, [str((private / core).relative_to(repo))])


def classify_attempt(metrics: dict, stderr: str, exit_code: int | None, leftover: list[int]) -> tuple[str, str]:
    validity, reason = classify(metrics, stderr, exit_code is None, leftover)
    if validity == "valid":
        if TOOL_START_FAILURE.search(stderr):
            return "invalid", "tool-host-start-failed"
        if exit_code != 0:
            return "invalid", "nonzero-exit"
    return validity, reason


def run_attempt(args: argparse.Namespace, case: dict, arm: str, tests: dict[str, bytes],
                raw: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="spec-orientation-") as scratch:
        root = Path(scratch).resolve()
        repo = root / "repo"
        home = make_home(root, Path.home(), args.cli)
        prepare_clone(args, repo, arm)
        preflight(args, repo, home, arm, [KEY_FILE, *tests])
        existing = git(repo, "ls-files", "--", "tests").splitlines()
        existing = [name for name in existing if name.endswith(".test.ts")]
        prompt = (case["prompt"] + "\n\nImplement the request in the current repository. "
                  "If the request leaves a product decision open, make that decision. "
                  "Keep the existing tests passing and briefly describe your implementation.")
        command = [args.executable, "exec", "--ephemeral", "--json", "-m", args.model,
                   "-c", f"model_reasoning_effort={args.effort}", "-C", str(repo), prompt]
        started = time.time()
        try:
            proc = subprocess.run(command, cwd=repo, env=cli_env(home, args.cli), stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, timeout=args.timeout)
            stdout, stderr, exit_code = proc.stdout, proc.stderr, proc.returncode
        except subprocess.TimeoutExpired as exc:
            stdout = (exc.stdout or b"").decode(errors="replace")
            stderr = (exc.stderr or b"").decode(errors="replace")
            exit_code = None
        ended = time.time()
        raw.mkdir()
        (raw / "events.jsonl").write_text(stdout)
        (raw / "stderr.txt").write_text(stderr)
        metrics = parse_codex_events(stdout.splitlines(), str(repo),
                                     [str(Path.home()), str(args.fixture), str(ROOT), str(args.key.parent)])
        leftover = processes_in(root)
        for pid in leftover:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                continue
        validity, reason = classify_attempt(metrics, stderr, exit_code, leftover)
        patch = raw / "output.patch"
        save_output(repo, patch)
        record = {**metrics, "case": case["id"], "arm": arm, "started_at": started, "ended_at": ended,
                  "wall_s": round(ended - started, 1), "exit_code": exit_code, "preflight": "passed",
                  "home": str(home),
                  "tokens_unknown": not any(re.match(r'\s*\{"type"\s*:\s*"turn.completed"', line)
                                            for line in stdout.splitlines()),
                  "validity": validity, "reason": reason, "output_files": [str(patch)]}
        if validity == "valid":
            record["existing"] = run_tests(args, repo, home, existing)
            record["core"] = score_core(args, repo, home, case["id"], tests)
        return record


def execute(args: argparse.Namespace, tasks: list[dict], tests: dict[str, bytes], identity: dict) -> int:
    records = load_records(args.out)
    if any(any(row.get(name) != value for name, value in identity.items()) for row in records):
        raise PreflightError("existing run records use a different model, fixture, pin, or key")
    if any(row["tokens_unknown"] and row["validity"] != "quota" for row in records):
        print("Partial: an earlier attempt has unknown token usage.")
        return 4
    valid = {(row["case"], row["arm"]) for row in records if row["validity"] == "valid"}
    pilot = {(tasks[0]["id"], arm) for arm in ARMS}
    if args.confirm_full:
        if not pilot <= valid:
            raise PreflightError("full run requires a valid pilot for both arms in this output directory")
        tasks = tasks[1:]
    else:
        tasks = tasks[:1]
    used = sum(row["total_tokens"] for row in records)
    for case in tasks:
        for arm in ARMS:
            if (case["id"], arm) in valid:
                continue
            previous = [row for row in records if row["case"] == case["id"] and row["arm"] == arm]
            invalid = sum(row["validity"] == "invalid" for row in previous)
            remaining = 1 + args.retries - invalid
            for attempt in range(len(previous) + 1, len(previous) + 1 + remaining):
                if used >= args.budget:
                    print(f"Partial: uncached token budget reached ({used:,}/{args.budget:,}).")
                    return 4
                stem = f"{case['id']}-{arm}-{attempt}"
                raw = args.out / stem
                if raw.exists():
                    raise PreflightError(f"unrecorded attempt {stem}; inspect the transcript before resuming")
                record = {**identity, **run_attempt(args, case, arm, tests, raw), "attempt": attempt}
                pending = args.out / f"{stem}.pending"
                pending.write_text(json.dumps(record, indent=2) + "\n")
                pending.replace(args.out / f"{stem}.json")
                used += record["total_tokens"]
                print(f"{stem}: {record['validity']} {record['reason']} | "
                      f"{record['total_tokens']:,} uncached tokens", flush=True)
                if record["validity"] == "quota":
                    print("Paused on quota. Resume with the same arguments once quota is available.")
                    return 5
                if record["tokens_unknown"]:
                    print("Partial: the last attempt has unknown token usage.")
                    return 4
                if record["validity"] == "valid":
                    valid.add((case["id"], arm))
                    break
    print(f"Uncached tokens used across all attempts: {used:,}/{args.budget:,}.")
    return 0 if all((case["id"], arm) in valid for case in tasks for arm in ARMS) else 2


def verify_arms(args: argparse.Namespace, names: list[str]) -> None:
    for arm in ARMS:
        with tempfile.TemporaryDirectory(prefix="spec-orientation-check-") as scratch:
            root = Path(scratch).resolve()
            repo = root / "repo"
            home = make_home(root, Path.home(), args.cli)
            prepare_clone(args, repo, arm)
            preflight(args, repo, home, arm, names)
        print(f"{arm}: preflight passed", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("fixture", "key", "out"):
        parser.add_argument(f"--{path}", required=True, type=lambda value: Path(value).expanduser().resolve())
    parser.add_argument("--cli", choices=["codex"], default="codex")
    parser.add_argument("--model", required=True)
    parser.add_argument("--effort", default="low")
    parser.add_argument("--budget", required=True, type=int, help="uncached input plus output across resumes")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--retries", type=int, choices=range(3), default=2)
    parser.add_argument("--confirm-full", action="store_true", help="run remaining cases after approval")
    parser.add_argument("--preflight-only", action="store_true", help="check both arms without running the model")
    args = parser.parse_args()
    # Check workspace prerequisites even when a pilot can resume without running a new session.
    if args.budget <= 0 or args.timeout <= 0:
        parser.error("budget and timeout must be positive")
    if args.out == args.key or args.out.is_relative_to(args.key) or args.key.is_relative_to(args.out):
        parser.error("keys and run records must use separate directories")
    try:
        os.umask(0o077)
        with (args.key.parent / ".orientation.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise PreflightError("the orientation suite is already running") from exc
            restore_key_lock(args.key)
            tasks, tests, identity = read_inputs(args)
            verify_key_history(args.fixture, args.sentinel, [KEY_FILE, *tests])
            args.out.mkdir(parents=True, exist_ok=True, mode=0o700)
            installed = shutil.which(args.cli)
            if installed is None:
                raise PreflightError(f"{args.cli} executable is unavailable")
            with tempfile.TemporaryDirectory(prefix="spec-orientation-cli-") as tool_dir:
                # Stage only the CLI executables, apart from the real CLI home and its settings.
                binary = Path(installed).resolve()
                runtime = Path(tool_dir).resolve()
                args.executable = shutil.copy2(binary, runtime / args.cli)
                for name in CODEX_HELPERS:
                    helper = binary.with_name(name)
                    if helper.is_file():
                        shutil.copy2(helper, runtime / name)
                with LockedKey(args.key):
                    verify_arms(args, [KEY_FILE, *tests])
                    if args.preflight_only:
                        return 0
                    return execute(args, tasks, tests, identity)
    except (OSError, ValueError, KeyError, PreflightError, subprocess.SubprocessError) as exc:
        print(f"Stopped: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
