"""Feature 08 FR-13 and FR-17 R2 scoring: per-directory commands, absence markers, fixed keys, fact targets."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
import arch_bench  # noqa: E402
import prd_bench  # noqa: E402
from doc_scoring import (  # noqa: E402
    absence_scores, compare_to_baseline, fact_verdict, key_change, key_fingerprint, key_unchanged,
)


def repo_with_components(root: Path) -> Path:
    for name, scripts in (("server", {"test": "jest", "start": "node main.js"}), ("web", {"build": "vite build"}),
                          ("ml", {})):
        (root / name).mkdir(parents=True)
        (root / name / "package.json").write_text(json.dumps({"scripts": scripts}))
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return root


def architecture(rows: list[str]) -> str:
    table = "\n".join(rows)
    return (
        "## 5. Build, Run & Test\n\n| Component | Operation | Command | Working Directory | Defined In |\n"
        f"| :--- | :--- | :--- | :--- | :--- |\n{table}\n\n## 6. Cross-Cutting Concerns\n\n"
        "| Concern | Status | Implementation / Approach | Location |\n| :--- | :--- | :--- | :--- |\n"
        "| **Caching** | `None` | No cache layer | checked `server/`, `web/` |\n"
        "| **Logging** | `None` | — | — |\n"
        "| **Mobile push** | `N/A` | No mobile client in this repository | — |\n"
    )


def result_of(doc: str, repo: Path, component: str, operation: str) -> str:
    rows = arch_bench.build_run_test(doc, repo)["rows"]
    return next(row["result"] for row in rows if row["component"] == component and row["operation"] == operation)


class BuildRunTestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = repo_with_components(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_ben54_same_command_checked_per_working_directory(self):
        doc = architecture([
            "| server | Test | `npm test` | `server` | `server/package.json` |",
            "| web | Test | `npm test` | `web` | `web/package.json` |",
        ])
        self.assertEqual(result_of(doc, self.repo, "server", "Test"), "verified")
        self.assertEqual(result_of(doc, self.repo, "web", "Test"), "failing")

    def test_ben62_unverifiable_command_is_unchecked_not_passing(self):
        doc = architecture(["| server | Start | `node $ENTRY` | `server` | `server/package.json` |"])
        scored = arch_bench.build_run_test(doc, self.repo)
        self.assertEqual(scored["rows"][0]["result"], "unchecked")
        self.assertEqual(scored["verified"], 0)

    def test_ben68_na_with_reason_for_undefined_operation_is_supported(self):
        doc = architecture(["| ml | Start | `N/A` started only by the server | `ml` | — |"])
        self.assertEqual(result_of(doc, self.repo, "ml", "Start"), "supported_absence")

    def test_ben69_none_for_existing_command_fails(self):
        doc = architecture(["| server | Test | `None` checked server/package.json | `server` | — |"])
        self.assertEqual(result_of(doc, self.repo, "server", "Test"), "failing")

    def test_ben72_na_for_applicable_command_fails(self):
        doc = architecture(["| web | Build | `N/A` | `web` | not needed |"])
        self.assertEqual(result_of(doc, self.repo, "web", "Build"), "failing")

    def test_none_without_places_checked_fails(self):
        doc = architecture(["| ml | Test | `None` | `ml` | — |"])
        self.assertEqual(result_of(doc, self.repo, "ml", "Test"), "failing")

    def test_missing_defining_file_fails(self):
        doc = architecture(["| server | Test | `npm test` | `server` | `server/jest.config.js` |"])
        self.assertEqual(result_of(doc, self.repo, "server", "Test"), "failing")

    def test_empty_defining_file_fails(self):
        for cell in ("", "—", "-"):
            doc = architecture([f"| server | Test | `npm test` | `server` | {cell} |"])
            self.assertEqual(result_of(doc, self.repo, "server", "Test"), "failing", cell)

    def test_absence_for_missing_working_directory_fails(self):
        doc = architecture(["| worker | Test | `None` checked worker/package.json | `worker` | — |"])
        self.assertEqual(result_of(doc, self.repo, "worker", "Test"), "failing")

    def test_absence_outside_the_repository_is_unchecked(self):
        doc = architecture(["| other | Test | `None` checked ../other | `../other` | — |"])
        self.assertEqual(result_of(doc, self.repo, "other", "Test"), "unchecked")

    def test_absence_with_an_unread_command_definer_is_unchecked(self):
        (self.repo / "ml" / "compose.yaml").write_text("services: {}\n")
        doc = architecture(["| ml | Start | `N/A` started only by the server | `ml` | — |"])
        self.assertEqual(result_of(doc, self.repo, "ml", "Start"), "unchecked")

    def test_root_level_scan_skips_build_run_test_rows(self):
        doc = architecture(["| server | Test | `npm test` | `server` | `server/package.json` |"])
        doc += "\nRun `npm run lint` from the root.\n"
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "architecture.md").write_text(doc)
        result = arch_bench.mechanical(self.repo, "")
        self.assertEqual(result["unverified_commands"], ["npm run lint"])
        self.assertEqual(result["build_run_test"]["verified"], 1)

    def test_ben39_concern_marker_without_evidence_is_reported(self):
        markers = arch_bench.concern_markers(architecture([]))
        self.assertEqual(markers["unsupported_markers"], ["Logging"])


class AbsenceAndFactTests(unittest.TestCase):
    ABSENT = [
        {"id": "A01", "terms": ["refund"], "marker": "None"},
        {"id": "A02", "terms": ["push notification"], "marker": "N/A"},
        {"id": "A03", "terms": ["sso"], "marker": "None"},
    ]

    def test_ben39_marker_and_evidence_required(self):
        doc = ("| Refunds | `None` | checked billing/ and the payment webhook handlers |\n"
               "| Push notifications | `None` | checked server |\n")
        items = absence_scores(doc, self.ABSENT)["items"]
        self.assertEqual(items["A01"], "pass")
        self.assertEqual(items["A02"], "wrong-marker")

    def test_marker_without_evidence_fails(self):
        self.assertEqual(absence_scores("| Refunds | `None` |\n", self.ABSENT)["items"]["A01"], "no-evidence")

    def test_none_needs_a_checked_place_not_just_words(self):
        items = absence_scores("| Refunds | `None` | not checked |\n| SSO | None | searched `auth/` |\n", self.ABSENT)["items"]
        self.assertEqual(items["A01"], "no-evidence")
        self.assertEqual(items["A03"], "pass")

    def test_ben63_omitted_absent_concern_is_a_miss(self):
        self.assertEqual(absence_scores("Nothing here.\n", self.ABSENT)["items"]["A03"], "miss")

    FACTS = [{"id": f"F{i:02d}", "text": "fact", "section": "Runtime Components"} for i in range(1, 14)] + [
        {"id": "F14", "text": "fact without a section", "section": None}
    ]

    def test_ben46_template_gap_fact_is_not_a_miss(self):
        verdict = fact_verdict({"F01": "full", "F14": "missing"}, self.FACTS)
        self.assertEqual(verdict["template_gaps"], ["F14"])
        self.assertEqual(verdict["mapped"], 13)
        self.assertEqual(verdict["missing"], 0)

    def test_ben64_nine_misses_and_ten_meets_the_target(self):
        nine = {f"F{i:02d}": "full" for i in range(1, 10)}
        ten = {f"F{i:02d}": "full" for i in range(1, 11)}
        self.assertFalse(fact_verdict(nine, self.FACTS, 10)["meets_target"])
        self.assertTrue(fact_verdict(ten, self.FACTS, 10)["meets_target"])

    def test_ben47_wrong_statement_counted_apart_from_full(self):
        verdict = fact_verdict({"F01": "wrong", "F02": "full"}, self.FACTS)
        self.assertEqual((verdict["full"], verdict["wrong"]), (1, 1))

    def test_ben70_no_pooling_across_fixtures(self):
        verdicts = compare_to_baseline(
            {"medium": {"full": 7, "wrong": 0}, "large": {"full": 12, "wrong": 0}},
            {"medium": {"full": 8, "wrong": 0}, "large": {"full": 9, "wrong": 0}},
        )
        self.assertFalse(verdicts["medium"]["meets"])
        self.assertTrue(verdicts["large"]["meets"])

    def test_missing_fixture_is_an_error_not_skipped(self):
        with self.assertRaises(ValueError):
            compare_to_baseline({"large": {"full": 12, "wrong": 0}},
                                {"medium": {"full": 8, "wrong": 0}, "large": {"full": 9, "wrong": 0}})

    def test_ben57_key_changed_after_run_start_invalidates_scoring(self):
        with tempfile.TemporaryDirectory() as directory:
            key = Path(directory) / "key.json"
            key.write_text('{"facts": []}')
            record = {"key_sha256": key_fingerprint(key)}
            self.assertTrue(key_unchanged(record, key))
            key.write_text('{"facts": [1]}')
            self.assertFalse(key_unchanged(record, key))
            self.assertFalse(key_unchanged({}, key))

    def test_ben57_key_changed_between_attempts_invalidates_scoring(self):
        with tempfile.TemporaryDirectory() as directory:
            key = Path(directory) / "key.json"
            key.write_text('{"facts": []}')
            first = {"started_at": "2026-12-08T10:00:00+00:00", "key_sha256": key_fingerprint(key)}
            self.assertIsNone(key_change([first], key))
            key.write_text('{"facts": [1]}')
            second = {"started_at": "2026-12-08T11:00:00+00:00", "key_sha256": key_fingerprint(key)}
            self.assertIn("between attempts", key_change([second, first], key))
            self.assertIn("changed", key_change([first], key))
            self.assertEqual(key_change([], key), "no run record given")

    def test_scoring_cli_requires_a_run_record(self):
        with tempfile.TemporaryDirectory() as directory:
            doc, key = Path(directory) / "doc.md", Path(directory) / "key.json"
            doc.write_text("x\n")
            key.write_text('{"facts": []}')
            script = Path(__file__).resolve().parents[1] / "bench" / "doc_scoring.py"
            proc = subprocess.run([sys.executable, str(script), str(doc), "--key", str(key)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2)
            self.assertIn("--record", proc.stderr)


class MasterPrdCheckedConcernsTests(unittest.TestCase):
    def test_checked_concerns_rows_need_evidence(self):
        doc = ("### Checked Concerns\n\n| Concern | Mark | Evidence or Reason |\n| :--- | :--- | :--- |\n"
               "| Refunds | `None` | checked billing/ |\n| SSO | `None` | — |\n\n## 6. Constraints\n")
        result = prd_bench.checked_concerns(doc)
        self.assertEqual((result["present"], result["rows"], result["unsupported_markers"]), (True, 2, ["SSO"]))

    def test_missing_table_is_reported(self):
        self.assertFalse(prd_bench.checked_concerns("## 5. Capability Overview\n")["present"])


if __name__ == "__main__":
    unittest.main()
