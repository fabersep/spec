"""Regression checks for the Feature 08 paired architecture benchmark."""

from argparse import Namespace
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_context_bench import make_fixture

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench"))

import large_repo_arch_bench as bench  # noqa: E402
from large_repo_arch_bench import account_usage, nested_tool_denied, prepare_clone, git  # noqa: E402


class LargeRepoArchitectureTests(unittest.TestCase):
    def test_treatment_is_in_the_only_commit(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            fixture = make_fixture(root)
            git(fixture, "rm", "docs/architecture.md")
            git(fixture, "-c", "user.name=Benchmark", "-c", "user.email=benchmark@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-qm", "Remove prior architecture")
            a = root / "a"
            b = root / "b"
            a_tree = prepare_clone(fixture, a)
            b_tree = prepare_clone(fixture, b, architecture=b"# Verified guide\n")
            self.assertEqual(a_tree, b_tree)
            self.assertFalse((a / "docs/architecture.md").exists())
            self.assertEqual(git(b, "show", "HEAD:docs/architecture.md"), "# Verified guide\n")
            self.assertEqual(git(b, "rev-list", "--all", "--reflog", "--count").strip(), "1")

    def test_nested_denial_requires_a_tool_error(self):
        def payload(exit_code):
            return [{"type": "custom_tool_call_output", "output": [
                {"type": "input_text", "text": json.dumps({
                    "exit_code": exit_code, "output": "Operation not permitted",
                })},
            ]}]

        self.assertTrue(nested_tool_denied(payload(1)))
        self.assertFalse(nested_tool_denied(payload(0)))

    def test_partial_usage_counts_known_uncached_tokens_and_pauses(self):
        usage = {"input_tokens": 42, "cached_input_tokens": 34, "output_tokens": 5}
        events = [{"type": "token_count", "info": {"total_token_usage": usage}}]
        metrics = {}
        self.assertFalse(account_usage(metrics, '{"type":"turn.started"}', events))
        self.assertEqual(metrics["total_tokens"], 13)
        self.assertTrue(account_usage(metrics, '{"type":"turn.completed"}', events))


class BenchmarkGatesTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        root = Path(area.name)
        self.args = Namespace(key=root / "key.json", out=root / "raw", phase="full",
                              confirm_full=True, token_budget=50, cli="codex", model="test-model", effort="low")
        self.cases = [{"id": f"case-{i}", "prompt": f"Request {i}"} for i in range(6)]
        self.architecture = b"Verified treatment"
        validation = patch.object(bench, "validate_inputs", return_value=(
            {"commit": "fixture", "cases": self.cases}, self.architecture,
        ))
        validation.start()
        self.addCleanup(validation.stop)
        self.runner = patch.object(bench, "record_run")
        self.record_run = self.runner.start()
        self.addCleanup(self.runner.stop)

    def store(self, index, arm, attempt, **overrides):
        case = self.cases[index]
        record = {
            "arm": arm, "case": case["id"], "phase": "pilot" if index == 0 else "full",
            "validity": "valid", "cli": self.args.cli, "model": self.args.model, "effort": self.args.effort,
            "fixture_commit": "fixture", "total_tokens": 5, "token_budget": 20 if index == 0 else 50,
            "architecture_sha256": bench.digest(self.architecture) if arm == "B" else None,
            "prompt_sha256": bench.digest((case["prompt"] + bench.PROMPT_TAIL).encode()),
        }
        record.update(overrides)
        directory = self.args.out / case["id"] / arm / f"attempt-{attempt}"
        directory.mkdir(parents=True)
        (directory / "record.json").write_text(json.dumps(record))
        return directory

    def test_full_requires_confirmation_and_matching_pilot(self):
        self.store(0, "A", 1)
        with self.assertRaisesRegex(bench.PreflightError, "valid paired pilot"):
            bench.run_locked(self.args)
        record = self.store(0, "B", 1, architecture_sha256="mismatched") / "record.json"
        with self.assertRaisesRegex(bench.PreflightError, "valid paired pilot"):
            bench.run_locked(self.args)
        data = json.loads(record.read_text())
        data["architecture_sha256"] = bench.digest(self.architecture)
        record.write_text(json.dumps(data))
        self.args.confirm_full = False
        with self.assertRaisesRegex(bench.PreflightError, "explicit confirmation"):
            bench.run_locked(self.args)
        self.record_run.assert_not_called()

    def test_budget_stop_and_phase_budget_are_enforced(self):
        self.store(0, "A", 1)
        self.store(0, "B", 1)
        self.store(1, "A", 1, total_tokens=40)
        with self.assertRaisesRegex(bench.PreflightError, "budget exhausted"):
            bench.run_locked(self.args)
        self.args.token_budget = 51
        with self.assertRaisesRegex(bench.PreflightError, "approved token budget differs"):
            bench.run_locked(self.args)
        self.record_run.assert_not_called()

    def test_only_two_retries_even_for_zero_usage(self):
        self.store(0, "A", 1)
        self.store(0, "B", 1)
        for attempt in range(1, 4):
            self.store(1, "A", attempt, total_tokens=0, validity="invalid")
        with self.assertRaisesRegex(bench.PreflightError, "exhausted its two retries"):
            bench.run_locked(self.args)
        self.record_run.assert_not_called()

    def test_started_attempt_without_a_record_blocks_resume(self):
        directory = self.args.out / "case-0/A/attempt-1"
        directory.mkdir(parents=True)
        (directory / "started").write_text("started")
        with self.assertRaisesRegex(bench.PreflightError, "reconcile token usage"):
            bench.run_locked(self.args)
        self.record_run.assert_not_called()
