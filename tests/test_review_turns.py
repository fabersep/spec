"""Feature 03 FR-13: the three review turns, handed out one at a time, and the record that must account for them."""

import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "faber-pr-review"
sys.path[:0] = [str(ROOT / "skills" / "faber-discuss"), str(SKILL), str(Path(__file__).parent)]

import ledger_safety  # noqa: E402
import review_result  # noqa: E402
import review_turns  # noqa: E402
from isolated_home import isolate_home  # noqa: E402

TOKEN = "ghp_" + "Z" * 36
SHARED = {"severity": "MAJOR", "axis": "correctness", "confidence": 85, "anchor": "a.py:1", "quote": "x = 1",
          "evidence": "e", "proposed_fix": "f", "proof": "read"}
DECIDED = {"original_severity": "MAJOR", "decision": "MUST", "decision_reason": "Users lose data.", "family": "logic"}


def setUpModule() -> None:
    isolate_home(unittest.addModuleCleanup)


class Turns(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ledger = Path(tmp.name).resolve() / "ledger"
        ledger_safety.prepare(self.ledger, "pr-review", new_run=False)

    def start(self, mode: str = "standalone", second_turn: str = "on") -> str:
        return review_turns.start(self.ledger, mode, second_turn)

    def save(self, turn: int, *claims: str, by: str | None = None) -> str:
        text = "".join(f"### {claim}\n- Place: a.py:1\n" for claim in claims) or "NOTHING FOUND\n"
        return review_turns.save(self.ledger, turn, text, by)

    def refused(self, message: str, call, *args, **kwargs) -> None:
        with self.assertRaisesRegex(ValueError, message):
            call(*args, **kwargs)

    def cli(self, *args) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = review_turns.main([str(arg) for arg in args])
        return code, out.getvalue()


class HandingOut(Turns):
    def test_feature03_AC160_nothing_read_before_the_first_turn_tells_what_comes_later(self) -> None:
        for mode in review_turns.MODES:
            first = (SKILL / "SKILL.md").read_text() + (SKILL / "running-the-change.md").read_text() + self.start(mode)
            (self.ledger / "turns.json").unlink()
            for word in ("BLOCKER", "MAJOR", "MINOR", "WORTH", "architecture.md", "acceptance", "PRD", "five-axis", "review-questions", "ten times"):
                self.assertNotIn(word, first)
            self.assertNotRegex(first, r"\bax[ei]s\b")

    def test_feature03_AC161_the_next_question_needs_the_list_before_it(self) -> None:
        self.assertIn("in your own way", self.start())
        self.refused("list of turn 1 is missing", review_turns.show, self.ledger, 2)
        self.refused("list of turn 1 is missing", self.save, 2, "x")
        self.assertEqual(self.cli("save", self.ledger, "--turn", 1, "--from", self.ledger / "missing.md")[0], 1)
        self.refused("no finding in this list", review_turns.save, self.ledger, 1, "All good, I think.")
        self.assertIn("in your own way", review_turns.show(self.ledger))

    def test_an_empty_first_turn_is_followed_by_the_second(self) -> None:
        self.start()
        self.assertIn("Second turn", self.save(1))

    def test_feature03_AC181_the_second_turn_has_the_angles_only(self) -> None:
        self.start()
        text = self.save(1, "Crashes")
        self.assertEqual(re.findall(r"^(\d)\. ", text, re.M), list("123456"))
        self.assertIn("- T1-1 Crashes", text)
        for word in ("BLOCKER", "axis", "review-questions", "acceptance"):
            self.assertNotIn(word, text)

    def test_feature03_AC185_AC150_the_second_turn_is_off_by_default(self) -> None:
        self.assertEqual(self.cli("start", self.ledger, "--engine-mode", "standalone")[0], 0)
        self.assertIn("Third turn", self.save(1))
        turns = {number: {"status": "done"} for number in "123"}
        errors = review_result._turn_errors(self.ledger, {"turns": turns, "candidates": []})
        self.assertIn("turns.2 says done, but the saved turn is off", errors)

    def test_feature03_AC126_the_second_turn_can_be_switched_off(self) -> None:
        self.start(second_turn="off")
        self.assertIn("Third turn", self.save(1, "Crashes"))
        self.refused("already finished or left out", self.save, 2, "x")

    def test_feature03_AC125_there_is_no_fourth_turn(self) -> None:
        self.start()
        self.save(1, "a")
        self.save(2, "b")
        self.assertIn("All turns are finished", self.save(3, "c"))
        self.assertTrue((SKILL / "after-the-turns.md").exists())
        self.refused("already finished", self.save, 3, "d")

    def test_feature03_AC151_AC182_a_continuation_goes_on_with_the_saved_lists(self) -> None:
        self.start()
        self.save(1, "Crashes")
        self.refused("have begun", self.start)
        text = review_turns.show(self.ledger)
        self.assertIn("Second turn", text)
        self.assertIn("- T1-1 Crashes", text)
        self.save(2)
        self.assertIn("Third turn", review_turns.show(self.ledger))
        self.assertIn("### T1-1 Crashes\n- Place: a.py:1", (self.ledger / "turn-1.md").read_text())

    def test_feature03_AC177_the_external_reviewer_is_not_told_to_run_the_change(self) -> None:
        self.assertIn("built copy", self.start())
        (self.ledger / "turns.json").unlink()
        text = self.start("cross-model")
        self.assertIn("Do not run anything", text)
        self.assertNotIn("built copy", text)
        self.assertIn("VERDICT: DONE", text)
        self.assertNotIn("built copy", self.save(1, "a", by="reviewer"))
        third = self.save(2, by="reviewer")
        self.assertNotIn("git show", third)
        self.assertIn("## One list", third)

    def test_feature03_AC183_an_empty_review_without_documents_ends_early(self) -> None:
        self.start("cross-model")
        self.save(1, by="reviewer")
        self.save(2, by="reviewer")
        self.refused("say why", review_turns.save, self.ledger, 3, None)
        self.assertIn("All turns are finished", review_turns.save(self.ledger, 3, None, not_needed="No documents."))

    def test_a_turn_with_findings_or_an_early_turn_cannot_be_left_out(self) -> None:
        self.start(second_turn="off")
        self.refused("only a third turn", review_turns.save, self.ledger, 1, None, not_needed="x")
        self.save(1, "a")
        self.refused("only a third turn", review_turns.save, self.ledger, 3, None, not_needed="x")

    def test_lists_are_numbered_masked_and_owner_only(self) -> None:
        self.start()
        text = f"### One {TOKEN}\n- Place: a.py:1\n```md\n### not a finding\n```\n###   Two  \n- **Place:** b.py:2\n"
        shown = review_turns.save(self.ledger, 1, text)
        self.assertIn("Saved: T1-2 Two", shown)
        self.assertNotIn("T1-3", shown)
        for name in ("turn-1.md", "turns.json"):
            self.assertNotIn(TOKEN, (self.ledger / name).read_text())
            self.assertEqual((self.ledger / name).stat().st_mode & 0o777, 0o600)

    def test_a_section_title_is_not_numbered_as_a_finding(self) -> None:
        text = "### Crashes\n- Place: a.py:1\n### Examined\n- everything\n"
        self.start()
        self.refused("no '- Place:' line under: Examined", review_turns.save, self.ledger, 1, text)
        (self.ledger / "turns.json").unlink()
        self.start("cross-model")
        self.assertIn("Saved: T1-2 Examined", review_turns.save(self.ledger, 1, text, "reviewer"))

    def test_code_blocks_hide_no_finding_and_add_none(self) -> None:
        cases = {"```x``` is inline\n### Two": 2, "```\n~~~\n```\n### Two": 2, "````md\n```\n### quoted\n```\n````\n### Two": 2,
                 "```\nnever closed\n### Two": 2, "~~~\n### quoted\n~~~": 1}
        for text, count in cases.items():
            with self.subTest(text):
                self.assertEqual(len(review_turns.number_findings(f"### One\n{text}\n", 1, strict=False)[1]), count)

    def test_a_reviewers_complete_reply_without_the_closing_line_is_accepted(self) -> None:
        for text in ("Nothing found.", "## Checked\n- x\n\n## One list\n| T1-1 | MAJOR |", "WRONG: T1-1 guarded\n\n## Tried\n- x"):
            self.assertEqual(review_turns.number_findings(text, 3, strict=False)[1], {})
        for text in ("All good.", "## One list\n| new: crash | MAJOR |"):
            self.refused("no finding in this list", review_turns.number_findings, text, 3, strict=False)
        self.refused("no finding in this list", review_turns.number_findings, "## Tried\n- x", 2)

    def test_feature03_AC26_a_failed_first_turn_can_start_again_as_standalone(self) -> None:
        self.start("cross-model")
        self.assertNotIn("VERDICT", self.start())
        self.refused("have begun", self.start, "cross-model")
        self.save(1, "a")
        self.refused("have begun", self.start)

    def test_only_a_safe_review_ledger_is_used(self) -> None:
        self.refused("does not exist", review_turns.start, self.ledger.parent / "missing", "standalone", "on")
        other = self.ledger.parent / "other"
        other.mkdir(mode=0o700)
        self.refused("not a pr-review ledger", review_turns.start, other, "standalone", "on")
        victim = self.ledger.parent / "victim"
        victim.write_text("keep")
        (self.ledger / ".turns.json.tmp").symlink_to(victim)
        with self.assertRaises((ValueError, OSError)):
            self.start()
        self.assertEqual(victim.read_text(), "keep")

    def test_the_command_line_runs_a_review(self) -> None:
        listed = self.ledger / "list.md"
        listed.write_text("NOTHING FOUND\n")
        self.assertIn("in your own way", self.cli("start", self.ledger, "--engine-mode", "standalone", "--second-turn", "on")[1])
        code, text = self.cli("save", self.ledger, "--turn", 1, "--from", "")
        self.assertEqual((code, "left out" in text), (1, False))
        self.assertIn("Second turn", self.cli("save", self.ledger, "--turn", 1, "--from", listed)[1])
        self.assertIn("Second turn", self.cli("show", self.ledger)[1])
        self.cli("save", self.ledger, "--turn", 2, "--from", listed)
        self.assertIn("All turns", self.cli("save", self.ledger, "--turn", 3, "--not-needed", "No documents.")[1])

    def test_a_run_that_lost_the_ledger_saves_nothing(self) -> None:
        target = self.ledger.parent / "owned"
        earlier = ledger_safety.prepare(target, "pr-review", new_run=False)
        review_turns.start(target, "standalone", "on", earlier)
        ledger_safety.prepare(target, "pr-review", new_run=False, continuing=True)
        self.refused("continued by another run", review_turns.save, target, 1, "### a", None, "", earlier)
        self.refused("continued by another run", review_turns.show, target, None, earlier)
        self.assertFalse((target / "turn-1.md").exists())


class Accounting(Turns):
    def draft(self, *candidates: dict, **turns) -> dict:
        done = {number: {"status": "done", "examined": ["a.py"]} for number in "123"}
        done.update({name[1:]: turn for name, turn in turns.items()})
        return {"record_version": 1, "target": "#1", "base_sha": "b", "head_sha": "h", "diff_fingerprint": None,
                "confidence_threshold": 80, "candidates": list(candidates), "owner_questions": [], "uncovered_files": [],
                "execution": {"ran": ["x -> y"], "untried": []}, "turns": done}

    def record(self, *candidates: dict, **turns) -> dict:
        with mock.patch.object(review_result, "_source_errors", return_value=[]):
            review_result.record(self.ledger, self.draft(*candidates, **turns), [])
        return review_result.load_record(self.ledger)[0]

    def found(self, name: str, *sources: str, **changes) -> dict:
        return {"id": name, "disposition": "actionable", "sources": list(sources), **SHARED, **DECIDED, **changes}

    def dropped(self, name: str, *sources: str, **changes) -> dict:
        return {"id": name, "disposition": "rejected", "sources": list(sources), **SHARED, "reason": "The guard is above.", **changes}

    def turns(self, mode: str = "standalone", by=(None, None, None)) -> None:
        self.start(mode)
        self.save(1, "a", "b", by=by[0])
        self.save(2, "c", by=by[1])
        self.save(3, by=by[2])

    def test_feature03_AC165_AC174_every_finding_is_accounted_for(self) -> None:
        self.turns()
        self.refused("no candidate names T1-2, T2-1", self.record, self.found("F-1", "T1-1"))
        saved = self.record(self.found("F-1", "T1-1", "T1-2"), self.found("F-2", "T2-1"))
        self.assertEqual(saved["candidates"][1]["sources"], ["T2-1"])
        self.refused("T2-9, which no saved turn", self.record, self.found("F-1", "T1-1", "T1-2", "T2-1", "T2-9"))
        self.refused("sources must list", self.record, {**self.found("F-1"), "sources": None})

    def test_feature03_AC170_a_dropped_finding_needs_a_reason(self) -> None:
        self.turns()
        kept = self.found("F-1", "T1-1", "T1-2")
        self.refused("reason must say why it is rejected", self.record, kept, self.dropped("F-2", "T2-1", reason=""))
        self.assertEqual(self.record(kept, self.dropped("F-2", "T2-1"))["candidates"][1]["reason"], "The guard is above.")

    def test_feature03_AC178_a_record_that_contradicts_a_saved_turn_is_refused(self) -> None:
        self.start()
        self.save(1, "a")
        finding = self.found("F-1", "T1-1")
        self.refused("turns.2 says done, but the saved turn is not finished", self.record, finding)
        self.save(2)
        self.save(3)
        self.refused("turns.2 says off, but the saved turn is done", self.record, finding, _2={"status": "off", "reason": "x"})
        self.record(finding)

    def test_a_record_without_saved_turns_is_refused(self) -> None:
        self.refused("no saved turns", self.record)

    def test_feature03_AC168_AC179_and_feature05_AC106_AC107_ratings_by_the_author_alone_are_shown(self) -> None:
        self.turns("cross-model", ("reviewer", "author", "author"))
        minor = {"severity": "MINOR", "original_severity": "MINOR", "disposition": "minor", "decision": "SKIP", "decision_reason": "Nobody meets it."}
        saved = self.record(self.found("F-1", "T1-1", **minor), self.dropped("F-2", "T1-2"), self.dropped("F-3", "T2-1"))
        self.assertEqual([item["id"] for item in review_result.derive(saved)["author_rated"]], ["F-1", "F-2"])
        draft = {**review_result.example(str(ROOT), "HEAD", "HEAD")["handoff_draft"], "target": "#1", "base_sha": "b", "head_sha": "h",
                 "engine_mode": "cross-model"}
        block = review_result.shared_block(review_result.read(review_result.write(self.ledger, draft, [])))
        self.assertIn("- Verdict: `APPROVE`", block)
        self.assertIn("- Turn 3: done by the author", block)
        self.assertIn("the severities are the author's own", block)
        self.assertIn("  - F-1 (T1-1) MINOR: Nobody meets it.\n  - F-2 (T1-2) rejected: The guard is above.", block)

    def test_a_finding_set_aside_as_debt_by_the_author_alone_is_shown(self) -> None:
        self.turns("cross-model", ("reviewer", "author", "author"))
        debt = {key: value for key, value in self.found("F-1", "T1-1", "T1-2", disposition="debt").items() if key not in DECIDED}
        rated = review_result.derive(self.record(debt, self.dropped("F-2", "T2-1")))["author_rated"]
        self.assertEqual([(item["id"], item["reason"]) for item in rated], [("F-1", "existing debt")])

    def test_turns_done_by_the_author_alone_replace_no_reviewer(self) -> None:
        self.turns("cross-model", ("author", "author", "author"))
        self.assertNotIn("author_rated", review_result.derive(self.record(self.dropped("F-1", "T1-1", "T1-2", "T2-1"))))

    def test_an_unknown_turn_or_another_engine_mode_is_refused(self) -> None:
        self.turns()
        finding = self.dropped("F-1", "T1-1", "T1-2", "T2-1")
        self.refused("turns holds 4", self.record, finding, _4="bogus")
        self.record(finding)
        draft = {**review_result.example(str(ROOT), "HEAD", "HEAD")["handoff_draft"], "target": "#1", "base_sha": "b", "head_sha": "h",
                 "engine_mode": "cross-model", "reviewer_cli": "agy", "reviewer_model": "m"}
        self.refused("engine_mode 'cross-model' does not match", review_result.write, self.ledger, draft, [])

    def test_a_reviewers_own_third_turn_adds_no_such_lines(self) -> None:
        self.turns("cross-model", ("reviewer", "reviewer", "reviewer"))
        self.assertNotIn("author_rated", review_result.derive(self.record(self.dropped("F-1", "T1-1", "T1-2", "T2-1"))))
        self.refused("--by reviewer or --by author", self.cross_model_without_author)

    def cross_model_without_author(self) -> None:
        (self.ledger / "turns.json").unlink()
        self.start("cross-model")
        self.save(1, "a")


if __name__ == "__main__":
    unittest.main()
