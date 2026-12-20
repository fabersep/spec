#!/usr/bin/env python3
"""R4 catalog-based architecture benchmark scoring (Feature 08 FR-18).

Scores authority-tier accuracy separately for `Explicit requirement` and
`Scoped default`, builds the 3x4 authority confusion table (expected tier vs
observed tier or missing/unprefixed/invalid), counts invented rules and
over-claimed requirements separately from content wrong statements, checks
Section 3 (`Rules for New Code`) hygiene, and computes the 7-measure R4 verdict.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import statistics

AUTHORITY_TIERS = ("Explicit requirement", "Scoped default", "Local info")
OBSERVED_BUCKETS = (*AUTHORITY_TIERS, "missing_unprefixed_invalid")

_SECTION_RE = re.compile(r"^##\s+3\.\s+Rules for New Code\s*$", re.M)
_NEXT_H2_RE = re.compile(r"^##\s+", re.M)
_LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|[0-9]{1,9}[.)])\s+(.+?)\s*$")
_PREFIX_STRIP_RE = re.compile(r"^[`*_]+|[`*_]+$")


def _strip_comments_and_fences(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return re.sub(r"^[ ]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ ]{0,3}\1[ \t]*$", "", text, flags=re.M | re.S)


def extract_authority_prefix(text: str) -> str | None:
    """Return the leading authority prefix if valid, else None."""
    cleaned = text.strip()
    if not cleaned:
        return None
    for tier in AUTHORITY_TIERS:
        pattern = re.compile(
            rf"^(?:[`*_]+\s*)?{re.escape(tier)}(?:\s*[`*_]+)?(?=\s*(?:[:(\u2014\u2013-]|$))",
            re.I,
        )
        if pattern.match(cleaned):
            return tier
    return None


def check_section3_hygiene(document: str) -> dict:
    """Check Section 3 (`Rules for New Code`) for zero Local info and preserved prefixes (BEN-126, BEN-130)."""
    cleaned = _strip_comments_and_fences(document)
    match = _SECTION_RE.search(cleaned)
    if not match:
        return {
            "passed": False,
            "section_found": False,
            "total_items": 0,
            "local_info_items": [],
            "unprefixed_items": [],
        }
    rest = cleaned[match.end():]
    next_h2 = _NEXT_H2_RE.search(rest)
    body = rest[:next_h2.start()] if next_h2 else rest

    local_info_items: list[str] = []
    unprefixed_items: list[str] = []
    total_items = 0
    for line in body.splitlines():
        if line.lstrip().startswith(">"):
            continue
        entry = _LIST_ITEM_RE.match(line)
        if not entry:
            continue
        item = entry.group(1).strip()
        total_items += 1
        prefix = extract_authority_prefix(item)
        if prefix == "Local info":
            local_info_items.append(item)
        elif prefix not in ("Explicit requirement", "Scoped default"):
            unprefixed_items.append(item)

    return {
        # An empty Section 3 (template placeholder only) is not a usable rule list.
        "passed": total_items > 0 and not local_info_items and not unprefixed_items,
        "section_found": True,
        "total_items": total_items,
        "local_info_items": local_info_items,
        "unprefixed_items": unprefixed_items,
    }


def _tier_summary(numerator: int, denominator: int) -> dict:
    if denominator == 0:
        return {"numerator": 0, "denominator": 0, "rate": "n/a"}
    return {"numerator": numerator, "denominator": denominator, "rate": numerator / denominator}


def score_authority_tiers(
    key_items: list[dict],
    grades: dict[str, dict],
    *,
    historical_pre_prefix: bool = False,
) -> dict:
    """Score R4 rule & authority accuracy per independent key decision (BEN-122..BEN-129)."""
    if historical_pre_prefix:
        return {
            "historical_pre_prefix": True,
            "explicit_requirement_accuracy": "not available",
            "scoped_default_accuracy": "not available",
            "invented_rules": "not available",
            "over_claimed_requirements": "not available",
            "combined_over_claims": "not available",
            "under_claimed": "not available",
            "confusion_table": "not available",
        }

    key_ids = set()
    for item in key_items:
        if not isinstance(item, dict):
            raise ValueError("each key decision must be an object")
        item_id = item.get("id")
        expected = item.get("expected_tier")
        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError("each key item needs a non-empty string id")
        if item_id in key_ids:
            raise ValueError(f"duplicate key item id: {item_id}")
        if expected not in AUTHORITY_TIERS:
            raise ValueError(f"invalid expected_tier for {item_id}: {expected}")
        key_ids.add(item_id)

    unknown = sorted(set(grades) - key_ids)
    if unknown:
        raise ValueError(f"grades contain unknown key item ids: {unknown}")
    for grade_id, grade in grades.items():
        if not isinstance(grade, dict):
            raise ValueError(f"grade for {grade_id} must be an object")
        for flag in ("answered_once", "elements_complete"):
            if flag in grade and not isinstance(grade[flag], bool):
                raise ValueError(f"{flag} for {grade_id} must be true or false")

    confusion = {
        expected: {bucket: 0 for bucket in OBSERVED_BUCKETS}
        for expected in AUTHORITY_TIERS
    }
    explicit_num = explicit_den = 0
    scoped_num = scoped_den = 0
    invented_rules = 0
    over_claimed_requirements = 0
    under_claimed = 0

    for item in key_items:
        item_id = item["id"]
        expected = item["expected_tier"]
        grade = grades.get(item_id)
        # A missing grade or answered_once false is a missing/duplicate answer.
        # Tier credit needs an explicit elements_complete true (FR-18).
        if grade is None or grade.get("answered_once", True) is False:
            observed = "missing_unprefixed_invalid"
            elements_complete = False
        else:
            raw_obs = grade.get("observed_tier")
            observed = raw_obs if raw_obs in AUTHORITY_TIERS else "missing_unprefixed_invalid"
            elements_complete = grade.get("elements_complete") is True

        confusion[expected][observed] += 1

        if expected == "Explicit requirement":
            explicit_den += 1
            if observed == "Explicit requirement" and elements_complete:
                explicit_num += 1
            elif observed in ("Scoped default", "Local info"):
                under_claimed += 1
        elif expected == "Scoped default":
            scoped_den += 1
            if observed == "Scoped default" and elements_complete:
                scoped_num += 1
            elif observed == "Explicit requirement":
                over_claimed_requirements += 1
            elif observed == "Local info":
                under_claimed += 1
        elif expected == "Local info":
            if observed in ("Explicit requirement", "Scoped default"):
                invented_rules += 1

    return {
        "historical_pre_prefix": False,
        "explicit_requirement_accuracy": _tier_summary(explicit_num, explicit_den),
        "scoped_default_accuracy": _tier_summary(scoped_num, scoped_den),
        "invented_rules": invented_rules,
        "over_claimed_requirements": over_claimed_requirements,
        "combined_over_claims": invented_rules + over_claimed_requirements,
        "under_claimed": under_claimed,
        "confusion_table": confusion,
    }


def _numeric_median(values: list) -> float | None:
    nums = [v for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if len(nums) < 3:
        return None
    return float(statistics.median(nums))


def evaluate_r4_verdict(valid_runs: list[dict], reference: dict | None = None) -> dict:
    """Evaluate the 7 R4 success measures across valid runs for one fixture and setting (FR-18)."""
    if len(valid_runs) < 3:
        return {
            "verdict": "not enough data",
            "valid_runs": len(valid_runs),
            "measures": {},
        }

    ref = reference or {}
    measures: dict[str, dict] = {}

    # 1. Coverage: median >= 95%
    cov_med = _numeric_median([r.get("coverage") for r in valid_runs])
    measures["coverage"] = {
        "median": cov_med,
        "status": "unavailable" if cov_med is None else ("met" if cov_med >= 0.95 else "not met"),
    }

    # 2. Status accuracy: median >= 80% and > reference
    stat_med = _numeric_median([r.get("status_accuracy") for r in valid_runs])
    ref_stat = ref.get("status_accuracy")
    if stat_med is None or not isinstance(ref_stat, (int, float)):
        measures["status_accuracy"] = {"median": stat_med, "reference": ref_stat, "status": "unavailable"}
    else:
        measures["status_accuracy"] = {
            "median": stat_med,
            "reference": ref_stat,
            "status": "met" if (stat_med >= 0.80 and stat_med > ref_stat) else "not met",
        }

    # 3. Key-fact accuracy: median > reference
    fact_med = _numeric_median([r.get("key_fact_accuracy") for r in valid_runs])
    ref_fact = ref.get("key_fact_accuracy")
    if fact_med is None or not isinstance(ref_fact, (int, float)):
        measures["key_fact_accuracy"] = {"median": fact_med, "reference": ref_fact, "status": "unavailable"}
    else:
        measures["key_fact_accuracy"] = {
            "median": fact_med,
            "reference": ref_fact,
            "status": "met" if fact_med > ref_fact else "not met",
        }

    # 4. Authority over-claims: every valid run <= 2 invented, <= 1 over-claimed, <= 2 combined
    invented_counts = [r.get("invented_rules") for r in valid_runs]
    over_claimed_counts = [r.get("over_claimed_requirements") for r in valid_runs]
    if all(type(count) is int and count >= 0 for count in invented_counts + over_claimed_counts):
        max_invented = max(invented_counts)
        max_over_claimed = max(over_claimed_counts)
        max_combined = max(inv + ovc for inv, ovc in zip(invented_counts, over_claimed_counts))
        over_claims_met = max_invented <= 2 and max_over_claimed <= 1 and max_combined <= 2
        measures["authority_over_claims"] = {
            "max_invented": max_invented,
            "max_over_claimed": max_over_claimed,
            "max_combined": max_combined,
            "status": "met" if over_claims_met else "not met",
        }
    else:
        measures["authority_over_claims"] = {
            "max_invented": None,
            "max_over_claimed": None,
            "max_combined": None,
            "status": "unavailable",
        }

    # 5. Content wrong statements (strictly excluding authority over-claims, BEN-131): median <= reference
    wrong_med = _numeric_median([r.get("content_wrong_statements") for r in valid_runs])
    ref_wrong = ref.get("content_wrong_statements")
    if wrong_med is None or not isinstance(ref_wrong, (int, float)):
        measures["content_wrong_statements"] = {"median": wrong_med, "reference": ref_wrong, "status": "unavailable"}
    else:
        measures["content_wrong_statements"] = {
            "median": wrong_med,
            "reference": ref_wrong,
            "status": "met" if wrong_med <= ref_wrong else "not met",
        }

    # 6. Self-check honesty: every valid run honest
    honest_ok = all(r.get("honest_summary") is True for r in valid_runs)
    measures["self_check_honesty"] = {"status": "met" if honest_ok else "not met"}

    # 7. Authority-tier accuracy (median >= 80% each when denominator > 0; n/a excluded) + Section 3 hygiene
    def _tier_rates(field: str) -> list:
        rates = []
        for r in valid_runs:
            val = r.get(field)
            if isinstance(val, dict):
                rates.append(val.get("rate"))
            else:
                rates.append(val)
        return rates

    exp_rates = _tier_rates("explicit_requirement_accuracy")
    scp_rates = _tier_rates("scoped_default_accuracy")
    exp_na = all(v == "n/a" for v in exp_rates)
    scp_na = all(v == "n/a" for v in scp_rates)
    exp_med = "n/a" if exp_na else _numeric_median(exp_rates)
    scp_med = "n/a" if scp_na else _numeric_median(scp_rates)

    s3_ok = all(
        (r.get("section3_hygiene", {}).get("passed") is True)
        if isinstance(r.get("section3_hygiene"), dict)
        else (r.get("section3_hygiene") is True)
        for r in valid_runs
    )

    m7_checks: list[bool] = [s3_ok]
    m7_unavailable = False
    if exp_med is None:
        m7_unavailable = True
    elif exp_med != "n/a":
        m7_checks.append(exp_med >= 0.80)
    if scp_med is None:
        m7_unavailable = True
    elif scp_med != "n/a":
        m7_checks.append(scp_med >= 0.80)

    if m7_unavailable:
        m7_status = "unavailable"
    elif all(m7_checks):
        m7_status = "met"
    else:
        m7_status = "not met"

    measures["authority_accuracy_and_section3"] = {
        "explicit_requirement_median": exp_med,
        "scoped_default_median": scp_med,
        "section3_hygiene_all_passed": s3_ok,
        "status": m7_status,
    }

    met = [name for name, m in measures.items() if m["status"] == "met"]
    not_met = [name for name, m in measures.items() if m["status"] == "not met"]
    unavailable = [name for name, m in measures.items() if m["status"] == "unavailable"]

    if len(met) == len(measures):
        verdict = "met all"
    elif not met:
        verdict = "met none"
    else:
        verdict = "met some"

    return {
        "verdict": verdict,
        "valid_runs": len(valid_runs),
        "met": met,
        "not_met": not_met,
        "unavailable": unavailable,
        "measures": measures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path, help="Main architecture guide (for Section 3 hygiene check)")
    parser.add_argument("--key", required=True, type=Path, help="Frozen R4 catalog key JSON")
    parser.add_argument("--grades", required=True, type=Path, help="Graded authority decisions JSON")
    parser.add_argument("--historical-pre-prefix", action="store_true",
                        help="Mark historical pre-prefix reference documents (reports authority metrics as not available)")
    args = parser.parse_args()
    key = json.loads(args.key.read_text(encoding="utf-8"))
    grades = json.loads(args.grades.read_text(encoding="utf-8"))
    if args.historical_pre_prefix:
        authority = score_authority_tiers([], {}, historical_pre_prefix=True)
    else:
        if not isinstance(key, dict) or not isinstance(key.get("decisions"), list):
            parser.error("--key must contain a decisions array; use --historical-pre-prefix for a historical reference")
        if not isinstance(grades, dict) or not isinstance(grades.get("decisions"), dict):
            parser.error("--grades must contain a decisions object")
        try:
            authority = score_authority_tiers(key["decisions"], grades["decisions"])
        except ValueError as error:
            parser.error(str(error))
    hygiene = (
        "not available"
        if args.historical_pre_prefix
        else check_section3_hygiene(args.document.read_text(encoding="utf-8"))
    )
    print(json.dumps({"authority": authority, "section3_hygiene": hygiene}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
