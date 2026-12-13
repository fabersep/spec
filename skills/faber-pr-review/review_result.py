#!/usr/bin/env python3
"""The faber-pr-review handoff file: write and read <ledger>/result.json (schema version 1).

  review_result.py write <ledger> <draft.json> [--root PATH ...]
      Validate a draft, rewrite absolute anchors under each --root (the temporary review worktree,
      the repository) as repository-relative paths, use recorded reviewer totals when available,
      mask secrets, and write <ledger>/result.json
      (directory 0700, file 0600). A draft inside the ledger is deleted once written, so no unmasked
      copy stays behind. Exit 0 written, 1 invalid draft.
  review_result.py check <result.json>
      Validate a handoff file and print a one-line summary. Exit 0 valid, 1 invalid,
      3 written by a newer schema version than this reader understands.

The secret masking is the shared one in faber-discuss/discuss_log.py, found next to this skill
(../faber-discuss) or in the staged copy (~/.faber/spec/skills/faber-discuss)."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


def _load_ledger_helpers():
    here = Path(__file__).resolve().parent
    home = Path(os.environ.get("FABER_USER_HOME") or Path.home())
    for folder in (here.parent / "faber-discuss", home / ".faber" / "spec" / "skills" / "faber-discuss"):
        if (folder / "discuss_log.py").exists():
            sys.path.insert(0, str(folder))
            from discuss_log import _jsonl, redact_text  # noqa: PLC0415

            return _jsonl, redact_text
    raise SystemExit("ERROR: faber-discuss/discuss_log.py not found next to this skill or in ~/.faber/spec/")


_jsonl, redact_text = _load_ledger_helpers()

SCHEMA_VERSION = 1
VERDICTS = ("APPROVE", "REQUEST_CHANGES", "NEEDS_DECISION")
SEVERITIES = ("BLOCKER", "MAJOR")
AXES = ("spec", "correctness", "security", "architecture", "tests")
CHECKS = ("not-run", "passed", "failed", "declined")
FIELDS: dict[str, tuple] = {
    "schema_version": (int,),
    "target": (str,),
    "base_sha": (str, type(None)),
    "head_sha": (str, type(None)),
    "pr_state": (str,),
    "head_matches_local": (bool,),
    "action": (str,),
    "engine_mode": (str,),
    "reviewer_cli": (str, type(None)),
    "reviewer_model": (str, type(None)),
    "reviewer_conversation_id": (str, type(None)),
    "last_round_timestamp": (str, type(None)),
    "uncached_tokens": (int,),
    "verdict": (str,),
    "actionable_findings": (list,),
    "minor_count": (int,),
    "existing_debt_count": (int,),
    "unconfirmed_critical": (list,),
    "owner_questions": (list,),
    "uncovered_files": (list,),
    "checks_status": (str,),
    "post_fix": (dict, type(None)),
    "ledger_path": (str,),
}
ENUMS = {
    "pr_state": ("open", "closed", "merged", "local"),
    "action": ("review", "fix"),
    "engine_mode": ("standalone", "cross-model"),
    "verdict": VERDICTS,
    "checks_status": CHECKS,
}
FINDING_KEYS = ("id", "severity", "axis", "confidence", "anchor", "evidence", "proposed_fix")
QUESTION_KEYS = ("id", "text", "recommended_default")
ANCHOR = re.compile(r"^(?P<path>[^:]+?)(?::(?P<line>\d+(?:-\d+)?))?$")


class Invalid(ValueError):
    pass


def _is_type(value, types: tuple) -> bool:
    # bool is a subclass of int: an integer field never accepts true/false.
    if isinstance(value, bool) and bool not in types:
        return False
    return isinstance(value, types)


def validate(data: dict) -> list[str]:
    """Every problem with a handoff object, empty when it is valid schema version 1."""
    if not isinstance(data, dict):
        return ["result must be a JSON object"]
    errors: list[str] = []
    for field, types in FIELDS.items():
        if field not in data:
            errors.append(f"missing field: {field}")
        elif not _is_type(data[field], types):
            errors.append(f"{field}: wrong type {type(data[field]).__name__}")
    if errors:
        return errors
    if data["schema_version"] != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    for field, allowed in ENUMS.items():
        if data[field] not in allowed:
            errors.append(f"{field}: {data[field]!r} not one of {', '.join(allowed)}")
    for field in ("uncached_tokens", "minor_count", "existing_debt_count"):
        if data[field] < 0:
            errors.append(f"{field} must not be negative")
    if data["last_round_timestamp"] is not None:
        try:
            datetime.fromisoformat(data["last_round_timestamp"].replace("Z", "+00:00"))
        except ValueError:
            errors.append("last_round_timestamp must be ISO-8601")
    if data["engine_mode"] == "standalone":
        for field in ("reviewer_cli", "reviewer_model", "reviewer_conversation_id"):
            if data[field] is not None:
                errors.append(f"{field} must be null in standalone mode")
    if data["action"] == "review" and data["post_fix"] is not None:
        errors.append("post_fix must be null when action is review")
    for i, finding in enumerate(data["actionable_findings"]):
        where = f"actionable_findings[{i}]"
        if not isinstance(finding, dict):
            errors.append(f"{where} must be an object")
            continue
        missing = [k for k in FINDING_KEYS if k not in finding]
        if missing:
            errors.append(f"{where} missing {', '.join(missing)}")
            continue
        if finding["severity"] not in SEVERITIES:
            errors.append(f"{where}: only BLOCKER and MAJOR belong here; count MINOR in minor_count")
        if finding["axis"] not in AXES:
            errors.append(f"{where}: axis {finding['axis']!r} not one of {', '.join(AXES)}")
        if not _is_type(finding["confidence"], (int,)) or not 0 <= finding["confidence"] <= 100:
            errors.append(f"{where}: confidence must be an integer 0-100")
        anchor = str(finding["anchor"])
        if anchor.startswith("/") or re.match(r"^[A-Za-z]:[\\/]", anchor) or ".." in Path(anchor).parts:
            errors.append(f"{where}: anchor must be repository-relative, got {anchor!r}")
    for i, question in enumerate(data["owner_questions"]):
        if not isinstance(question, dict) or any(k not in question for k in QUESTION_KEYS):
            errors.append(f"owner_questions[{i}] needs {', '.join(QUESTION_KEYS)}")
    for path in data["uncovered_files"]:
        if not isinstance(path, str) or path.startswith("/"):
            errors.append(f"uncovered_files: {path!r} must be a repository-relative path")
    errors += _verdict_errors(data)
    return errors


def _verdict_errors(data: dict) -> list[str]:
    """faber-pr-review's strict verdict precedence: REQUEST_CHANGES > NEEDS_DECISION > APPROVE."""
    if data["actionable_findings"]:
        expected = "REQUEST_CHANGES"
    elif data["owner_questions"] or data["unconfirmed_critical"] or data["uncovered_files"]:
        expected = "NEEDS_DECISION"
    else:
        expected = "APPROVE"
    if data["verdict"] != expected:
        return [f"verdict {data['verdict']} does not follow the verdict table (expected {expected})"]
    return []


def _roots(paths: list[str]) -> list[str]:
    """Each root as given and resolved (macOS /tmp vs /private/tmp), longest first, with a trailing slash."""
    out: set[str] = set()
    for raw in paths:
        for form in (raw, str(Path(raw).resolve())):
            out.add(form.rstrip("/") + "/")
    return sorted(out, key=len, reverse=True)


def relativize(value, roots: list[str]):
    """Strip every root prefix from every string, so no temporary worktree path survives."""
    if isinstance(value, str):
        for root in roots:
            value = value.replace(root, "")
        return value
    if isinstance(value, list):
        return [relativize(v, roots) for v in value]
    if isinstance(value, dict):
        return {k: (v if k == "ledger_path" else relativize(v, roots)) for k, v in value.items()}
    return value


def mask(value):
    if isinstance(value, str):
        return redact_text(value)[0]
    if isinstance(value, list):
        return [mask(v) for v in value]
    if isinstance(value, dict):
        return {k: mask(v) for k, v in value.items()}
    return value


def _recorded_reviewer_tokens(ledger: Path) -> int | None:
    totals = []
    for row in _jsonl(ledger / "rounds.jsonl"):
        usage = row.get("usage") if isinstance(row, dict) else None
        if not isinstance(usage, dict):
            continue
        total = usage.get("total_tokens")
        if total is None:
            continue
        if not _is_type(total, (int,)) or total < 0:
            raise Invalid("rounds.jsonl: usage.total_tokens must be a non-negative integer")
        totals.append(total)
    return sum(totals) if totals else None


def write(ledger: Path, draft: dict, roots: list[str]) -> Path:
    data = mask(relativize(draft, _roots(roots)))
    data.setdefault("ledger_path", str(ledger))
    if data.get("engine_mode") == "cross-model":
        recorded_tokens = _recorded_reviewer_tokens(ledger)
        if recorded_tokens is not None:
            data["uncached_tokens"] = recorded_tokens
    errors = validate(data)
    if errors:
        raise Invalid("; ".join(errors))
    ledger.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(ledger, 0o700)
    target = ledger / "result.json"
    tmp = ledger / ".result.json.tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    os.replace(tmp, target)
    os.chmod(target, 0o600)
    return target


def read(path: Path) -> dict:
    """Load and validate a handoff file; raises Invalid, or SystemExit(3) on a newer schema."""
    data = json.loads(path.read_text())
    version = data.get("schema_version") if isinstance(data, dict) else None
    if isinstance(version, int) and not isinstance(version, bool) and version > SCHEMA_VERSION:
        print(
            f"ERROR: {path} uses schema version {version}; this reader understands up to {SCHEMA_VERSION}. "
            "Update FaberSEP Spec.",
            file=sys.stderr,
        )
        raise SystemExit(3)
    errors = validate(data)
    if errors:
        raise Invalid("; ".join(errors))
    return data


def summary(data: dict) -> str:
    return (
        f"verdict {data['verdict']}; actionable {len(data['actionable_findings'])}; "
        f"minor {data['minor_count']}; debt {data['existing_debt_count']}; "
        f"owner questions {len(data['owner_questions'])}; unconfirmed {len(data['unconfirmed_critical'])}; "
        f"uncovered {len(data['uncovered_files'])}; checks {data['checks_status']}; "
        f"pr {data['pr_state']}; head matches local {'yes' if data['head_matches_local'] else 'no'}; "
        f"conversation {data['reviewer_conversation_id'] or '-'}; tokens {data['uncached_tokens']}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write")
    w.add_argument("ledger")
    w.add_argument("draft")
    w.add_argument("--root", action="append", default=[], help="absolute prefix to strip from paths (repeatable)")
    c = sub.add_parser("check")
    c.add_argument("result")
    args = parser.parse_args(argv)
    try:
        if args.command == "write":
            draft = Path(args.draft)
            target = write(Path(args.ledger), json.loads(draft.read_text()), args.root)
            if draft.resolve().parent == Path(args.ledger).resolve() and draft.resolve() != target.resolve():
                draft.unlink()
            print(f"result.json written: {target}")
            print(summary(read(target)))
            return 0
        print(summary(read(Path(args.result))))
        return 0
    except (Invalid, json.JSONDecodeError) as exc:
        print(f"ERROR: invalid handoff: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
