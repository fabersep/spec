#!/usr/bin/env python3
"""The faber-pr-review handoff file: write and read <ledger>/result.json (schema version 1).

  review_result.py example --root CHECKOUT --base SHA --head SHA
      Print a complete valid verified record and handoff draft for that change, to copy the format from.
  review_result.py record <ledger> <verified.draft.json> [--root PATH ...] [--run ID]
      Save the verified set right after disk verification, before any report is written:
      the pinned target and every candidate finding with its disposition, the owner questions
      and the uncovered files. Every actionable and minor finding needs its original severity,
      decision (CRITICAL, MUST, WORTH or SKIP), one-sentence reason and problem family; every reported
      finding needs its proof and a quote that is found at its anchor in the reviewed version (a --root
      must be a checkout that has the commits). Existing debt on a line the change adds is refused. The
      record also states what was run and what each review turn examined, and refers to every finding of the
      saved turn lists (review_turns.py). Writes <ledger>/verified.json (0600). An earlier result.json in
      the ledger is kept as result.superseded-<time>.json, so it cannot stand in for this run.
      Exit 0 saved, 1 invalid record.
  review_result.py write <ledger> <draft.json> [--root PATH ...] [--local-checkout PATH] [--run ID]
      Derive the findings, counts, owner questions, uncovered files and verdict from
      <ledger>/verified.json; any of these the draft supplies must match it (a missing or extra
      finding ID is named). Rewrite absolute anchors under each --root (the temporary review
      worktree, the repository) as repository-relative paths, use recorded reviewer totals when
      available, mask secrets, write <ledger>/result.json (directory 0700, file 0600) bound to the
      record by its hash, and refresh the generated verified block in <ledger>/summary.md.
      Derive the local head match from the explicitly supplied original checkout. A draft
      inside the ledger is deleted once written, so no unmasked copy stays behind.
      Exit 0 written, 1 invalid draft or no verified record.
  review_result.py check <result.json> [--head SHA] [--local-checkout PATH]
      Validate a handoff file against the verified record next to it (and, with --head, the
      expected reviewed head). With --local-checkout, also require the reviewed commit or
      working-tree diff to still match in the original checkout before fixing.
      Print a one-line summary. Exit 0 valid, 1 invalid, incomplete
      or stale, 3 written by a newer schema version than this reader understands.
  review_result.py working-tree-fingerprint <local-checkout> <base> [--ledger PATH] [--review-input]
      Fingerprint tracked changes and non-ignored new files together. With --review-input,
      print JSON containing the masked review input and fingerprint from the same capture.

The secret masking is the shared one in faber-discuss/discuss_log.py, found next to this skill
(../faber-discuss) or in the staged copy (~/.faber/spec/skills/faber-discuss)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path


def _load_ledger_helpers():
    here = Path(__file__).resolve().parent
    home = Path(os.environ.get("FABER_USER_HOME") or Path.home())
    for folder in (here.parent / "faber-discuss", home / ".faber" / "spec" / "skills" / "faber-discuss"):
        if (folder / "discuss_log.py").exists():
            sys.path.insert(0, str(folder))
            import discuss_log  # noqa: PLC0415

            return discuss_log
    raise SystemExit("ERROR: faber-discuss/discuss_log.py not found next to this skill or in ~/.faber/spec/")


_helpers = _load_ledger_helpers()
_jsonl, redact_text, is_lowered = _helpers._jsonl, _helpers.redact_text, _helpers.is_lowered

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
# Added in 0.11: optional for schema version 1 readers, required by this writer and checker.
OPTIONAL_FIELDS: dict[str, tuple] = {"verified_record_sha256": (str,)}
# Kept apart from actionable_findings: version 1 readers compare those entries key by key.
DECISION_FIELDS: dict[str, tuple] = {"decisions": (list,), "skip_count": (int,)}
# What the review ran and which turns it made; shown in both report formats. author_rated: what the external
# reviewer found and the author alone rated MINOR or dropped, because the reviewer did not make the third turn.
RUN_FIELDS: dict[str, tuple] = {"execution": (dict,), "turns": (dict,), "author_rated": (list,)}
DECISION_KEYS = ("original_severity", "decision", "decision_reason")
DECIDED = ("actionable", "minor")
WORTH_MARKS = ("applied", "undone", "declined", "not-offered")
FINDING_KEYS = ("id", "severity", "axis", "confidence", "anchor", "evidence", "proposed_fix")
RECORD_VERSION = 1
# The rules a record was written under. 2: CRITICAL, proof, checked quotes and debt, execution. 3: review turns instead of a second look.
RECORD_RULES = 3
PROOFS = ("executed", "exact", "read")
READ_LIMIT = 89
REPORTED = ("actionable", "minor", "unconfirmed", "debt")
SIDES = ("head", "base")
TURNS_NAME = "turns.json"
TURN_STATUS = {"1": ("done",), "2": ("done", "off"), "3": ("done", "not-needed")}
SOURCE = re.compile(r"T[123]-[1-9]\d*")
POST_FIX_MARKS = ("ADDRESSED", "NOT_ADDRESSED")
# How strongly a disposition is reported; a duplicate may only point to one reported at least as strongly.
REPORT_RANK = {"actionable": 3, "unconfirmed": 2, "minor": 1, "debt": 1, "below-threshold": 1}
RECORD_NAME = "verified.json"
DISPOSITIONS = ("actionable", "unconfirmed", "minor", "debt", "rejected", "below-threshold", "duplicate")
DERIVED = ("actionable_findings", "unconfirmed_critical", "minor_count", "existing_debt_count",
           "owner_questions", "uncovered_files", "verdict")
PINS = ("target", "base_sha", "head_sha")
SUMMARY_START = "<!-- faber-pr-review:verified:start -->"
SUMMARY_END = "<!-- faber-pr-review:verified:end -->"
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
    for field, types in (OPTIONAL_FIELDS | DECISION_FIELDS | RUN_FIELDS).items():
        if field in data and not _is_type(data[field], types):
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
        if problem := _anchor_error(where, finding["anchor"]):
            errors.append(problem)
    for i, question in enumerate(data["owner_questions"]):
        if not isinstance(question, dict) or any(k not in question for k in QUESTION_KEYS):
            errors.append(f"owner_questions[{i}] needs {', '.join(QUESTION_KEYS)}")
    for path in data["uncovered_files"]:
        if not isinstance(path, str) or path.startswith("/"):
            errors.append(f"uncovered_files: {path!r} must be a repository-relative path")
    if data["action"] == "fix" and isinstance(data["post_fix"], dict):
        known = {f.get("id") for f in data["actionable_findings"] if isinstance(f, dict)}
        marked = data["post_fix"].get("findings")
        marked = {} if marked is None else marked
        if not isinstance(marked, dict):
            errors.append("post_fix.findings must map finding IDs to ADDRESSED or NOT_ADDRESSED")
            marked = {}
        bad = sorted(k for k, v in marked.items() if v not in POST_FIX_MARKS)
        if bad:
            errors.append(f"post_fix.findings must be ADDRESSED or NOT_ADDRESSED: {', '.join(bad)}")
        unknown = sorted(set(marked) - known)
        if unknown:
            errors.append(f"post_fix.findings names IDs that are not actionable findings: {', '.join(unknown)}")
        worth = data["post_fix"].get("worth", {})
        if not isinstance(worth, dict) or any(mark not in WORTH_MARKS for mark in worth.values()):
            errors.append(f"post_fix.worth must map finding IDs to {', '.join(WORTH_MARKS)}")
        else:
            decided = {d.get("id") for d in data.get("decisions", []) if isinstance(d, dict)}
            if set(worth) - decided:
                errors.append(f"post_fix.worth names IDs without a decision: {', '.join(sorted(set(worth) - decided))}")
    errors += _verdict_errors(data)
    return errors


def expected_verdict(actionable: list, questions: list, unconfirmed: list, uncovered: list) -> str:
    if actionable:
        return "REQUEST_CHANGES"
    if questions or unconfirmed or uncovered:
        return "NEEDS_DECISION"
    return "APPROVE"


def _verdict_errors(data: dict) -> list[str]:
    """faber-pr-review's strict verdict precedence: REQUEST_CHANGES > NEEDS_DECISION > APPROVE."""
    expected = expected_verdict(
        data["actionable_findings"], data["owner_questions"], data["unconfirmed_critical"], data["uncovered_files"]
    )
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


def _anchor_error(where: str, anchor) -> str | None:
    anchor = str(anchor)
    if anchor.startswith("/") or re.match(r"^[A-Za-z]:[\\/]", anchor) or ".." in Path(anchor).parts:
        return f"{where}: anchor must be repository-relative, got {anchor!r}"
    return None


def _proof_error(cand: dict) -> str:
    """Why the proof of a candidate breaks the current rules (feature 03 FR-04), or an empty string."""
    if cand["disposition"] in ("rejected", "duplicate"):
        return ""
    proof = cand.get("proof")
    if proof not in PROOFS:
        return f"proof must be one of {', '.join(PROOFS)}"
    if proof == "read" and cand["confidence"] > READ_LIMIT:
        return f"confidence {cand['confidence']} needs a run or an exact proof; a finding only read gets at most {READ_LIMIT}"
    if proof == "executed" and not str(cand.get("probe") or "").strip():
        return "proof executed needs probe: the command and what it showed"
    if cand["disposition"] in REPORTED and len(re.sub(r"\s", "", str(cand.get("quote") or ""))) < 3:
        return "quote is missing: the text at the anchor line"
    if cand.get("side", "head") not in SIDES:
        return "side must be head, or base for a deleted line"
    return ""


def _source_error(cand: dict) -> str:
    """Why a candidate cannot be traced to the turn lists, or was dropped without a reason (feature 03 FR-13)."""
    sources = cand.get("sources")
    if not _texts(sources) or not all(SOURCE.fullmatch(number) for number in sources):
        return "sources must list the numbers of its findings, such as T1-2 (empty when found while verifying)"
    if cand["disposition"] in ("rejected", "duplicate") and not str(cand.get("reason") or "").strip():
        return f"reason must say why it is {cand['disposition']}"
    return ""


def _texts(value) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) and item.strip() for item in value)


def _run_errors(rec: dict) -> list[str]:
    """What is missing about the execution and the turns of a review."""
    errors = []
    execution = rec.get("execution")
    if not isinstance(execution, dict) or not _texts(execution.get("ran")) or not _texts(execution.get("untried")):
        errors.append("execution must hold the lists ran (command and result) and untried (entry points, failure cases)")
    elif not execution["ran"] and not str(execution.get("reason") or "").strip():
        errors.append("execution.reason must say why nothing was run")
    turns = rec.get("turns")
    if isinstance(turns, dict) and (extra := sorted(set(turns) - set(TURN_STATUS))):
        errors.append(f"turns holds {', '.join(extra)}, but a review has only the turns {', '.join(TURN_STATUS)}")
    for number, allowed in TURN_STATUS.items():
        turn = turns.get(number) if isinstance(turns, dict) else None
        if not isinstance(turn, dict) or turn.get("status") not in allowed:
            errors.append(f"turns.{number}.status is missing: one of {', '.join(allowed)}")
        elif turn["status"] == "done" and not (_texts(turn.get("examined")) and turn["examined"]):
            errors.append(f"turns.{number}.examined must name what this turn examined")
        elif turn["status"] != "done" and not str(turn.get("reason") or "").strip():
            errors.append(f"turns.{number}.reason must say why this turn was left out")
    return errors


def _decision_error(cand: dict, required: bool, before_critical: bool = False) -> str:
    present = any(key in cand for key in DECISION_KEYS)
    if cand["disposition"] not in DECIDED:
        return "only a verified finding at or above the threshold takes a decision" if present else ""
    if not present and not required:
        return ""  # saved before decisions existed
    if not present:
        return "original_severity, decision and decision_reason are missing"
    if cand.get("original_severity") not in (*SEVERITIES, "MINOR"):
        return "original_severity must be BLOCKER, MAJOR or MINOR"
    problem = _helpers.decision_problem({**cand, "security": cand["axis"] == "security"}, not required, before_critical)
    return problem or (_helpers.family_problem(cand) if required or "family" in cand else "")


def validate_record(rec: dict, new: bool = False) -> list[str]:
    """Every problem with a verified record, including a disposition the rubric does not allow.

    A new record needs a decision and a problem family for every decided finding; a saved one may predate
    them. A saved record that names its skill version was written under the current rules."""
    if not isinstance(rec, dict):
        return ["verified record must be a JSON object"]
    current = new or ("skill" in rec and rec.get("rules") == RECORD_RULES)
    new = new or "skill" in rec
    errors: list[str] = []
    if rec.get("record_version") != RECORD_VERSION:
        errors.append(f"record_version must be {RECORD_VERSION}")
    if not isinstance(rec.get("target"), str) or not rec["target"]:
        errors.append("target must be a non-empty string")
    for field in ("base_sha", "head_sha", "diff_fingerprint"):
        if not _is_type(rec.get(field), (str, type(None))):
            errors.append(f"{field} must be a string or null")
    if rec.get("target") == "working-tree":
        if "head_sha" not in rec or rec["head_sha"] is not None:
            errors.append("working-tree requires an explicit null head_sha")
        if not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", str(rec.get("base_sha"))):
            errors.append("working-tree requires a pinned base_sha")
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", str(rec.get("diff_fingerprint"))):
            errors.append("working-tree requires a diff_fingerprint")
    elif not rec.get("head_sha"):
        errors.append("a commit target needs head_sha")
    threshold = rec.get("confidence_threshold")
    if not _is_type(threshold, (int,)) or not 0 <= threshold <= 100:
        errors.append("confidence_threshold must be an integer 0-100")
        threshold = None
    for field in ("candidates", "owner_questions", "uncovered_files"):
        if not isinstance(rec.get(field), list):
            errors.append(f"{field} must be a list")
    if current and not errors:
        errors += _run_errors(rec)
    if errors:
        return errors
    ids = [c.get("id") for c in rec["candidates"] if isinstance(c, dict)]
    dispositions = {c.get("id"): c.get("disposition") for c in rec["candidates"] if isinstance(c, dict)}
    for i, cand in enumerate(rec["candidates"]):
        where = f"candidates[{i}]"
        if not isinstance(cand, dict):
            errors.append(f"{where} must be an object")
            continue
        missing = [k for k in (*FINDING_KEYS, "disposition") if k not in cand]
        if missing:
            errors.append(f"{where} missing {', '.join(missing)}")
            continue
        where = f"{where} ({cand['id']})"
        if ids.count(cand["id"]) > 1:
            errors.append(f"{where}: duplicate ID; record a repeat with disposition duplicate and a new ID")
        sev, axis, conf, disp = cand["severity"], cand["axis"], cand["confidence"], cand["disposition"]
        if sev not in (*SEVERITIES, "MINOR"):
            errors.append(f"{where}: severity {sev!r} not one of BLOCKER, MAJOR, MINOR")
        if axis not in AXES:
            errors.append(f"{where}: axis {axis!r} not one of {', '.join(AXES)}")
        if not _is_type(conf, (int,)) or not 0 <= conf <= 100:
            errors.append(f"{where}: confidence must be an integer 0-100")
            continue
        if disp not in DISPOSITIONS:
            errors.append(f"{where}: disposition {disp!r} not one of {', '.join(DISPOSITIONS)}")
            continue
        if (problem := _anchor_error(where, cand["anchor"])) and disp != "rejected":
            errors.append(problem)
        if problem := _decision_error(cand, new, not current):
            errors.append(f"{where}: {problem}")
        if current and (problem := _proof_error(cand) or _source_error(cand)):
            errors.append(f"{where}: {problem}")
        if disp in ("rejected", "debt"):
            continue
        critical = sev == "BLOCKER" or axis == "security"
        above = conf >= threshold
        allowed = (
            "actionable" if above and sev in SEVERITIES
            else "minor" if above
            else "unconfirmed" if critical
            else "below-threshold"
        )
        if disp == "duplicate":
            original = cand.get("duplicate_of")
            if original not in ids or original == cand["id"]:
                errors.append(f"{where}: duplicate_of must name another candidate ID")
                continue
            kept = dispositions.get(original)
            if REPORT_RANK.get(kept, 0) < REPORT_RANK[allowed]:
                errors.append(
                    f"{where}: duplicate_of {original} is {kept}; a duplicate of a {allowed} finding must point "
                    f"to a candidate reported at least as strongly (not rejected or another duplicate)"
                )
            continue
        if disp != allowed:
            errors.append(
                f"{where}: {sev} {axis} at confidence {conf} (threshold {threshold}) must be {allowed}, not {disp}"
            )
    for i, question in enumerate(rec["owner_questions"]):
        if not isinstance(question, dict) or any(k not in question for k in QUESTION_KEYS):
            errors.append(f"owner_questions[{i}] needs {', '.join(QUESTION_KEYS)}")
        elif not isinstance(held := question.get("holds", []), list) or any(
            dispositions.get(fid) not in ("actionable", "minor") for fid in held
        ):
            errors.append(f"owner_questions[{i}].holds must list actionable or minor finding IDs")
    for path in rec["uncovered_files"]:
        if not isinstance(path, str) or path.startswith("/"):
            errors.append(f"uncovered_files: {path!r} must be a repository-relative path")
    return errors


def load_turns(ledger: Path) -> dict | None:
    """The saved turns of this review: engine mode, second_turn, and per turn who did it and its findings."""
    path = ledger / TURNS_NAME
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _turn_errors(ledger: Path, rec: dict) -> list[str]:
    """Where the record contradicts the saved turns or loses a finding; also notes who did each turn."""
    saved = load_turns(ledger)
    if not saved:
        return ["this review has no saved turns; make them with review_turns.py"]
    errors = []
    for number, turn in rec["turns"].items():
        off = number == "2" and saved["second_turn"] == "off"
        kept = saved["turns"].get(number) or {"status": "off" if off else "not finished"}
        if turn["status"] != kept["status"]:
            errors.append(f"turns.{number} says {turn['status']}, but the saved turn is {kept['status']}")
        elif "by" in kept:
            turn["by"] = kept["by"]
    rec["engine_mode"] = saved["engine_mode"]
    numbers = [number for turn in saved["turns"].values() for number in turn["findings"]]
    named = {number for cand in rec["candidates"] for number in cand["sources"]}
    if lost := [number for number in numbers if number not in named]:
        errors.append(f"no candidate names {', '.join(lost)} in its sources; a dropped finding is recorded as rejected")
    if unknown := sorted(named - set(numbers)):
        errors.append(f"sources names {', '.join(unknown)}, which no saved turn list has")
    return errors


def _author_rated(rec: dict) -> list[dict] | None:
    """The external reviewer's findings that the author alone rated MINOR, dropped or set aside as existing debt.

    None when the reviewer made the third turn or no turn at all."""
    turns = rec.get("turns") or {}
    if rec.get("engine_mode") != "cross-model" or turns.get("3", {}).get("by") != "author":
        return None
    reviewer = {number for number, turn in turns.items() if turn.get("by") == "reviewer"}
    if not reviewer:
        return None
    rated = []
    for cand in rec["candidates"]:
        sources = [number for number in cand["sources"] if number[1] in reviewer]
        if sources and (cand["severity"] == "MINOR" or cand["disposition"] in ("rejected", "duplicate", "below-threshold", "debt")):
            reason = cand.get("reason") or cand.get("decision_reason") or (
                "existing debt" if cand["disposition"] == "debt" else f"confidence {cand['confidence']}")
            rated.append({"id": cand["id"], "sources": sources, "severity": cand["severity"],
                          "disposition": cand["disposition"], "reason": reason})
    return rated


def derive(rec: dict) -> dict:
    """The handoff fields that come from the verified record, in handoff form."""
    def pick(disp: str) -> list[dict]:
        return [{k: c[k] for k in FINDING_KEYS} for c in rec["candidates"] if c["disposition"] == disp]

    out = {
        "actionable_findings": pick("actionable"),
        "unconfirmed_critical": pick("unconfirmed"),
        "minor_count": sum(c["disposition"] == "minor" for c in rec["candidates"]),
        "existing_debt_count": sum(c["disposition"] == "debt" for c in rec["candidates"]),
        "owner_questions": rec["owner_questions"],
        "uncovered_files": rec["uncovered_files"],
    }
    out["verdict"] = expected_verdict(
        out["actionable_findings"], out["owner_questions"], out["unconfirmed_critical"], out["uncovered_files"]
    )
    out.update({field: rec[field] for field in RUN_FIELDS if field in rec})
    if (rated := _author_rated(rec)) is not None:
        out["author_rated"] = rated
    decided = [c for c in rec["candidates"] if c["disposition"] in DECIDED and "decision" in c]
    if decided:
        # A WORTH finding carries its full detail, because no other handoff field lists it.
        out["decisions"] = [
            {k: c[k] for k in (*(("id", "severity") if c["decision"] != "WORTH" else FINDING_KEYS),
                               *DECISION_KEYS, *(("proof",) if "proof" in c else ()))}
            for c in decided
        ]
        out["skip_count"] = sum(c["decision"] == "SKIP" for c in decided)
    return out


def _ids(items: list) -> list:
    return [i.get("id") if isinstance(i, dict) else i for i in items]


def _mismatches(data: dict, rec: dict) -> list[str]:
    """Where a handoff disagrees with its verified record, naming missing and extra IDs."""
    errors = [
        f"{pin} {data.get(pin)!r} does not match the verified record ({rec.get(pin)!r})"
        for pin in PINS
        if data.get(pin) != rec.get(pin)
    ]
    if "engine_mode" in rec and data.get("engine_mode") != rec["engine_mode"]:
        errors.append(f"engine_mode {data.get('engine_mode')!r} does not match the saved turns ({rec['engine_mode']!r})")
    want = derive(rec)
    for field in DERIVED:
        if field not in data or data[field] == want[field]:
            continue
        if isinstance(want[field], list):
            have_ids, want_ids = _ids(data[field]), _ids(want[field])
            missing = [i for i in want_ids if i not in have_ids]
            extra = [i for i in have_ids if i not in want_ids]
            detail = "; ".join(
                part
                for part in (
                    missing and f"missing {', '.join(map(str, missing))}",
                    extra and f"not in the verified record {', '.join(map(str, extra))}",
                )
                if part
            ) or "entries differ (severity, anchor, confidence or text)"
            errors.append(f"{field}: {detail}")
        else:
            errors.append(f"{field} {data[field]!r} does not match the verified record ({want[field]!r})")
    errors += [
        f"{field} does not match the verified record"
        for field in (*DECISION_FIELDS, *RUN_FIELDS)
        if field in data and data[field] != want.get(field)
    ]
    return errors


def _masked_json(obj) -> str:
    """JSON text that `discuss_log.py redact` leaves byte-for-byte unchanged.

    Fields are masked one by one first; the serialized text is then masked the way the ledger
    redaction does (it reads raw text, so a value split by an escaped newline can match there and
    not in the field). Repeating until nothing changes keeps the record hash valid after redaction."""
    text = json.dumps(mask(obj), indent=2, ensure_ascii=False) + "\n"
    for _ in range(5):
        masked, count = redact_text(text)
        if not count or masked == text:
            break
        text = masked
    else:
        raise Invalid("secret masking did not settle; remove the secret from the evidence and record again")
    try:
        json.loads(text)
    except json.JSONDecodeError as exc:
        raise Invalid(f"secret masking broke the JSON structure ({exc}); shorten the quoted evidence") from exc
    return text


def _private_write(path: Path, text: str) -> None:
    tmp = path.with_name(f".{path.name}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0), 0o600)
    with os.fdopen(fd, "w") as handle:
        handle.write(text)
    os.replace(tmp, path)
    os.chmod(path, 0o600)


def _private_ledger(ledger: Path) -> None:
    ledger.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(ledger, 0o700)


def _quote_lines(text: str, quote: str) -> list[tuple[int, int]]:
    """Every line range of text that holds the quote; spacing inside a line does not matter."""
    lines = [" ".join(line.split()) for line in text.splitlines()]
    wanted = [" ".join(line.split()) for line in quote.strip("\n").splitlines()]
    return [
        (start + 1, start + len(wanted))
        for start in range(len(lines) - len(wanted) + 1)
        if all(part in lines[start + offset] for offset, part in enumerate(wanted))
    ]


def _added_lines(diff: str) -> dict[str, set[int]]:
    """The added or modified head lines of each file in a zero-context diff."""
    added: dict[str, set[int]] = {}
    path, left = "", 0
    for line in diff.split("\n"):
        if left:  # A body line; it may look like a header.
            left -= not line.startswith("\\")
        elif line.startswith("+++ "):
            path = line[4:].rstrip("\t").strip('"').removeprefix("b/")
        elif hunk := re.match(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line):
            old, count = int(hunk[1] or 1), int(hunk[3] or 1)
            added.setdefault(path, set()).update(range(int(hunk[2]), int(hunk[2]) + count))
            left = old + count
    return added


class _Source:
    """The reviewed version of the files, read from Git, or from the checkout for a working-tree review."""

    def __init__(self, rec: dict, roots: list[str]) -> None:
        self.base, self.head = rec["base_sha"], rec["head_sha"]
        self.root = next((root for root in map(Path, roots) if self._has_commits(root)), None)
        if self.root is None:
            raise Invalid("no --root is a checkout that has the reviewed commits, so the quotes cannot be checked")
        self._added: dict[str, set[int]] | None = None

    def _has_commits(self, root: Path) -> bool:
        try:
            for sha in filter(None, (self.base, self.head)):
                _checkout_git(root, "cat-file", "-e", f"{sha}^{{commit}}")
            # Without a head the files are read from disk, so only the user's checkout at the base will do.
            return bool(self.head) or _local_head(root) == self.base
        except (OSError, subprocess.SubprocessError):
            return False

    def text(self, side: str, path: str) -> str | None:
        try:
            sha = self.base if side == "base" else self.head
            if sha:
                raw = _checkout_git(self.root, "show", f"{sha}:{path}")
            else:
                raw = _new_file(self.root.resolve(), path, 16 * 1024 * 1024)[1]
        except (OSError, ValueError, subprocess.SubprocessError):
            return None
        return raw.decode("utf-8", errors="replace")

    def adds(self, path: str, lines: range) -> bool:
        if self._added is None:
            versions = [self.base, self.head] if self.head else [self.base]
            self._added = _added_lines(_checkout_git(
                self.root, "-c", "core.quotepath=false", "diff", "-U0", "-M", "--no-color", "--no-ext-diff",
                "--no-textconv", "--src-prefix=a/", "--dst-prefix=b/", *versions, "--",
            ).decode("utf-8", errors="replace"))
            if not self.head:
                for name in _checkout_git(self.root, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
                    self._added[os.fsdecode(name)] = set(range(1, 1_000_000))
        return not self._added.get(path, set()).isdisjoint(lines)


def _source_errors(rec: dict, roots: list[str]) -> list[str]:
    """Findings whose quote is not at the anchor, and existing debt on lines the change adds."""
    reported = [c for c in rec["candidates"] if c["disposition"] in REPORTED]
    if not reported:
        return []
    source, errors = _Source(rec, roots), []
    for cand in reported:
        anchor, side = ANCHOR.match(str(cand["anchor"])), cand.get("side", "head")
        path, span = (anchor["path"], anchor["line"]) if anchor else (str(cand["anchor"]), None)
        text = source.text(side, path)
        if text is None:
            errors.append(f"{cand['id']}: {path} cannot be read on the {side} side of the reviewed change")
            continue
        found = _quote_lines(text, str(cand["quote"]))
        first, last = (int(part) for part in ((span or "1").split("-") * 2)[:2])
        if not found:
            errors.append(f"{cand['id']}: the quote is not in {path} on the {side} side")
        elif span and not any(start <= last and end >= first for start, end in found):
            where = ", ".join(str(start) for start, _ in found[:5])
            errors.append(f"{cand['id']}: the quote is at line {where} of {path}, not at {span}")
        if cand["disposition"] == "debt" and side == "head":
            if not span:
                errors.append(f"{cand['id']}: existing debt needs the line in its anchor")
            elif source.adds(path, range(first, last + 1)):
                errors.append(f"{cand['id']}: {path}:{span} is added or changed by this change, so it is not existing debt")
    return errors


def example(root: str, base: str, head: str) -> dict:
    """A valid record and handoff draft for this change, around its first quotable added line."""
    pins = {"target": "#1", "base_sha": base, "head_sha": head}
    source = _Source(pins, [root])
    source.adds("", range(0))
    candidates = []
    for path, numbers in sorted((source._added or {}).items()):
        lines = (source.text("head", path) or "").splitlines()
        quotable = [n for n in sorted(numbers) if n <= len(lines) and len(re.sub(r"\s", "", lines[n - 1])) >= 3]
        if not quotable:
            continue
        candidates.append({
            "id": "F-1", "severity": "MINOR", "original_severity": "MINOR", "axis": "correctness", "confidence": 92,
            "anchor": f"{path}:{quotable[0]}", "side": "head", "quote": lines[quotable[0] - 1].strip(), "sources": ["T1-1"],
            "evidence": "EXAMPLE: what is wrong and how it shows", "proof": "executed",
            "probe": "EXAMPLE: the command that was run -> what it showed",
            "proposed_fix": "EXAMPLE: the smallest fix", "disposition": "minor", "decision": "WORTH",
            "decision_reason": "EXAMPLE: the consequence if nothing changes.", "family": "logic",
        })
        break
    return {
        "verified_record": {
            "record_version": RECORD_VERSION, **pins, "diff_fingerprint": None, "confidence_threshold": 80,
            "candidates": candidates, "owner_questions": [], "uncovered_files": [],
            "execution": {"ran": ["EXAMPLE: command -> result"], "untried": ["EXAMPLE: entry point or failure case"]},
            "turns": {number: {"status": "done", "examined": [f"EXAMPLE: {what}"]}
                      for number, what in (("1", "entry point"), ("2", "angle"), ("3", "document"))},
        },
        "handoff_draft": {
            "schema_version": SCHEMA_VERSION, **pins, "pr_state": "open", "action": "review",
            "engine_mode": "standalone", "reviewer_cli": None, "reviewer_model": None,
            "reviewer_conversation_id": None, "last_round_timestamp": None, "uncached_tokens": 0,
            "checks_status": "not-run", "post_fix": None,
        },
    }


def record(ledger: Path, draft: dict, roots: list[str], run: str | None = None) -> Path:
    """Save the verified set; set aside any earlier result.json so it cannot pass as this run's."""
    _helpers.require_owner(ledger, run)
    plain = relativize(draft, _roots(roots))
    rec = mask(plain)
    # The quotes are looked up before masking, so a quoted secret does not hide its line.
    errors = validate_record(rec, new=True) or _turn_errors(ledger, rec) or _source_errors(plain, roots)
    if errors:
        raise Invalid(mask("; ".join(errors)))
    rec["skill"], rec["rules"] = _helpers.skill_version(), RECORD_RULES
    _private_ledger(ledger)
    old = ledger / "result.json"
    if old.exists():
        stamp = datetime.now().strftime("%Y%m%dT%H%M%S%f")
        os.replace(old, ledger / f"result.superseded-{stamp}.json")
    target = ledger / RECORD_NAME
    _private_write(target, _masked_json(rec))
    return target


def load_record(ledger: Path) -> tuple[dict, str]:
    path = ledger / RECORD_NAME
    if not path.exists():
        raise Invalid(
            f"no verified record at {path}: save the verified set with `review_result.py record` "
            "after disk verification, then write the handoff again"
        )
    raw = path.read_bytes()
    try:
        rec = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise Invalid(f"{path} is not valid JSON: {exc}") from exc
    errors = validate_record(rec)
    if errors:
        raise Invalid(f"{path}: " + "; ".join(errors))
    return rec, hashlib.sha256(raw).hexdigest()


def _finding_detail(finding: dict) -> list[str]:
    def one_line(value) -> str:
        return " ".join(str(value).split())

    return [f"  - Evidence: {one_line(finding['evidence'])}", f"  - Fix: {one_line(finding['proposed_fix'])}"]


def _decision_lines(data: dict) -> list[str]:
    decisions = data.get("decisions")
    if decisions is None:
        return ["- Decisions: not recorded"] if data["actionable_findings"] or data["minor_count"] else []
    lines = []
    for d in decisions:
        reason = " ".join(str(d["decision_reason"]).split())
        if d["decision"] == "WORTH":
            lines.append(f"- WORTH {d['id']} `{d['anchor']}`: {reason}")
        if is_lowered(d):
            lines.append(
                f"- Lowered {d['id']} `{d['original_severity']}` -> `{d['severity']}`, {d['decision']}: {reason}"
            )
    return [*lines, f"- SKIP: {data['skip_count']}"]


def _run_lines(data: dict) -> list[str]:
    lines = []
    if execution := data.get("execution"):
        ran = execution["ran"]
        lines.append("- Run:" if ran else f"- Run: nothing ({execution['reason']})")
        lines += [f"  - {' '.join(item.split())}" for item in ran]
        lines.append(f"- Untried: {'; '.join(execution['untried']) or 'none named'}")
    for number, turn in (data.get("turns") or {}).items():
        by = f" by the {turn['by']}" if data["engine_mode"] == "cross-model" and "by" in turn else ""
        detail = "; ".join(turn["examined"]) if turn["status"] == "done" else turn["reason"]
        lines.append(f"- Turn {number}: {turn['status']}{by} ({' '.join(detail.split())})")
    if (rated := data.get("author_rated")) is not None:
        lines.append("- The author made the third turn in place of the reviewer, so the severities are the author's own.")
        for item in rated:
            what = item["severity"] if item["disposition"] in DECIDED else item["disposition"]
            lines.append(f"  - {item['id']} ({', '.join(item['sources'])}) {what}: {' '.join(item['reason'].split())}")
    return lines


def shared_block(data: dict) -> str:
    """The fields every report shares, rendered from the handoff (never from free-form Markdown)."""
    lines = [SUMMARY_START, "## Verified result (generated)", "", f"- Verdict: `{data['verdict']}`"]
    lines.append(f"- Target: `{data['target']}` base `{data['base_sha']}` head `{data['head_sha']}`")
    decisions = {d["id"]: d for d in data.get("decisions", [])}
    for f in data["actionable_findings"]:
        lines.append(f"- {f['id']} `{f['severity']}` {f['axis']} ({f['confidence']}) `{f['anchor']}`")
        lines += _finding_detail(f)
        if decided := decisions.get(f["id"]):
            lines.append(f"  - {decided['decision']}: {' '.join(str(decided['decision_reason']).split())}")
            if "proof" in decided:
                lines.append(f"  - Proof: {decided['proof']}")
    if not data["actionable_findings"]:
        lines.append("- Actionable findings: none")
    for f in data["unconfirmed_critical"]:
        lines.append(f"- Unconfirmed {f['id']} `{f['severity']}` {f['axis']} ({f['confidence']}) `{f['anchor']}`")
        lines += _finding_detail(f)
    for q in data["owner_questions"]:
        lines.append(f"- {q['id']}: {q['text']} (recommended: {q['recommended_default']})")
        if q.get("holds"):
            lines.append(f"  - Not fixed until answered: {', '.join(q['holds'])}")
    for path in data["uncovered_files"]:
        lines.append(f"- Uncovered: `{path}`")
    lines.append(f"- Minor: {data['minor_count']}; existing debt: {data['existing_debt_count']}")
    lines += _decision_lines(data)
    lines += _run_lines(data)
    if data["post_fix"] is not None:
        marks = data["post_fix"].get("findings") or {}
        status = ", ".join(f"{k} {v}" for k, v in marks.items()) or "none"
        lines.append(f"- Post-fix working tree (initial verdict unchanged): {status}")
        if data["post_fix"].get("worth"):
            lines.append(f"- WORTH findings: {', '.join(f'{k} {v}' for k, v in data['post_fix']['worth'].items())}")
    lines.append(SUMMARY_END)
    return "\n".join(lines) + "\n"


def _refresh_summary(ledger: Path, data: dict) -> None:
    path = ledger / "summary.md"
    block = shared_block(data)
    lines = path.read_text().splitlines(keepends=True) if path.exists() else []
    # Markers count only as whole lines: quoted evidence inside the block may contain the marker text.
    start = next((i for i, line in enumerate(lines) if line.rstrip("\n") == SUMMARY_START), None)
    end = None if start is None else next(
        (i for i in range(start + 1, len(lines)) if lines[i].rstrip("\n") == SUMMARY_END), None
    )
    if end is not None:
        rest = "".join(lines[end + 1:]).lstrip("\n")
        text = "".join(lines[:start]) + block + rest
    else:
        text = "".join(lines)
        text = (text.rstrip("\n") + "\n\n" if text else "") + block
    _private_write(path, text)


def _checkout_git(checkout: Path, *args: str) -> bytes:
    # Inherited Git overrides can redirect commands away from the supplied checkout.
    env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    # Suppress Git's line-ending conversion warning without changing normalization.
    diff_config = ["-c", "core.safecrlf=false"] if "diff" in args[:3] else []
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(checkout), *diff_config, *args],
        env=env, capture_output=True, check=True, timeout=15,
    )
    # Git can return success after skipping an unreadable directory.
    if result.stderr and args[0] in ("ls-files", "diff"):
        raise OSError("Git reported an incomplete capture")
    return result.stdout


def _local_head(checkout: Path) -> str | None:
    try:
        if not checkout.is_absolute():
            return None
        root = _checkout_git(checkout, "rev-parse", "--show-toplevel").removesuffix(b"\n")
        if not root or Path(os.fsdecode(root)).resolve() != checkout.resolve():
            return None
        return _checkout_git(checkout, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        return None


_POSIX_SAFE_OPEN = os.name == "posix" and hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW")


def _new_file(root: Path, name: str, remaining: int) -> tuple[int, bytes]:
    """Read through pinned directories without following a link, even during a rename."""
    if not _POSIX_SAFE_OPEN:
        raise Invalid(
            "safe working-tree file capture requires a POSIX system; commit the changes and review a commit instead"
        )
    path = Path(name)
    if path.is_absolute() or ".." in path.parts or name.endswith("/"):
        raise ValueError("unsupported path or nested repository")
    with ExitStack() as stack:
        parent = None
        for directory in (root, *path.parts[:-1]):
            parent = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            stack.callback(os.close, parent)
        before = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        if stat.S_ISLNK(before.st_mode):
            raw = os.fsencode(os.readlink(path.name, dir_fd=parent))
        elif stat.S_ISREG(before.st_mode):
            fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
            with os.fdopen(fd, "rb") as stream:
                if not os.path.samestat(before, os.fstat(fd)):
                    raise ValueError("file replaced")
                raw = stream.read(remaining + 1)
        else:
            raise ValueError("unsupported file type")
        after = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        if not os.path.samestat(before, after) or before.st_ctime_ns != after.st_ctime_ns:
            raise ValueError("file changed")
        if len(raw) > remaining:
            raise Invalid(
                f"captured files exceed 16 MiB at {mask(name)!r}; commit large binary files, ignore "
                "unrelated files or stage large text additions, then review again"
            )
        return before.st_mode, raw


def _review_paths(checkout: Path, ledger: Path | None) -> list[str]:
    from ledger_safety import require_kind

    paths = ["--", "."]
    root = checkout.resolve()
    if ledger is not None:
        directory = ledger.resolve()
        if not directory.is_relative_to(root):
            return paths
        if directory == root or ledger.is_symlink():
            raise ValueError("invalid review ledger")
        if ledger.exists() and any(ledger.iterdir()):
            require_kind(ledger, "pr-review")
        paths.append(f":(top,exclude,literal){directory.relative_to(root).as_posix()}")
    return paths


def _review_text(raw: bytes, location: str) -> str:
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise Invalid(
            f"invalid UTF-8 in {mask(location)!r}; use UTF-8 for text paths and contents, then review again"
        ) from exc


def _dirty_submodule(checkout: Path, paths: list[str]) -> str | None:
    """Name a submodule whose own edits the parent diff would only show as `-dirty`."""
    status = _checkout_git(checkout, "status", "--porcelain=v2", "-z", "--ignore-submodules=none", *paths)
    rows = iter(status.split(b"\0"))
    for row in rows:
        kind = row[:2]
        if kind not in (b"1 ", b"2 ", b"u "):
            continue
        fields = row.split(b" ", {b"1 ": 8, b"2 ": 9, b"u ": 10}[kind])
        if kind == b"2 ":
            next(rows, None)  # A rename row is followed by its original path.
        if fields[2].startswith(b"S") and fields[2][2:] != b"..":
            return os.fsdecode(fields[-1])
    return None


def working_tree_capture(checkout: Path, base: str | None, ledger: Path | None = None) -> dict:
    if not base or _local_head(checkout) != base:
        raise Invalid("cannot confirm the working-tree base in the original checkout; review the current diff again")
    # _local_head confirmed this is the checkout root; read files through its real path.
    root = checkout.resolve()
    digest = hashlib.sha256()

    def include(raw: bytes) -> None:
        digest.update(len(raw).to_bytes(8, "big"))
        digest.update(raw)

    location = "original checkout"
    try:
        paths = _review_paths(checkout, ledger)
        submodule = _dirty_submodule(checkout, paths)
        if submodule is not None:
            raise Invalid(
                f"submodule {mask(submodule)!r} has uncommitted or untracked changes; commit or clean them "
                "inside the submodule, then review again"
            )
        binary_redaction_hit = False
        remaining = 16 * 1024 * 1024
        # Changed tracked or staged binaries stay out of the packet, but a reviewer with checkout
        # access can read them, so their current contents still feed the secret indicator.
        # Enforce the shared 16 MiB cap before `git diff --binary` so oversized binaries do not buffer a huge patch.
        numstat = _checkout_git(
            checkout, "diff", "--numstat", "-z", "--no-renames", "--diff-filter=d", "--no-ext-diff",
            "--no-textconv", "--ignore-submodules=none", base, *paths,
        )
        for row in filter(None, numstat.split(b"\0")):
            added, deleted, name = row.split(b"\t", 2)
            if added != b"-" or deleted != b"-":
                continue
            location = _review_text(name, "tracked binary path")
            _, raw = _new_file(root, location, remaining)
            remaining -= len(raw)
            binary_redaction_hit |= bool(redact_text(raw.decode("utf-8", errors="replace"))[1])
        location = "original checkout"
        diff = _checkout_git(
            checkout, "diff", "--binary", "--no-ext-diff", "--no-textconv", "--no-color",
            "--ignore-submodules=none", base, *paths,
        )
        include(base.encode())
        include(diff)
        # Binary patches contribute to drift detection but never enter a reviewer packet.
        text = re.sub(rb"(?ms)^GIT binary patch\n.*?(?=^diff --git |\Z)", b"[binary omitted]\n", diff)
        packet = {"tracked_diff": _review_text(text, "tracked diff"), "new_files": []}
        list_args = ("ls-files", "--others", "--exclude-standard", "-z", *paths)
        listing = _checkout_git(checkout, *list_args)
        for name in sorted(filter(None, listing.split(b"\0"))):
            location = _review_text(name, "new file path")
            mode, raw = _new_file(root, location, remaining)
            remaining -= len(raw)
            include(name)
            include(mode.to_bytes(4, "big"))
            include(raw)
            entry = {"path": location, "mode": oct(mode)}
            if b"\0" in raw:
                binary_redaction_hit |= bool(redact_text(raw.decode("utf-8", errors="replace"))[1])
                entry["binary"] = True
            else:
                entry["content"] = _review_text(raw, location)
            packet["new_files"].append(entry)
        location = "original checkout"
        if _local_head(checkout) != base or listing != _checkout_git(checkout, *list_args):
            raise Invalid("working-tree input changed during capture; review again")
    except Invalid:
        raise
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise Invalid(f"cannot capture {mask(location)!r} safely; check the input and review again") from exc
    safe = mask(packet)
    return dict(safe, secrets_detected=binary_redaction_hit or safe != packet, diff_fingerprint="sha256:" + digest.hexdigest())


def write(ledger: Path, draft: dict, roots: list[str], local_checkout: Path | None = None,
          run: str | None = None) -> Path:
    _helpers.require_owner(ledger, run)
    rec, digest = load_record(ledger)
    data = mask(relativize(draft, _roots(roots)))
    mismatches = _mismatches(data, rec)
    if mismatches:
        raise Invalid("handoff disagrees with the verified record: " + "; ".join(mismatches))
    data.update(derive(rec))
    head = rec["head_sha"]
    data["head_matches_local"] = (
        head is not None and local_checkout is not None and _local_head(local_checkout) == head
    )
    data["verified_record_sha256"] = digest
    data.setdefault("ledger_path", str(ledger))
    if data.get("engine_mode") == "cross-model":
        recorded_tokens = _recorded_reviewer_tokens(ledger)
        if recorded_tokens is not None:
            data["uncached_tokens"] = recorded_tokens
    errors = validate(data)
    if errors:
        raise Invalid("; ".join(errors))
    text = _masked_json(data)
    _private_ledger(ledger)
    # The summary first and the handoff last: a failure before this point leaves no new result.json.
    _refresh_summary(ledger, json.loads(text))
    target = ledger / "result.json"
    _private_write(target, text)
    return target


def read(path: Path, head: str | None = None, local_checkout: Path | None = None) -> dict:
    """Load a handoff file and check it against its verified record (and the expected head).

    Raises Invalid for an invalid, incomplete or stale handoff, or SystemExit(3) on a newer schema."""
    if not path.exists():
        raise Invalid(
            f"no handoff at {path}: the review did not finish writing it; "
            "run `review_result.py write` again from the verified record, or review again"
        )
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
    if not data.get("verified_record_sha256"):
        raise Invalid(f"{path} has no verified record binding; it cannot be trusted for automated use")
    rec, digest = load_record(path.parent)
    if digest != data["verified_record_sha256"]:
        raise Invalid(
            f"{path} is stale: the verified record changed after it was written; "
            "run `review_result.py write` again for the current record"
        )
    mismatches = _mismatches(data, rec)
    if mismatches:
        raise Invalid("handoff disagrees with the verified record: " + "; ".join(mismatches))
    if head is not None and data["head_sha"] != head:
        raise Invalid(f"{path} reviewed head {data['head_sha']}, not the expected {head}; review again")
    if local_checkout is not None:
        if rec["target"] != "working-tree":
            if head is None:
                raise Invalid("expected a working-tree review; for a commit supply --head with the pinned SHA")
            if not data["head_matches_local"] or _local_head(local_checkout) != rec["head_sha"]:
                raise Invalid("cannot confirm the reviewed commit in the original checkout; sync it and review again")
        else:
            current = working_tree_capture(local_checkout, rec["base_sha"], path.parent)
            if current["diff_fingerprint"] != rec["diff_fingerprint"]:
                raise Invalid("the original checkout no longer matches the reviewed working-tree diff; review again")
    return data


def summary(data: dict) -> str:
    decided = data.get("decisions")
    if decided is None:
        decisions = "not recorded" if data["actionable_findings"] or data["minor_count"] else "none"
    else:
        decisions = " ".join(f"{name} {sum(d['decision'] == name for d in decided)}" for name in _helpers.DECISIONS)
    return (
        f"verdict {data['verdict']}; actionable {len(data['actionable_findings'])}; "
        f"minor {data['minor_count']}; debt {data['existing_debt_count']}; decisions {decisions}; "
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
    w.add_argument("--local-checkout", type=Path, help="absolute original checkout root for the recorded head match")
    r = sub.add_parser("record")
    r.add_argument("ledger")
    r.add_argument("draft")
    r.add_argument("--root", action="append", default=[], help="absolute prefix to strip from paths (repeatable)")
    for command in (w, r):
        command.add_argument("--run", help="the run ID printed when the ledger was prepared")
    e = sub.add_parser("example")
    e.add_argument("--root", required=True, help="a checkout that has the commits")
    e.add_argument("--base", required=True)
    e.add_argument("--head", required=True)
    c = sub.add_parser("check")
    c.add_argument("result")
    c.add_argument("--head", help="expected reviewed head SHA (continuation against the same target)")
    c.add_argument("--local-checkout", type=Path, help="require the original checkout to match before fixing")
    f = sub.add_parser("working-tree-fingerprint")
    f.add_argument("local_checkout", type=Path)
    f.add_argument("base")
    f.add_argument("--ledger", type=Path, help="exclude the dedicated run ledger inside this checkout")
    f.add_argument("--review-input", action="store_true", help="include the masked review input as JSON")
    args = parser.parse_args(argv)
    try:
        if args.command == "working-tree-fingerprint":
            capture = working_tree_capture(args.local_checkout, args.base, args.ledger)
            print(json.dumps(capture) if args.review_input else capture["diff_fingerprint"])
            return 0
        if args.command == "example":
            print(json.dumps(mask(example(args.root, args.base, args.head)), indent=2, ensure_ascii=False))
            return 0
        if args.command == "record":
            draft = Path(args.draft)
            target = record(Path(args.ledger), json.loads(draft.read_text()), args.root, args.run)
            if draft.resolve().parent == Path(args.ledger).resolve() and draft.resolve() != target.resolve():
                draft.unlink()
            print(f"verified record saved: {target}")
            return 0
        if args.command == "write":
            draft = Path(args.draft)
            target = write(Path(args.ledger), json.loads(draft.read_text()), args.root, args.local_checkout, args.run)
            if draft.resolve().parent == Path(args.ledger).resolve() and draft.resolve() != target.resolve():
                draft.unlink()
            print(f"result.json written: {target}")
            data = read(target)
            print(summary(data))
            print(shared_block(data), end="")
            return 0
        print(summary(read(Path(args.result), args.head, args.local_checkout)))
        return 0
    except _helpers.LedgerError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except (Invalid, json.JSONDecodeError) as exc:
        print(f"ERROR: invalid handoff: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
