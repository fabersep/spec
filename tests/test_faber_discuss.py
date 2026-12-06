import json
import sys
import unittest
from pathlib import Path
from unittest import mock

SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "faber-discuss"
sys.path.insert(0, str(SKILL_DIR))

import discuss_log  # noqa: E402
import discuss_round  # noqa: E402


class TestDiscussRound(unittest.TestCase):
    def test_resolve_cli_and_cheapest_test_models(self) -> None:
        self.assertEqual(discuss_round.resolve_cli_and_model("agy", None, "", test=True), ("agy", "gemini-4-hydrogen-low"))
        self.assertEqual(discuss_round.resolve_cli_and_model("claude", None, "", test=True), ("claude", "haiku"))
        with self.assertRaises(ValueError):
            discuss_round.resolve_cli_and_model("agy", "gemini-4-neon-medium", "", test=True)
        with self.assertRaises(ValueError):
            discuss_round.resolve_cli_and_model("claude", "opus", "", test=True)

    def test_infer_cli_distinguishes_backends(self) -> None:
        self.assertEqual(discuss_round.infer_cli("gemini-4-neon-medium"), "agy")
        self.assertEqual(discuss_round.infer_cli("claude-opus-5-5-medium"), "agy")
        self.assertEqual(discuss_round.infer_cli("opus"), "claude")
        self.assertEqual(discuss_round.infer_cli("haiku"), "claude")
        self.assertEqual(discuss_round.infer_cli("claude-sonnet-4-6"), "claude")

    def test_build_command_readonly_flags(self) -> None:
        agy_cmd, agy_stdin = discuss_round.build_command(
            cli="agy",
            model="gemini-4-hydrogen-low",
            prompt="hello",
            timeout=120,
            add_dirs=["/tmp/other"],
            conversation="conv-1",
            effort="",
        )
        self.assertIsNone(agy_stdin)
        self.assertIn("--conversation", agy_cmd)
        self.assertIn("conv-1", agy_cmd)
        self.assertIn("--add-dir", agy_cmd)
        self.assertIn("write_file(*)", agy_cmd[agy_cmd.index("--settings") + 1])

        claude_cmd, claude_stdin = discuss_round.build_command(
            cli="claude",
            model="haiku",
            prompt="hello",
            timeout=120,
            add_dirs=["/tmp/other"],
            conversation="sess-1",
            effort="low",
        )
        self.assertEqual(claude_stdin, "hello")
        self.assertIn("--resume", claude_cmd)
        self.assertIn("sess-1", claude_cmd)
        self.assertIn("Read,Glob,Grep", claude_cmd)
        self.assertIn("--disallowedTools", claude_cmd)
        self.assertIn("plan", claude_cmd)

    def test_round_usage_handles_agy_cumulative_vs_claude_per_turn(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp)
            (ledger / "p1-r1-reply.json").write_text(
                json.dumps(
                    {
                        "cli": "agy",
                        "conversation_id": "c1",
                        "usage": {"input_tokens": 100, "output_tokens": 20, "cache_read_tokens": 50, "total_tokens": 120},
                    }
                )
            )
            (ledger / "p1-r2-reply.json").write_text(
                json.dumps(
                    {
                        "cli": "agy",
                        "conversation_id": "c1",
                        "usage": {"input_tokens": 140, "output_tokens": 35, "cache_read_tokens": 200, "total_tokens": 175},
                    }
                )
            )
            (ledger / "p2-r1-reply.json").write_text(
                json.dumps(
                    {
                        "cli": "claude",
                        "conversation_id": "s1",
                        "usage_cumulative": False,
                        "usage": {"input_tokens": 80, "output_tokens": 15, "cache_read_tokens": 10, "total_tokens": 95},
                    }
                )
            )
            usage = dict(discuss_round.round_usage(ledger))
            self.assertEqual(usage["p1-r1"]["total_tokens"], 120)
            self.assertEqual(usage["p1-r2"]["total_tokens"], 55)
            self.assertEqual(usage["p1-r2"]["cache_read_tokens"], 150)
            self.assertEqual(usage["p2-r1"]["total_tokens"], 95)

    def test_parse_and_extract_custom_verdicts(self) -> None:
        self.assertEqual(discuss_round.parse_verdicts(None), ("CONTINUE", "DONE"))
        self.assertEqual(
            discuss_round.parse_verdicts("APPROVE, REQUEST_CHANGES, NEEDS_DECISION"),
            ("APPROVE", "REQUEST_CHANGES", "NEEDS_DECISION"),
        )
        with self.assertRaises(ValueError):
            discuss_round.parse_verdicts(" , ")

        text = "No defects found.\nVERDICT: APPROVE\n"
        self.assertEqual(discuss_round.extract_verdicts(text), [])
        self.assertEqual(
            discuss_round.extract_verdicts(text, ("APPROVE", "REQUEST_CHANGES", "NEEDS_DECISION")),
            ["APPROVE"],
        )

    def test_main_cwd_and_clean_approve_with_zero_findings(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "ledger"
            worktree = root / "worktree"
            ledger.mkdir()
            worktree.mkdir()
            (ledger / "p1-r1-prompt.md").write_text("Review PR diff.")

            fake_stdout = json.dumps(
                {
                    "session_id": "sess-pr-1",
                    "result": "Checked all five axes. Everything matches the spec.\nVERDICT: APPROVE",
                    "num_turns": 2,
                    "usage": {"input_tokens": 120, "output_tokens": 30},
                    "is_error": False,
                }
            )
            fake_done = mock.Mock(stdout=fake_stdout, stderr="", returncode=0)

            with mock.patch("discuss_round.subprocess.run", return_value=fake_done) as run_mock:
                code = discuss_round.main(
                    [
                        str(ledger),
                        "p1-r1",
                        "--cli",
                        "claude",
                        "--test",
                        "--cwd",
                        str(worktree),
                        "--add-dir",
                        str(ledger),
                        "--verdicts",
                        "APPROVE,REQUEST_CHANGES,NEEDS_DECISION",
                    ]
                )

            self.assertEqual(code, 0)
            run_mock.assert_called_once()
            self.assertEqual(run_mock.call_args.kwargs["cwd"], str(worktree.resolve()))
            row = json.loads((ledger / "rounds.jsonl").read_text().strip())
            self.assertEqual(row["verdict"], "APPROVE")
            self.assertEqual(row["findings"], [])
            self.assertEqual(row["cwd"], str(worktree.resolve()))
            self.assertEqual(row["model"], "haiku")

    def test_main_rejects_missing_cwd_without_running_cli(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger"
            ledger.mkdir()
            (ledger / "p1-r1-prompt.md").write_text("Prompt")
            missing = Path(tmp) / "does-not-exist"

            with mock.patch("discuss_round.subprocess.run") as run_mock:
                code = discuss_round.main([str(ledger), "p1-r1", "--cli", "claude", "--test", "--cwd", str(missing)])

            self.assertEqual(code, 2)
            run_mock.assert_not_called()

    def test_main_missing_cli_returns_exit_code_2(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger"
            ledger.mkdir()
            (ledger / "p1-r1-prompt.md").write_text("Prompt")

            with mock.patch("discuss_round.subprocess.run", side_effect=FileNotFoundError("not found")):
                code = discuss_round.main([str(ledger), "p1-r1", "--cli", "claude", "--test"])

            self.assertEqual(code, 2)
            row = json.loads((ledger / "rounds.jsonl").read_text().strip())
            self.assertEqual(row["exit_code"], 2)

    def test_main_resolves_relative_add_dir_when_cwd_is_set(self) -> None:
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            caller_dir = root / "caller"
            rel_ledger = caller_dir / "rel-ledger"
            worktree = root / "worktree"
            rel_ledger.mkdir(parents=True)
            worktree.mkdir()
            (rel_ledger / "p1-r1-prompt.md").write_text("Review PR diff.")

            fake_stdout = json.dumps(
                {
                    "session_id": "sess-pr-2",
                    "result": "VERDICT: APPROVE",
                    "num_turns": 1,
                    "usage": {"input_tokens": 50, "output_tokens": 10},
                    "is_error": False,
                }
            )
            fake_done = mock.Mock(stdout=fake_stdout, stderr="", returncode=0)

            old_cwd = os.getcwd()
            try:
                os.chdir(caller_dir)
                with mock.patch("discuss_round.subprocess.run", return_value=fake_done) as run_mock:
                    code = discuss_round.main(
                        [
                            "rel-ledger",
                            "p1-r1",
                            "--cli",
                            "claude",
                            "--test",
                            "--cwd",
                            str(worktree),
                            "--add-dir",
                            "rel-ledger",
                            "--verdicts",
                            "APPROVE,REQUEST_CHANGES,NEEDS_DECISION",
                        ]
                    )
            finally:
                os.chdir(old_cwd)

            self.assertEqual(code, 0)
            cmd = run_mock.call_args.args[0]
            add_dir_value = cmd[cmd.index("--add-dir") + 1]
            self.assertEqual(add_dir_value, str(rel_ledger.resolve()))
            row = json.loads((rel_ledger / "rounds.jsonl").read_text().strip())
            self.assertEqual(row["add_dir"], [str(rel_ledger.resolve())])


class TestDiscussLog(unittest.TestCase):
    def test_parse_findings_and_stats(self) -> None:
        import tempfile

        text = "F-1 [BLOCKER] [OPEN]: Missing guard.\nF-2 [MINOR] [CLOSED]: Typo.\nOQ-1: Decide price.\nVERDICT: CONTINUE\n"
        parsed = discuss_log.parse_findings(text)
        self.assertEqual(len(parsed), 2)
        self.assertEqual(parsed[0], {"id": "F-1", "severity": "BLOCKER", "status": "OPEN"})

        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp)
            discuss_log.cmd_init(
                mock.Mock(
                    ledger=str(ledger),
                    topic="demo",
                    scenario="demo",
                    author_model="gemini-4-neon-medium",
                    author_effort="medium",
                    reviewer_cli="claude",
                    reviewer_model="haiku",
                    budget=100000,
                    rounds=3,
                    phase="both",
                    repo=[],
                    author_context=None,
                    plan_5h=None,
                )
            )
            (ledger / "p1-r1-prompt.md").write_text("Brief")
            (ledger / "p1-r1-reply.md").write_text(text)
            (ledger / "rounds.jsonl").write_text(
                json.dumps(
                    {
                        "tag": "p1-r1",
                        "cli": "claude",
                        "model": "haiku",
                        "gap_minutes": None,
                        "usage": {"input_tokens": 50, "cache_read_tokens": 0, "output_tokens": 25, "total_tokens": 75},
                        "findings": parsed,
                        "verdict": "CONTINUE",
                    }
                )
                + "\n"
            )
            discuss_log.cmd_rule(
                mock.Mock(ledger=str(ledger), round="p1-r1", id="F-1", by="author", ruling="ACCEPT", reason="valid", note="ok")
            )
            discuss_log.cmd_end(
                mock.Mock(ledger=str(ledger), reason="done", author_tokens=None, author_context=None, plan_5h=None)
            )
            report = discuss_log.stats(ledger)
            self.assertIn("reviewer claude/haiku", report)
            self.assertIn("Findings: 2 (BLOCKER 1, MINOR 1)", report)
            self.assertIn("Findings with no ruling: F-2", report)
            self.assertIn("Owner questions raised: 1", report)


class TestCodexReviewer(unittest.TestCase):
    EVENTS = "\n".join(
        json.dumps(e)
        for e in (
            {"type": "thread.started", "thread_id": "th-1"},
            {"type": "turn.started"},
            {"type": "item.completed", "item": {"type": "command_execution", "command": "rg x"}},
            {"type": "item.completed", "item": {"type": "agent_message", "text": "F-1 ok\nVERDICT: DONE"}},
            {"type": "turn.completed", "usage": {"input_tokens": 1000, "cached_input_tokens": 600,
                                                 "output_tokens": 50, "reasoning_output_tokens": 20}},
        )
    ) + "\nnot json\n"

    def test_ac16_readonly_command(self) -> None:
        cmd, stdin = discuss_round.build_command(
            cli="codex", model="gpt-6-sol", prompt="hello", timeout=120,
            add_dirs=["/tmp/other"], conversation="", effort="",
        )
        self.assertEqual(stdin, "hello")
        self.assertEqual(cmd[:2], ["codex", "exec"])
        self.assertIn('sandbox_mode="read-only"', cmd)
        self.assertIn('approval_policy="never"', cmd)
        self.assertIn("model_reasoning_effort=medium", cmd)
        self.assertEqual(cmd[cmd.index("-m") + 1], "gpt-6-sol")
        self.assertIn("--json", cmd)
        self.assertEqual(cmd[-1], "-")
        for banned in ("--ephemeral", "--dangerously-bypass-approvals-and-sandbox", "danger-full-access", "resume"):
            self.assertNotIn(banned, cmd)

    def test_ac17_resume(self) -> None:
        cmd, _ = discuss_round.build_command(
            cli="codex", model="gpt-6-luna", prompt="p", timeout=120,
            add_dirs=[], conversation="th-1", effort="low",
        )
        self.assertEqual(cmd[:4], ["codex", "exec", "resume", "th-1"])
        self.assertIn('sandbox_mode="read-only"', cmd)
        self.assertEqual(cmd[-1], "-")

    def test_ac18_events_normalized(self) -> None:
        reply = discuss_round.normalize_reply("codex", discuss_round.parse_codex_events(self.EVENTS), "")
        self.assertEqual(reply["status"], "SUCCESS")
        self.assertEqual(reply["conversation_id"], "th-1")
        self.assertEqual(reply["response"], "F-1 ok\nVERDICT: DONE")
        self.assertEqual(reply["usage"], {"input_tokens": 400, "output_tokens": 50, "thinking_tokens": 20,
                                          "cache_read_tokens": 600, "total_tokens": 450})
        self.assertFalse(reply["usage_cumulative"])

    def test_ac18_errors_stop(self) -> None:
        events = json.dumps({"type": "thread.started", "thread_id": "th-2"}) + "\n" + json.dumps(
            {"type": "turn.failed", "error": {"message": "You've hit your usage limit."}})
        reply = discuss_round.normalize_reply("codex", discuss_round.parse_codex_events(events), "")
        self.assertEqual(reply["status"], "ERROR")
        self.assertTrue(discuss_round.STOP_WORDS.search(reply["error"]))

    def test_ac19_guard_and_inference(self) -> None:
        self.assertEqual(discuss_round.infer_cli("gpt-6-sol"), "codex")
        self.assertEqual(discuss_round.infer_cli("gpt-oss-120b-medium"), "agy")
        self.assertEqual(discuss_round.resolve_cli_and_model(None, "gpt-6-sol", "", test=False), ("codex", "gpt-6-sol"))
        self.assertEqual(discuss_round.resolve_cli_and_model("codex", None, "", test=True), ("codex", "gpt-6-luna"))
        self.assertEqual(discuss_round.resolve_cli_and_model("codex", None, "", test=False), ("codex", "gpt-6-sol"))
        with self.assertRaises(ValueError):
            discuss_round.resolve_cli_and_model("codex", "gpt-6-sol", "", test=True)
        with self.assertRaises(ValueError):
            discuss_round.resolve_cli_and_model("codex", None, "max", test=False)


if __name__ == "__main__":
    unittest.main()
