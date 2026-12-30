"""Feature 03 FR-04, FR-07, FR-09, FR-13: checked records and one owner per review ledger."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "skills" / "faber-discuss"), str(ROOT / "skills" / "faber-pr-review"), str(Path(__file__).parent)]

import discuss_log  # noqa: E402
import ledger_safety  # noqa: E402
import review_ledger  # noqa: E402
import review_result  # noqa: E402
import review_turns  # noqa: E402
from isolated_home import isolate_home  # noqa: E402

TOKEN = "ghp_" + "Z" * 36
LOG = ROOT / "skills" / "faber-discuss" / "discuss_log.py"


def setUpModule() -> None:
    isolate_home(unittest.addModuleCleanup)


def git(repo: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
    return subprocess.run(["git", *identity, *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def log(*args) -> tuple[int, str]:
    out = io.StringIO()
    with mock.patch.object(sys, "argv", ["discuss_log.py", *map(str, args)]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = discuss_log.main()
    return code, out.getvalue()


class ReviewedChange(unittest.TestCase):
    """A repository whose change replaces line 2, adds lines 5 and 6, and deletes the guard on base line 4."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.repo = self.tmp / "shop"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        app = self.repo / "app.py"
        app.write_text("def total(items):\n    start = 0\n    old_debt()\n    guard(items)\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD")
        app.write_text(f"def total(items):\n    start = 1\n    old_debt()\n    call()\n    key = '{TOKEN}'\n    return items[0]\n")
        git(self.repo, "commit", "-qam", "head")
        self.head = git(self.repo, "rev-parse", "HEAD")
        self.ledger = self.tmp / "ledger"

    def finding(self, **changes) -> dict:
        return {"id": "F-1", "severity": "MAJOR", "original_severity": "MAJOR", "axis": "correctness", "confidence": 95,
                "anchor": "app.py:6", "quote": "return items[0]", "evidence": "crashes", "proposed_fix": "guard",
                "disposition": "actionable", "decision": "MUST", "decision_reason": "Crashes.", "family": "logic",
                "proof": "executed", "probe": "python3 x.py -> IndexError", "sources": ["T1-1"], **changes}

    def debt(self, **changes) -> dict:
        found = self.finding(disposition="debt", **changes)
        return {name: value for name, value in found.items() if name not in review_result.DECISION_KEYS}

    def draft(self, *findings: dict, **changes) -> dict:
        return {"record_version": 1, "target": "#1", "base_sha": self.base, "head_sha": self.head,
                "diff_fingerprint": None, "confidence_threshold": 80, "candidates": list(findings),
                "owner_questions": [], "uncovered_files": [],
                "execution": {"ran": ["python3 x.py -> IndexError"], "untried": ["empty cart"]},
                "turns": {"1": {"status": "done", "examined": ["app.py"]}, "2": {"status": "off", "reason": "Not asked for."},
                          "3": {"status": "done", "examined": ["AGENTS.md"]}}, **changes}

    def make_turns(self, *run: str) -> None:
        """A finished review whose only finding is T1-1."""
        if not (self.ledger / "turns.json").exists():
            if not self.ledger.exists():
                ledger_safety.prepare(self.ledger, "pr-review", new_run=False)
            review_turns.start(self.ledger, "standalone", "off", *run)
            review_turns.save(self.ledger, 1, "### Crashes on an empty cart\n- Place: app.py:6\n", None, "", *run)
            review_turns.save(self.ledger, 3, "NOTHING FOUND\n", None, "", *run)

    def record(self, *findings: dict, **changes) -> dict:
        self.make_turns()
        findings = findings or (dict(self.debt(), disposition="rejected", reason="Checked again."),)
        path = review_result.record(self.ledger, self.draft(*findings, **changes), [str(self.repo)])
        return json.loads(path.read_text())

    def refused(self, message: str, *findings: dict, **changes) -> None:
        with self.assertRaisesRegex(review_result.Invalid, message):
            self.record(*findings, **changes)


class CheckedRecords(ReviewedChange):
    def test_feature03_AC128_a_blocker_is_critical(self) -> None:
        blocker = self.finding(severity="BLOCKER", original_severity="BLOCKER")
        self.refused("F-1.*BLOCKER cannot be MUST", blocker)
        self.record(dict(blocker, decision="CRITICAL"))
        self.refused("F-1.*MAJOR cannot be CRITICAL", self.finding(decision="CRITICAL"))

    def test_feature03_AC129_an_older_record_stays_readable(self) -> None:
        saved = self.record(self.finding(severity="BLOCKER", original_severity="BLOCKER", decision="CRITICAL"))
        for name in ("rules", "execution", "turns"):
            del saved[name]
        for name in ("proof", "probe", "quote"):
            del saved["candidates"][0][name]
        saved["candidates"][0]["decision"] = "MUST"
        (self.ledger / "verified.json").write_text(json.dumps(saved))
        loaded, _ = review_result.load_record(self.ledger)
        self.assertEqual(review_result.derive(loaded)["decisions"][0]["decision"], "MUST")
        # A record from before the three turns says what the second look did.
        saved.update(rules=2, second_look={"status": "done", "examined": ["app.py"]})
        saved["candidates"][0].update(decision="CRITICAL", proof="read", look=2)
        (self.ledger / "verified.json").write_text(json.dumps(saved))
        loaded, _ = review_result.load_record(self.ledger)
        self.assertEqual(review_result.derive(loaded)["decisions"][0]["decision"], "CRITICAL")

    def test_feature03_AC131_new_code_is_not_existing_debt(self) -> None:
        for anchor, quote in (("app.py:6", "return items[0]"), ("app.py:2", "start = 1")):
            self.refused("F-1: .*not existing debt", self.debt(anchor=anchor, quote=quote))
        self.record(self.debt(anchor="app.py:3", quote="old_debt()"))

    def test_feature03_AC132_a_quote_at_the_wrong_line_is_refused(self) -> None:
        self.refused("F-1: the quote is at line 6 of app.py, not at 3", self.finding(anchor="app.py:3"))
        self.refused("F-1: the quote is not in app.py", self.finding(quote="return nothing"))
        self.refused("F-1: gone.py cannot be read", self.finding(anchor="gone.py:1"))
        self.record(self.finding(anchor="app.py:5-6", quote=f"key = '{TOKEN}'\n\treturn   items[0]"))

    def test_feature03_AC133_reading_alone_gets_at_most_89(self) -> None:
        self.refused("F-1.*at most 89", self.finding(proof="read", confidence=96))
        self.refused("F-1.*at most 89", self.finding(proof="read", confidence=90))
        self.record(self.finding(proof="read", confidence=89))
        self.refused("F-1.*needs probe", self.finding(probe=" "))
        self.refused("F-1.*proof must be", self.finding(proof=None))

    def test_feature03_AC152_a_deleted_line_is_checked_on_the_base_side(self) -> None:
        deleted = self.finding(anchor="app.py:4", quote="guard(items)")
        self.record(dict(deleted, side="base"))
        self.refused("F-1: the quote is not in app.py on the head side", deleted)

    def test_feature03_AC153_a_quoted_secret_is_checked_and_masked(self) -> None:
        saved = self.record(self.finding(anchor="app.py:5", quote=f"key = '{TOKEN}'"))
        self.assertIn("REDACTED", saved["candidates"][0]["quote"])
        self.assertNotIn(TOKEN, (self.ledger / "verified.json").read_text())
        with self.assertRaises(review_result.Invalid) as refused:
            self.record(self.finding(anchor=f"{TOKEN}.py:5"))
        self.assertNotIn(TOKEN, str(refused.exception))

    def test_quotes_need_a_checkout_with_the_commits(self) -> None:
        self.make_turns()
        with self.assertRaisesRegex(review_result.Invalid, "no --root is a checkout"):
            review_result.record(self.ledger, self.draft(self.finding()), [str(self.tmp)])

    def test_working_tree_findings_are_checked_on_disk(self) -> None:
        git(self.repo, "checkout", "-q", self.base)
        (self.repo / "new.py").write_text("print('new')\n")
        tree = {"target": "working-tree", "head_sha": None, "diff_fingerprint": "sha256:" + "c" * 64}
        new = self.finding(anchor="new.py:1", quote="print('new')")
        self.record(new, **tree)
        self.refused("not existing debt", self.debt(anchor="new.py:1", quote="print('new')"), **tree)

    def test_feature03_AC135_the_example_is_accepted_unchanged(self) -> None:
        out = io.StringIO()
        args = ["example", "--root", str(self.repo), "--base", self.base, "--head", self.head]
        with contextlib.redirect_stdout(out):
            self.assertEqual(review_result.main(args), 0)
        example = json.loads(out.getvalue())
        self.assertEqual(len(example["verified_record"]["candidates"]), 1)
        ledger_safety.prepare(self.ledger, "pr-review", new_run=False)
        review_turns.start(self.ledger, "standalone", "on")
        for turn, text in enumerate(("### Example\n- Place: app.py:2", "NOTHING FOUND", "NOTHING FOUND"), 1):
            review_turns.save(self.ledger, turn, text)
        review_result.record(self.ledger, example["verified_record"], [str(self.repo)])
        review_result.read(review_result.write(self.ledger, example["handoff_draft"], []))

    def test_feature03_AC134_an_assumption_is_not_settled(self) -> None:
        log("prepare", self.ledger, "--kind", "pr-review")
        words = ("decision", self.ledger, "--text", "Use the first option.", "--feature", "shop")
        code, text = log(*words, "--settled")
        self.assertEqual(code, 2)
        self.assertIn("Only an answer of the owner", text)
        self.assertEqual(log(*words, "--assumption")[0], 0)
        log("comment", self.ledger, "--text", "Take the first one.")
        self.assertEqual(log(*words, "--settled", "--answer", "C-1")[0], 0)
        first, second = discuss_log.owner_decisions(self.ledger).values()
        self.assertEqual((first["settled"], first["assumption"], second["settled"]), (False, True, True))
        self.assertEqual(discuss_log.waiting_decisions(self.ledger), [])


class HardCases(unittest.TestCase):
    def test_feature03_AC140_the_hard_cases_ship_with_the_questions(self) -> None:
        text = (ROOT / "skills" / "faber-pr-review" / "review-questions.md").read_text()
        for case in ("Deleted input", "Root below the repository top", "Fallback that reports success", "Silent limit",
                     "Built-in names as keys", "Interrupted write"):
            self.assertIn(f"- **{case}:**", text)


class TurnsAndExecution(ReviewedChange):
    def test_feature03_AC149_a_record_without_the_state_of_a_turn_is_refused(self) -> None:
        turns = self.draft()["turns"]
        self.refused("turns.2.status is missing", turns={name: turns[name] for name in ("1", "3")})
        self.refused("turns.1.examined", turns=dict(turns, **{"1": {"status": "done", "examined": []}}))
        self.refused("turns.2.reason", turns=dict(turns, **{"2": {"status": "off"}}))
        self.refused("turns.1.status is missing", turns=None)

    def test_feature03_AC122_AC123_and_feature05_AC101_the_report_says_what_was_run(self) -> None:
        def block(**changes) -> str:
            self.record(self.finding(), **changes)
            data = review_result.example(str(self.repo), self.base, self.head)["handoff_draft"]
            return review_result.shared_block(review_result.read(review_result.write(self.ledger, data, [])))

        tried = block()
        self.assertIn("- Run:\n  - python3 x.py -> IndexError\n- Untried: empty cart\n- Turn 1: done (app.py)\n- Turn 2: off (Not asked for.)", tried)
        self.assertIn("  - MUST: Crashes.\n  - Proof: executed", tried)
        nothing = block(execution={"ran": [], "untried": ["all"], "reason": "the user declined"})
        self.assertIn("- Run: nothing (the user declined)", nothing)
        self.refused("execution.reason", execution={"ran": [], "untried": []})


class ReviewLedgers(ReviewedChange):
    def new_path(self, repo: Path, target: str = "#42", **options) -> Path:
        return review_ledger.new_ledger_path(repo, target, **options)

    def test_feature03_AC136_two_reviews_of_one_target_have_their_own_folder(self) -> None:
        first, second = self.new_path(self.repo), self.new_path(self.repo)
        self.assertEqual(first.parent, second.parent)
        self.assertNotEqual(first, second)
        self.assertRegex(first.name, r"^\d{4}-\d\d-\d\d-pr-42-[0-9a-f]{6}$")
        self.assertIn("-feature-x-fix-", self.new_path(self.repo, "feature/x", fix=True).name)

    def test_feature03_AC139_the_repository_name_comes_from_origin(self) -> None:
        for remote in ("git@example.com:Acme/Shop.git", "https://user@example.com/acme/shop", "ssh://git@example.com:22/acme/shop.git/"):
            with self.subTest(remote):
                folder = self.tmp / f"checkout-{abs(hash(remote))}"
                folder.mkdir()
                git(folder, "init", "-q")
                git(folder, "remote", "add", "origin", remote)
                self.assertEqual(review_ledger.repository_name(folder), "acme-shop")

    def test_without_a_hosted_remote_the_main_checkout_names_the_repository(self) -> None:
        git(self.repo, "worktree", "add", "-q", "--detach", str(self.tmp / "elsewhere"))
        git(self.repo, "remote", "add", "origin", str(self.tmp / "local.bundle"))
        self.assertEqual(review_ledger.repository_name(self.tmp / "elsewhere"), "shop")
        with self.assertRaisesRegex(ledger_safety.LedgerError, "not a Git checkout"):
            review_ledger.repository_name(self.tmp)

    def prepared(self) -> str:
        code, text = log("prepare", self.ledger, "--kind", "pr-review")
        self.assertEqual(code, 0, text)
        return text.split("run ID: ")[1].strip()

    def test_feature03_AC137_AC138_another_review_is_refused_and_a_continuation_accepted(self) -> None:
        self.prepared()
        for finished in (False, True):
            with self.subTest(finished=finished):
                if finished:
                    self.record(self.finding())
                before = {path.name: path.read_bytes() for path in self.ledger.iterdir()}
                code, text = log("prepare", self.ledger, "--kind", "pr-review")
                self.assertEqual(code, 3)
                self.assertIn("belongs to another review", text)
                self.assertEqual({path.name: path.read_bytes() for path in self.ledger.iterdir()}, before)
        self.assertEqual(log("prepare", self.ledger, "--kind", "pr-review", "--continue")[0], 0)

    def test_feature03_AC154_only_one_of_two_simultaneous_starts_gets_the_folder(self) -> None:
        def start(_) -> int:
            return subprocess.run([sys.executable, str(LOG), "prepare", str(self.ledger), "--kind", "pr-review"],
                                  capture_output=True, timeout=60, env=dict(os.environ)).returncode

        with ThreadPoolExecutor(4) as pool:
            codes = sorted(pool.map(start, range(4)))
        self.assertEqual(codes.count(0), 1, codes)
        self.assertEqual(set(codes), {0, 3})

    def test_feature03_AC159_and_feature05_AC104_a_takeover_stops_the_earlier_run(self) -> None:
        earlier = self.prepared()
        self.assertEqual(log("owns", self.ledger, "--run", earlier)[0], 0)
        _, text = log("prepare", self.ledger, "--kind", "pr-review", "--continue")
        later = text.split("run ID: ")[1].strip()
        self.make_turns(later)
        path = review_result.record(self.ledger, self.draft(self.finding()), [str(self.repo)], later)
        saved = path.read_bytes()
        for run in (earlier, None):
            with self.subTest(run=run), self.assertRaisesRegex(ledger_safety.LedgerError, "continued by another run"):
                review_result.record(self.ledger, self.draft(), [str(self.repo)], run)
        self.assertEqual(path.read_bytes(), saved)
        self.assertEqual(log("owns", self.ledger, "--run", earlier)[0], 3)
        self.assertEqual(log("comment", self.ledger, "--text", "x", "--run", earlier)[0], 3)
        self.assertEqual(log("owns", self.ledger, "--run", later)[0], 0)


if __name__ == "__main__":
    unittest.main()
