#!/usr/bin/env python3
"""Run Codex document benchmarks by setting, fixture and repetition."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from collections import Counter
import fcntl
import json
from pathlib import Path
from statistics import median

import arch_bench
import prd_bench
from context_bench import PreflightError
from doc_bench_settings import DEFAULT_CEILING, MAX_ATTEMPTS, frozen_fingerprint, lookup_settings, save_record

HARNESSES = {"arch": arch_bench, "prd": prd_bench}
SUMMARY_FIELDS = (
    "suite", "case", "arm", "cli", "setting", "model", "effort", "started_at", "ended_at", "wall_seconds",
    "exit_code", "validity", "invalid_reason", "tool_calls", "input_tokens", "cache_read_tokens",
    "output_tokens", "reasoning_output_tokens", "total_tokens", "usage_source", "usage_incomplete",
    "token_ceiling", "token_overshoot", "ceiling_interrupted_live", "repetition",
)


def summarize(records: list[dict], planned: int, budget: int, spent: int, reason: str) -> dict:
    counts = Counter(record["validity"] for record in records)
    valid = [record for record in records if record["validity"] == "valid"]
    stats = {}
    for field in ("total_tokens", "wall_seconds"):
        values = [record[field] for record in valid]
        stats[field] = {"median": median(values), "spread": max(values) - min(values)} if values else None
    return {
        "planned_repetitions": planned, "counts": {state: counts[state] for state in ("valid", "invalid", "ceiling", "quota")},
        "partial": bool(reason), "stop_reason": reason, "usage_incomplete": any(r.get("usage_incomplete") for r in records),
        "setting_budget": budget, "setting_tokens_used": spent, "statistics": stats, "runs": records,
    }


def valid_medium_pilot(attempts: list[tuple[Path, dict]]) -> bool:
    return any(record["case"] == "medium" and record["validity"] == "valid" for _, record in attempts)


def public_record(record: dict, directory: Path, root: Path) -> dict:
    result = {field: record[field] for field in SUMMARY_FIELDS if field in record}
    result["record"] = (directory / "record.json").relative_to(root).as_posix()
    result["output_files"] = [Path(path).relative_to(root).as_posix() for path in record.get("output_files", [])]
    return result


class Matrix:
    def __init__(self, args: argparse.Namespace, plan: dict, execute: Callable[[str, dict, Path], dict]):
        self.args = args
        self.plan = plan
        self.execute = execute

    def run(self) -> int:
        incomplete = False
        for setting in self.plan["settings"]:
            reason = self.run_setting(setting)
            if reason in {"quota", "confirm-pilot", "unknown-usage"} or (reason and not self.args.confirm_pilot):
                print(f"{setting}: {reason}", flush=True)
                return {"quota": 5, "confirm-pilot": 6}.get(reason, 4)
            incomplete |= bool(reason)
        return 4 if incomplete else 0

    def run_setting(self, setting: str) -> str:
        base = self.args.out / setting
        saved = self.saved_attempts(base)
        spent = sum(record["total_tokens"] for _, record in saved)
        reason = ""
        has_valid_pilot = valid_medium_pilot(saved)
        for fixture in self.plan["fixtures"]:
            case = fixture["case"]
            for rep in range(1, self.args.trials + 1):
                previous = [r for _, r in saved if r["case"] == case and r["repetition"] == rep]
                reason, spent = self.run_repetition(setting, fixture, rep, previous, saved, spent, has_valid_pilot)
                if reason:
                    break
                has_valid_pilot |= case == "medium" and valid_medium_pilot(saved)
                if has_valid_pilot and not self.args.confirm_pilot:
                    reason = "confirm-pilot"
                    break
            if reason:
                break
        if not reason and not self.args.confirm_pilot:
            reason = "missing-valid-pilot"
        self.write_summaries(base, setting, saved, spent, reason)
        return reason

    def run_repetition(self, setting: str, fixture: dict, rep: int, previous: list[dict],
                       saved: list[tuple[Path, dict]], spent: int, has_valid_pilot: bool) -> tuple[str, int]:
        if any(r["validity"] in {"valid", "ceiling"} for r in previous):
            return "", spent
        if any(r["validity"] == "invalid" and r.get("usage_incomplete") for r in previous):
            return "unknown-usage", spent
        invalid = sum(r["validity"] == "invalid" for r in previous)
        attempts_left = MAX_ATTEMPTS - invalid
        for attempt in range(len(previous) + 1, len(previous) + 1 + attempts_left):
            if spent >= self.plan["setting_budget"]:
                return "setting-budget", spent
            if fixture["case"] == "large" and not has_valid_pilot:
                return "missing-valid-pilot", spent
            directory = self.args.out / setting / fixture["case"] / f"trial-{rep}" / f"attempt-{attempt}"
            record = self.attempt(setting, fixture, rep, directory)
            saved.append((directory, record))
            spent += record["total_tokens"]
            validity = record["validity"]
            if validity == "quota":
                return "quota", spent
            if validity in {"valid", "ceiling"}:
                return "", spent
            if record.get("usage_incomplete"):
                return "unknown-usage", spent
        return "", spent

    def attempt(self, setting: str, fixture: dict, rep: int, directory: Path) -> dict:
        directory.mkdir(mode=0o700, parents=True)
        try:
            record = self.execute(setting, fixture, directory)
        except PreflightError:
            if not any(directory.iterdir()):
                directory.rmdir()
            raise
        record["repetition"] = rep
        save_record(directory / "record.json", record)
        print(f"{setting}/{fixture['case']}/trial-{rep}: {record['validity']} ({record['total_tokens']} uncached tokens)",
              flush=True)
        return record

    def saved_attempts(self, base: Path) -> list[tuple[Path, dict]]:
        saved = []
        directories = base.glob("*/trial-*/attempt-*")
        for directory in sorted(directories, key=lambda p: (
                p.parent.parent.name, int(p.parent.name.split("-")[1]), int(p.name.split("-")[1]))):
            path = directory / "record.json"
            if not path.is_file():
                raise PreflightError("an earlier attempt has no record. Its token usage cannot be confirmed")
            saved.append((directory, json.loads(path.read_text())))
        return saved

    def write_summaries(self, base: Path, setting: str, saved: list[tuple[Path, dict]],
                        spent: int, reason: str) -> None:
        base.mkdir(mode=0o700, parents=True, exist_ok=True)
        for fixture in self.plan["fixtures"]:
            case = fixture["case"]
            records = [public_record(record, directory, self.args.out)
                       for directory, record in saved if record["case"] == case]
            summary = summarize(records, self.args.trials, self.plan["setting_budget"], spent, reason)
            save_record(base / f"{case}-summary.json", {
                "setting": setting, "fixture": case, **self.plan["settings"][setting], **summary,
            })


def plan_matrix(args: argparse.Namespace, parser: argparse.ArgumentParser) -> dict:
    if len(set(args.setting)) != len(args.setting):
        parser.error("settings must be unique")
    settings = lookup_settings(parser, args.setting)
    cases = [case for case, _, _ in args.fixture]
    if any(case not in {"medium", "large"} for case in cases) or len(set(cases)) != len(cases):
        parser.error("use unique medium and large fixture cases")
    if "large" in cases and cases[0] != "medium":
        parser.error("place the medium fixture first so its pilot can be checked before the large fixture")
    fixtures = [{"case": case, "repo": str(Path(repo).resolve()), "key": str(Path(key).resolve())}
                for case, repo, key in args.fixture]
    budget = args.setting_budget
    if budget is None:
        budget = len(fixtures) * args.trials * MAX_ATTEMPTS * args.ceiling
    if min(args.trials, args.ceiling, budget, args.timeout) <= 0:
        parser.error("trials, ceiling, setting budget and timeout must be positive")
    return {"harness": args.harness, "settings": settings, "fixtures": fixtures, "trials": args.trials,
            "ceiling": args.ceiling, "timeout": args.timeout, "setting_budget": budget}


def freeze_plan(plan: dict, output: Path, harness) -> None:
    for fixture in plan["fixtures"]:
        repo, key = Path(fixture["repo"]), Path(fixture["key"])
        if any(path.is_relative_to(root) for root in (repo, harness.ROOT) for path in (key, output)):
            raise PreflightError("keep keys and matrix output outside the repositories")
        fixture.update(key_sha256=frozen_fingerprint(key, required=True),
                       commit=harness.git(repo, "rev-parse", "HEAD").strip())


def run_matrix(args: argparse.Namespace, plan: dict, parser: argparse.ArgumentParser) -> int:
    harness = HARNESSES[args.harness]
    freeze_plan(plan, args.out, harness)
    args.out.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (args.out / ".matrix.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise PreflightError("another matrix is using this output directory") from exc
        manifest = args.out / "matrix.json"
        if manifest.is_file():
            saved = json.loads(manifest.read_text())
            if saved != plan or list(saved["settings"]) != list(plan["settings"]):
                raise PreflightError("the persisted matrix plan differs from this invocation")
        else:
            save_record(manifest, plan)
        matrix = Matrix(args, plan, lambda setting, fixture, path: execute(
            args, plan, parser, harness, setting, fixture, path,
        ))
        if args.confirm_pilot:
            first = next(iter(plan["settings"]))
            if not valid_medium_pilot(matrix.saved_attempts(args.out / first)):
                raise PreflightError("run the matrix without --confirm-pilot to produce a valid medium pilot first")
        return matrix.run()


def execute(args, plan, parser, harness, setting, fixture, path) -> dict:
    repo = Path(fixture["repo"])
    if harness.git(repo, "rev-parse", "HEAD").strip() != fixture["commit"]:
        raise PreflightError("fixture HEAD changed since the matrix was planned")
    run = argparse.Namespace(
        cli="codex", setting=setting, **plan["settings"][setting],
        case=fixture["case"], fixture=repo, key=Path(fixture["key"]), out=args.out,
        ceiling=args.ceiling, timeout=args.timeout, confirm_pilot=args.confirm_pilot,
        frozen_key_sha256=fixture["key_sha256"],
    )
    return harness.benchmark(run, parser, attempt=path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Each key needs a sibling <key>.sha256 containing its SHA-256 digest. "
               "The runner pauses after a valid medium pilot. Review the artifact, then rerun "
               "the same command with --confirm-pilot. Summaries report the median and range "
               "width of uncached tokens and wall time for valid runs.",
    )
    parser.add_argument("--harness", choices=HARNESSES, default="arch")
    parser.add_argument("--fixture", action="append", nargs=3, metavar=("CASE", "REPO", "KEY"), required=True)
    parser.add_argument("--setting", action="append", required=True, help="Repeat in the desired execution order.")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--ceiling", type=int, default=DEFAULT_CEILING)
    parser.add_argument("--setting-budget", type=int, help="Uncached token budget applied independently to each setting.")
    parser.add_argument("--timeout", type=int, default=420)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--confirm-pilot", action="store_true", help="Continue the full matrix after reviewing the pilot.")
    parser.add_argument("--dry-run", action="store_true", help="Print the resolved plan without starting Codex.")
    args = parser.parse_args()
    plan = plan_matrix(args, parser)
    if args.dry_run:
        print(json.dumps(plan, indent=2))
        return 0
    args.out = args.out.resolve()
    try:
        return run_matrix(args, plan, parser)
    except (PreflightError, OSError, ValueError) as exc:
        print(f"Matrix stopped: {exc}", flush=True)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
