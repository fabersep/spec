"""Reviewer usage accounting for faber-discuss ledgers.

Each attempt tag is counted once: its measured usage when the provider reported counters (a true zero
included), zero when the runner proved the reviewer never started, zero when a later cumulative
measurement of the same conversation already includes it, and otherwise the reservation saved for it.
An unknown attempt with no reservation stops further spending until a reservation or a measured amount
is recorded with `discuss_log.py reconcile`. Reserved amounts are estimates, never provider charges."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ledger_safety import LedgerError, read_record

ATTEMPT_TAG = re.compile(r"p\d+-r[1-9]\d*")
ATTEMPT_MARKER = re.compile(r"^(p\d+-r[1-9]\d*)-attempt(?:\.json)?$")
STATES = ("measured", "not-dispatched", "unknown")
USAGE_RECORDS = "usage.jsonl"
MARKER_RECOVERY = (
    "record a reservation or the measured amount for its tag with discuss_log.py reconcile, then restore the "
    "marker from an intact copy or remove it"
)
CONTINUATIONS = "continuations.jsonl"


class AccountingError(LedgerError):
    """Saved usage cannot be established; the message names the recovery."""


def read_jsonl(path: Path) -> list[dict]:
    """Every row of an append-only log; a partial or invalid row stops accounting instead of reading as zero."""
    try:
        text = read_record(path).decode("utf-8")
    except FileNotFoundError:
        return []
    except UnicodeDecodeError as error:
        raise AccountingError(f"{path} cannot be read ({error}); inspect or restore it") from error
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            raise AccountingError(
                f"{path} line {number} is incomplete or invalid; restore it or remove the partial line "
                "after checking what it recorded"
            ) from error
        if not isinstance(row, dict):
            raise AccountingError(f"{path} line {number} is not a JSON object; inspect it")
        rows.append(row)
    return rows


def _phase(tag: str) -> str:
    return tag.split("-")[0]


def _total(row: dict) -> int:
    total = (row.get("usage") or {}).get("total_tokens", 0)
    return total if type(total) is int and total >= 0 else 0


def row_state(row: dict) -> str:
    """Recorded state; older rows without one count as measured only when they hold a positive total."""
    state = row.get("usage_state")
    if state in STATES:
        return state
    return "measured" if _total(row) > 0 else "unknown"


def marker_estimate(path: Path) -> int | None:
    """The estimate saved with an attempt marker; None for an older empty marker."""
    data = read_record(path)
    if not data:
        return None
    try:
        value = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise AccountingError(f"{path} is incomplete; {MARKER_RECOVERY}") from error
    estimate = value.get("estimate") if isinstance(value, dict) else None
    if type(estimate) is not int or estimate <= 0:
        raise AccountingError(f"{path} holds no usable estimate; {MARKER_RECOVERY}")
    return estimate


def marker_paths(ledger: Path) -> list[tuple[str, Path]]:
    """Every attempt marker with its tag; an attempt can have both an older and a newer marker name."""
    found = []
    for path in sorted(ledger.iterdir()):
        match = ATTEMPT_MARKER.match(path.name)
        if match:
            found.append((match[1], path))
    return found


def markers(ledger: Path) -> dict[str, Path]:
    return dict(marker_paths(ledger))


def _run(ledger: Path) -> dict:
    try:
        run = json.loads(read_record(ledger / "run.json").decode("utf-8"))
    except FileNotFoundError as error:
        raise AccountingError(f"{ledger / 'run.json'} is missing; initialize or restore the run record") from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise AccountingError(f"{ledger / 'run.json'} cannot be read; restore the run record") from error
    if not isinstance(run, dict):
        raise AccountingError(f"{ledger / 'run.json'} is not a JSON object; restore the run record")
    return run


def _whole(value, name: str, path: Path) -> int:
    if type(value) is not int or value < 0:
        raise AccountingError(f"{path} has an invalid {name}; inspect it")
    return value


def saved_limits(ledger: Path) -> tuple[int, int | None, list[dict]]:
    """(allowance, attempt cap per phase or None, continuation rows): the initial budget plus saved increments."""
    run = _run(ledger)
    allowance = _whole(run.get("budget"), "budget", ledger / "run.json")
    cap = run.get("rounds_per_phase")
    if cap is not None:
        cap = _whole(cap, "attempt cap", ledger / "run.json")
    continuations = read_jsonl(ledger / CONTINUATIONS)
    for row in continuations:
        allowance += _whole(row.get("budget_increment", 0), "budget increment", ledger / CONTINUATIONS)
    return allowance, cap, continuations


def phase_cap(cap: int | None, continuations: list[dict], phase: str) -> int | None:
    """Attempt cap of a phase: a saved cap plus its increments, or, for an uncapped run, the continuation
    segment an explicit increment opened (attempts at that continuation plus the increment)."""
    rows = [row for row in continuations if row.get("phase") == phase and (row.get("rounds_increment") or 0) > 0]
    if cap is not None:
        return cap + sum(row["rounds_increment"] for row in rows)
    segments = [row for row in rows if type(row.get("segment_start_attempts")) is int]
    if not segments:
        return None
    latest = segments[-1]
    return latest["segment_start_attempts"] + latest["rounds_increment"]


def recorded_tags(ledger: Path) -> set[str]:
    """Every attempt tag the ledger knows: rounds, markers and reconciliation records."""
    tags = {row["tag"] for row in read_jsonl(ledger / "rounds.jsonl") if isinstance(row.get("tag"), str)}
    tags |= set(markers(ledger))
    tags |= {row["tag"] for row in read_jsonl(ledger / USAGE_RECORDS)
             if isinstance(row.get("tag"), str) and ATTEMPT_TAG.fullmatch(row["tag"])}
    return tags


def phase_attempts(ledger: Path, phase: str) -> int:
    """Attempt tags of a phase saved so far, without reading their usage."""
    return sum(1 for tag in recorded_tags(ledger) if _phase(tag) == phase)


def attempt_usage(ledger: Path) -> dict:
    """Measured, reserved and covered usage per attempt; raises when an unknown attempt has no reservation."""
    rows = read_jsonl(ledger / "rounds.jsonl")
    by_tag = {row["tag"]: row for row in rows if isinstance(row.get("tag"), str)}
    records: dict[str, dict] = {}
    for record in read_jsonl(ledger / USAGE_RECORDS):
        records[record.get("tag", "")] = record
    found = markers(ledger)
    # Every marker must be readable, whichever record later decides its usage.
    estimates: dict[str, int] = {}
    for tag, path in marker_paths(ledger):
        estimate = marker_estimate(path)
        if estimate is not None:
            estimates[tag] = estimate
    covered = {tag: row["tag"] for row in rows for tag in row.get("covers") or []}
    result = {"measured": 0, "reserved": 0, "unknown": [], "covered": covered, "phases": {}, "states": {}}
    missing = []
    # A reconciled tag whose damaged marker was removed still counts once.
    for tag in sorted(set(by_tag) | set(found) | {tag for tag in records if ATTEMPT_TAG.fullmatch(tag)}):
        phase = result["phases"].setdefault(_phase(tag), {"measured": 0, "reserved": 0, "attempts": 0})
        phase["attempts"] += 1
        row = by_tag.get(tag)
        state = row_state(row) if row else "unknown"
        if tag in covered:
            result["states"][tag] = "covered"
            continue
        if state in ("measured", "not-dispatched"):
            amount = _total(row) if state == "measured" else 0
            result["measured"] += amount
            phase["measured"] += amount
            result["states"][tag] = state
            continue
        record = records.get(tag)
        if record and record.get("kind") == "measured":
            amount = _whole(record.get("amount"), "measured amount", ledger / USAGE_RECORDS)
            result["measured"] += amount
            phase["measured"] += amount
            result["states"][tag] = "measured"
            continue
        if record and record.get("kind") == "reserve":
            amount = _whole(record.get("amount"), "reservation", ledger / USAGE_RECORDS)
        else:
            amount = estimates.get(tag)
        if not amount:
            missing.append(tag)
            continue
        result["reserved"] += amount
        phase["reserved"] += amount
        result["unknown"].append(tag)
        result["states"][tag] = "unknown"
    if missing:
        tags = ", ".join(missing)
        raise AccountingError(
            f"usage of attempt {tags} is unknown and no estimate was saved; record a conservative reservation "
            f"or the measured amount first: discuss_log.py reconcile <ledger> <tag> --reserve N|--measured N "
            "--source TEXT"
        )
    return result


def check_launch(usage: dict, allowance: int, estimate: int, phase: str,
                 phase_ceiling: int | None = None, cap: int | None = None) -> str:
    """Empty when the next attempt fits every saved limit; otherwise the reason it does not."""
    spent = usage["measured"] + usage["reserved"]
    current = usage["phases"].get(phase, {"measured": 0, "reserved": 0, "attempts": 0})
    if cap is not None and current["attempts"] >= cap:
        return f"attempt cap {cap} reached for {phase}"
    if spent >= allowance or spent + estimate > allowance:
        return "the next estimate does not fit the remaining allowance"
    if phase_ceiling is not None and current["measured"] + current["reserved"] + estimate > phase_ceiling:
        return f"the next estimate does not fit the {phase} ceiling of {phase_ceiling}"
    return ""


def report_lines(usage: dict, allowance: int | None) -> list[str]:
    lines = [f"measured reviewer usage: {usage['measured']} uncached tokens"]
    reserved = usage["reserved"]
    tags = ", ".join(usage["unknown"])
    lines.append(
        f"reserved for unknown usage (estimate, not a provider charge): {reserved}" + (f" ({tags})" if tags else "")
    )
    if allowance is not None:
        lines.append(f"remaining allowance: {max(allowance - usage['measured'] - reserved, 0)} of {allowance}")
    return lines
