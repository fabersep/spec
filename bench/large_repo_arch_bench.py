#!/usr/bin/env python3
"""Run the paired large-repository architecture benchmark (FR-14).

Keep the case manifest and raw output outside the fixture and this repository.
The manifest contains a fixture commit, a unique sentinel and ordered cases
with an id, a prompt and the expected production paths in targets.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from arch_bench import ARCH, ROOT, check_key_history, git
from context_bench import (
    DENIED_RE, SANDBOX_NOISE_RE, LockedKey, PreflightError, classify, cli_env, make_home, parse_codex_events,
    processes_in, restore_key_lock, save_output,
)
from prd_bench import configure_home, preflight, prepare_clone


SUITE = "2a-large-repo-arch"
ARMS = ("A", "B")
PROMPT_TAIL = (
    "\n\nImplement the change in this checkout. Add or update a focused test if appropriate. "
    "Use only this checkout and the local commands available to you. Keep the change focused. "
    "Do not run build or test commands in this isolated snapshot. Summarize the change."
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def install_context(home: Path, cli: str) -> None:
    script = """
import { readFileSync } from 'node:fs';
import { defaultOnIds, loadCatalog, pinsVersion, shippedPins, syncGlobalBlock } from './src/pins.mjs';
const [root, home, cli] = process.argv.slice(1);
const pins = shippedPins(loadCatalog(root));
if (!defaultOnIds(pins).includes('context')) throw new Error('Context pin is not default-on');
const pkg = JSON.parse(readFileSync('package.json', 'utf8'));
const result = syncGlobalBlock(cli, home, ['context'], { pins, version: pinsVersion(pins, pkg.version) });
if (result.error || result.after.join(',') !== 'context') throw new Error('Context pin install failed');
"""
    subprocess.run(
        ["node", "--input-type=module", "-e", script, str(ROOT), str(home), cli],
        cwd=ROOT, check=True, timeout=30,
    )


def validate_private_paths(args: argparse.Namespace) -> None:
    for private in (args.key, args.out, args.architecture):
        if private.is_relative_to(ROOT) or private.is_relative_to(args.fixture):
            raise PreflightError("keep the key, architecture handoff and raw output outside the repositories")
    if not args.out.is_relative_to(args.key.parent):
        raise PreflightError("keep raw output with its private case manifest")
    if not args.architecture.is_relative_to(args.key.parent.parent):
        raise PreflightError("the verified handoff must be inside the benchmark's sandbox-denied root")


def validate_inputs(args: argparse.Namespace) -> tuple[dict, bytes]:
    key = json.loads(args.key.read_text())
    check_key_history(args.fixture, args.key)
    if key.get("commit") != git(args.fixture, "rev-parse", "HEAD").strip():
        raise PreflightError("fixture commit differs from the case manifest")
    cases = key["cases"]
    if not 6 <= len(cases) <= 8 or len({case["id"] for case in cases}) != len(cases):
        raise PreflightError("expected six to eight distinct cases")
    for case in cases:
        if not re.fullmatch(r"[a-z0-9-]+", case["id"]) or not case["prompt"].strip() or not case["targets"]:
            raise PreflightError("invalid case metadata")
        for target in case["targets"]:
            path = Path(target)
            if path.is_absolute() or ".." in path.parts:
                raise PreflightError("expected production paths must be fixture-relative")
            if git(args.fixture, "cat-file", "-t", f"HEAD:{path.as_posix()}").strip() != "blob":
                raise PreflightError("expected production file is missing from the fixture")
    architecture = args.architecture.read_bytes()
    if digest(architecture) != key["verified_architecture_sha256"]:
        raise PreflightError("architecture does not match the verified handoff")
    return key, architecture


def signal_group(pid: int, signum: int) -> None:
    try:
        os.killpg(pid, signum)
    except ProcessLookupError:
        pass


def execute_subject(
    args: argparse.Namespace, repo: Path, home: Path, prompt: str,
) -> tuple[str, str, int | None, list[int]]:
    command = [
        args.cli, "exec", "--json", "-m", args.model, "-c", f"model_reasoning_effort={args.effort}",
        "-C", str(repo), prompt,
    ]
    with subprocess.Popen(
        command, cwd=repo, env=cli_env(home, args.cli), stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", start_new_session=True,
    ) as process:
        timed_out = False
        try:
            stdout, stderr = process.communicate(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            signal_group(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate()
        leftover = processes_in(repo.parent)
        if leftover:
            signal_group(process.pid, signal.SIGKILL)
        return stdout, stderr, None if timed_out else process.returncode, leftover


def rollout_payloads(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    payloads = []
    for line in path.read_text(errors="replace").splitlines():
        try:
            payloads.append(json.loads(line).get("payload", {}))
        except json.JSONDecodeError:
            # A stopped process can leave a partial final event.
            continue
    return payloads


def last_usage(payloads: list[dict]) -> dict:
    for payload in reversed(payloads):
        if payload.get("type") == "token_count" and payload.get("info"):
            return payload["info"]["total_token_usage"]
    return {}


def nested_tool_denied(payloads: list[dict]) -> bool:
    for payload in payloads:
        if payload.get("type") not in {"function_call_output", "custom_tool_call_output"}:
            continue
        output = payload.get("output", [])
        texts = [output] if isinstance(output, str) else [item.get("text", "") for item in output]
        for text in texts:
            try:
                result = json.loads(text)
            except ValueError:
                continue
            if isinstance(result, dict) and result.get("exit_code"):
                lines = result.get("output", "").splitlines()
                if any(DENIED_RE.search(line) and not SANDBOX_NOISE_RE.search(line) for line in lines):
                    return True
    return False


def account_usage(metrics: dict, stdout: str, payloads: list[dict]) -> bool:
    events = [line for line in stdout.splitlines() if '"type":"turn.' in line]
    if any('"turn.completed"' in event for event in events):
        return True
    usage = last_usage(payloads)
    if usage:
        cached = usage["cached_input_tokens"]
        uncached = usage["input_tokens"] - cached
        output = usage["output_tokens"]
        metrics.update(input_tokens=uncached, cache_read_tokens=cached, output_tokens=output,
                       total_tokens=uncached + output)
    # Partial usage is a known lower bound, so it cannot open the next run.
    return not payloads and not events


def record_run(args: argparse.Namespace, case: dict, arm: str, architecture: bytes, directory: Path) -> dict:
    directory.mkdir(mode=0o700, parents=True)
    with tempfile.TemporaryDirectory(prefix="spec-large-arch-", dir="/private/tmp" if Path("/private/tmp").is_dir() else "/tmp") as scratch:
        root = Path(scratch).resolve()
        repo = root / "repo"
        home = make_home(root, Path.home(), args.cli)
        configure_home(home, args)
        common_tree = prepare_clone(args.fixture, repo, architecture=architecture if arm == "B" else None)
        if arm == "A" and os.path.lexists(repo / ARCH):
            raise PreflightError("unexpected source context document")
        prompt = case["prompt"] + PROMPT_TAIL
        with (directory / "started").open("w") as marker, LockedKey(args.key.parent):
            preflight(repo, home, args)
            if arm == "B":
                install_context(home, args.cli)
            started = datetime.now(timezone.utc)
            marker.write(started.isoformat() + "\n")
            marker.flush()
            os.fsync(marker.fileno())
            stdout, stderr, exit_code, leftover = execute_subject(args, repo, home, prompt)
            ended = datetime.now(timezone.utc)
        (directory / "events.jsonl").write_text(stdout)
        (directory / "stderr.txt").write_text(stderr)
        rollouts = list((home / ".codex/sessions").rglob("*.jsonl"))
        if len(rollouts) == 1:
            shutil.copyfile(rollouts[0], directory / "rollout.jsonl")
        metrics = parse_codex_events(stdout.splitlines(), str(repo), [str(Path.home()), str(args.fixture)])
        payloads = rollout_payloads(directory / "rollout.jsonl")
        metrics["denied"] |= nested_tool_denied(payloads)
        usage_complete = account_usage(metrics, stdout, payloads)
        validity, reason = classify(metrics, stderr, exit_code is None, leftover)
        if validity == "valid" and exit_code != 0:
            validity, reason = "invalid", "nonzero-exit"
        if validity == "valid" and not payloads:
            validity, reason = "invalid", "missing-rollout"
        final_paths = []
        if not leftover:
            save_output(repo, directory / "change.patch")
            final_paths = git(repo, "diff", "--cached", "--name-only", "HEAD").splitlines()
        return {
            "suite": SUITE, "case": case["id"], "arm": arm, "cli": args.cli,
            "model": args.model, "effort": args.effort, "fixture_commit": git(args.fixture, "rev-parse", "HEAD").strip(),
            "common_snapshot": common_tree, "architecture_sha256": digest(architecture) if arm == "B" else None,
            "phase": args.phase, "started_at": started.isoformat(), "ended_at": ended.isoformat(),
            "validity": validity, "invalid_reason": reason, "exit_code": exit_code, "repo": str(repo),
            "usage_complete": usage_complete, "leftover_pids": leftover,
            "rollout_count": len(rollouts),
            "preflight": "passed", "home": str(home), "prompt_sha256": digest(prompt.encode()),
            "output_files": sorted(path.name for path in directory.iterdir()),
            "final_paths": final_paths, "target_paths_in_final_patch": sorted(set(case["targets"]) & set(final_paths)),
            **metrics,
        }


def pilot_ready(
    records: list[dict], case: dict, identity: dict, architecture_hash: str,
) -> bool:
    return all(
        any(record["arm"] == arm and record["case"] == case["id"] and record["phase"] == "pilot"
            and record["validity"] == "valid" and all(record.get(k) == v for k, v in identity.items())
            and record.get("prompt_sha256") == digest((case["prompt"] + PROMPT_TAIL).encode())
            and record["architecture_sha256"] == (architecture_hash if arm == "B" else None)
            for record in records)
        for arm in ARMS
    )


def run_locked(args: argparse.Namespace) -> None:
    restore_key_lock(args.key.parent)
    key, architecture = validate_inputs(args)
    cases = key["cases"]
    args.out.mkdir(mode=0o700, parents=True, exist_ok=True)
    for marker in args.out.glob("*/*/attempt-*/started"):
        if marker.stat().st_size and not marker.with_name("record.json").is_file():
            raise PreflightError("a started attempt has no final record; reconcile token usage before retrying")
    records = [json.loads(path.read_text()) for path in args.out.glob("*/*/attempt-*/record.json")]
    if any(record.get("usage_complete") is False and record["validity"] != "quota" for record in records):
        raise PreflightError("a preceding attempt ended with incomplete token accounting")
    identity = {name: getattr(args, name) for name in ("cli", "model", "effort")}
    identity.update(fixture_commit=key["commit"])
    if any(any(record.get(k) != v for k, v in identity.items()) for record in records):
        raise PreflightError("recorded attempts use a different model, CLI or fixture revision")
    if any(record.get("token_budget") != args.token_budget
           for record in records if record["phase"] == args.phase and "token_budget" in record):
        raise PreflightError("the approved token budget differs from recorded attempts in this phase")
    prompts = {case["id"]: digest((case["prompt"] + PROMPT_TAIL).encode()) for case in cases}
    if any(record.get("prompt_sha256") != prompts.get(record["case"])
           for record in records if record["validity"] == "valid"):
        raise PreflightError("a valid run used a different case prompt")
    if args.phase == "full" and (
        not args.confirm_full or not pilot_ready(records, cases[0], identity, digest(architecture))
    ):
        raise PreflightError("the full run requires a valid paired pilot and explicit confirmation")
    selected = cases[:1] if args.phase == "pilot" else cases[1:]
    total = sum(record["total_tokens"] for record in records)
    if total > args.token_budget:
        raise PreflightError("the existing runs exceed the requested uncached token budget")
    print(f"Uncached token budget: {total}/{args.token_budget}", flush=True)
    for case in selected:
        for arm in ARMS:
            if any(record["case"] == case["id"] and record["arm"] == arm
                   and record["validity"] == "valid" for record in records):
                continue
            measured_invalid = sum(
                record["case"] == case["id"] and record["arm"] == arm and record["validity"] == "invalid"
                for record in records
            )
            if measured_invalid >= 3:
                raise PreflightError("case exhausted its two retries")
            if total >= args.token_budget:
                raise PreflightError("uncached token budget exhausted")
            base = args.out / case["id"] / arm
            attempt = max((int(path.name.removeprefix("attempt-")) for path in base.glob("attempt-*")), default=0) + 1
            directory = base / f"attempt-{attempt}"
            print(f"Starting {case['id']} / {arm} / attempt {attempt}", flush=True)
            record = record_run(args, case, arm, architecture, directory)
            total += record["total_tokens"]
            record.update(token_budget=args.token_budget, cumulative_uncached_tokens=total)
            pending = directory / "record.tmp"
            pending.write_text(json.dumps(record, indent=2) + "\n")
            pending.replace(directory / "record.json")
            print(f"{arm}: {record['validity']} {record['invalid_reason']}, budget {total}/{args.token_budget}", flush=True)
            if record["validity"] == "quota":
                raise PreflightError("paused on quota; rerun to resume")
            if not record["usage_complete"] or total > args.token_budget:
                raise PreflightError("partial results: stopped after incomplete usage or budget overrun")
            if record["validity"] != "valid":
                raise PreflightError("invalid run recorded; rerun to use the next allowed attempt")


def run(args: argparse.Namespace) -> None:
    validate_private_paths(args)
    lock = args.key.parent.parent / f".{args.key.parent.name}.run.lock"
    with lock.open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise PreflightError("another benchmark process owns the private suite") from exc
        run_locked(args)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("fixture", "key", "architecture", "out"):
        parser.add_argument(f"--{name}", required=True, type=lambda value: Path(value).expanduser().resolve())
    parser.add_argument("--cli", required=True, choices=("codex",))
    parser.add_argument("--model", required=True)
    parser.add_argument("--effort", required=True)
    parser.add_argument("--token-budget", required=True, type=int)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--phase", required=True, choices=("pilot", "full"))
    parser.add_argument("--confirm-full", action="store_true")
    args = parser.parse_args()
    if args.token_budget <= 0 or args.timeout <= 0:
        parser.error("token budget and timeout must be positive")
    try:
        run(args)
    except (PreflightError, OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Benchmark stopped: {exc}\n")


if __name__ == "__main__":
    main()
