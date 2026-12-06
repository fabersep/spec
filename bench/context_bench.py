#!/usr/bin/env python3
"""Context benchmark harness (feature 08, FR-04).

Runs the same change requests on a fixture repository in three arms:
  A  code only: docs and the agent rules file removed
  B  docs and rules file in the repository, the agent is not pointed to them
  C  as B, plus a context packet (rules, Master PRD, architecture, matching
     feature spec) placed in the prompt

Every run uses a fresh single-commit clone (no history) and a throwaway home
with no MCP servers, plugins, skills or global instruction files. Hidden
acceptance tests from the answer key are copied in after the agent finishes.

The answer key lives outside the fixture repository:
  <key>/tasks.json            task list (id, text, trap, feature, sentinel)
  <key>/tests/<id>-core.test.ts and <id>-trap.test.ts
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ARMS = ("A", "B", "C")
DEFAULT_MODEL = "gemini-4-hydrogen-medium"
DOC_PATHS_REMOVED_IN_A = ("docs", "AGENTS.md", "CLAUDE.md", "GEMINI.md")
AGENT_CONFIG_DIRS = (".agents", ".agent", ".gemini", ".claude", ".codex", ".cursor")
WRITE_WORDS = ("write", "edit", "replace", "sed_file", "create_file")
SEARCH_WORDS = ("grep", "find", "search_files", "glob")
READ_WORDS = ("read_file", "view_file", "list_dir", "list_files")
QUOTA_RE = re.compile(r"quota|RESOURCE_EXHAUSTED|rate limit|\b429\b", re.I)
DENIED_RE = re.compile(r"permission denied|not permitted|denied by", re.I)
AGY_AUTH_FILES = ("oauth_creds.json", "google_accounts.json", "settings.json")
TAP_RE = re.compile(r"^# (pass|fail) (\d+)$", re.M)
PROMPT_TAIL = (
    "\n\nImplement this in the repository in the current directory. Keep the existing tests passing "
    "(`npm test`). Do not ask questions; when something is not specified, decide and keep going. "
    "When you are done, reply with a short summary of what you changed."
)


class PreflightError(RuntimeError):
    """A condition that stops the suite before any run (FR-01, FR-03)."""


# ---------------------------------------------------------------- key and leaks

def load_key(key_dir: Path) -> dict:
    key = json.loads((key_dir / "tasks.json").read_text(encoding="utf-8"))
    if not key.get("sentinel") or not key.get("tasks"):
        raise PreflightError("answer key needs a sentinel and at least one task")
    return key


def key_file_names(key_dir: Path) -> list[str]:
    return sorted(p.name for p in key_dir.rglob("*") if p.is_file())


def find_key_leaks(fixture: Path, sentinel: str, names: list[str]) -> list[str]:
    """Return places where key content is reachable from the fixture (BEN-08, BEN-09)."""
    leaks: list[str] = []
    revs = subprocess.run(
        ["git", "-C", str(fixture), "rev-list", "--all"], capture_output=True, text=True, check=True, timeout=60
    ).stdout.split()
    if revs:
        grep = subprocess.run(
            ["git", "-C", str(fixture), "grep", "-l", "-F", sentinel, *revs],
            capture_output=True, text=True, timeout=120,
        )
        leaks += [f"sentinel in {line}" for line in grep.stdout.splitlines() if line.strip()]
    tracked = subprocess.run(
        ["git", "-C", str(fixture), "log", "--all", "--name-only", "--format="],
        capture_output=True, text=True, check=True, timeout=60,
    ).stdout.splitlines()
    tracked_names = {Path(p).name for p in tracked if p.strip()}
    leaks += [f"key file name in history: {n}" for n in names if n in tracked_names and n != "tasks.json"]
    if "tasks.json" in tracked_names:
        leaks.append("key file name in history: tasks.json")
    return leaks


def tool_leaks(home: Path, workdir: Path, env: dict) -> list[str]:
    """Return FaberSEP tools, plugins, skills or instruction files the agent could reach (BEN-04, BEN-33)."""
    leaks: list[str] = []
    mcp = subprocess.run(["agy", "mcp", "list"], cwd=workdir, env=env, capture_output=True, text=True, timeout=60)
    if "No MCP servers configured" not in mcp.stdout:
        leaks.append("MCP servers configured: " + mcp.stdout.strip()[:200])
    plugins = subprocess.run(["agy", "plugin", "list"], cwd=workdir, env=env, capture_output=True, text=True, timeout=60)
    if "No plugins installed" not in plugins.stdout:
        leaks.append("plugins installed: " + plugins.stdout.strip()[:200])
    for name in ("GEMINI.md", "AGENTS.md", "CLAUDE.md"):
        if (home / ".gemini" / name).exists() or (home / name).exists():
            leaks.append(f"global instruction file in throwaway home: {name}")
    if (home / ".gemini" / "skills").exists():
        leaks.append("skills folder in throwaway home")
    return leaks


def make_home(root: Path, real_home: Path) -> Path:
    """Throwaway home holding only the CLI sign-in (no settings beyond auth, no MCP, no plugins)."""
    home = root / "home"
    gemini = home / ".gemini"
    gemini.mkdir(parents=True)
    for name in AGY_AUTH_FILES:
        src = real_home / ".gemini" / name
        if src.exists():
            shutil.copy2(src, gemini / name)
    keychains = real_home / "Library" / "Keychains"
    if keychains.exists():
        (home / "Library").mkdir()
        (home / "Library" / "Keychains").symlink_to(keychains)
    return home


# ---------------------------------------------------------------- arms

def prepare_clone(fixture: Path, arm: str, dest: Path) -> None:
    """Fresh single-commit repository from the fixture's HEAD tree; arm A drops docs and rules files."""
    dest.mkdir(parents=True)
    archive = subprocess.run(["git", "-C", str(fixture), "archive", "HEAD"], capture_output=True, check=True, timeout=60)
    subprocess.run(["tar", "-x", "-C", str(dest)], input=archive.stdout, check=True, timeout=60)
    if arm == "A":
        for rel in DOC_PATHS_REMOVED_IN_A:
            target = dest / rel
            if target.is_dir():
                shutil.rmtree(target)
            elif target.exists():
                target.unlink()
    for rel in AGENT_CONFIG_DIRS:
        if (dest / rel).exists():
            raise PreflightError(f"fixture holds an agent configuration folder: {rel}")
    git = ["git", "-C", str(dest), "-c", "user.name=dev", "-c", "user.email=dev@example.invalid"]
    subprocess.run(["git", "-C", str(dest), "init", "-q", "-b", "main"], check=True, timeout=30)
    subprocess.run([*git, "add", "-A"], check=True, timeout=30)
    subprocess.run([*git, "commit", "-q", "-m", "Initial commit"], check=True, timeout=30)


def context_packet(repo: Path, feature: str) -> str:
    parts = []
    for rel in ("AGENTS.md", "docs/master-prd.md", "docs/architecture.md", f"{feature}/prd.md", f"{feature}/acceptance_criteria.md"):
        path = repo / rel
        if path.exists():
            parts.append(f"### {rel}\n\n{path.read_text(encoding='utf-8').strip()}")
    return "## Project context\n\n" + "\n\n".join(parts) + "\n\n## Task\n\n"


def build_prompt(task: dict, arm: str, repo: Path) -> str:
    head = context_packet(repo, task["feature"]) if arm == "C" else ""
    return head + task["text"] + PROMPT_TAIL


# ---------------------------------------------------------------- measuring

def tool_kind(name: str) -> str:
    """Classify a tool by its name: write, search, read or other (CLI tool names vary by version)."""
    lowered = name.lower()
    if "web" in lowered or "url" in lowered or "browser" in lowered:
        return "other"
    if any(word in lowered for word in WRITE_WORDS):
        return "write"
    if any(word in lowered for word in SEARCH_WORDS):
        return "search"
    if any(word in lowered for word in READ_WORDS):
        return "read"
    return "other"


def parse_events(lines: list[str]) -> dict:
    """Metrics from agy stream-json events (FR-04 measures)."""
    files_read = searches = tool_calls = 0
    tool_names: dict[str, int] = {}
    first_write_seen = False
    reads_before_edit = searches_before_edit = calls_before_edit = 0
    denied = False
    result: dict = {}
    for raw in lines:
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if event.get("event") == "result":
            result = event.get("result") or {}
            continue
        step = event.get("step_update") or {}
        if step.get("step_type") != "tool" or step.get("state") != "DONE":
            continue
        name = step.get("tool_name") or ""
        tool_calls += 1
        tool_names[name] = tool_names.get(name, 0) + 1
        kind = tool_kind(name)
        output = str((step.get("tool_info") or {}).get("output") or "")
        if DENIED_RE.search(output):
            denied = True
        if kind == "write":
            first_write_seen = True
        files_read += kind == "read"
        searches += kind == "search"
        if not first_write_seen:
            calls_before_edit += 1
            reads_before_edit += kind == "read"
            searches_before_edit += kind == "search"
    usage = result.get("usage") or {}
    return {
        "status": result.get("status", "NO_RESULT"),
        "reply": (result.get("response") or "")[-4000:],
        "tool_calls": tool_calls,
        "files_read": files_read,
        "searches": searches,
        "calls_before_first_edit": calls_before_edit,
        "files_read_before_first_edit": reads_before_edit,
        "searches_before_first_edit": searches_before_edit,
        "edited": first_write_seen,
        "tool_names": tool_names,
        "denied": denied,
        "input_tokens": usage.get("input_tokens", 0),
        "cache_read_tokens": usage.get("cache_read_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "total_tokens": usage.get("total_tokens", 0),
    }


def tap_counts(output: str) -> tuple[int, int]:
    counts = {"pass": 0, "fail": 0}
    for kind, value in TAP_RE.findall(output):
        counts[kind] = int(value)
    return counts["pass"], counts["fail"]


def run_node_tests(repo: Path, files: list[str], timeout: int = 180) -> tuple[int, int]:
    if not files:
        return 0, 0
    proc = subprocess.run(
        ["node", "--experimental-strip-types", "--test", "--test-reporter=tap", *files],
        cwd=repo, capture_output=True, text=True, timeout=timeout,
    )
    return tap_counts(proc.stdout)


def score_hidden(repo: Path, key_dir: Path, task_id: str) -> dict:
    hidden = repo / "tests" / "_hidden"
    hidden.mkdir(parents=True, exist_ok=True)
    scores: dict = {}
    for kind in ("core", "trap"):
        src = key_dir / "tests" / f"{task_id}-{kind}.test.ts"
        if not src.exists():
            scores[kind] = None
            continue
        shutil.copy2(src, hidden / src.name)
        passed, failed = run_node_tests(repo, [f"tests/_hidden/{src.name}"])
        scores[kind] = {"passed": passed, "failed": failed, "ok": failed == 0 and passed > 0}
    existing = sorted(str(p.relative_to(repo)) for p in (repo / "tests").rglob("*.test.ts") if "_hidden" not in p.parts)
    passed, failed = run_node_tests(repo, existing)
    scores["existing"] = {"passed": passed, "failed": failed, "ok": failed == 0}
    return scores


def classify(metrics: dict, stderr: str, timed_out: bool) -> tuple[str, str]:
    """Return (validity, reason): valid | invalid | quota (FR-02)."""
    if QUOTA_RE.search(stderr) or QUOTA_RE.search(metrics.get("status", "")):
        return "quota", "quota-or-rate-limit"
    if timed_out:
        return "invalid", "timeout"
    if metrics["denied"]:
        return "invalid", "permission-denied"
    if metrics["status"] != "SUCCESS":
        return "invalid", f"status-{metrics['status'].lower()}"
    return "valid", ""


# ---------------------------------------------------------------- one run

def run_one(task: dict, arm: str, rep: int, args: argparse.Namespace, key_dir: Path, home: Path) -> dict:
    root = Path(tempfile.mkdtemp(prefix=f"ctx-{task['id']}-{arm}-{rep}-"))
    repo = root / "repo"
    record = {"suite": "context", "case": task["id"], "arm": arm, "rep": rep, "cli": "agy",
              "model": args.model, "trap": bool(task.get("trap")), "home": str(home)}
    try:
        prepare_clone(args.fixture, arm, repo)
        prompt = build_prompt(task, arm, repo)
        env = {**os.environ, "HOME": str(home)}
        cmd = ["agy", "-p", prompt, "--model", args.model, "--output-format", "stream-json",
               "--dangerously-skip-permissions", "--disable-slash-commands", "--print-timeout", f"{args.timeout}s"]
        started = time.time()
        timed_out = False
        try:
            proc = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=args.timeout + 60)
            stdout, stderr = proc.stdout, proc.stderr
            record["exit_code"] = proc.returncode
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            stderr = exc.stderr.decode() if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            record["exit_code"] = None
        record["started_at"] = started
        record["wall_s"] = round(time.time() - started, 1)
        raw_dir = args.out / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / f"{task['id']}-{arm}-{rep}.jsonl").write_text(stdout, encoding="utf-8")
        metrics = parse_events(stdout.splitlines())
        record.update(metrics)
        record["validity"], record["invalid_reason"] = classify(metrics, stderr, timed_out)
        record["stderr_tail"] = stderr[-1500:]
        if record["validity"] == "valid":
            record["scores"] = score_hidden(repo, key_dir, task["id"])
        diff = subprocess.run(["git", "-C", str(repo), "diff", "--stat", "HEAD"], capture_output=True, text=True, timeout=30)
        record["diff_stat"] = diff.stdout[-2000:]
    finally:
        if not args.keep_clones:
            shutil.rmtree(root, ignore_errors=True)
        else:
            record["clone"] = str(repo)
    return record


# ---------------------------------------------------------------- summary

def _median(values: list[float]) -> float | None:
    return round(statistics.median(values), 1) if values else None


def _spread(values: list[float]) -> str:
    return f"{min(values):g}–{max(values):g}" if values else "-"


def summarize(records: list[dict]) -> dict:
    valid = [r for r in records if r.get("validity") == "valid"]
    by_arm: dict = {}
    for arm in ARMS:
        rows = [r for r in valid if r["arm"] == arm]
        if not rows:
            continue
        core = [r["scores"]["core"]["ok"] for r in rows if r["scores"].get("core")]
        trap = [r["scores"]["trap"]["ok"] for r in rows if r.get("trap") and r["scores"].get("trap")]
        by_arm[arm] = {
            "runs": len(rows),
            "calls_before_first_edit": _median([r["calls_before_first_edit"] for r in rows]),
            "calls_before_first_edit_spread": _spread([r["calls_before_first_edit"] for r in rows]),
            "files_read_before_first_edit": _median([r["files_read_before_first_edit"] for r in rows]),
            "tool_calls": _median([r["tool_calls"] for r in rows]),
            "input_tokens": _median([r["input_tokens"] for r in rows]),
            "total_tokens": _median([r["total_tokens"] for r in rows]),
            "total_tokens_spread": _spread([r["total_tokens"] for r in rows]),
            "wall_s": _median([r["wall_s"] for r in rows]),
            "core_ok": f"{sum(core)}/{len(core)}",
            "trap_ok": f"{sum(trap)}/{len(trap)}",
            "existing_ok": f"{sum(r['scores']['existing']['ok'] for r in rows)}/{len(rows)}",
        }
    invalid = [
        {"case": r["case"], "arm": r["arm"], "rep": r["rep"], "reason": r.get("invalid_reason")}
        for r in records if r.get("validity") == "invalid"
    ]
    return {"by_arm": by_arm, "invalid": invalid, "runs": len(records), "valid": len(valid)}


def summary_markdown(summary: dict, records: list[dict], model: str) -> str:
    lines = ["# Context benchmark — draft summary", "", f"- Model: `{model}` (agy, fresh session per run, throwaway home, no MCP servers, plugins or skills)",
             f"- Runs: {summary['runs']} ({summary['valid']} valid)", "", "## Per arm (medians; spread in brackets)", "",
             "| Arm | Runs | Tool calls before first edit | Files read before first edit | Tool calls | Input tokens | Total tokens | Wall s | Core tasks passed | Trap decisions right | Existing tests kept |",
             "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for arm, s in summary["by_arm"].items():
        lines.append(
            f"| {arm} | {s['runs']} | {s['calls_before_first_edit']} ({s['calls_before_first_edit_spread']}) | {s['files_read_before_first_edit']} | "
            f"{s['tool_calls']} | {s['input_tokens']} | {s['total_tokens']} ({s['total_tokens_spread']}) | {s['wall_s']} | {s['core_ok']} | {s['trap_ok']} | {s['existing_ok']} |"
        )
    lines += ["", "## Per run", "", "| Case | Arm | Rep | Valid | Calls before edit | Total tokens | Core | Trap |", "| :--- | :--- | ---: | :--- | ---: | ---: | :--- | :--- |"]
    for r in sorted(records, key=lambda x: (x["case"], x["arm"], x["rep"])):
        scores = r.get("scores") or {}
        core = scores.get("core") or {}
        trap = scores.get("trap") or {}
        lines.append(
            f"| {r['case']} | {r['arm']} | {r['rep']} | {r.get('validity')}{(' (' + r['invalid_reason'] + ')') if r.get('invalid_reason') else ''} | "
            f"{r.get('calls_before_first_edit', '-')} | {r.get('total_tokens', '-')} | "
            f"{core.get('passed', '-')}/{(core.get('passed', 0) + core.get('failed', 0)) if core else '-'} | "
            f"{(str(trap.get('passed')) + '/' + str(trap.get('passed', 0) + trap.get('failed', 0))) if trap else 'n/a'} |"
        )
    if summary["invalid"]:
        lines += ["", "## Invalid runs", "", "| Case | Arm | Rep | Reason |", "| :--- | :--- | ---: | :--- |"]
        lines += [f"| {i['case']} | {i['arm']} | {i['rep']} | {i['reason']} |" for i in summary["invalid"]]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- main

def load_records(out: Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((out / "runs").glob("*.json"))]


def plan_runs(tasks: list[dict], arms: list[str], reps: int, pilot: bool) -> list[tuple[dict, str, int]]:
    if pilot:
        return [(tasks[0], arm, 1) for arm in arms]
    return [(task, arm, rep) for rep in range(1, reps + 1) for task in tasks for arm in arms]


def full_run_blocker(confirmed: bool, pilot_out: Path | None) -> str:
    """Why a full run may not start yet, or an empty string (FR-09, BEN-25)."""
    if not confirmed:
        return "full run needs --confirm-full after a valid pilot (FR-09)"
    if pilot_out is None:
        return "full run needs --pilot-out pointing at the pilot's output folder"
    pilot = load_records(pilot_out)
    if not pilot:
        return f"no pilot runs found in {pilot_out}"
    bad = [f"{r['case']}-{r['arm']}" for r in pilot if r.get("validity") != "valid"]
    if bad:
        return "pilot has runs that are not valid: " + ", ".join(bad)
    return ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fixture", type=Path, required=True)
    ap.add_argument("--key", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--arms", default="A,B,C")
    ap.add_argument("--tasks", default="")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--budget", type=int, default=3_000_000, help="total-token budget for this invocation")
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--pilot", action="store_true", help="one case per arm (FR-09)")
    ap.add_argument("--confirm-full", action="store_true", help="operator confirmation for the full run (BEN-25)")
    ap.add_argument("--pilot-out", type=Path, help="output folder of the pilot; the full run needs all its runs valid")
    ap.add_argument("--keep-clones", action="store_true")
    ap.add_argument("--summary-only", action="store_true")
    args = ap.parse_args(argv)
    args.fixture = args.fixture.resolve()

    out = args.out
    (out / "runs").mkdir(parents=True, exist_ok=True)
    if args.summary_only:
        records = load_records(out)
        (out / "SUMMARY.draft.md").write_text(summary_markdown(summarize(records), records, args.model), encoding="utf-8")
        print(f"summary: {out / 'SUMMARY.draft.md'}")
        return 0

    if not args.pilot:
        problem = full_run_blocker(args.confirm_full, args.pilot_out)
        if problem:
            print(problem, file=sys.stderr)
            return 2

    key = load_key(args.key)
    tasks = [t for t in key["tasks"] if not args.tasks or t["id"] in args.tasks.split(",")]
    arms = [a for a in args.arms.split(",") if a in ARMS]
    leaks = find_key_leaks(args.fixture, key["sentinel"], key_file_names(args.key))
    if leaks:
        print("STOP: answer key reachable from the fixture:\n  " + "\n  ".join(leaks), file=sys.stderr)
        return 3

    work = Path(tempfile.mkdtemp(prefix="ctx-bench-"))
    home = make_home(work, Path.home())
    env = {**os.environ, "HOME": str(home)}
    leaks = tool_leaks(home, work, env)
    if leaks:
        print("STOP: other tools reachable by the agent:\n  " + "\n  ".join(leaks), file=sys.stderr)
        return 3

    used = sum(r.get("total_tokens", 0) for r in load_records(out))
    spent_now = 0
    for task, arm, rep in plan_runs(tasks, arms, args.reps, args.pilot):
        stem = f"{task['id']}-{arm}-{rep}"
        record_path = out / "runs" / f"{stem}.json"
        if record_path.exists():
            continue
        for attempt in range(args.retries + 1):
            if spent_now >= args.budget:
                print(f"budget reached ({spent_now} tokens this invocation); results are partial", file=sys.stderr)
                return 4
            record = run_one(task, arm, rep, args, args.key, home)
            record["attempt"] = attempt
            spent_now += record.get("total_tokens", 0)
            if record["validity"] == "quota":
                print(f"quota or rate limit on {stem}; pausing, finished runs kept", file=sys.stderr)
                return 5
            if record["validity"] == "valid" or attempt == args.retries:
                break
            (out / "attempts").mkdir(exist_ok=True)
            (out / "attempts" / f"{stem}-attempt{attempt}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        record_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
        print(f"{stem}: {record['validity']} calls_before_edit={record.get('calls_before_first_edit')} "
              f"tokens={record.get('total_tokens')} scores={json.dumps(record.get('scores'))}")

    records = load_records(out)
    (out / "SUMMARY.draft.md").write_text(summary_markdown(summarize(records), records, args.model), encoding="utf-8")
    print(f"done; previously used {used} tokens, this invocation {spent_now}; summary: {out / 'SUMMARY.draft.md'}")
    shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
