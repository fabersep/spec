import argparse
import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))

import orientation_bench as bench


class OrientationBenchmarkTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()

    def fixture(self):
        repo = self.root / "fixture"
        repo.mkdir()
        (repo / "docs").mkdir()
        (repo / bench.PRD).write_text("Fixture Master PRD\n")
        (repo / "AGENTS.md").write_text("Common rules\n")
        bench.git(repo, "init", "-q", "-b", "main", "--template=")
        self.commit(repo)
        return repo

    @staticmethod
    def commit(repo):
        bench.git(repo, "add", "-A")
        bench.git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                  "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture")

    def test_clone_only_changes_presence_of_master_prd(self):
        fixture = self.fixture()
        args = argparse.Namespace(fixture=fixture)
        arm_a, arm_b = self.root / "a", self.root / "b"
        bench.prepare_clone(args, arm_a, "A")
        bench.prepare_clone(args, arm_b, "B")
        self.assertFalse((arm_a / bench.PRD).exists())
        self.assertEqual((arm_b / bench.PRD).read_text(), (fixture / bench.PRD).read_text())
        self.assertEqual((arm_a / "AGENTS.md").read_text(), (arm_b / "AGENTS.md").read_text())
        self.assertEqual(bench.git(arm_a, "rev-list", "--all", "--count").strip(), "1")
        self.assertEqual(bench.git(arm_b, "remote").strip(), "")
        (fixture / "AGENTS.md").write_text("<!-- faber-spec:pins:start -->\n")
        self.commit(fixture)
        with self.assertRaisesRegex(bench.PreflightError, "already contains"):
            bench.prepare_clone(args, self.root / "conflicting", "B")

    def test_hidden_key_is_detected_even_if_removed_from_head(self):
        repo = self.fixture()
        bench.verify_key_history(repo, "private-marker", ["private-key.json"])
        key = repo / "docs/private-key.json"
        key.write_text("private-marker\n")
        self.commit(repo)
        key.unlink()
        self.commit(repo)
        with self.assertRaisesRegex(bench.PreflightError, "docs/private-key.json"):
            bench.verify_key_history(repo, "private-marker", ["private-key.json"])

    def test_test_runner_reports_empty_and_unusable_results_as_errors(self):
        args = argparse.Namespace(cli="codex", executable="codex")
        self.assertEqual(bench.run_tests(args, self.root, self.root, [])["error"], "no test files")
        command = subprocess.CompletedProcess(["node"], 1, "", "could not start")
        with patch.object(bench.subprocess, "run", return_value=command):
            result = bench.run_tests(args, self.root, self.root, ["test.ts"])
        self.assertFalse(result["ok"])
        self.assertIn("no usable results", result["error"])

    def test_collision_in_grading_path_is_a_failed_score(self):
        (self.root / "tests").write_text("replacement")
        result = bench.score_core(None, self.root, self.root, "T0", {})
        self.assertFalse(result["ok"])
        self.assertIn("replaced the grading path", result["error"])

    def test_tool_host_failure_invalidates_completed_model_turn(self):
        metrics = {"status": "SUCCESS", "denied": False}
        self.assertEqual(bench.classify_attempt(metrics, "", 0, []), ("valid", ""))
        error = "failed to spawn code-mode host /tmp/codex-code-mode-host: host executable was not found"
        self.assertEqual(bench.classify_attempt(metrics, error, 0, []), ("invalid", "tool-host-start-failed"))

    def test_full_run_gate_retry_quota_resume_and_budget(self):
        args = argparse.Namespace(out=self.root, confirm_full=True, budget=18, retries=2)
        tasks = [{"id": "T0"}, {"id": "T1"}]
        calls = []
        outcomes = iter([("invalid", 4), ("valid", 7), ("quota", 0), ("valid", 8),
                         ("valid", 10), ("valid", 10)])

        def simulate(_args, case, arm, _tests, _raw):
            calls.append((case["id"], arm))
            validity, tokens = next(outcomes)
            return {"case": case["id"], "arm": arm, "validity": validity, "reason": "",
                    "total_tokens": tokens, "tokens_unknown": validity == "quota",
                    "cache_read_tokens": 1_000}

        with patch.object(bench, "run_attempt", side_effect=simulate), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(bench.PreflightError, "valid pilot"):
                bench.execute(args, tasks, {}, {})
            args.confirm_full = False
            self.assertEqual(bench.execute(args, tasks, {}, {}), 5)
            self.assertEqual(bench.execute(args, tasks, {}, {}), 0)
            args.confirm_full = True
            self.assertEqual(bench.execute(args, tasks, {}, {}), 4)
            args.budget = 39
            self.assertEqual(bench.execute(args, tasks, {}, {}), 0)
        self.assertEqual(calls, [("T0", "A"), ("T0", "A"), ("T0", "B"), ("T0", "B"), ("T1", "A"), ("T1", "B")])

    def test_unknown_usage_stops_retries_and_resumes(self):
        args = argparse.Namespace(out=self.root, confirm_full=False, budget=100, retries=2)
        row = {"case": "T0", "arm": "A", "validity": "invalid", "reason": "timeout",
               "total_tokens": 0, "tokens_unknown": True}
        with patch.object(bench, "run_attempt", return_value=row) as attempt, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(bench.execute(args, [{"id": "T0"}], {}, {}), 4)
            self.assertEqual(bench.execute(args, [{"id": "T0"}], {}, {}), 4)
        attempt.assert_called_once()


if __name__ == "__main__":
    unittest.main()
