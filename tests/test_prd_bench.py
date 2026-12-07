"""Regression checks for the Feature 08 master PRD benchmark."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from argparse import Namespace
from unittest.mock import patch

from test_context_bench import make_fixture

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench"))

import prd_bench as bench  # noqa: E402

TEMPLATE = (ROOT / "templates/master-prd.md").read_text()
DRAFT = """---
id: project.master_prd
type: master_prd
status: draft
last_updated: 2026-12-07
---

# Sample — Master Product Requirements Document (PRD)
""" + "\n".join(line for line in TEMPLATE.splitlines() if line.startswith("## ") and line[3].isdigit())


class MasterPrdBenchmarkTests(unittest.TestCase):
    def test_ben37_reports_sections_numbering_placeholders_and_metric_candidates(self):
        draft = DRAFT.replace("## 8.", "- **NG-01:** Payment collection.\n- **NG-02:** A user interface.\n\n## 8.")
        draft = draft.replace(
            "## 9.", "| Metric ID | Objective | Target / Signal | Measurement Method |\n"
            "| KPI-01 | Precision | 99% | Checks |\n\n## 9.",
        )
        report = bench.mechanical(draft + "\n- **GAP-01:** [TODO]\n- No identifier\n", TEMPLATE)
        self.assertTrue(report["title"])
        self.assertTrue(all(report["frontmatter"].values()))
        self.assertEqual(sum(report["sections"].values()), 9)
        self.assertTrue(report["sections_in_order"])
        self.assertTrue(report["non_goals"]["sequential"])
        self.assertFalse(report["gaps"]["sequential"])
        self.assertEqual(report["placeholders"], ["[TODO]"])
        self.assertEqual(report["metric_review_candidates"], ["| KPI-01 | Precision | 99% | Checks |"])

    def test_ben37_fenced_headings_do_not_count(self):
        heading = "## 2. Problem Statement & Value Pillars"
        draft = DRAFT.replace(heading, f"```text\n{heading}\n```")
        self.assertFalse(bench.mechanical(draft, TEMPLATE)["sections"]["2"])

    def test_ben01_brownfield_clone_keeps_architecture_but_drops_old_prd_and_instructions(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            fixture = make_fixture(root, {".faber-atlas/index": "atlas", "src/AGENTS.md": "instructions"})
            clone = root / "clone"
            bench.prepare_clone(fixture, clone)
            self.assertTrue((clone / "docs/architecture.md").is_file())
            self.assertTrue((clone / "docs/features/02-subs/prd.md").is_file())
            self.assertFalse((clone / bench.PRD).exists())
            self.assertFalse(list(clone.rglob("AGENTS.md")))
            self.assertFalse((clone / ".faber-atlas").exists())
            self.assertEqual(bench.git(clone, "rev-list", "--all", "--count").strip(), "1")
            self.assertEqual(bench.git(clone, "remote"), "")

    def test_ben08_answer_key_sentinel_in_source_history_stops_preflight(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            key_path = root / "test-key.json"
            fixture = make_fixture(root, {"source.txt": "PRIVATE-SENTINEL"})
            key_path.write_text(json.dumps({
                "commit": bench.git(fixture, "rev-parse", "HEAD").strip(),
                "sentinel": "PRIVATE-SENTINEL",
                "facts": ["fact"] * 10,
                "absent": ["absent"] * 2,
            }))
            with self.assertRaisesRegex(bench.PreflightError, "appears in fixture history"):
                bench.check_key_history(fixture, key_path)

    def test_ben29_budget_stops_next_run_and_ignores_cache_reads(self):
        with tempfile.TemporaryDirectory() as scratch:
            args = Namespace(out=Path(scratch), case="medium", budget=30)
            attempts = [
                {"validity": "invalid", "invalid_reason": "timeout", "total_tokens": 10,
                 "cache_read_tokens": 500},
                {"validity": "invalid", "invalid_reason": "timeout", "total_tokens": 20,
                 "cache_read_tokens": 500},
            ]
            identity = {"case": "medium", "fixture_commit": "test"}
            with patch.object(bench, "run_attempt", side_effect=attempts) as runner:
                self.assertEqual(bench.run_case(args, identity, "", ""), 4)
            self.assertEqual(runner.call_count, 2)
            records = sorted(args.out.glob("medium/attempt-*/record.json"))
            self.assertEqual(len(records), 2)
            self.assertTrue(json.loads(records[-1].read_text())["budget_reached"])

    def test_ben29_unreported_usage_pauses_instead_of_charging_zero(self):
        with tempfile.TemporaryDirectory() as scratch:
            args = Namespace(out=Path(scratch), case="medium", budget=30)
            identity = {"case": "medium", "fixture_commit": "test"}
            unknown = {**identity, "validity": "invalid", "invalid_reason": "timeout",
                       "total_tokens": 0, "tokens_unknown": True}
            with patch.object(bench, "run_attempt", return_value=unknown) as runner:
                self.assertEqual(bench.run_case(args, identity, "", ""), 4)
                self.assertEqual(bench.run_case(args, identity, "", ""), 4)
            self.assertEqual(runner.call_count, 1)

    def test_ben30_quota_pause_resumes_without_using_an_invalid_retry(self):
        with tempfile.TemporaryDirectory() as scratch:
            args = Namespace(out=Path(scratch), case="medium", budget=30)
            identity = {"case": "medium", "fixture_commit": "test"}
            quota = {**identity, "validity": "quota", "invalid_reason": "quota-or-rate-limit",
                     "total_tokens": 0, "tokens_unknown": True}
            valid = {**identity, "validity": "valid", "invalid_reason": "", "total_tokens": 10}
            with patch.object(bench, "run_attempt", side_effect=[quota, valid]) as runner:
                self.assertEqual(bench.run_case(args, identity, "", ""), 5)
                self.assertEqual(bench.run_case(args, identity, "", ""), 0)
            self.assertEqual(runner.call_count, 2)
            stages = sorted(args.out.glob("medium/attempt-*/record.json"))
            self.assertEqual([json.loads(path.read_text())["validity"] for path in stages], ["quota", "valid"])

    def test_ben25_large_case_requires_a_valid_medium_pilot(self):
        with tempfile.TemporaryDirectory() as scratch:
            args = Namespace(out=Path(scratch), case="large", budget=30)
            identity = {"case": "large", "fixture_commit": "test"}
            with self.assertRaisesRegex(bench.PreflightError, "valid medium pilot"):
                bench.run_case(args, identity, "", "")
