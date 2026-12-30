"""The shared budget, log and reviewer rounds of the faber-discuss runner."""

import argparse
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "faber-discuss"))

import discuss_log  # noqa: E402
import discuss_round  # noqa: E402
import ledger_safety  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from isolated_home import isolate_home  # noqa: E402

TOKEN = "ghp_" + "Z" * 36


def setUpModule() -> None:
    isolate_home(unittest.addModuleCleanup)


def quiet(func, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = func(*args)
    return code, out.getvalue() + err.getvalue()


class TestSharedBudget(unittest.TestCase):
    def ledger_with(self, tmp: str, totals: list[int]) -> Path:
        ledger = Path(tmp)
        rows = [
            {"tag": tag, "usage": {"total_tokens": total}}
            for tag, total in zip(("p1-r1", "p2-r1", "p3-r1", "p3-r2"), totals)
        ]
        (ledger / "rounds.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        return ledger

    def test_AC29_budget_counts_review_debate_and_verification_together(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = self.ledger_with(tmp, [60000, 30000])
            fits, spent, estimate = discuss_log.budget_check(ledger, 100000)
            self.assertEqual((fits, spent, estimate), (False, 90000, 30000))
            code, out = quiet(discuss_log.cmd_budget, argparse.Namespace(ledger=tmp, budget=100000))
            self.assertEqual(code, 1)
            self.assertIn("spent 90000 of 100000", out)

    def test_AC19_round_within_budget_is_allowed_and_over_budget_is_not(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = self.ledger_with(tmp, [40000, 10000])
            self.assertTrue(discuss_log.budget_check(ledger, 60000)[0])
            self.assertFalse(discuss_log.budget_check(ledger, 59999)[0])


class TestLoggerExtensions(unittest.TestCase):
    def test_FR07_logger_accepts_review_fix_phase_zero_progress_and_stalemate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            argv = [
                ["init", tmp, "--topic", "pr-42", "--author-model", "opus", "--reviewer-model", "none",
                 "--phase", "review-fix"],
                ["rule", tmp, "p2-r2", "F-1", "--ruling", "STALEMATE", "--reason", "owner-decides"],
                ["end", tmp, "--reason", "zero-progress"],
            ]
            for args in argv:
                with mock.patch.object(sys, "argv", ["discuss_log.py", *args]):
                    self.assertEqual(quiet(discuss_log.main)[0], 0)
            run = json.loads((Path(tmp) / "run.json").read_text())
            self.assertEqual((run["phase"], run["end_reason"]), ("review-fix", "zero-progress"))
            self.assertIn("STALEMATE 1", discuss_log.stats(Path(tmp)))

    def test_FR07_redact_masks_every_saved_ledger_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp)
            (ledger / "p1-r1-prompt.md").write_text(f"diff: +token = '{TOKEN}'\n")
            (ledger / "p1-r1-reply.md").write_text(f"F-1 [MAJOR] [OPEN] hardcoded {TOKEN}\nVERDICT: REQUEST_CHANGES\n")
            (ledger / "rulings.jsonl").write_text(json.dumps({"id": "F-1", "note": TOKEN}) + "\n")
            (ledger / "snapshots").mkdir()
            (ledger / "snapshots" / "key.md").write_text(
                "-----BEGIN RSA PRIVATE KEY-----\nMIIabc\n-----END RSA PRIVATE KEY-----\n"
            )
            with mock.patch.object(sys, "argv", ["discuss_log.py", "redact", tmp]):
                code, out = quiet(discuss_log.main)
            self.assertEqual(code, 0)
            for path in ledger.rglob("*"):
                if path.is_file():
                    self.assertNotIn(TOKEN, path.read_text())
                    self.assertNotIn("MIIabc", path.read_text())
            json.loads((ledger / "rulings.jsonl").read_text())
            self.assertIn("masked", out)

    def test_redaction_keeps_ordinary_text(self) -> None:
        for text in ("uncached_tokens: 123456789", "token: integer", "VERDICT: APPROVE", "F-1 [MAJOR]"):
            self.assertEqual(discuss_log.redact_text(text), (text, 0))
        masked, count = discuss_log.redact_text("Authorization: Bearer abcdefghijklmnopqrstuvwx")
        self.assertEqual((masked, count), ("Authorization: Bearer [REDACTED:bearer]", 1))
        self.assertEqual(discuss_log.redact_text(masked), (masked, 0))


def fake_claude(result: str, session: str = "sess-1", is_error: bool = False):
    stdout = json.dumps(
        {"session_id": session, "result": result, "num_turns": 1,
         "usage": {"input_tokens": 100, "output_tokens": 20}, "is_error": is_error}
    )
    return mock.Mock(stdout=stdout, stderr="", returncode=0)


class TestReviewerRounds(unittest.TestCase):
    def run_round(self, ledger: Path, tag: str, reply, *extra: str) -> int:
        with mock.patch("discuss_round.subprocess.run", return_value=reply):
            code, _ = quiet(discuss_round.main, [str(ledger), tag, "--cli", "claude", "--test", "--caller", "pr-review",
                                                 *extra])
        return code

    def test_AC26_secret_quoted_by_the_reviewer_is_masked_when_saved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp)
            ledger_safety.prepare(ledger, "pr-review", new_run=False)
            (ledger / "p1-r1-prompt.md").write_text("Review.")
            reply = fake_claude(f"F-1 [BLOCKER] hardcoded {TOKEN}\nVERDICT: REQUEST_CHANGES")
            code = self.run_round(ledger, "p1-r1", reply, "--verdicts", "APPROVE,REQUEST_CHANGES,NEEDS_DECISION")
            self.assertEqual(code, 0)
            for name in ("p1-r1-reply.md", "p1-r1-reply.json"):
                self.assertNotIn(TOKEN, (ledger / name).read_text())
            json.loads((ledger / "p1-r1-reply.json").read_text())

    def test_AC34_a_malformed_reply_is_retried_and_both_attempts_are_logged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp)
            ledger_safety.prepare(ledger, "pr-review", new_run=False)
            (ledger / "p2-r1-prompt.md").write_text("Disputed F-2.")
            self.assertEqual(self.run_round(ledger, "p2-r1", fake_claude("I looked at it.")), 4)
            (ledger / "p2-r1-prompt.md").write_text("Disputed F-2. Answer format: F-n lines, then VERDICT.")
            self.assertEqual(self.run_round(ledger, "p2-r1", fake_claude("F-2 [MAJOR] [CLOSED]\nVERDICT: DONE")), 0)
            rows = [json.loads(line) for line in (ledger / "rounds.jsonl").read_text().splitlines()]
            self.assertEqual([r["tag"] for r in rows], ["p2-r1", "p2-r1"])
            self.assertEqual([r["exit_code"] for r in rows], [4, 0])

    def test_AC24_quota_error_stops_with_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp)
            ledger_safety.prepare(ledger, "pr-review", new_run=False)
            (ledger / "p2-r1-prompt.md").write_text("Disputed F-2.")
            reply = fake_claude("Quota exceeded: resource exhausted", is_error=True)
            self.assertEqual(self.run_round(ledger, "p2-r1", reply), 2)

    def test_AC25_new_conversation_is_reported_and_recorded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp)
            ledger_safety.prepare(ledger, "pr-review", new_run=False)
            (ledger / "p3-r1-prompt.md").write_text("Verify cycle 1.")
            reply = fake_claude("F-1 [MAJOR] [CLOSED]\nVERDICT: APPROVE", session="sess-new")
            code = self.run_round(
                ledger, "p3-r1", reply, "--conversation", "sess-old",
                "--verdicts", "APPROVE,REQUEST_CHANGES,NEEDS_DECISION",
            )
            self.assertEqual(code, 5)
            row = json.loads((ledger / "rounds.jsonl").read_text())
            self.assertEqual((row["conversation_requested"], row["conversation_id"]), ("sess-old", "sess-new"))


if __name__ == "__main__":
    unittest.main()
