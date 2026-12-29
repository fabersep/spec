"""Exercise the fix ledger through its CLI with a local reviewer fixture."""

import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from isolated_home import isolate_home  # noqa: E402


HELPER = Path(__file__).resolve().parents[1] / "skills" / "faber-pr-review-and-fix" / "fix_state.py"
sys.path.insert(0, str(HELPER.parent))
import fix_state  # noqa: E402
import discuss_round  # noqa: E402  (fix_state puts its folder on the path)


def setUpModule() -> None:
    isolate_home(unittest.addModuleCleanup)


class FixStateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.ledger = self.repo / ".review"
        self.ledger.mkdir()
        # The loop's run record (written by discuss_log.py init) is the ledger's ownership evidence.
        (self.ledger / "run.json").write_text(json.dumps({"phase": "review-fix"}))
        self.prompt = self.ledger / "safe-prompt.md"
        self.prompt.write_text("Review the proposed change.")
        self.code = self.repo / "example.txt"
        self.code.write_text("before\n")
        self.git("init", "-q")
        self.git("add", "example.txt")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "Fixture")
        self.head = self.git("rev-parse", "HEAD").strip()
        self.draft = {
            "repository": str(self.repo),
            "target": "working-tree",
            "base": self.head,
            "target_head": self.head,
            "options": {"engine_mode": "cross-model", "budget": 100, "cli": "claude", "model": "haiku", "test": True},
            "artifacts": [],
            "progress": {"cycle": 0, "open_findings": ["F-1"], "checks": {"status": "declined"}},
            "stage": "review",
        }
        self.reviewer = self.root / "claude"
        self.reply("NO VERDICT", 20)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True)

    def cli(self, *args, code=0):
        env = {**os.environ, "PATH": str(self.root) + os.pathsep + os.environ["PATH"]}
        command, *params = args
        done = subprocess.run(
            [sys.executable, str(HELPER), command, str(self.ledger), *map(str, params)],
            capture_output=True, text=True, env=env, timeout=10,
        )
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done

    def save(self, stage, cycle=0, artifacts=()):
        self.draft.update(stage=stage, artifacts=list(artifacts))
        self.draft["progress"]["cycle"] = cycle
        path = self.ledger / "draft.json"
        path.write_text(json.dumps(self.draft))
        self.cli("save", path)

    def reply(self, text, uncached):
        response = {"result": text, "session_id": "fixture", "usage": {"input_tokens": uncached}}
        self.reviewer.write_text(f"#!/bin/sh\nprintf '%s\\n' '{json.dumps(response)}'\n")
        self.reviewer.chmod(0o700)

    def attempt(self, phase, estimate, code=0):
        return self.cli("attempt", self.head, phase, self.prompt, estimate, self.repo, code=code)

    def record_fix(self):
        baseline = self.ledger / "snapshot-tree"
        baseline.write_text(self.git("rev-parse", "HEAD^{tree}"))
        self.save("patch", cycle=1, artifacts=[baseline.name])
        self.code.write_text("fixed\n")
        (self.repo / "new.txt").write_text("extra\n")
        diff = self.git("diff", "--binary", "HEAD", "--", "example.txt")
        diffs = ["fix-cycle-1.diff", "fix-cumulative-1.diff"]
        for name in diffs:
            (self.ledger / name).write_text(diff)
        self.save("verify", cycle=1, artifacts=[baseline.name, *diffs])

    def test_ac_35_resume_verifies_saved_fix(self):
        self.record_fix()
        checkpoint = json.loads(self.cli("resume", self.head).stdout)
        self.assertEqual(checkpoint["stage"], "verify")
        self.assertEqual(checkpoint["progress"], self.draft["progress"])
        self.assertEqual(checkpoint["options"], self.draft["options"])
        self.reply("VERDICT: APPROVE", 10)
        self.assertIn("p3-r1", self.attempt(3, 20).stdout)
        self.assertEqual(self.code.read_text(), "fixed\n")
        self.assertEqual(self.git("diff", "--cached"), "")

    def snapshot_tree(self):
        index = self.root / "index"
        index.write_bytes((self.repo / ".git/index").read_bytes())
        env = {**os.environ, "GIT_INDEX_FILE": str(index)}
        subprocess.run(["git", "-C", str(self.repo), "add", "-A", "--", ".", ":(top,exclude,literal).review"], env=env, check=True)
        return subprocess.check_output(["git", "-C", str(self.repo), "write-tree"], env=env, text=True).strip()

    def start_batch(self):
        (self.ledger / "worth-snapshot-tree").write_text(self.snapshot_tree() + "\n")
        saved = [name for name in ("snapshot-tree",) if (self.ledger / name).exists()]
        self.save("worth", cycle=1, artifacts=["worth-snapshot-tree", *saved])

    def test_feature05_ac_88_interrupted_offer_names_no_file(self):
        self.save("worth")
        state = json.loads(self.cli("resume", self.head).stdout)
        self.assertEqual((state["interrupted_batch"], state["changed_files"]), (True, []))
        self.assertEqual(self.code.read_text(), "before\n")

    def test_feature05_ac_89_ac_90_interrupted_batch_names_files_and_leaves_them(self):
        self.record_fix()
        self.start_batch()
        self.code.write_text("batch\n")
        (self.repo / "added.txt").write_text("batch\n")
        index = (self.repo / ".git/index").read_bytes()
        state = json.loads(self.cli("resume", self.head).stdout)
        self.assertEqual(state["changed_files"], ["added.txt", "example.txt"])
        self.assertEqual(self.code.read_text(), "batch\n")
        self.assertEqual((self.repo / "added.txt").read_text(), "batch\n")
        self.assertEqual((self.repo / ".git/index").read_bytes(), index)
        self.save("complete", cycle=1, artifacts=["worth-snapshot-tree", "snapshot-tree"])

    def test_feature05_ac_71_batch_stage_refuses_every_reviewer_call(self):
        self.start_batch()
        for phase in (1, 2, 3):
            self.assertIn("does not match", self.attempt(phase, 20, code=11).stderr)

    def test_feature05_ac_72_ac_73_undo_restores_the_batch_only_or_changes_nothing(self):
        self.record_fix()
        self.start_batch()
        before = (self.ledger / "worth-snapshot-tree").read_text().strip()
        self.code.write_text("batch\n")
        (self.repo / "added.txt").write_text("batch\n")
        patch = self.ledger / "worth-batch.diff"
        patch.write_text(self.git("diff", "--binary", before, self.snapshot_tree()))
        undo = ["git", "-C", str(self.repo), "apply", "-R", str(patch)]
        self.code.write_text("edited later\n")
        self.assertNotEqual(subprocess.run(undo, capture_output=True).returncode, 0)
        self.assertEqual(self.code.read_text(), "edited later\n")
        self.assertTrue((self.repo / "added.txt").exists())
        self.code.write_text("batch\n")
        subprocess.run(undo, check=True)
        self.assertEqual(self.code.read_text(), "fixed\n")
        self.assertFalse((self.repo / "added.txt").exists())
        self.assertEqual(self.snapshot_tree(), before)

    def test_ac_36_changed_worktree_head_or_diff_blocks_resume(self):
        self.record_fix()
        self.assertIn("target head changed", self.cli("resume", "different", code=11).stderr)
        self.assertIn("Reviewer", self.attempt(1, 20, code=11).stderr)
        untracked = self.repo / "new.txt"
        untracked.write_text("other\n")
        self.assertIn("working tree changed", self.cli("resume", self.head, code=11).stderr)
        self.assertIn("working tree changed", self.attempt(3, 20, code=11).stderr)
        self.assertEqual(list(self.ledger.glob("*-attempt.json")), [])
        untracked.write_text("extra\n")
        (self.ledger / "fix-cumulative-1.diff").write_text("different")
        self.assertIn("fix diff changed", self.cli("resume", self.head, code=11).stderr)

    def test_ac_37_retry_keeps_attempt_artifacts(self):
        self.save("review")
        self.assertIn("p1-r1", self.attempt(1, 30, code=4).stdout)
        failed_files = {path: path.read_bytes() for path in self.ledger.glob("p1-r1-*")}
        self.reply("VERDICT: REQUEST_CHANGES", 25)
        self.prompt.write_text("Return a verdict for the proposed change.")
        self.assertIn("p1-r2", self.attempt(1, 30).stdout)
        self.assertEqual(failed_files, {path: path.read_bytes() for path in failed_files})
        rounds = [json.loads(row) for row in (self.ledger / "rounds.jsonl").read_text().splitlines()]
        self.assertEqual([(r["tag"], r["exit_code"]) for r in rounds], [("p1-r1", 4), ("p1-r2", 0)])

    def test_ac_159_fix_loop_outlasts_the_round_limit(self):
        self.save("review")
        self.reply("VERDICT: APPROVE", 5)
        self.attempt(1, 30)
        limit = json.loads((self.ledger / "rounds.jsonl").read_text().splitlines()[0])["timeout"]
        with mock.patch.object(fix_state.subprocess, "run", return_value=mock.Mock(returncode=0)) as run, \
                mock.patch.object(fix_state, "resume", return_value={**self.draft, "stage": "review"}), \
                contextlib.redirect_stdout(io.StringIO()):
            args = argparse.Namespace(run=None, target_head=self.head, phase=1, prompt=str(self.prompt), estimate=30,
                                      review_root=str(self.repo), conversation="")
            self.assertEqual(fix_state.launch(args, self.ledger), 0)
        self.assertGreater(run.call_args.kwargs["timeout"],
                           limit + discuss_round.EXIT_GRACE + discuss_round.SIGN_IN_TIMEOUT)

    def test_ac_38_retry_spends_original_budget_across_phases(self):
        self.save("review")
        self.reply("VERDICT: REQUEST_CHANGES", 40)
        self.attempt(1, 50)
        self.record_fix()
        self.reply("NO VERDICT", 35)
        self.attempt(3, 60, code=4)
        self.assertIn('"measured": 75', self.attempt(3, 26, code=10).stdout)
        self.assertFalse((self.ledger / "p3-r2-attempt.json").exists())

    def test_ac_39_interrupted_attempt_reserves_estimate(self):
        self.save("review")
        (self.ledger / "p1-r1-attempt.json").write_text('{"estimate": 60}')
        (self.ledger / "p1-r1-prompt.md").write_text("Original request.")
        denied = self.attempt(1, 41, code=10)
        self.assertIn('"reserved_unknown": 60', denied.stdout)
        self.assertIn('"unknown": ["p1-r1"]', denied.stdout)
        self.reply("VERDICT: APPROVE", 25)
        self.assertIn("p1-r2", self.attempt(1, 40).stdout)
        usage = json.loads(self.cli("usage").stdout)
        self.assertEqual(usage, {"measured": 25, "reserved_unknown": 60, "unknown": ["p1-r1"], "budget": 100})

    def test_ac_39_truncated_reply_cannot_block_budgeted_retry(self):
        self.save("review")
        (self.ledger / "p1-r1-attempt.json").write_text('{"estimate": 60}')
        partial = self.ledger / "p1-r1-reply.json"
        partial.write_bytes(b'{"usage":')
        self.assertIn('"reserved_unknown": 60', self.attempt(1, 41, code=10).stdout)
        self.reply("VERDICT: APPROVE", 25)
        self.assertIn("p1-r2", self.attempt(1, 40).stdout)
        self.assertEqual(partial.read_bytes(), b'{"usage":')
        self.assertIn('"measured": 25', self.cli("usage").stdout)

    def test_ac_105_launch_without_usage_is_reserved_once(self):
        self.save("review")
        response = {"result": "VERDICT: APPROVE", "session_id": "fixture"}
        self.reviewer.write_text(f"#!/bin/sh\nprintf '%s\\n' '{json.dumps(response)}'\n")
        self.assertIn("p1-r1", self.attempt(1, 40).stdout)
        self.assertEqual(sorted(path.name for path in self.ledger.glob("p1-r1-attempt*")), ["p1-r1-attempt.json"])
        row = json.loads((self.ledger / "rounds.jsonl").read_text())
        self.assertEqual(row["usage_state"], "unknown")
        usage = json.loads(self.cli("usage").stdout)
        self.assertEqual(usage, {"measured": 0, "reserved_unknown": 40, "unknown": ["p1-r1"], "budget": 100})
        for path in self.ledger.iterdir():
            self.assertEqual(path.stat().st_mode & 0o077, 0, path)

    def test_ac_39_completed_round_usage_survives_truncated_reply(self):
        self.save("review")
        self.reply("NO VERDICT", 25)
        self.attempt(1, 60, code=4)
        (self.ledger / "p1-r1-reply.json").write_bytes(b'{"usage":')
        usage = json.loads(self.cli("usage").stdout)
        self.assertEqual(usage, {"measured": 25, "reserved_unknown": 0, "unknown": [], "budget": 100})
