"""Named Codex settings and synthetic live usage scenarios for Feature 08."""

import argparse
from contextlib import ExitStack, redirect_stderr
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from test_context_bench import make_fixture

import arch_bench
import codex_usage
import codex_usage_probe
import prd_bench
import run_matrix
from codex_usage import LiveRun, Usage, tokens
from doc_bench_settings import resolve_setting


def usage(gross, cached=0, output=0, reasoning=0):
    return dict(input_tokens=gross, cached_input_tokens=cached, output_tokens=output,
                reasoning_output_tokens=reasoning)


def event(total, last=None):
    return {"type": "event_msg", "payload": {"type": "token_count", "info": {
        "total_token_usage": total, "last_token_usage": last,
    }}}


COMPLETE = {"type": "event_msg", "payload": {"type": "task_complete"}}


class HarnessTests(unittest.TestCase):
    def run_harness(self, harness, setting=None, direct=False, fail_preflight=False):
        with tempfile.TemporaryDirectory() as scratch, ExitStack() as stack:
            root = Path(scratch)
            fixture = make_fixture(root)
            directory = root / "attempt"
            directory.mkdir()
            args = argparse.Namespace(
                fixture=fixture, cli="codex", case="medium", setting=setting,
                model="arbitrary-model" if direct else None, effort="xhigh" if direct else None,
                ceiling=400_000, timeout=100, frozen_key_sha256="frozen",
            )
            resolve_setting(argparse.ArgumentParser(), args)
            args.key = root / "key.json"
            args.key.write_text("{}")
            live = LiveRun(args.ceiling)
            call = usage(1024, 768, 50, 10)
            live.read([event(call, call), COMPLETE], 0, Mock())
            agent = stack.enter_context(patch.object(harness, "run_live", return_value=(
                json.dumps({"type": "turn.completed", "usage": usage(9999)}) + "\n",
                "", 0, False, live.metrics(),
            )))

            def clone(*pos, **_kwargs):
                repo = pos[-1]
                output = repo / (harness.ARCH if harness == arch_bench else harness.PRD)
                output.parent.mkdir(parents=True)
                output.write_text("# Fixture document\n")

            for name, options in {
                "make_home": {"return_value": root},
                "frozen_fingerprint": {"return_value": "frozen"},
                "LockedKey": {},
                "prepare_clone": {"side_effect": clone},
                "preflight": {},
                "processes_in": {"return_value": []},
                "git": {"return_value": ""},
                "mechanical": {"return_value": {}},
            }.items():
                stack.enter_context(patch.object(harness, name, **options))
            if harness == prd_bench:
                stack.enter_context(patch.object(harness, "configure_home"))
            if fail_preflight:
                stack.enter_context(patch.object(codex_usage_probe, "run_live", return_value=(
                    "", "", 0, True, {"total_tokens": 20, "ceiling_interrupted_live": False},
                )))
                probe = stack.enter_context(patch.object(
                    harness, "probe_live_usage", side_effect=lambda cli: codex_usage_probe.check_probe(cli, root, 1),
                ))
            else:
                probe = stack.enter_context(patch.object(harness, "probe_live_usage"))
            arguments = (args.key, root) if harness == arch_bench else (harness.run_identity(args),)
            if fail_preflight:
                with self.assertRaisesRegex(harness.PreflightError, "per-call usage cannot be read during a run"):
                    harness.run_attempt(args, directory, *arguments, "prompt", "template")
                agent.assert_not_called()
                self.assertEqual(list(directory.iterdir()), [])
                probe.assert_called_once_with("codex")
                return None
            record = harness.run_attempt(args, directory, *arguments, "prompt", "template")
            command = agent.call_args.args[0]
            self.assertEqual(command[command.index("-m") + 1], args.model)
            self.assertIn(f"model_reasoning_effort={args.effort}", command)
            self.assertEqual(record["total_tokens"], 306)
            self.assertEqual(record["reasoning_output_tokens"], 10)
            self.assertEqual(record["validity"], "valid")
            return tuple(record[field] for field in ("setting", "model", "effort"))

    def test_ben_97_architecture_records_resolved_setting(self):
        self.assertEqual(self.run_harness(arch_bench, "sol-medium"), ("sol-medium", "gpt-6.2-sol", "medium"))

    def test_ben_111_master_prd_records_resolved_setting(self):
        self.assertEqual(self.run_harness(prd_bench, "luna-medium"), ("luna-medium", "gpt-6-luna", "medium"))

    def test_ben_98_unknown_setting_lists_names_before_start(self):
        for harness in (arch_bench, prd_bench):
            argv = ["bench", "--case", "medium", "--fixture", "/fixture", "--key", "/key",
                    "--out", "/output", "--setting", "sol-high", "--cli", "codex"]
            stderr = io.StringIO()
            with patch.object(sys, "argv", argv), redirect_stderr(stderr), patch.object(harness, "benchmark") as run:
                with self.assertRaises(SystemExit) as err:
                    harness.main()
                self.assertEqual(err.exception.code, 2)
                self.assertIn("Known settings: luna-medium, sol-medium", stderr.getvalue())
                run.assert_not_called()

    def test_ben_99_direct_model_and_effort_are_kept(self):
        for harness in (arch_bench, prd_bench):
            self.assertEqual(self.run_harness(harness, direct=True), ("direct", "arbitrary-model", "xhigh"))

    def test_ben_119_usage_only_after_exit_prevents_the_run(self):
        self.run_harness(arch_bench, "luna-medium", fail_preflight=True)


class UsageTests(unittest.TestCase):
    def test_ben_88_post_call_stop_records_ceiling_and_overshoot(self):
        monitor = LiveRun(400_000)
        stop = Mock()
        a, b = usage(210_000, 10_000, 1_000), usage(215_000, 10_000, 4_000)
        both = {key: a[key] + b[key] for key in a}
        monitor.read([event(a, a), event(a, a)], 0, stop)
        stop.assert_not_called()
        monitor.read([event(both, b)], 1, stop)
        stop.assert_called_once_with()
        self.assertEqual(monitor.metrics()["total_tokens"], 410_000)
        self.assertEqual(monitor.metrics()["token_overshoot"], 10_000)
        self.assertEqual(arch_bench.doc_validity({}, "", 1, [], True, False), ("ceiling", "token-ceiling"))

    def test_ben_102_cumulative_usage_subtracts_the_pre_run_baseline(self):
        ledger = Usage(baseline=tokens(usage(55_000, 5_000)))
        monitor = LiveRun(400_000, ledger)
        monitor.read([event(usage(86_000, 6_000)), event(usage(100_000, 7_000, 2_000, 250)), COMPLETE], 0, Mock())
        record = monitor.metrics()
        self.assertEqual(record["total_tokens"], 45_000)
        self.assertEqual(record["cache_read_tokens"], 2_000)
        self.assertEqual(record["reasoning_output_tokens"], 250)
        self.assertEqual(record["usage_source"], "cumulative-delta")

    def test_partial_lines_and_paired_token_events_are_counted_once(self):
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "rollout-example.jsonl"
            values = usage(50, 25, 20, 10)
            call = {"type": "token_usage_record", "payload": {
                "response_id": "first", "usage": values, "thread_token_usage": values,
            }}
            rollout = codex_usage.Rollout(path.parent)
            monitor = LiveRun(100)
            path.write_text(json.dumps(call) + "\n" + json.dumps(event(values, values))[:10])
            monitor.read(rollout.events(), 0, Mock())
            with path.open("a") as dest:
                dest.write(json.dumps(event(values, values))[10:] + "\n")
            monitor.read(rollout.events(), 1, Mock())
            self.assertEqual(monitor.metrics()["total_tokens"], 45)
            self.assertEqual(monitor.metrics()["usage_source"], "per-call")


class MatrixTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.out = Path(scratch.name)
        self.args = argparse.Namespace(
            out=self.out, trials=3, confirm_pilot=True, harness="arch", ceiling=400_000, timeout=420,
            fixture=[("medium", "/fixture/medium", "/keys/medium/key.json"),
                     ("large", "/fixture/large", "/keys/large/key.json")],
            setting=["luna-medium", "sol-medium"], setting_budget=None,
        )
        self.plan = run_matrix.plan_matrix(self.args, argparse.ArgumentParser())
        self.calls = []
        self.results = {}

    def execute(self, setting, fixture, directory):
        case = fixture["case"]
        self.calls.append((setting, case, directory.parent.name, directory.name))
        return {"case": case, "validity": "valid", "total_tokens": 10, "wall_seconds": 2,
                **self.results.get(len(self.calls), {})}

    def run_matrix(self):
        with patch("builtins.print"):
            return run_matrix.Matrix(self.args, self.plan, self.execute).run()

    def summary(self, setting, case):
        return json.loads((self.out / setting / f"{case}-summary.json").read_text())

    def test_ben_100_matrix_finishes_all_six_trials_before_next_setting(self):
        self.assertEqual(self.plan["setting_budget"], 7_200_000)
        self.assertEqual(self.run_matrix(), 0)
        self.assertEqual([call[0] for call in self.calls], ["luna-medium"] * 6 + ["sol-medium"] * 6)
        expected = [("medium", f"trial-{n}") for n in range(1, 4)] + [
            ("large", f"trial-{n}") for n in range(1, 4)]
        self.assertEqual([call[1:3] for call in self.calls], expected * 2)

    def test_ben_89_invalid_retries_and_finished_ceiling_precede_next_setting(self):
        self.results[4] = {"validity": "ceiling"}
        self.results[5] = {"validity": "invalid"}
        self.assertEqual(self.run_matrix(), 0)
        self.assertEqual([call[0] for call in self.calls], ["luna-medium"] * 7 + ["sol-medium"] * 6)
        self.assertEqual([call[2:] for call in self.calls[3:7]], [
            ("trial-1", "attempt-1"), ("trial-2", "attempt-1"),
            ("trial-2", "attempt-2"), ("trial-3", "attempt-1"),
        ])

    def test_ben_112_summary_per_setting_and_fixture(self):
        self.results[2] = {"total_tokens": 22, "home": "/private/home", "key_sha256": "hidden"}
        self.assertEqual(self.run_matrix(), 0)
        self.assertEqual(len(list(self.out.rglob("*-summary.json"))), 4)
        report = self.summary("luna-medium", "medium")
        self.assertEqual(len(report["runs"]), 3)
        self.assertEqual(report["counts"], {"valid": 3, "invalid": 0, "ceiling": 0, "quota": 0})
        self.assertEqual(report["statistics"]["total_tokens"], {"median": 10, "spread": 12})
        self.assertNotIn("/private/home", json.dumps(report))
        self.assertNotIn("hidden", json.dumps(report))

    def test_ben_101_budget_stop_marks_partial_and_advances_to_next_setting(self):
        self.plan["setting_budget"] = 40
        for index in range(5, 11):
            self.results[index] = {"total_tokens": 1}
        self.assertEqual(self.run_matrix(), 4)
        self.assertEqual([call[0] for call in self.calls], ["luna-medium"] * 4 + ["sol-medium"] * 6)
        for case in ("medium", "large"):
            self.assertTrue(self.summary("luna-medium", case)["partial"])
            self.assertFalse(self.summary("sol-medium", case)["partial"])

    def test_ben_120_late_usage_increases_overshoot_and_setting_spend(self):
        stop = Mock()
        live = LiveRun(400_000)
        live.read([event(usage(410_000))], 10, stop)
        self.assertFalse(live.collected())
        live.read([event(usage(425_000), usage(15_000))], 11, stop)
        self.assertTrue(live.collected())
        stop.assert_called_once()
        self.results[4] = {"validity": "ceiling", **live.metrics()}
        self.plan["setting_budget"] = 425_029
        self.assertEqual(self.run_matrix(), 4)
        summary = self.summary("luna-medium", "large")
        self.assertEqual(summary["runs"][0]["total_tokens"], 425_000)
        self.assertEqual(summary["runs"][0]["token_overshoot"], 25_000)
        self.assertEqual(summary["setting_tokens_used"], 425_030)

    def test_ben_121_missing_late_usage_is_a_lower_bound_and_next_run_starts(self):
        live = LiveRun(400_000)
        process = Mock()
        process.poll.return_value = None
        rollout = Mock()
        rollout.events.side_effect = [[event(usage(410_000))], [], []]
        with patch.object(codex_usage.time, "monotonic", side_effect=[10, 10, 309.99, 310]), \
                patch.object(codex_usage.time, "sleep") as sleep, \
                patch.object(codex_usage, "signal_run", return_value=True) as signal:
            self.assertFalse(codex_usage.monitor(process, rollout, live, timeout=1))
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual([call.args for call in signal.call_args_list], [
            (process, codex_usage.signal.SIGINT), (process, codex_usage.signal.SIGKILL),
        ])
        self.results[4] = {"validity": "ceiling", **live.metrics()}
        self.assertEqual(self.run_matrix(), 0)
        summary = self.summary("luna-medium", "large")
        self.assertEqual(summary["counts"]["ceiling"], 1)
        self.assertTrue(summary["usage_incomplete"])
        self.assertTrue(summary["runs"][0]["usage_incomplete"])
        self.assertEqual(summary["runs"][0]["total_tokens"], 410_000)
        self.assertEqual(summary["runs"][1]["repetition"], 2)

    def test_pilot_can_be_reviewed_and_resumed_without_counting_it_twice(self):
        self.args.confirm_pilot = False
        self.assertEqual(self.run_matrix(), 6)
        self.assertEqual(len(self.calls), 1)
        self.args.confirm_pilot = True
        self.assertEqual(self.run_matrix(), 0)
        self.assertEqual(len(self.calls), 12)
