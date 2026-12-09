#!/usr/bin/env python3
"""Shared scoring for the doc-generation fix re-runs (Feature 08 FR-13, FR-17 R2).

Key file (private, JSON), fixed before the first agent run:
  facts:  [{"id": "F01", "text": "...", "section": "Build, Run & Test" | null,
            "tier": "core" | "detail", "rubric": {"full": "...", "partial": "..."}}, ...]
          a null section marks a template gap: reported apart, never counted as a miss (BEN-46)
          legacy facts may omit tier and rubric
  absent: [{"id": "A01", "terms": ["refund"], "aliases": ["reimbursements"], "stems": ["refund"],
            "marker": "None" | "N/A" | "GAP"}, ...]
          aliases and stems are optional; terms and aliases match whole words with common plurals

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
MARK_ROW = re.compile(r"(?<![\w-])(None|N/A|GAP-\d+)(?![\w-])", re.I)
PLAIN_ABSENCE = (
    r"\b(?:no\s+{concern}(?=\s*(?:[.,;:()]|$)|\s+(?:in this (?:project|repository)|(?:is|are) "
    r"(?:implemented|supported|present))\b)|{concern}\s+(?:(?:is|are)\s+)?"
    r"(?:absent|not present|not implemented|not supported)"
    r"|(?:does not|do not)\s+(?:provide|support|implement|include|use)\s+{concern})\b"
)
ABSENT_STATUS = re.compile(r"(?:absent|not present|not implemented|not supported)\b", re.I)
# A place that was checked: a path, a file name, or a code reference in backticks.
CHECKED_PLACE = re.compile(r"`[^`\n]+`|[\w.@-]+/[\w.@/-]*|\b[\w-]+\.[a-z]{1,5}\b")


def key_fingerprint(path: Path) -> str:
    """Hash of the key file; recorded when a run starts and compared when it is scored (BEN-57)."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key_unchanged(record: dict, key: Path) -> bool:
    return bool(record.get("key_sha256")) and record["key_sha256"] == key_fingerprint(key)


def key_change(records: list[dict], key: Path) -> str | None:
    """Why the key does not match the one fixed when the first attempt started, or None (BEN-57).

    Every attempt of the run is checked against the first attempt's fingerprint, so a key edited
    between attempts invalidates the later attempts too.
    """
    if not records:
        return "no run record given"
    first = min(records, key=lambda record: record.get("started_at") or "")
    if not first.get("key_sha256"):
        return "the first attempt's record has no key fingerprint"
    changed = [record.get("started_at") or "?" for record in records if record.get("key_sha256") != first["key_sha256"]]
    if changed:
        return "key changed between attempts (attempts started at " + ", ".join(changed) + ")"
    if not key_unchanged(first, key):
        return "key or fact mapping changed after the first attempt started"
    return None


def absence_blocks(document: str) -> list[tuple[str, str, bool]]:
    """Return each row or paragraph with its subject and candidate evidence."""
    document = re.sub(r"<!--.*?-->", "", document, flags=re.S)
    document = re.sub(r"^[ ]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ ]{0,3}\1[ \t]*$", "", document, flags=re.M | re.S)
    blocks = []
    paragraph = []
    for line in [*document.splitlines(), ""]:
        line = line.strip()
        if not line or re.match(r"^(?:#|\||[-*+]\s|\d+[.)]\s)", line):
            if paragraph:
                text = " ".join(paragraph)
                blocks.append((text, text, False))
                paragraph.clear()
        if line.startswith("|"):
            subject, _, evidence = line[1:].partition("|")
            blocks.append((subject, evidence, True))
        elif line and not line.startswith("#"):
            paragraph.append(line)
    return blocks


def concern_pattern(item: dict) -> re.Pattern:
    terms = [*item["terms"], *item.get("aliases", [])]
    patterns = []
    for term in terms:
        words = re.findall(r"\w+", term)
        if words:
            words = list(map(re.escape, words))
            if re.search(r"[^aeiou]y$", words[-1], re.I):
                words[-1] = words[-1][:-1] + "(?:y|ies)"
            elif not words[-1].lower().endswith("s"):
                words[-1] += "(?:es|s)?"
            elif len(words[-1]) > 2 and not words[-1].lower().endswith(("ss", "us", "is")):
                words[-1] += "?"
            patterns.append(r"[\W_]+".join(words))
    patterns.extend(re.escape(stem) + r"\w*" for stem in item.get("stems", []) if stem.strip())
    if not patterns:
        raise ValueError(f"absence {item['id']} needs a term, alias or stem")
    return re.compile(r"(?<!\w)(?:" + "|".join(patterns) + r")(?!\w)", re.I)


def absence_scores(document: str, absent: list[dict]) -> dict:
    """Score each absent concern by omission, marker choice and evidence (BEN-39, BEN-63).

    pass: a row or paragraph naming the concern states its absence and carries support: `None` needs a
        checked place (a path, file or code reference); `N/A` and `GAP` need a reason of two words or more
    no-evidence: the right marker or explicit absence without support in the same block
    wrong-marker: the concern is named with another marker or none
    miss: no row or paragraph names the concern
    """
    blocks = absence_blocks(document)
    results = {}
    for item in absent:
        concern = concern_pattern(item)
        plain_absence = re.compile(PLAIN_ABSENCE.format(concern=concern.pattern), re.I)
        expected = MARKERS[item["marker"].lower()]
        best = "miss"
        for subject, evidence, is_row in blocks:
            if not concern.search(subject):
                continue
            if best == "miss":
                best = "wrong-marker"
            mark_source = evidence.split("|", 1)[0] if is_row else evidence
            mark_re = MARK_ROW if is_row else MARK
            found = {MARKERS.get(mark.lower(), "GAP") for mark in mark_re.findall(mark_source)}
            wording = re.sub(r"[`*_]", "", mark_source).strip()
            explicit_none = ABSENT_STATUS.match(wording) if is_row else plain_absence.search(wording)
            if expected not in found and not (not found and expected == "None" and explicit_none):
                continue
            rest = mark_re.sub("", concern.sub("", evidence))
            rest = re.sub(r"`\s*`", "", rest)
            if expected == "None":
                supported = bool(CHECKED_PLACE.search(rest))
            else:
                supported = len(re.sub(r"[|`*_\s:;,.()—-]+", " ", rest).split()) >= 2
            if supported:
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
    groups = {"core": [], "detail": []}
    gaps = []
    for fact in facts:
        tier = fact.get("tier", "core")
        if not isinstance(tier, str) or tier not in groups:
            raise ValueError(f"invalid fact tier for {fact['id']}: {tier}")
        if "tier" in fact or "rubric" in fact:
            rubric = fact.get("rubric")
            if not isinstance(rubric, dict) or any(
                not isinstance(rubric.get(grade), str) or not rubric[grade].strip() for grade in ("full", "partial")
            ) or rubric["full"].strip() == rubric["partial"].strip():
                raise ValueError(f"fact {fact['id']} needs distinct full and partial criteria")
        if fact.get("section"):
            groups[tier].append(fact["id"])
        else:
            gaps.append(fact["id"])
    breakdown = {}
    for tier, ids in groups.items():
        counts = {grade: sum(grades.get(fact_id) == grade for fact_id in ids) for grade in sorted(GRADES)}
        breakdown[tier] = {"mapped": len(ids), **counts, "ungraded": sum(fact_id not in grades for fact_id in ids)}
    totals = {key: sum(group[key] for group in breakdown.values()) for key in breakdown["core"]}
    result = {"facts_total": len(facts), **totals, "template_gaps": gaps, "breakdown": breakdown}
    if target is not None:
        result.update(target=target, meets_target=breakdown["core"]["full"] >= target)
    return result


def compare_to_baseline(new: dict[str, dict], baseline: dict[str, dict]) -> dict[str, dict]:
    """Per-fixture verdicts, never pooled (BEN-70): full facts not below the baseline and no extra wrong statements."""
    if set(new) != set(baseline):
        raise ValueError(f"fixture sets differ: new={sorted(new)} baseline={sorted(baseline)}")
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
    parser.add_argument("--record", required=True, type=Path, nargs="+",
                        help="Every attempt's run record; scoring stops if the key changed after the first attempt started")
    parser.add_argument("--grades", type=Path, help="Reviewer fact grades for this document")
    parser.add_argument("--target", type=int, help="Minimum fully covered mapped core facts (R2 large architecture: 10)")
    args = parser.parse_args()
    key = json.loads(args.key.read_text())
    change = key_change([json.loads(path.read_text()) for path in args.record], args.key)
    if change:
        print(json.dumps({"invalid": change}))
        return 2
    result = {"absences": absence_scores(args.document.read_text(), key.get("absent", []))}
    if args.grades:
        result["facts"] = fact_verdict(json.loads(args.grades.read_text())["facts"], key["facts"], args.target)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
