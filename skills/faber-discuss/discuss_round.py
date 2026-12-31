#!/usr/bin/env python3
"""One faber-discuss round: send <ledger>/<tag>-prompt.md to a read-only reviewer CLI (agy, claude or codex),
save the raw reply, and print status, conversation id, token usage, verdict, and phase totals.

Exit codes:
  0  reply read and formatted cleanly
  2  quota, rate limit, or authentication error (stop the run)
  3  timeout
  4  reply missing findings and VERDICT, CLI error, or reused tag with --unique-tag
  5  reviewer did not resume --conversation and opened a new conversation
  6  required Phase 2 snapshot pair did not pass its integrity check
  7  discussion budget: the estimate does not fit the saved limits; nothing was dispatched
  8  the ledger, its run record or its usage records are unsafe, missing or unreadable, or the launch lacks
     a positive estimate; nothing was dispatched and the message names the recovery

A discussion launch (the default caller) reserves its estimate under the ledger lock before dispatch.
faber-pr-review passes --caller pr-review and the review-and-fix loop --caller fix; both keep their own
dispatch and reservation behavior."""

from __future__ import annotations

import argparse
import contextlib
import json
import re
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from discuss_log import _append, _jsonl, check_snapshot, parse_findings, redact_text  # noqa: E402
from ledger_safety import (  # noqa: E402
    LedgerError, ledger_lock, publish_record, read_record, require_kind, require_owner, secure_existing,
    write_record,
)
from usage_ledger import (  # noqa: E402
    AccountingError, attempt_usage, check_launch, phase_cap, recorded_tags, report_lines, row_state,
    saved_limits,
)

# agy loads the user's MCP servers and has no flag to skip them. An action in neither list can run unasked or end the
# turn with an empty reply; a denied one returns a tool error and the turn goes on. agy has no working permission
# action for web search, subagents, workflows, schedules or MCP resources: only the reviewer prompts forbid those.
AGY_PERMISSIONS = {
    "permissions": {
        "allow": ["read_file(*)"],
        "deny": ["write_file(*)", "edit_file(*)", "command(*)", "mcp(*)", "read_url(*)", "execute_url(*)"],
    }
}
CLAUDE_SESSION_DIR = "claude-session"
SIGN_IN_TIMEOUT = 10
ROUND_TIMEOUT = 1800  # Default limit of one reviewer round, in seconds; large reviews need more than 10 minutes.
EXIT_GRACE = 30  # Extra time for the CLI to report its own timeout before it is killed.
# For a caller that also bounds the runner: always later than the runner's own limits.
RUNNER_TIMEOUT = ROUND_TIMEOUT + EXIT_GRACE + SIGN_IN_TIMEOUT + 60
CLAUDE_READONLY_TOOLS = "Read,Glob,Grep"
CLAUDE_DISALLOWED_TOOLS = "Edit,Write,Bash,Agent,WebSearch,WebFetch,NotebookEdit"
# Codex reads files only through its shell tool, so it keeps the shell inside a read-only sandbox:
# it can read and search, never write, and never asks for approval.
# The user's config holds the trusted folders, and a worktree inherits that trust. Without it Codex starts no MCP
# server or hook from the reviewed folder; sign-in still works.
CODEX_READONLY_CONFIG = (
    "--ignore-user-config", "-c", 'sandbox_mode="read-only"', "-c", 'approval_policy="never"',
)

DEFAULT_MODELS = {
    "agy": "gemini-4-neon-medium",
    "claude": "opus",
    "codex": "gpt-6-sol",
}
DEFAULT_EFFORTS = {"codex": "medium"}
# Cheapest models, strictly for testing the skill itself.
CHEAPEST_TEST_MODELS = {
    "agy": ("gemini-4-hydrogen-low", "gemini-4-hydrogen-medium"),
    "claude": ("haiku",),
    "codex": ("gpt-6-luna",),
}
AGY_WARM_MINUTES = 7
DEFAULT_VERDICTS = ("CONTINUE", "DONE")
TAG = re.compile(r"p\d+-r[1-9]\d*")
USAGE_KEYS = ("input_tokens", "output_tokens", "thinking_tokens", "cache_read_tokens", "total_tokens")
STOP_WORDS = re.compile(
    r"quota|resource.?exhausted|rate.?limit|usage limit|hit your limit|not logged in|login|unauthenticated|unauthori[sz]ed|oauth|credit balance",
    re.I,
)


def parse_verdicts(raw: str | None) -> tuple[str, ...]:
    """Parse comma-separated allowed VERDICT tokens."""
    if raw is None:
        return DEFAULT_VERDICTS
    tokens = tuple(part.strip() for part in raw.split(",") if part.strip())
    if not tokens:
        raise ValueError("--verdicts must contain at least one verdict token")
    return tokens


def extract_verdicts(text: str, allowed: tuple[str, ...] = DEFAULT_VERDICTS) -> list[str]:
    """Return all matching VERDICT tokens from reviewer text."""
    pattern = r"VERDICT:\s*(" + "|".join(re.escape(v) for v in allowed) + r")\b"
    return re.findall(pattern, text)


def infer_cli(model: str | None) -> str | None:
    """Infer reviewer CLI from model name when --cli is omitted."""
    if not model:
        return None
    lower = model.lower()
    if lower in ("haiku", "sonnet", "opus", "fable"):
        return "claude"
    if lower.startswith(("gpt-6", "gpt-5")):
        return "codex"
    if lower.startswith(("gemini-", "gpt-oss-")) or lower.endswith(("-low", "-medium", "-high", "-xhigh")):
        return "agy"
    if lower.startswith("claude-"):
        return "claude"
    return None


def default_cli() -> str:
    """Pick an installed reviewer CLI if --cli is omitted and model does not disambiguate."""
    if shutil.which("agy"):
        return "agy"
    if shutil.which("claude"):
        return "claude"
    return "agy"


def resolve_cli_and_model(cli: str | None, model: str | None, effort: str | None, test: bool) -> tuple[str, str]:
    resolved_cli = cli or infer_cli(model) or default_cli()
    if test:
        allowed = CHEAPEST_TEST_MODELS[resolved_cli]
        resolved_model = model or allowed[0]
        if resolved_model not in allowed:
            raise ValueError(
                f"with --test on '{resolved_cli}', model must be one of the cheapest test models: {', '.join(allowed)}"
            )
        if resolved_cli == "codex" and effort not in ("", "low"):
            raise ValueError("with --test on 'codex', effort must be low")
    else:
        resolved_model = model or DEFAULT_MODELS[resolved_cli]
    if resolved_cli == "codex" and effort not in ("", "minimal", "low", "medium", "high", "xhigh"):
        raise ValueError(f"invalid --effort for codex: {effort}")
    if resolved_cli == "claude" and effort not in ("", "low", "medium", "high", "xhigh", "max"):
        raise ValueError(f"invalid --effort for claude: {effort}")
    return resolved_cli, resolved_model


def locate_review(prompt: str, root: str, add_dirs: list[str]) -> str:
    """Tell agy where the files are.

    agy runs hooks and MCP servers that its working folder or an --add-dir folder brings, without asking for
    trust. It therefore starts in an empty folder and reads the reviewed files by absolute path."""
    lines = [
        f"The folder under review is {root}. Your working directory is an empty folder, so open every file by its "
        "absolute path. A relative path below is relative to the folder under review.",
        *(f"You may also read {folder}." for folder in add_dirs),
    ]
    return "\n".join(lines) + "\n\n" + prompt


def build_command(
    cli: str,
    model: str,
    prompt: str,
    timeout: int,
    add_dirs: list[str],
    conversation: str,
    effort: str,
) -> tuple[list[str], str | None]:
    """Return (argv, stdin_text) for the chosen read-only reviewer CLI."""
    if cli == "agy":
        cmd = [
            "agy",
            "-p",
            prompt,
            "--model",
            model,
            "--disable-slash-commands",
            "--print-timeout",
            f"{timeout}s",
            "--output-format",
            "json",
            "--settings",
            json.dumps(AGY_PERMISSIONS),
        ]
        # No --add-dir: agy would run the hooks of that folder (see locate_review).
        if conversation:
            cmd += ["--conversation", conversation]
        return cmd, None

    if cli == "claude":
        cmd = [
            "claude",
            "-p",
            "--model",
            model,
            "--disable-slash-commands",
            "--permission-mode",
            "plan",
            "--tools",
            CLAUDE_READONLY_TOOLS,
            "--disallowedTools",
            CLAUDE_DISALLOWED_TOOLS,
            "--strict-mcp-config",
            "--setting-sources",
            "user",  # Settings of the reviewed folder can hold hooks, which run without a trust question.
            "--output-format",
            "json",
        ]
        if effort:
            cmd += ["--effort", effort]
        for folder in add_dirs:
            cmd += ["--add-dir", folder]
        if conversation:
            cmd += ["--resume", conversation]
        return cmd, prompt

    if cli == "codex":
        # The read-only sandbox can read every folder, so --add-dir needs no flag here.
        effort = effort or DEFAULT_EFFORTS["codex"]
        cmd = ["codex", "exec"]
        if conversation:
            cmd += ["resume", conversation]
        cmd += [
            *CODEX_READONLY_CONFIG,
            "-m",
            model,
            "-c",
            f"model_reasoning_effort={effort}",
            "--json",
            "--skip-git-repo-check",
            "-",
        ]
        return cmd, prompt

    raise ValueError(f"unsupported reviewer CLI: {cli}")


class ClaudeSignInError(RuntimeError):
    """A conversation kept in the ledger cannot be resumed because the sign-in check failed."""


def _claude_transcript(config: Path, conversation: str) -> Path | None:
    return next((p for p in config.glob("projects/*/*.jsonl") if p.stem == conversation), None)


def _can_save_sessions(config: Path) -> bool:
    """Try a real write: a host sandbox can deny one that the permission bits allow."""
    config = config.absolute()
    try:
        # Claude creates missing folders itself, so the nearest existing one decides.
        folder = next(p for p in (config / "projects", config, *config.parents) if p.is_dir())
        with tempfile.TemporaryFile(dir=folder):
            return True
    except OSError:
        return False


def _claude_signed_in(env: dict[str, str]) -> bool:
    try:
        done = subprocess.run(
            ["claude", "auth", "status"], env=env, capture_output=True, text=True, check=False,
            timeout=SIGN_IN_TIMEOUT,
        )
        return json.loads(done.stdout).get("loggedIn") is True
    except FileNotFoundError:  # A missing CLI is reported by the launch itself.
        raise
    except (OSError, subprocess.TimeoutExpired, ValueError, AttributeError):
        return False


def prune_claude_session(ledger: Path) -> None:
    """Keep only the transcripts: Claude also writes account details, caches and synced skills there."""
    folder = ledger / CLAUDE_SESSION_DIR
    if folder.is_symlink() or not folder.is_dir():
        return
    left = []
    for entry in folder.iterdir():
        if entry.is_dir() and not entry.is_symlink():
            if entry.name == "projects":
                continue
            shutil.rmtree(entry, ignore_errors=True)
        else:
            with contextlib.suppress(OSError):
                entry.unlink()
        if os.path.lexists(entry):
            left.append(entry.name)
    if left:
        print(f"WARNING: could not remove {', '.join(sorted(left))} from {folder}; it can hold Claude account "
              "details, so delete it yourself", file=sys.stderr)
    for empty in (folder / "projects", folder):
        with contextlib.suppress(OSError):  # A folder that holds transcripts stays.
            empty.rmdir()


def claude_session(ledger: Path, conversation: str) -> tuple[dict[str, str] | None, list[str], bool]:
    """Choose where Claude saves this conversation: (environment, extra arguments, can be resumed).

    Claude answers even when a host sandbox blocks its own session folder, but the next --resume then finds
    nothing. In that case the session is kept in the ledger, with the user's existing sign-in and settings."""
    configured = os.environ.get("CLAUDE_CONFIG_DIR", "")
    home = Path(configured) if configured else Path.home() / ".claude"
    folder = ledger.resolve() / CLAUDE_SESSION_DIR
    kept = _claude_transcript(folder, conversation) if conversation else None
    if not kept and _can_save_sessions(home):
        return None, [], True
    # Claude looks its sign-in up by config folder; this undocumented variable keeps the original lookup
    # (empty means the default folder), so the sign-in is checked before the reviewer starts.
    env = {"CLAUDE_SECURESTORAGE_CONFIG_DIR": configured, **os.environ, "CLAUDE_CONFIG_DIR": str(folder)}
    for part in (folder, folder / "projects"):
        part.mkdir(mode=0o700, exist_ok=True)
    if not _claude_signed_in(env):
        if kept:
            raise ClaudeSignInError(
                f"conversation {conversation} is kept in the ledger, but the Claude sign-in check failed; the reviewer "
                "was not started. Check `claude auth status`, then retry the same conversation with a new round tag"
            )
        return None, [], False
    settings = home / "settings.json"
    try:
        earlier = _claude_transcript(home, conversation) if conversation and not kept else None
        if earlier:
            target = folder / "projects" / earlier.parent.name
            target.mkdir(mode=0o700, exist_ok=True)
            write_record(target / earlier.name, earlier.read_bytes())
        extra = ["--settings", str(settings.resolve())] if settings.is_file() else []
    except (OSError, LedgerError):
        return None, [], False
    return env, extra, True


def parse_codex_events(stdout: str) -> dict:
    """Fold `codex exec --json` JSONL events into one payload: thread id, last message, usage, errors."""
    payload: dict = {"thread_id": "", "message": "", "usage": {}, "errors": [], "turns": 0}
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        kind = event.get("type")
        if kind == "thread.started":
            payload["thread_id"] = event.get("thread_id", "")
        elif kind == "item.completed" and (event.get("item") or {}).get("type") == "agent_message":
            payload["message"] = event["item"].get("text", "") or ""
        elif kind == "turn.completed":
            payload["turns"] += 1
            if event.get("usage"):
                payload["usage"] = event["usage"]
        elif kind == "turn.failed":
            payload["errors"].append(str((event.get("error") or {}).get("message", "turn failed")))
        elif kind == "error":
            payload["errors"].append(str(event.get("message", "error")))
    return payload


def _agy_usage(raw: dict) -> dict[str, int]:
    return {key: int(raw.get(key) or 0) for key in USAGE_KEYS}


def _codex_usage(raw: dict) -> dict[str, int]:
    cached = int(raw.get("cached_input_tokens") or 0)
    inp = max(int(raw.get("input_tokens") or 0) - cached, 0)
    out = int(raw.get("output_tokens") or 0)
    return {
        "input_tokens": inp,
        "output_tokens": out,
        "thinking_tokens": int(raw.get("reasoning_output_tokens") or 0),
        "cache_read_tokens": cached,
        "total_tokens": inp + out,
    }


def normalize_reply(cli: str, raw: dict, stderr: str) -> dict:
    """Normalize agy, claude and codex payloads into a common ledger schema."""
    if cli == "codex":
        ok = bool(raw.get("thread_id")) and bool(raw.get("message")) and not raw.get("errors")
        reply = {
            "cli": "codex",
            "status": "SUCCESS" if ok else "ERROR",
            "conversation_id": raw.get("thread_id", ""),
            "response": raw.get("message", ""),
            "num_turns": raw.get("turns", 0),
            "usage": _codex_usage(raw.get("usage") or {}),
            "usage_cumulative": False,
            "raw_provider": {**{k: v for k, v in raw.items() if k != "message"}, "usage_cumulative": True},
        }
        if raw.get("errors"):
            reply["error"] = " | ".join(raw["errors"])[:1000]
        if stderr.strip():
            reply["stderr"] = stderr[-4000:]
        return reply
    if cli == "agy":
        reply = dict(raw)
        reply["cli"] = "agy"
        reply["usage"] = _agy_usage(raw.get("usage") or {})
        reply["usage_cumulative"] = False
        reply["raw_provider"] = {
            "usage": raw.get("usage") or {},
            "usage_cumulative": raw.get("usage_cumulative", True),
        }
        if stderr.strip():
            reply["stderr"] = stderr[-4000:]
        return reply

    # Claude -p --output-format json normalization
    raw_usage = raw.get("usage") or {}
    cache_write = int(raw_usage.get("cache_creation_input_tokens") or 0)
    cache_read = int(raw_usage.get("cache_read_input_tokens") or 0)
    inp = int(raw_usage.get("input_tokens") or 0) + cache_write
    out = int(raw_usage.get("output_tokens") or 0)
    is_error = bool(raw.get("is_error"))
    has_payload = bool(raw.get("session_id") or raw.get("result") is not None)
    status = "ERROR" if (is_error or not has_payload) else "SUCCESS"
    reply = {
        "cli": "claude",
        "status": status,
        "conversation_id": raw.get("session_id", ""),
        "response": raw.get("result", "") if isinstance(raw.get("result"), str) else "",
        "num_turns": raw.get("num_turns"),
        "usage": {
            "input_tokens": inp,
            "output_tokens": out,
            "thinking_tokens": 0,
            "cache_read_tokens": cache_read,
            "total_tokens": inp + out,
        },
        "total_cost_usd": raw.get("total_cost_usd"),
        "usage_cumulative": False,
        "raw_provider": raw,
    }
    if is_error and raw.get("result"):
        reply["error"] = str(raw.get("result"))[:1000]
    if stderr.strip():
        reply["stderr"] = stderr[-4000:]
    return reply


def _parse_stdout(stdout: str, stderr: str) -> dict:
    try:
        return json.loads(stdout)
    except json.JSONDecodeError:
        return {"status": "ERROR", "is_error": True, "response": "", "raw": stdout[-4000:], "stderr": stderr[-4000:]}


COUNTER_KEYS = (
    "input_tokens", "output_tokens", "cached_input_tokens", "reasoning_output_tokens", "cache_creation_input_tokens",
    "cache_read_input_tokens", "thinking_tokens", "cache_read_tokens", "total_tokens",
)


def _has_counters(usage) -> bool:
    """Provider usage counts as measured only when a known token counter holds a whole number."""
    if not isinstance(usage, dict):
        return False
    for key in COUNTER_KEYS:
        value = usage.get(key)
        if (type(value) is int and value >= 0) or (isinstance(value, str) and value.strip().isdigit()):
            return True
    return False


def _covered_attempts(rounds: list[dict], baseline: dict, conversation: str, tag: str, started: float) -> list[str]:
    """Unknown attempts that a cumulative difference from `baseline` provably includes."""
    phase = tag.split("-")[0]
    since = baseline.get("finished_at")
    if not isinstance(since, (int, float)):
        return []
    covered = []
    for row in rounds:
        if (
            row_state(row) == "unknown"
            and row.get("tag", "").split("-")[0] == phase
            and row.get("conversation_requested") == conversation
            and row.get("conversation_id", "") in ("", conversation)
            and isinstance(row.get("started_at"), (int, float)) and row["started_at"] > since
            and isinstance(row.get("finished_at"), (int, float)) and row["finished_at"] < started
        ):
            covered.append(row["tag"])
    return covered


def _account_usage(reply: dict, rounds: list[dict], conversation: str, tag: str = "", started: float = 0.0) -> None:
    """Keep provider totals and use the prior observation of this session for the round cost."""
    raw = reply.get("raw_provider") or {}
    reported = reply["usage"]
    reply["usage_reported"] = reported
    if not (conversation and conversation == reply.get("conversation_id") and raw.get("usage_cumulative")):
        return
    cli = reply["cli"]
    previous = next(
        (row for row in reversed(rounds) if row.get("cli") == cli and row.get("conversation_id") == conversation),
        {},
    )
    baseline = previous.get("raw_provider") or {}
    if not raw.get("usage") or not baseline.get("usage_cumulative") or not baseline.get("usage"):
        reply["usage_fallback"] = "missing cumulative usage for this round or its baseline"
        return
    prior = (_codex_usage if cli == "codex" else _agy_usage)(baseline["usage"])
    if any(reported[key] < prior[key] for key in USAGE_KEYS):
        reply["usage_fallback"] = "cumulative counters decreased"
        return
    reply["usage"] = {key: reported[key] - prior[key] for key in USAGE_KEYS}
    # Only a measured round with a measured baseline can release earlier reservations.
    measured = reply.get("usage_state") == "measured" and row_state(previous) == "measured"
    covered = _covered_attempts(rounds, previous, conversation, tag, started) if tag and measured else []
    if covered:
        reply["covers"] = covered


def _totals(rounds: list[dict]) -> dict[str, int]:
    totals: dict[str, int] = {}
    for row in rounds:
        phase = row["tag"].split("-")[0]
        totals[phase] = totals.get(phase, 0) + row.get("usage", {}).get("total_tokens", 0)
    return totals


def _minutes_since_last(ledger: Path, conversation: str, now: float) -> float | None:
    times = [
        json.loads(p.read_text()).get("finished_at")
        for p in ledger.glob("p*-r*-reply.json")
        if json.loads(p.read_text()).get("conversation_id") == conversation
    ]
    times = [t for t in times if isinstance(t, (int, float))]
    return (now - max(times)) / 60 if times else None


def _log_round(
    ledger: Path,
    tag: str,
    cli: str,
    model: str,
    test: bool,
    conversation_requested: str,
    add_dir: list[str],
    timeout: int,
    started: float,
    reply: dict,
    code: int,
    prompt_chars: int,
    verdicts: tuple[str, ...] = DEFAULT_VERDICTS,
    cwd: str = "",
) -> None:
    text = reply.get("response", "")
    evidence = "" if code == 6 else text
    verdict = extract_verdicts(evidence, verdicts)
    row = {
        "tag": tag,
        "cli": cli,
        "model": model,
        "test": test,
        "conversation_requested": conversation_requested,
        "conversation_id": reply.get("conversation_id", ""),
        "started_at": started,
        "finished_at": reply.get("finished_at", time.time()),
        "gap_minutes": reply.get("gap_minutes"),
        "status": reply.get("status", "TIMEOUT" if code == 3 else ""),
        "exit_code": code,
        "num_turns": reply.get("num_turns"),
        "usage": reply.get("usage", {}),
        "usage_reported": reply.get("usage_reported", {}),
        "prompt_chars": prompt_chars,
        "reply_chars": len(text),
        "verdict": verdict[-1] if verdict else "",
        "findings": parse_findings(evidence),
        "owner_questions": sorted(set(re.findall(r"\bOQ-\d+\b", evidence))),
        "add_dir": add_dir,
        "timeout": timeout,
        "usage_state": reply.get("usage_state", "unknown"),
    }
    if reply.get("covers"):
        row["covers"] = reply["covers"]
    if cwd:
        row["cwd"] = cwd
    if cli == "agy":
        row["isolated"] = True  # Started in an empty folder; only such a conversation may be resumed.
    raw = reply.get("raw_provider") or {}
    if raw.get("usage_cumulative"):
        row["raw_provider"] = {"usage": raw["usage"], "usage_cumulative": True}
    if "usage_fallback" in reply:
        row["usage_fallback"] = reply["usage_fallback"]
    _append(ledger / "rounds.jsonl", row)


def _report(
    rounds: list[dict],
    tag: str,
    reply: dict,
    text: str,
    stderr: str,
    verdicts: tuple[str, ...] = DEFAULT_VERDICTS,
) -> int:
    usage = reply["usage"]
    print(f"cli: {reply.get('cli', 'agy')}  status: {reply.get('status')}  conversation_id: {reply.get('conversation_id', '')}")
    print(
        f"tokens this round: uncached {usage.get('total_tokens', 0)}, input {usage.get('input_tokens', 0)}, "
        f"cache read {usage.get('cache_read_tokens', 0)}, turns {reply.get('num_turns', 0)}"
    )
    if reply.get("gap_minutes") is not None:
        cold = " (agy cache likely cold)" if reply["cli"] == "agy" and reply["gap_minutes"] > AGY_WARM_MINUTES else ""
        print(f"gap since the last round: {reply['gap_minutes']} min{cold}")
    if reply.get("usage_fallback"):
        print(f"usage fallback: using reported tokens ({reply['usage_fallback']})")
    totals = _totals([*rounds, {"tag": tag, "usage": usage}])
    print("totals so far: " + ", ".join(f"{phase} {total}" for phase, total in totals.items()))
    if reply.get("status") == "INVALID_SNAPSHOT":
        return 6
    if reply.get("status") != "SUCCESS":
        found = stderr + reply.get("raw", "") + str(reply.get("error", "")) + text
        print(f"ERROR: {redact_text(str(reply.get('error') or reply.get('raw') or stderr or text))[0][:600]}")
        if "DEADLINE_EXCEEDED" in found or "print timeout" in found:
            return 3
        return 2 if STOP_WORDS.search(found) else 4
    verdict = extract_verdicts(text, verdicts)
    findings = re.findall(r"\bF-\d+\b", text)
    print(f"verdict: {verdict[-1] if verdict else 'none'}  finding ids: {len(set(findings))}")
    if not text.strip():
        reason = redact_text(stderr.strip())[0][-600:] or "the reviewer CLI gave no reason"
        print(f"EMPTY REPLY: {reason}")
    return 0 if verdict or findings else 4


def _parse(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("ledger")
    parser.add_argument("tag", help="p1-r1, p2-r3, ...")
    parser.add_argument("--cli", choices=("agy", "claude", "codex"), default=None)
    parser.add_argument("--model", default=None)
    parser.add_argument("--effort", default="", help="reasoning effort for the claude or codex CLI (low, medium, high)")
    parser.add_argument("--conversation", default="")
    parser.add_argument("--add-dir", action="append", default=[])
    parser.add_argument("--cwd", default="", help="working directory for the external reviewer CLI")
    parser.add_argument(
        "--verdicts",
        default=None,
        help="comma-separated accepted VERDICT tokens (default: CONTINUE,DONE)",
    )
    parser.add_argument("--timeout", type=int, default=ROUND_TIMEOUT,
                        help=f"seconds one reviewer round may take (default: {ROUND_TIMEOUT})")
    parser.add_argument("--unique-tag", action="store_true", help="reject previously used attempt tags")
    parser.add_argument("--spec-snapshots", action="store_true", help="require a sealed Phase 2 pair")
    parser.add_argument("--test", action="store_true", help="enforce cheapest model for testing the skill itself")
    parser.add_argument("--run", help="review callers: the run ID printed when the ledger was prepared")
    parser.add_argument("--caller", choices=("discuss", "pr-review", "fix"), default="discuss",
                        help="flow that owns the ledger (default: discuss, which reserves its estimate)")
    parser.add_argument("--estimate", type=int, help="discussion: uncached tokens reserved for this attempt")
    parser.add_argument("--budget", type=int, help="discussion: must equal the saved allowance when given")
    parser.add_argument("--phase-ceiling", type=int, help="discussion: explicit token ceiling of this phase")
    return parser.parse_args(argv)


def _tag_used(ledger: Path, tag: str) -> bool:
    if any(os.path.lexists(ledger / f"{tag}-{suffix}") for suffix in ("attempt", "reply.json", "reply.md", "attempt.json")):
        return True
    return tag in recorded_tags(ledger)


def _reserve_attempt(ledger: Path, tag: str, estimate: int | None = None, conversation: str = "") -> bool:
    """Claim the tag, with the reserved estimate, even if the helper is interrupted before it logs the result."""
    if _tag_used(ledger, tag):
        return False
    content = b""
    if estimate is not None:
        content = json.dumps({"estimate": estimate, "conversation": conversation, "at": time.time()}).encode()
    return publish_record(ledger / f"{tag}-attempt", content)


def _print_usage(ledger: Path) -> None:
    try:
        for line in report_lines(attempt_usage(ledger), saved_limits(ledger)[0]):
            print(line)
    except LedgerError as error:
        print(f"usage accounting: {error}")


def _reserve_discussion(ledger: Path, args: argparse.Namespace) -> int:
    """Check the saved limits and publish the reservation as one locked step; 0 when the launch may proceed."""
    if args.estimate is None or args.estimate <= 0:
        print("ERROR: a discussion launch needs a positive --estimate; nothing was dispatched", file=sys.stderr)
        return 8
    phase = args.tag.split("-")[0]
    with ledger_lock(ledger):
        if _tag_used(ledger, args.tag):
            print(f"ERROR: round tag {args.tag} already used; choose an unused round tag", file=sys.stderr)
            return 4
        allowance, cap, continuations = saved_limits(ledger)
        if args.budget is not None and args.budget != allowance:
            raise AccountingError(
                f"the saved allowance is {allowance}, not {args.budget}; record an increment with "
                "discuss_log.py continue --add-budget N"
            )
        usage = attempt_usage(ledger)
        reason = check_launch(usage, allowance, args.estimate, phase, args.phase_ceiling,
                              phase_cap(cap, continuations, phase))
        if reason:
            print(f"BUDGET: {reason}; nothing was dispatched (next estimate {args.estimate})")
            for line in report_lines(usage, allowance):
                print(line)
            return 7
        if not _reserve_attempt(ledger, args.tag, args.estimate, args.conversation):
            print(f"ERROR: round tag {args.tag} already used; choose an unused round tag", file=sys.stderr)
            return 4
    return 0


def is_spec_round(ledger: Path, tag: str) -> bool:
    if not tag.startswith("p2-"):
        return False
    try:
        run = json.loads((ledger / "run.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return False
    if not isinstance(run, dict):
        raise ValueError("Expected a run record object.")
    return run.get("phase") in ("both", "spec")


def main(argv: list[str] | None = None) -> int:
    args = _parse(argv)
    if not TAG.fullmatch(args.tag):
        print(f"ERROR: round tag {args.tag!r} must look like p<phase>-r<n> (n >= 1); nothing was dispatched",
              file=sys.stderr)
        return 8
    try:
        cli, model = resolve_cli_and_model(args.cli, args.model, args.effort, args.test)
        verdicts = parse_verdicts(args.verdicts)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    run_cwd: str | None = None
    if args.cwd:
        cwd_path = Path(args.cwd)
        if not cwd_path.is_dir():
            print(f"ERROR: --cwd directory does not exist: {args.cwd}", file=sys.stderr)
            return 2
        run_cwd = str(cwd_path.resolve())

    resolved_add_dirs = [str(Path(d).resolve()) for d in args.add_dir] if run_cwd else list(args.add_dir)

    ledger = Path(args.ledger)
    try:
        secure_existing(ledger)
        require_kind(ledger, args.caller)
        require_owner(ledger, args.run)
        prompt = read_record(ledger / f"{args.tag}-prompt.md").decode("utf-8")
    except (LedgerError, FileNotFoundError, UnicodeDecodeError) as error:
        print(f"ERROR: {error}; nothing was dispatched", file=sys.stderr)
        return 8
    sent = prompt
    if cli == "agy":
        # An agy conversation keeps the folders it was started with, so an older one would still run their hooks.
        if args.conversation and not any(row.get("isolated") and row.get("conversation_id") == args.conversation
                                         for row in _jsonl(ledger / "rounds.jsonl")):
            print(f"ERROR: conversation {args.conversation} was not started in an empty folder by this runner; "
                  "nothing was dispatched. Send the round as a new conversation (without --conversation), with the "
                  "packet for a cold start", file=sys.stderr)
            return 8
        sent = locate_review(prompt, run_cwd or os.getcwd(), [str(Path(d).resolve()) for d in args.add_dir])
    command, stdin_text = build_command(
        cli=cli,
        model=model,
        prompt=sent,
        timeout=args.timeout,
        add_dirs=resolved_add_dirs,
        conversation=args.conversation,
        effort="low" if args.test and cli == "codex" else args.effort,
    )
    try:
        spec_snapshots = args.spec_snapshots or is_spec_round(ledger, args.tag)
        if spec_snapshots:
            check_snapshot(ledger, args.tag)
    except (OSError, ValueError) as error:
        print(f"ERROR: snapshot {args.tag}: {error}", file=sys.stderr)
        return 6
    try:
        if args.caller == "discuss":
            code = _reserve_discussion(ledger, args)
            if code:
                return code
        elif (args.unique_tag or spec_snapshots) and not _reserve_attempt(ledger, args.tag):
            print(f"ERROR: round tag {args.tag} already used; choose an unused round tag", file=sys.stderr)
            return 4
    except LedgerError as error:
        print(f"ERROR: {error}; nothing was dispatched", file=sys.stderr)
        return 8

    env, extra, resumable = None, [], True
    empty_dir = tempfile.mkdtemp(prefix="faber-reviewer-") if cli == "agy" else None
    started = time.time()
    try:
        if cli == "claude":
            env, extra, resumable = claude_session(ledger, args.conversation)
        if not resumable:
            print("NOT RESUMABLE: this environment blocks Claude's session folder and the session could not be kept "
                  "in the ledger; run the runner outside the sandbox, or send the next round as a new conversation")
        done = subprocess.run(
            command + extra,
            input=stdin_text,
            cwd=empty_dir or run_cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=args.timeout + EXIT_GRACE,
            check=False,
        )
    except (FileNotFoundError, ClaudeSignInError) as error:
        missing = isinstance(error, FileNotFoundError)
        print(f"ERROR: {f'reviewer CLI {cli!r} not found on PATH' if missing else error}", file=sys.stderr)
        _log_round(
            ledger, args.tag, cli, model, args.test, args.conversation, resolved_add_dirs,
            args.timeout, started, {"status": "ERROR", "usage_state": "not-dispatched",
                                    "error": f"{cli} not found" if missing else str(error)},
            2, len(prompt), verdicts=verdicts, cwd=run_cwd or "",
        )
        return 2
    except subprocess.TimeoutExpired:
        print("TIMEOUT: no answer within the limit")
        _log_round(
            ledger, args.tag, cli, model, args.test, args.conversation, resolved_add_dirs,
            args.timeout, started, {"usage_state": "unknown"}, 3, len(prompt), verdicts=verdicts, cwd=run_cwd or "",
        )
        if args.caller == "discuss":
            _print_usage(ledger)
        return 3
    finally:
        prune_claude_session(ledger)
        if empty_dir:
            shutil.rmtree(empty_dir, ignore_errors=True)

    raw = parse_codex_events(done.stdout) if cli == "codex" else _parse_stdout(done.stdout, done.stderr)
    reply = normalize_reply(cli, raw, done.stderr)
    reply["usage_state"] = "measured" if _has_counters(raw.get("usage")) else "unknown"
    rounds = _jsonl(ledger / "rounds.jsonl")
    _account_usage(reply, rounds, args.conversation, args.tag, started)
    reply["finished_at"] = time.time()
    if not resumable:
        reply["resumable"] = False
    if args.conversation:
        gap = _minutes_since_last(ledger, args.conversation, started)
        if gap is not None:
            reply["gap_minutes"] = round(gap, 1)

    # Secrets the reviewer quotes are masked before anything is saved.
    reply["response"] = redact_text(reply.get("response", "") or "")[0]
    text = reply["response"]
    write_record(ledger / f"{args.tag}-reply.md", text.encode("utf-8"))

    if spec_snapshots:
        try:
            check_snapshot(ledger, args.tag)
        except (OSError, ValueError) as error:
            reply["status"] = "INVALID_SNAPSHOT"
            print(f"ERROR: snapshot {args.tag}: {error}; the reply is not review evidence", file=sys.stderr)
    code = _report(rounds, args.tag, reply, text, done.stderr, verdicts=verdicts)
    if code == 0 and args.conversation and reply.get("conversation_id") != args.conversation:
        print(f"NEW CONVERSATION: asked to resume {args.conversation}, reviewer answered in {reply.get('conversation_id')}")
        code = 5
    write_record(
        ledger / f"{args.tag}-reply.json",
        redact_text(json.dumps(reply, indent=2, ensure_ascii=False))[0].encode("utf-8"),
    )
    with ledger_lock(ledger):
        _log_round(
            ledger, args.tag, cli, model, args.test, args.conversation, resolved_add_dirs,
            args.timeout, started, reply, code, len(prompt), verdicts=verdicts, cwd=run_cwd or "",
        )
    if args.caller == "discuss":
        _print_usage(ledger)
    return code


if __name__ == "__main__":
    # A host that stops the runner still gets the cleanup of Claude's session folder.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(128 + signal.SIGTERM))
    sys.exit(main())
