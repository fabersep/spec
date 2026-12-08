#!/usr/bin/env python3
"""Shared scoring for the doc-generation fix re-runs (Feature 08 FR-13, FR-17 R2).

Key file (private, JSON), fixed before the first agent run:
  facts:  [{"id": "F01", "text": "...", "section": "Build, Run & Test" | null}, ...]
          a null section marks a template gap: reported apart, never counted as a miss (BEN-46)
  absent: [{"id": "A01", "terms": ["refund"], "marker": "None" | "N/A" | "GAP"}, ...]

Fact grades (full / partial / missing / wrong) are set by the reviewer in a private grades file:
  {"facts": {"F01": "full", ...}}
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

GRADES = {"full", "partial", "missing", "wrong"}
MARKERS = {"none": "None", "n/a": "N/A", "gap": "GAP"}
MARK = re.compile(r"(?<![\w-])(None|N/A|GAP-\d+)(?![\w-])")


def key_fingerprint(path: Path) -> str:
    """Hash of the key file; recorded when a run starts and compared when it is scored (BEN-57)."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key_unchanged(record: dict, key: Path) -> bool:
    return bool(record.get("key_sha256")) and record["key_sha256"] == key_fingerprint(key)


def absence_scores(document: str, absent: list[dict]) -> dict:
    """Score each absent concern by omission, marker choice and evidence (BEN-39, BEN-63).

    pass: a line naming the concern carries the expected marker and some evidence or reason
    no-evidence: the right marker but nothing after it on that line
    wrong-marker: the concern is named with another marker or none
    miss: no line names the concern
    """
    lines = document.splitlines()
    results = {}
    for item in absent:
        terms = [term.lower() for term in item["terms"]]
        expected = MARKERS[item["marker"].lower()]
        hits = [line for line in lines if any(term in line.lower() for term in terms)]
        if not hits:
            results[item["id"]] = "miss"
            continue
        best = "wrong-marker"
        for line in hits:
            marks = MARK.findall(line)
            found = [("GAP" if mark.startswith("GAP-") else mark) for mark in marks]
            if expected not in found:
                continue
            rest = MARK.sub("", line)
            for term in terms:
                rest = re.sub(re.escape(term), "", rest, flags=re.I)
            evidence = re.sub(r"[|`*_\s:;,.()—-]+", " ", rest).strip()
            if len(evidence.split()) >= 2:
                best = "pass"
                break
            best = "no-evidence"
        results[item["id"]] = best
    return {"items": results, "passed": sum(value == "pass" for value in results.values()), "total": len(absent)}


def fact_verdict(grades: dict[str, str], facts: list[dict], target: int | None = None) -> dict:
    """Count graded facts; template-gap facts are listed apart and never count as misses (BEN-46, BEN-64)."""
    unknown = sorted(set(grades) - {fact["id"] for fact in facts})
    bad = sorted(fact_id for fact_id, grade in grades.items() if grade not in GRADES)
    if unknown or bad:
        raise ValueError(f"grades do not match the key: unknown={unknown} invalid={bad}")
    gaps = [fact["id"] for fact in facts if not fact.get("section")]
    mapped = [fact["id"] for fact in facts if fact.get("section")]
    counts = {grade: sum(grades.get(fact_id) == grade for fact_id in mapped) for grade in GRADES}
    counts["ungraded"] = sum(fact_id not in grades for fact_id in mapped)
    result = {"facts_total": len(facts), "mapped": len(mapped), "template_gaps": gaps, **counts}
    if target is not None:
        result.update(target=target, meets_target=counts["full"] >= target)
    return result


def compare_to_baseline(new: dict[str, dict], baseline: dict[str, dict]) -> dict[str, dict]:
    """Per-fixture verdicts, never pooled (BEN-70): full facts not below the baseline and no extra wrong statements."""
    verdicts = {}
    for fixture, result in new.items():
        base = baseline[fixture]
        verdicts[fixture] = {
            "full": result["full"], "baseline_full": base["full"],
            "wrong": result["wrong"], "baseline_wrong": base["wrong"],
            "meets": result["full"] >= base["full"] and result["wrong"] <= base["wrong"],
        }
    return verdicts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("document", type=Path, help="Generated document to score")
    parser.add_argument("--key", required=True, type=Path)
    parser.add_argument("--record", type=Path, help="Run record; scoring stops if the key changed after the run started")
    parser.add_argument("--grades", type=Path, help="Reviewer fact grades for this document")
    parser.add_argument("--target", type=int, help="Minimum fully covered mapped facts (R2 large architecture: 10)")
    args = parser.parse_args()
    key = json.loads(args.key.read_text())
    if args.record and not key_unchanged(json.loads(args.record.read_text()), args.key):
        print(json.dumps({"invalid": "key or fact mapping changed after the run started"}))
        return 2
    result = {"absences": absence_scores(args.document.read_text(), key.get("absent", []))}
    if args.grades:
        result["facts"] = fact_verdict(json.loads(args.grades.read_text())["facts"], key["facts"], args.target)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
