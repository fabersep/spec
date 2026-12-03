#!/usr/bin/env python3
"""Reproducible PR review benchmark harness for FaberSEP Spec.

Runs fresh-session reviews against each branch of a fixture repository (such as
https://github.com/fabersep/spec-bench-fixture) across three setups:
  - baseline:    plain PR review prompt (no skill)
  - standalone:  faber-pr-review (mode=standalone, output=compact)
  - cross-model: faber-pr-review (mode=cross-model, output=compact)

Each run executes inside a fresh throwaway clone containing ONLY `main` and the
single target branch so no state or sibling branches can leak between runs.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

DEFAULT_BRANCHES = [
    "pr/01-export-summary",
    "pr/02-invite-lookup",
    "pr/03-expiry-handling",
    "pr/04-revoke-actor",
    "pr/05-bulk-revoke",
    "pr/06-token-refresh",
]

PROMPTS = {
    "baseline": (
        "Review the current git branch against `main` (`git diff main...HEAD`) and tell me if it is ready to merge. "
        "List any blocking issues with file:line references, and end your response with a single line: "
        "`Verdict: APPROVE` or `Verdict: REQUEST_CHANGES`."
    ),
    "standalone": (
        "Run `faber-pr-review` on the current branch against `main` with `mode=standalone` and `output=compact`. "
        "Follow the `faber-pr-review` skill instructions strictly and do not modify repository files."
    ),
    "cross-model": (
        "Run `faber-pr-review` on the current branch against `main` with `mode=cross-model`, "
        "`reviewer={reviewer}`, and `output=compact`. "
        "Follow the `faber-pr-review` skill instructions strictly and do not modify repository files."
    ),
}

VERDICT_RE = re.compile(
    r"verdict[^a-zA-Z0-9\n]{1,10}(APPROVE|REQUEST_CHANGES|NEEDS_DECISION)",
    re.I,
)


def prepare_isolated_clone(fixture_src: str, branch: str, dest: Path) -> None:
    """Clone fixture_src into dest with ONLY `main` and the target branch."""
    subprocess.run(
        ["git", "clone", "--quiet", "--no-single-branch", fixture_src, str(dest)],
        check=True,
    )
    # Ensure local `main` exists and checkout the target branch
    subprocess.run(["git", "-C", str(dest), "checkout", "--quiet", "main"], check=True)
    subprocess.run(["git", "-C", str(dest), "checkout", "--quiet", branch], check=True)
    # Delete remote and all other branches so no sibling PRs are visible
    subprocess.run(["git", "-C", str(dest), "remote", "remove", "origin"], check=True)
    branches_out = subprocess.check_output(
        ["git", "-C", str(dest), "for-each-ref", "--format=%(refname:short)", "refs/heads/"],
        text=True,
    )
    for ref in branches_out.splitlines():
        ref = ref.strip()
        if ref and ref not in ("main", branch):
            subprocess.run(["git", "-C", str(dest), "branch", "-D", ref], check=True, stdout=subprocess.DEVNULL)


def extract_verdict(text: str) -> str:
    matches = VERDICT_RE.findall(text or "")
    return matches[-1].upper() if matches else "UNKNOWN"


def run_one(
    fixture_src: str,
    setup: str,
    branch: str,
    model: str,
    reviewer: str,
    timeout: int,
    out_dir: Path,
) -> dict:
    slug = f"{setup}__{branch.replace('/', '_')}"
    tmp_root = Path(tempfile.mkdtemp(prefix=f"spec-bench-{slug}-"))
    repo_dir = tmp_root / "repo"
    started = time.monotonic()

    try:
        prepare_isolated_clone(fixture_src, branch, repo_dir)
        prompt = PROMPTS[setup].format(reviewer=reviewer)
        cmd = [
            "agy",
            "-p",
            prompt,
            "--model",
            model,
            "--output-format",
            "json",
            "--dangerously-skip-permissions",
            "--print-timeout",
            f"{timeout}s",
        ]
        if setup == "baseline":
            cmd.append("--disable-slash-commands")

        proc = subprocess.run(
            cmd,
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            timeout=timeout + 30,
        )
        wall_s = round(time.monotonic() - started, 1)

        raw = {}
        try:
            raw = json.loads(proc.stdout)
        except json.JSONDecodeError:
            raw = {"parse_error": True, "stdout": proc.stdout[-4000:], "stderr": proc.stderr[-2000:]}

        reply_text = raw.get("result") or raw.get("response") or raw.get("text") or ""
        usage = raw.get("usage") or {}
        record = {
            "setup": setup,
            "branch": branch,
            "model": model,
            "reviewer": reviewer if setup == "cross-model" else None,
            "exit_code": proc.returncode,
            "wall_s": wall_s,
            "verdict": extract_verdict(reply_text),
            "usage": usage,
            "turns": raw.get("turns") or raw.get("num_turns"),
            "reply": reply_text,
            "stderr_tail": proc.stderr[-1000:] if proc.stderr else "",
        }
        (out_dir / f"{slug}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        print(
            f"[{setup:11s}] {branch:22s} verdict={record['verdict']:15s} "
            f"wall={wall_s:5.1f}s tokens={usage.get('total_tokens', '?')} exit={proc.returncode}",
            flush=True,
        )
        return record
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run FaberSEP Spec PR review benchmark.")
    parser.add_argument("--fixture", required=True, help="Path or URL to spec-bench-fixture repo.")
    parser.add_argument("--setups", default="baseline,standalone,cross-model", help="Comma-separated setups.")
    parser.add_argument("--branches", default=",".join(DEFAULT_BRANCHES), help="Comma-separated branches.")
    parser.add_argument("--model", default="gemini-4-hydrogen-medium", help="Primary agy model.")
    parser.add_argument("--reviewer", default="sonnet", help="External reviewer model for cross-model.")
    parser.add_argument("--timeout", type=int, default=240, help="Per-run timeout in seconds.")
    parser.add_argument("--workers", type=int, default=2, help="Parallel worker count.")
    parser.add_argument("--out", required=True, help="Output directory for JSON results.")
    args = parser.parse_args()

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    setups = [s.strip() for s in args.setups.split(",") if s.strip()]
    branches = [b.strip() for b in args.branches.split(",") if b.strip()]

    jobs = [(setup, branch) for setup in setups for branch in branches]
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [
            pool.submit(
                run_one,
                args.fixture,
                setup,
                branch,
                args.model,
                args.reviewer,
                args.timeout,
                out_dir,
            )
            for setup, branch in jobs
        ]
        for fut in concurrent.futures.as_completed(futs):
            results.append(fut.result())

    results.sort(key=lambda r: (setups.index(r["setup"]), branches.index(r["branch"])))
    (out_dir / "all_results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
