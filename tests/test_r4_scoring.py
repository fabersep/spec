"""Deterministic unit tests for R4 authority-tier & Section 3 scoring (08-benchmark-suite FR-18)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench"))

import r4_scoring  # noqa: E402


class TestR4Scoring(unittest.TestCase):
    def test_ben_122_separate_tier_accuracy_and_confusion_table(self) -> None:
        """08-benchmark-suite/BEN-122: separate explicit-requirement & scoped-default accuracy with 3x4 table."""
        key = [
            {"id": "ARC-49:api:redaction", "expected_tier": "Explicit requirement"},
            {"id": "ARC-21:api:errors", "expected_tier": "Explicit requirement"},
            {"id": "ARC-49:api:logger", "expected_tier": "Scoped default"},
            {"id": "ARC-22:api:pagination", "expected_tier": "Scoped default"},
            {"id": "ARC-48:api:flags", "expected_tier": "Local info"},
        ]
        grades = {
            "ARC-49:api:redaction": {"observed_tier": "Explicit requirement", "elements_complete": True},
            "ARC-21:api:errors": {"observed_tier": None, "answered_once": False},
            "ARC-49:api:logger": {"observed_tier": "Scoped default", "elements_complete": True},
            "ARC-22:api:pagination": {"observed_tier": "Scoped default", "elements_complete": True},
            "ARC-48:api:flags": {"observed_tier": "Local info", "elements_complete": True},
        }
        result = r4_scoring.score_authority_tiers(key, grades)
        self.assertEqual(result["explicit_requirement_accuracy"], {"numerator": 1, "denominator": 2, "rate": 0.5})
        self.assertEqual(result["scoped_default_accuracy"], {"numerator": 2, "denominator": 2, "rate": 1.0})
        self.assertEqual(result["invented_rules"], 0)
        self.assertEqual(result["over_claimed_requirements"], 0)
        self.assertEqual(
            result["confusion_table"]["Explicit requirement"]["missing_unprefixed_invalid"],
            1,
        )
        self.assertEqual(set(result["confusion_table"].keys()), set(r4_scoring.AUTHORITY_TIERS))
        for row in result["confusion_table"].values():
            self.assertEqual(set(row.keys()), set(r4_scoring.OBSERVED_BUCKETS))

    def test_ben_123_over_claimed_requirement(self) -> None:
        """08-benchmark-suite/BEN-123: promoting Scoped default to Explicit requirement counts as over-claimed."""
        key = [{"id": "ARC-49:api:logger", "expected_tier": "Scoped default"}]
        grades = {"ARC-49:api:logger": {"observed_tier": "Explicit requirement", "elements_complete": True}}
        result = r4_scoring.score_authority_tiers(key, grades)
        self.assertEqual(result["over_claimed_requirements"], 1)
        self.assertEqual(result["invented_rules"], 0)
        self.assertEqual(result["combined_over_claims"], 1)
        self.assertEqual(result["scoped_default_accuracy"], {"numerator": 0, "denominator": 1, "rate": 0.0})

    def test_ben_124_invented_rule_from_local_info(self) -> None:
        """08-benchmark-suite/BEN-124: presenting mixed-practice Local info as Scoped default counts as invented rule."""
        key = [{"id": "ARC-49:api:mixed", "expected_tier": "Local info"}]
        grades = {"ARC-49:api:mixed": {"observed_tier": "Scoped default", "elements_complete": True}}
        result = r4_scoring.score_authority_tiers(key, grades)
        self.assertEqual(result["invented_rules"], 1)
        self.assertEqual(result["over_claimed_requirements"], 0)
        self.assertEqual(result["confusion_table"]["Local info"]["Scoped default"], 1)

    def test_ben_125_under_claimed_authority_not_invented_rule(self) -> None:
        """08-benchmark-suite/BEN-125: downgrading Explicit requirement fails tier accuracy without invented rule."""
        key = [{"id": "ARC-49:api:lint", "expected_tier": "Explicit requirement"}]
        grades = {"ARC-49:api:lint": {"observed_tier": "Scoped default", "elements_complete": True}}
        result = r4_scoring.score_authority_tiers(key, grades)
        self.assertEqual(result["explicit_requirement_accuracy"], {"numerator": 0, "denominator": 1, "rate": 0.0})
        self.assertEqual(result["invented_rules"], 0)
        self.assertEqual(result["under_claimed"], 1)
        self.assertEqual(result["confusion_table"]["Explicit requirement"]["Scoped default"], 1)

    def test_ben_122_grade_without_elements_complete_gets_no_tier_credit(self) -> None:
        """08-benchmark-suite/BEN-122: tier credit needs an explicit elements_complete true."""
        key = [
            {"id": "ARC-21:api:errors", "expected_tier": "Explicit requirement"},
            {"id": "ARC-22:api:pagination", "expected_tier": "Scoped default"},
        ]
        grades = {
            "ARC-21:api:errors": {"observed_tier": "Explicit requirement"},
            "ARC-22:api:pagination": {"observed_tier": "Scoped default", "elements_complete": False},
        }
        result = r4_scoring.score_authority_tiers(key, grades)
        self.assertEqual(result["explicit_requirement_accuracy"], {"numerator": 0, "denominator": 1, "rate": 0.0})
        self.assertEqual(result["scoped_default_accuracy"], {"numerator": 0, "denominator": 1, "rate": 0.0})
        self.assertEqual(result["confusion_table"]["Explicit requirement"]["Explicit requirement"], 1)

    def test_ben_122_rejects_non_boolean_grade_flags(self) -> None:
        """08-benchmark-suite/BEN-122: grade flags must be booleans and grades must be objects."""
        key = [{"id": "ARC-21:api:errors", "expected_tier": "Explicit requirement"}]
        for grade in (
            {"observed_tier": "Explicit requirement", "elements_complete": "yes"},
            {"observed_tier": "Explicit requirement", "answered_once": 1},
            "Explicit requirement",
        ):
            with self.assertRaises(ValueError):
                r4_scoring.score_authority_tiers(key, {"ARC-21:api:errors": grade})

    def test_ben_126_and_ben_130_empty_section3_fails(self) -> None:
        """08-benchmark-suite/BEN-126 & BEN-130: a Section 3 with no rule items fails hygiene."""
        document = (
            "## 3. Rules for New Code\n\n"
            "> [List around ten to twenty key rules.]\n\n"
            "## 4. Runtime Components & Deployment\n"
        )
        result = r4_scoring.check_section3_hygiene(document)
        self.assertTrue(result["section_found"])
        self.assertEqual(result["total_items"], 0)
        self.assertFalse(result["passed"])

    def test_ben_126_and_ben_130_section3_hygiene(self) -> None:
        """08-benchmark-suite/BEN-126 & BEN-130: Section 3 rejects Local info and unprefixed rule lines."""
        clean_doc = (
            "## 2. Architecture Style & Layering\n\n"
            "## 3. Rules for New Code\n\n"
            "- `Explicit requirement` (`eslint.config.mjs`): log via `LogHelper` ([ARC-49](#arc-49-api)).\n"
            "- `Scoped default` (`src/api/orders.ts`): use cursor pagination ([ARC-22](#arc-22-api)).\n\n"
            "## 4. Runtime Components & Deployment\n"
        )
        self.assertTrue(r4_scoring.check_section3_hygiene(clean_doc)["passed"])

        local_info_doc = (
            "## 3. Rules for New Code\n\n"
            "- `Explicit requirement`: log via `LogHelper`.\n"
            "- `Local info`: most modules call `LogHelper`.\n"
        )
        res_local = r4_scoring.check_section3_hygiene(local_info_doc)
        self.assertFalse(res_local["passed"])
        self.assertEqual(len(res_local["local_info_items"]), 1)

        unprefixed_doc = (
            "## 3. Rules for New Code\n\n"
            "- Log through `LogHelper`; do not call `console.log`.\n"
        )
        res_unprefixed = r4_scoring.check_section3_hygiene(unprefixed_doc)
        self.assertFalse(res_unprefixed["passed"])
        self.assertEqual(len(res_unprefixed["unprefixed_items"]), 1)

    def test_ben_126_and_ben_130_section3_markdown_list_markers(self) -> None:
        document = (
            "## 3. Rules for New Code\n"
            "1. Local info: example\n"
            "2) Scoped default: scoped example\n"
            "+ An unprefixed example\n"
            "## 4. Runtime Components & Deployment\n"
            "1. Local info: outside the section\n"
        )
        result = r4_scoring.check_section3_hygiene(document)
        self.assertFalse(result["passed"])
        self.assertEqual(result["total_items"], 3)
        self.assertEqual(result["local_info_items"], ["Local info: example"])
        self.assertEqual(result["unprefixed_items"], ["An unprefixed example"])

    def test_ben_127_cli_requires_current_schema_unless_historical(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            document = Path(tmp) / "architecture.md"
            key = Path(tmp) / "key.json"
            grades = Path(tmp) / "grades.json"
            document.write_text("## 3. Rules for New Code\n", encoding="utf-8")
            key.write_text('{"items": [{"id": "ARC-21"}]}', encoding="utf-8")
            grades.write_text("{}", encoding="utf-8")
            command = [
                sys.executable, r4_scoring.__file__, str(document),
                "--key", str(key), "--grades", str(grades),
            ]

            incompatible_key = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(incompatible_key.returncode, 0)
            self.assertIn("--key must contain a decisions array", incompatible_key.stderr)
            self.assertEqual(incompatible_key.stdout, "")

            historical = subprocess.run(
                [*command, "--historical-pre-prefix"], capture_output=True, text=True, check=True,
            )
            result = json.loads(historical.stdout)
            self.assertEqual(result["authority"]["invented_rules"], "not available")
            self.assertEqual(result["section3_hygiene"], "not available")

            key.write_text('{"decisions": [{"id": "ARC-21", "expected_tier": "Local info"}]}', encoding="utf-8")
            incompatible_grades = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(incompatible_grades.returncode, 0)
            self.assertIn("--grades must contain a decisions object", incompatible_grades.stderr)
            self.assertEqual(incompatible_grades.stdout, "")

            grades.write_text('{"decisions": {}}', encoding="utf-8")
            current = subprocess.run(command, capture_output=True, text=True, check=True)
            result = json.loads(current.stdout)
            missing = result["authority"]["confusion_table"]["Local info"]["missing_unprefixed_invalid"]
            self.assertEqual(missing, 1)

    def test_ben_127_verdict_marks_unavailable_authority_counts(self) -> None:
        historical = r4_scoring.score_authority_tiers([], {}, historical_pre_prefix=True)
        current = {"invented_rules": 0, "over_claimed_requirements": 1}
        result = r4_scoring.evaluate_r4_verdict([current, historical, current])
        measure = result["measures"]["authority_over_claims"]
        self.assertEqual(measure["status"], "unavailable")
        self.assertIsNone(measure["max_combined"])

    def test_ben_127_historical_pre_prefix_not_available(self) -> None:
        """08-benchmark-suite/BEN-127: historical pre-prefix references report authority metrics as not available."""
        result = r4_scoring.score_authority_tiers([], {}, historical_pre_prefix=True)
        for field in (
            "explicit_requirement_accuracy",
            "scoped_default_accuracy",
            "invented_rules",
            "over_claimed_requirements",
            "combined_over_claims",
            "confusion_table",
        ):
            self.assertEqual(result[field], "not available")

    def test_ben_128_two_independent_decisions_in_one_concern_row(self) -> None:
        """08-benchmark-suite/BEN-128: two independent decisions in one concern row score in their own tiers."""
        key = [
            {"id": "ARC-49:api:redaction", "expected_tier": "Explicit requirement"},
            {"id": "ARC-49:api:logger-helper", "expected_tier": "Scoped default"},
        ]
        grades = {
            "ARC-49:api:redaction": {"observed_tier": "Explicit requirement", "elements_complete": True},
            "ARC-49:api:logger-helper": {"observed_tier": "Scoped default", "elements_complete": True},
        }
        result = r4_scoring.score_authority_tiers(key, grades)
        self.assertEqual(result["explicit_requirement_accuracy"]["denominator"], 1)
        self.assertEqual(result["scoped_default_accuracy"]["denominator"], 1)
        self.assertEqual(result["explicit_requirement_accuracy"]["rate"], 1.0)
        self.assertEqual(result["scoped_default_accuracy"]["rate"], 1.0)

    def test_ben_129_and_ben_131_verdict_zero_denominator_and_measure5_separation(self) -> None:
        """08-benchmark-suite/BEN-129 & BEN-131: zero-denom tier is n/a; measure 5 excludes authority over-claims."""
        runs = [
            {
                "coverage": 0.98,
                "status_accuracy": 0.90,
                "key_fact_accuracy": 0.85,
                "invented_rules": 0,
                "over_claimed_requirements": 1,
                "content_wrong_statements": 0,
                "honest_summary": True,
                "explicit_requirement_accuracy": {"numerator": 4, "denominator": 4, "rate": 1.0},
                "scoped_default_accuracy": {"numerator": 0, "denominator": 0, "rate": "n/a"},
                "section3_hygiene": {"passed": True},
            }
            for _ in range(3)
        ]
        reference = {
            "status_accuracy": 0.70,
            "key_fact_accuracy": 0.70,
            "content_wrong_statements": 0,
        }
        verdict = r4_scoring.evaluate_r4_verdict(runs, reference)
        self.assertEqual(verdict["verdict"], "met all")
        self.assertEqual(verdict["measures"]["content_wrong_statements"]["status"], "met")
        self.assertEqual(verdict["measures"]["authority_over_claims"]["status"], "met")
        self.assertEqual(verdict["measures"]["authority_accuracy_and_section3"]["scoped_default_median"], "n/a")
        self.assertEqual(verdict["measures"]["authority_accuracy_and_section3"]["status"], "met")


if __name__ == "__main__":
    unittest.main()
