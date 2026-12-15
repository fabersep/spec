"""Feature 05: faber-pr-review handoff file and the faber-pr-review-and-fix loop helpers."""

import argparse
import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "faber-discuss"))
sys.path.insert(0, str(ROOT / "skills" / "faber-pr-review"))

import discuss_log  # noqa: E402
import discuss_round  # noqa: E402
import ledger_safety  # noqa: E402
import review_result  # noqa: E402

TOKEN = "ghp_" + "Z" * 36


def draft(**overrides) -> dict:
    base = {
        "schema_version": 1,
        "target": "#42",
        "base_sha": "a" * 40,
        "head_sha": "b" * 40,
        "pr_state": "open",
        "head_matches_local": True,
        "action": "review",
        "engine_mode": "standalone",
        "reviewer_cli": None,
        "reviewer_model": None,
        "reviewer_conversation_id": None,
        "last_round_timestamp": None,
        "uncached_tokens": 0,
        "verdict": "REQUEST_CHANGES",
        "actionable_findings": [
            {
                "id": "F-1",
                "severity": "MAJOR",
                "axis": "correctness",
                "confidence": 90,
                "anchor": "src/app.py:12",
                "evidence": "return items[0]",
                "proposed_fix": "guard the empty list",
            }
        ],
        "minor_count": 2,
        "existing_debt_count": 3,
        "unconfirmed_critical": [],
        "owner_questions": [],
        "uncovered_files": [],
        "checks_status": "not-run",
        "post_fix": None,
        "ledger_path": "",
    }
    base.update(overrides)
    return base


def quiet(func, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = func(*args)
    return code, out.getvalue() + err.getvalue()


class TestHandoffFile(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.ledger = self.root / "reviews" / "demo" / "2026-12-02-pr-42"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write_draft(self, data: dict) -> Path:
        self.ledger.mkdir(parents=True, exist_ok=True)
        path = self.ledger / "result.draft.json"
        path.write_text(json.dumps(data))
        return path

    def test_AC03_every_review_writes_versioned_handoff_file_private_to_the_user(self) -> None:
        path = self.write_draft(draft())
        code, _ = quiet(review_result.main, ["write", str(self.ledger), str(path)])
        self.assertEqual(code, 0)
        result = self.ledger / "result.json"
        data = json.loads(result.read_text())
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(set(review_result.FIELDS), set(data))
        self.assertEqual(stat.S_IMODE(os.stat(self.ledger).st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(os.stat(result).st_mode), 0o600)
        self.assertFalse(path.exists(), "the unmasked draft must not stay in the ledger")
        self.assertEqual(data["ledger_path"], "")
        self.assertEqual(quiet(review_result.main, ["check", str(result)])[0], 0)

    def test_AC04_only_blocking_findings_are_listed_and_the_rest_counted(self) -> None:
        minor = dict(draft()["actionable_findings"][0], id="F-2", severity="MINOR")
        bad = draft(actionable_findings=draft()["actionable_findings"] + [minor])
        self.assertTrue(any("only BLOCKER and MAJOR" in e for e in review_result.validate(bad)))
        target = review_result.write(self.ledger, draft(), [])
        data = json.loads(target.read_text())
        self.assertEqual([f["id"] for f in data["actionable_findings"]], ["F-1"])
        self.assertEqual((data["minor_count"], data["existing_debt_count"]), (2, 3))

    def test_AC05_anchors_are_repository_relative(self) -> None:
        worktree = self.root / "faber-review-pr-42-x1"
        worktree.mkdir()
        finding = dict(draft()["actionable_findings"][0], anchor=f"{worktree}/src/app.py:12")
        finding["evidence"] = f"see {worktree}/src/app.py"
        data = draft(actionable_findings=[finding], uncovered_files=[])
        target = review_result.write(self.ledger, data, [str(worktree)])
        text = target.read_text()
        self.assertNotIn(str(worktree), text)
        self.assertEqual(json.loads(text)["actionable_findings"][0]["anchor"], "src/app.py:12")
        outside = dict(finding, anchor="/elsewhere/app.py:3")
        with self.assertRaises(review_result.Invalid):
            review_result.write(self.ledger, draft(actionable_findings=[outside]), [str(worktree)])

    def test_AC06_secrets_are_masked_in_the_handoff_file(self) -> None:
        finding = dict(draft()["actionable_findings"][0], evidence=f'GITHUB_TOKEN = "{TOKEN}"')
        target = review_result.write(self.ledger, draft(actionable_findings=[finding]), [])
        text = target.read_text()
        self.assertNotIn(TOKEN, text)
        self.assertIn("[REDACTED:", text)

    def test_verdict_must_follow_the_verdict_table(self) -> None:
        self.assertEqual(review_result.validate(draft(verdict="APPROVE", actionable_findings=[])), [])
        self.assertTrue(review_result.validate(draft(verdict="APPROVE")))
        question = {"id": "OQ-1", "text": "Keep the old price?", "recommended_default": "yes"}
        needs = draft(verdict="NEEDS_DECISION", actionable_findings=[], owner_questions=[question])
        self.assertEqual(review_result.validate(needs), [])
        self.assertTrue(review_result.validate(dict(needs, verdict="APPROVE")))

    def test_feature03_ac20_major_and_owner_question_both_survive_handoff(self) -> None:
        question = {"id": "OQ-1", "text": "Keep the original records?", "recommended_default": "Keep them."}
        mixed = draft(owner_questions=[question])
        with self.assertRaisesRegex(review_result.Invalid, "expected REQUEST_CHANGES"):
            review_result.write(self.ledger, dict(mixed, verdict="NEEDS_DECISION"), [])
        target = review_result.write(self.ledger, mixed, [])
        result = json.loads(target.read_text())
        self.assertEqual(result["verdict"], "REQUEST_CHANGES")
        self.assertEqual(result["actionable_findings"], mixed["actionable_findings"])
        self.assertEqual(result["owner_questions"], [question])

    def test_feature03_ac43_hydrogen_handoff_uses_normalized_round_total(self) -> None:
        handoff = draft(engine_mode="cross-model", reviewer_cli="agy", uncached_tokens=3932)
        path = self.write_draft(handoff)
        # Sanitized usage from the Hydrogen smoke test.
        usage = {"input_tokens": 21137, "output_tokens": 2323, "cache_read_tokens": 17205, "total_tokens": 23460}
        row = {"tag": "p1-r2", "exit_code": 0, "usage": usage}
        (self.ledger / "rounds.jsonl").write_text(json.dumps(row) + "\n")

        code, output = quiet(review_result.main, ["write", str(self.ledger), str(path)])

        self.assertEqual(code, 0)
        self.assertIn("tokens 23460", output)
        self.assertEqual(review_result.read(self.ledger / "result.json")["uncached_tokens"], 23460)

    def test_feature03_ac43_counts_measured_failures_and_preserves_legacy_drafts(self) -> None:
        handoff = draft(engine_mode="cross-model", uncached_tokens=300)
        target = review_result.write(self.ledger, handoff, [])
        self.assertEqual(review_result.read(target)["uncached_tokens"], 300)
        rows = [
            {"tag": "p1-r1", "exit_code": 4, "usage": {"total_tokens": 40}},
            {"tag": "p1-r2", "exit_code": 0, "usage": {"total_tokens": 80}},
            {"tag": "p2-r1", "exit_code": 3, "usage": {}},
        ]
        (self.ledger / "rounds.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
        target = review_result.write(self.ledger, handoff, [])
        self.assertEqual(review_result.read(target)["uncached_tokens"], 120)
        target = review_result.write(self.ledger, draft(), [])
        self.assertEqual(review_result.read(target)["uncached_tokens"], 0)

    def test_reader_rejects_a_newer_schema_version(self) -> None:
        self.ledger.mkdir(parents=True)
        path = self.ledger / "result.json"
        path.write_text(json.dumps(draft(schema_version=2)))
        with self.assertRaises(SystemExit) as stop, contextlib.redirect_stderr(io.StringIO()):
            review_result.read(path)
        self.assertEqual(stop.exception.code, 3)

    def test_missing_field_and_standalone_reviewer_fields_are_invalid(self) -> None:
        data = draft()
        del data["checks_status"]
        self.assertIn("missing field: checks_status", review_result.validate(data))
        self.assertTrue(review_result.validate(draft(reviewer_model="opus")))
        self.assertTrue(review_result.validate(draft(uncached_tokens=True)))
        self.assertTrue(review_result.validate(draft(last_round_timestamp="yesterday")))
        self.assertTrue(review_result.validate(draft(post_fix={"stop_reason": "clean"})))

    def test_AC33_declined_checks_are_recorded_after_a_fix_run(self) -> None:
        post_fix = {"stop_reason": "clean", "cycles": 1, "findings": {"F-1": "ADDRESSED"}}
        data = draft(action="fix", checks_status="declined", post_fix=post_fix)
        target = review_result.write(self.ledger, data, [])
        self.assertEqual(json.loads(target.read_text())["checks_status"], "declined")


class TestFixLoopDecision(unittest.TestCase):
    def test_AC15_stops_clean_after_the_cycle_that_closes_everything(self) -> None:
        self.assertEqual(discuss_log.cycle_decision(1, 0, 0, cycle=1, max_cycles=5), "clean")

    def test_AC16_one_fixed_and_one_regression_is_zero_progress(self) -> None:
        self.assertEqual(discuss_log.cycle_decision(2, 2, 0, cycle=1, max_cycles=5), "zero-progress")

    def test_AC17_two_fixed_and_one_regression_continues(self) -> None:
        self.assertEqual(discuss_log.cycle_decision(3, 2, 0, cycle=1, max_cycles=5), "continue")

    def test_AC18_stops_at_the_cycle_cap(self) -> None:
        self.assertEqual(discuss_log.cycle_decision(3, 2, 0, cycle=2, max_cycles=2), "cap")

    def test_AC32_a_newly_failing_check_prevents_a_clean_stop(self) -> None:
        self.assertNotEqual(discuss_log.cycle_decision(1, 0, 1, cycle=1, max_cycles=5), "clean")

    def test_AC09_owner_questions_keep_the_pr_from_being_called_clean(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            args = argparse.Namespace(
                ledger=tmp, k=1, open_before=1, open_after=0, new_failing_checks=0, open_owner=1, max_cycles=5
            )
            code, out = quiet(discuss_log.cmd_cycle, args)
            self.assertEqual(code, 0)
            self.assertIn("decision: clean", out)
            self.assertIn("pr clean: no", out)
            row = json.loads((Path(tmp) / "cycles.jsonl").read_text())
            self.assertFalse(row["pr_clean"])
            self.assertIn("| 1 | 1 | 0 | 0 | clean |", discuss_log.stats(Path(tmp)))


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
