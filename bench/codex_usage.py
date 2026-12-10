"""Read live Codex rollout usage and interrupt the isolated process at its ceiling."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time

TOKEN_FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")
ZERO = (0, 0, 0, 0)
COLLECTION_TIMEOUT = 300
POLL_INTERVAL = 0.05
# Keep one model thread. Newer Codex installs may enable delegation by default.
LIVE_FLAGS = ["--disable", "multi_agent_v2", "--disable", "multi_agent"]


def tokens(data: dict | None) -> tuple[int, ...] | None:
    if not isinstance(data, dict) or not all(key in data for key in TOKEN_FIELDS[:3]):
        return None
    values = tuple(data.get(key, 0) for key in TOKEN_FIELDS)
    if any(type(value) is not int or value < 0 for value in values):
        return None
    return values if values[1] <= values[0] and values[3] <= values[2] else None


@dataclass
class Usage:
    """Accept call records or older token-count snapshots for one fresh thread."""

    baseline: tuple[int, ...] = ZERO
    previous: tuple[int, ...] = field(init=False)
    spent: tuple[int, ...] = ZERO
    sources: set[str] = field(default_factory=set)
    response_ids: set[str] = field(default_factory=set)
    finished: bool = False
    gap: bool = False

    def __post_init__(self) -> None:
        self.previous = self.baseline

    @property
    def total(self) -> int:
        gross, cached, output, _ = self.spent
        return gross - cached + output

    def add(self, call: tuple[int, ...], source: str) -> None:
        self.spent = tuple(a + b for a, b in zip(self.spent, call))
        self.sources.add(source)

    def account(self, latest: tuple[int, ...] | None, cumulative: tuple[int, ...] | None) -> None:
        if cumulative is None:
            if latest is not None:
                self.add(latest, "per-call")
                self.previous = tuple(a + b for a, b in zip(self.previous, latest))
            return
        delta = tuple(a - b for a, b in zip(cumulative, self.previous))
        if delta == ZERO:  # Rate limit updates and paired usage events can repeat the snapshot.
            return
        if any(value < 0 for value in delta) or delta[1] > delta[0] or delta[3] > delta[2]:
            self.gap = True
            return
        self.previous = cumulative
        if latest is None:
            self.add(delta, "cumulative-delta")
        else:
            self.add(latest, "per-call")
            self.gap |= latest != delta

    def event(self, event: dict) -> None:
        payload = event.get("payload", {})
        if event.get("type") == "token_usage_record":
            response = payload.get("response_id")
            if response and response in self.response_ids:
                return
            if response:
                self.response_ids.add(response)
            latest, cumulative = tokens(payload.get("usage")), tokens(payload.get("thread_token_usage"))
            self.account(latest, cumulative)
        elif payload.get("type") == "token_count" and payload.get("info"):
            info = payload["info"]
            self.account(tokens(info.get("last_token_usage")), tokens(info.get("total_token_usage")))
        elif payload.get("type") == "task_complete":
            self.finished = True

    def metrics(self, ceiling: int, incomplete: bool) -> dict:
        gross, cached, output, reasoning = self.spent
        return {
            "input_tokens": gross - cached, "cache_read_tokens": cached,
            "output_tokens": output, "reasoning_output_tokens": reasoning,
            "total_tokens": self.total, "usage_source": "+".join(sorted(self.sources)) or "unavailable",
            "usage_incomplete": incomplete, "tokens_unknown": not self.sources,
            "token_ceiling": ceiling, "token_overshoot": max(0, self.total - ceiling),
        }


class Rollout:
    def __init__(self, sessions: Path):
        self.sessions = sessions
        self.path: Path | None = None
        self.offset = 0

    def events(self):
        if self.path is None:
            self.path = next(self.sessions.rglob("rollout-*.jsonl"), None)
        if self.path is None:
            return
        with self.path.open("rb") as stream:
            stream.seek(self.offset)
            for line in stream:
                if not line.endswith(b"\n"):
                    break
                self.offset += len(line)
                try:
                    yield json.loads(line)
                except (UnicodeDecodeError, json.JSONDecodeError):
                    # A malformed event can hide usage. Preserve the recorded lower bound.
                    yield None


@dataclass
class LiveRun:
    ceiling: int
    usage: Usage = field(default_factory=Usage)
    stopped_at: float | None = None
    at_stop: tuple[int, ...] = ZERO
    interrupted_live: bool = False

    def read(self, events, now: float, interrupt) -> None:
        for event in events:
            if event is None:
                self.usage.gap = True
                continue
            self.usage.event(event)
            if self.stopped_at is None and self.usage.total >= self.ceiling:
                self.stopped_at = now
                self.at_stop = self.usage.spent
                interrupt()

    def collected(self) -> bool:
        # A single thread has at most one model call outstanding after interruption.
        return self.usage.finished or (self.stopped_at is not None and self.usage.spent != self.at_stop)

    def expired(self, now: float) -> bool:
        return self.stopped_at is not None and now - self.stopped_at >= COLLECTION_TIMEOUT

    def metrics(self) -> dict:
        incomplete = self.usage.gap or (not self.collected() if self.stopped_at is not None
                                        else not self.usage.finished or not self.usage.sources)
        return {**self.usage.metrics(self.ceiling, incomplete), "ceiling_interrupted_live": self.interrupted_live}


def signal_run(process: subprocess.Popen, signum: int) -> bool:
    try:
        os.killpg(process.pid, signum)
    except ProcessLookupError:
        return False
    return True


def monitor(process: subprocess.Popen, rollout: Rollout, live: LiveRun, timeout: int) -> bool:
    deadline = time.monotonic() + timeout

    def interrupt() -> None:
        live.interrupted_live = process.poll() is None and signal_run(process, signal.SIGINT)

    while process.poll() is None:
        now = time.monotonic()
        live.read(rollout.events(), now, interrupt)
        if live.stopped_at is None:
            if now >= deadline:
                signal_run(process, signal.SIGKILL)
                return True
        elif live.expired(now):
            signal_run(process, signal.SIGKILL)
            return False
        elif live.collected():
            # Give exec a short interval to serialize completion after its interrupt.
            try:
                process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                signal_run(process, signal.SIGKILL)
            return False
        time.sleep(POLL_INTERVAL)
    return False


def run_live(command: list[str], repo: Path, env: dict, timeout: int, ceiling: int) -> tuple:
    rollout = Rollout(Path(env["CODEX_HOME"]) / "sessions")
    live = LiveRun(ceiling)
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        with subprocess.Popen(command, cwd=repo, env=env, stdin=subprocess.DEVNULL,
                              stdout=out, stderr=err, start_new_session=True) as process:
            try:
                timed_out = monitor(process, rollout, live, timeout)
                process.wait()
                live.read(rollout.events(), time.monotonic(), lambda: None)
            finally:
                if process.poll() is None:
                    signal_run(process, signal.SIGKILL)
        out.seek(0)
        err.seek(0)
        return (out.read().decode(errors="replace"), err.read().decode(errors="replace"),
                None if timed_out else process.returncode, live.stopped_at is not None, live.metrics())
