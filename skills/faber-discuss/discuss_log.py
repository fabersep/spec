#!/usr/bin/env python3
"""Run records for faber-discuss so runs across different author/reviewer pairs can be compared.

  discuss_log.py init <ledger> --topic T --scenario S --author-model M --author-effort E
                       --reviewer-cli CLI --reviewer-model R [--budget N] [--rounds N]
                       [--phase both|discuss|spec|review-fix] [--repo PATH ...]
  discuss_log.py rule <ledger> <round-tag> F-n --ruling ACCEPT|REJECT|PARTIAL|OWNER|SETTLED|STALEMATE
                       [--reason wrong-claim|out-of-scope|already-covered|owner-decides|valid] [--note TEXT]
  discuss_log.py end <ledger> --reason done|cap|budget|error|stalemate|zero-progress [--author-tokens N]
                       [--author-context N] [--plan-5h PCT]
  discuss_log.py outcome <ledger> F-n --was right|wrong [--note TEXT]
  discuss_log.py budget <ledger> --budget N [--estimate N]
                       exit 0 when the round fits, 1 when out of budget, 2 for an invalid estimate
  discuss_log.py cycle <ledger> <k> --open-before N --open-after N [--new-failing-checks N]
                       [--open-owner N] --max-cycles N
                       record one fix cycle and print the loop decision (continue|clean|zero-progress|cap)
  discuss_log.py snapshot <ledger> <phase-2-tag> <prd> <acceptance-criteria>
  discuss_log.py check-snapshot <ledger> <phase-2-tag>
  discuss_log.py redact <ledger>
                       mask known secret patterns in every text file of the ledger
  discuss_log.py stats <ledger>

Files in the ledger: run.json, rounds.jsonl, rulings.jsonl, outcomes.jsonl, cycles.jsonl, stats.md,
transcript.md, and per-round p<phase>-r<n>-prompt.md / -reply.json / -reply.md."""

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

RULINGS = ("ACCEPT", "REJECT", "PARTIAL", "OWNER", "SETTLED", "STALEMATE")
REASONS = ("valid", "wrong-claim", "out-of-scope", "already-covered", "owner-decides")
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
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        original = path.read_text(errors="replace")
        masked, count = redact_text(original)
        if count and masked != original:
            path.write_text(masked)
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
    with open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o400)) as output:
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

    seal.parent.mkdir(exist_ok=True)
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
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _commit(path: str) -> str:
    done = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
    return done.stdout.strip()


def cmd_init(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    ledger.mkdir(parents=True, exist_ok=True)
    run = {
        "topic": args.topic,
        "scenario": args.scenario,
        "started_at": time.time(),
        "author": {"model": args.author_model, "effort": args.author_effort},
        "reviewer": {"cli": args.reviewer_cli, "model": args.reviewer_model},
        "budget": args.budget,
        "rounds_per_phase": args.rounds,
        "phase": args.phase,
        "repos": {repo: _commit(repo) for repo in args.repo},
    }
    if args.author_context is not None:
        run["author"]["context_start"] = args.author_context
    if args.plan_5h is not None:
        run["author"]["plan_5h_start"] = args.plan_5h
    (ledger / "run.json").write_text(json.dumps(run, indent=2, ensure_ascii=False))
    print(f"run.json written: {ledger / 'run.json'}")
    return 0


def cmd_rule(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    row = {
        "at": time.time(),
        "round": args.round,
        "id": args.id,
        "by": args.by,
        "ruling": args.ruling,
        "reason": args.reason or ("owner-decides" if args.ruling == "OWNER" else ""),
        "note": args.note,
    }
    _append(ledger / "rulings.jsonl", row)
    print(f"{args.id}: {args.ruling} {row['reason']}")
    return 0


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
    path.write_text(json.dumps(run, indent=2, ensure_ascii=False))
    print(f"run ended: {args.reason}")
    return 0


def budget_check(ledger: Path, budget: int, estimate: int | None = None) -> tuple[bool, int, int]:
    """Check the next round against total usage, including retries in both phases.

    When no estimate is supplied, use the most recently logged attempt.
    """
    rows = _jsonl(ledger / "rounds.jsonl")
    spent = sum(int((row.get("usage") or {}).get("total_tokens", 0) or 0) for row in rows)
    if estimate is None:
        estimate = int((rows[-1].get("usage") or {}).get("total_tokens", 0) or 0) if rows else 0
    return spent < budget and spent + estimate <= budget, spent, estimate


def cmd_budget(args: argparse.Namespace) -> int:
    estimate = getattr(args, "estimate", None)
    if estimate is not None and estimate < 0:
        print("ERROR: --estimate must be non-negative", file=sys.stderr)
        return 2
    fits, spent, estimate = budget_check(Path(args.ledger), args.budget, estimate)
    state = "ok" if fits else "over: do not send the round, stop with reason budget"
    print(f"spent {spent} of {args.budget} uncached tokens; next round estimate {estimate}; {state}")
    return 0 if fits else 1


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
    last: dict[str, dict] = {}
    for row in rulings:
        if last.get(row["id"], {}).get("by") == "owner" and row.get("by", "author") != "owner":
            continue
        last[row["id"]] = row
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
        f"- Rulings set by the owner: {by_owner}",
        f"- Later outcomes: right {sum(1 for v in outcomes.values() if v == 'right')}, "
        f"wrong {sum(1 for v in outcomes.values() if v == 'wrong')}",
        f"- Owner questions raised: {len(owner_qs)}",
        f"- Findings with no ruling: {', '.join(unruled) or 'none'}",
    ]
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
    (ledger / "stats.md").write_text(text)
    (ledger / "transcript.md").write_text(redact_text(transcript(ledger))[0])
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
    rule.set_defaults(func=cmd_rule)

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
    bud.add_argument("--budget", type=int, required=True)
    bud.add_argument("--estimate", type=int, help="next reviewer round estimate in uncached tokens")
    bud.set_defaults(func=cmd_budget)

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

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
