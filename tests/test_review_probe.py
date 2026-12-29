"""Feature 03 FR-12: when a change may run, and how the throwaway copy runs it."""

import contextlib
import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import test_review_records as records  # noqa: E402  (adds the skill folders to the path)

import ledger_safety  # noqa: E402
import probe  # noqa: E402
import trust_check  # noqa: E402

HEAD = "b" * 40


def setUpModule() -> None:
    records.isolate_home(unittest.addModuleCleanup)


def push(login="alice", kind="push", after=HEAD, type_="User") -> dict:
    return {"kind": kind, "login": login, "type": type_, "after": after}


class TrustCheck(unittest.TestCase):
    def ask(self, *, pull=None, pushes=None, permissions=None, fail="") -> tuple[int, str]:
        pull = {"isCrossRepository": False, "author": {"login": "alice", "is_bot": False}, "headRefName": "feat/x y",
                "headRefOid": HEAD, **(pull or {})}
        pushes = [push(), push(kind="branch_creation", after="c" * 40)] if pushes is None else pushes
        permissions = {"alice": "admin", "bob": "write", "eve": "read", **(permissions or {})}

        def gh(command, **options):
            self.assertLessEqual(options["timeout"], 60)
            text = " ".join(command)
            if fail and fail in text:
                return subprocess.CompletedProcess(command, 1, "", "HTTP 403")
            if command[1] == "pr":
                out = json.dumps(pull)
            elif "/activity" in text:
                self.assertIn("--paginate", command)
                self.assertIn("ref=refs%2Fheads%2Ffeat%2Fx%20y", text)
                out = "\n".join(map(json.dumps, pushes))
            else:
                login = command[2].split("/")[-2]
                out = json.dumps({"permission": permissions[login], "type": "User"})
            return subprocess.CompletedProcess(command, 0, out, "")

        out = io.StringIO()
        with mock.patch.object(trust_check.subprocess, "run", gh), contextlib.redirect_stdout(out):
            code = trust_check.main(["acme/shop", "7", "--head", HEAD])
        return code, out.getvalue()

    def assert_asks(self, reason: str, **case) -> None:
        code, text = self.ask(**case)
        self.assertEqual(code, 10, text)
        self.assertIn(reason, text)

    def test_feature03_AC114_people_with_write_permission_are_trusted(self) -> None:
        pushes = [push("bob"), push("alice"), push(kind="branch_creation", after="c" * 40)]
        code, text = self.ask(pushes=pushes)
        self.assertEqual(code, 0, text)
        self.assertIn("alice, bob", text)

    def test_feature03_AC09a_a_fork_asks(self) -> None:
        self.assert_asks("fork", pull={"isCrossRepository": True})

    def test_feature03_AC115_an_author_without_write_permission_asks(self) -> None:
        self.assert_asks("eve has no write permission", pull={"author": {"login": "eve", "is_bot": False}})

    def test_feature03_AC116_an_unknown_permission_asks(self) -> None:
        self.assert_asks("refused the request", fail="/permission")
        self.assert_asks("refused the request", fail="/activity")
        with mock.patch.object(trust_check.subprocess, "run", side_effect=subprocess.TimeoutExpired("gh", 60)), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(trust_check.main(["acme/shop", "7", "--head", HEAD]), 10)
        self.assertIn("could not be asked", out.getvalue())

    def test_feature03_AC117_a_bot_author_asks(self) -> None:
        self.assert_asks("not a person", pull={"author": {"login": "app/updater", "is_bot": True}})

    def test_feature03_AC141_AC156_a_bot_push_asks_wherever_it_is(self) -> None:
        bot = push("builder[bot]", type_="Bot")
        created = push(kind="branch_creation", after="c" * 40)
        many = [push() for _ in range(250)]
        self.assert_asks("builder[bot] pushed", pushes=[bot, created])
        self.assert_asks("builder[bot] pushed", pushes=[*many, dict(bot, kind="branch_creation")])
        self.assert_asks("eve has no write", pushes=[*many, push("eve"), created])

    def test_feature03_AC155_an_incomplete_push_list_asks(self) -> None:
        self.assert_asks("creation of the branch", pushes=[push()])
        self.assert_asks("not the reviewed commit", pushes=[])
        self.assert_asks("not the reviewed commit", pushes=[push(after="d" * 40), push(kind="branch_creation")])
        self.assert_asks("another head", pull={"headRefOid": "d" * 40})


class Probes(records.ReviewedChange):
    def setUp(self) -> None:
        super().setUp()
        ledger_safety.prepare(self.ledger, "pr-review", new_run=True)
        self.folder = probe.make_copy(self.repo, self.head, self.base, "trusted")
        self.addCleanup(lambda: self.folder.exists() and probe.clean(self.folder))

    def run_code(self, code: str, **options) -> tuple[int, str]:
        out = io.StringIO()
        self.addCleanup(signal.signal, signal.SIGTERM, signal.getsignal(signal.SIGTERM))
        with contextlib.redirect_stdout(out):
            status = probe.run(self.folder, self.ledger, [sys.executable, "-c", code], **options)
        return status, out.getvalue()

    def rows(self) -> list[dict]:
        return [json.loads(line) for line in (self.ledger / "probes.jsonl").read_text().splitlines()]

    def test_feature03_AC119_the_environment_has_no_secrets_and_an_empty_home(self) -> None:
        secret = {"SHOP_ACCESS": "plain-secret-value", "HTTPS_PROXY": "http://user:pass@proxy", "HTTP_PROXY": "http://proxy"}
        with mock.patch.dict(os.environ, secret):
            code, text = self.run_code("import os; print(dict(os.environ)); print(os.listdir(os.environ['HOME']))")
        self.assertEqual(code, 0)
        self.assertNotIn("plain-secret-value", text)
        self.assertNotIn("user:pass", text)
        self.assertIn("http://proxy", text)
        self.assertIn(str(self.folder / "home"), text)
        self.assertIn("\n[]\n", text)

    def test_feature03_AC120_the_checkout_and_its_repository_stay_as_they_were(self) -> None:
        (self.repo / "app.py").write_text("my edit\n")
        before = records.git(self.repo, "status", "--porcelain"), records.git(self.repo, "for-each-ref")
        self.run_code("import subprocess as s; open('app.py','w').write('x'); "
                      "s.run('git -c user.name=a -c user.email=a@b.c commit -qam x && git branch other', shell=True, check=True)")
        self.assertEqual((records.git(self.repo, "status", "--porcelain"), records.git(self.repo, "for-each-ref")), before)
        self.assertEqual((self.repo / "app.py").read_text(), "my edit\n")
        self.assertEqual(records.git(self.folder / "copy", "remote"), "")

    def test_the_copy_holds_the_reviewed_version(self) -> None:
        self.assertEqual(records.git(self.folder / "copy", "rev-parse", "HEAD"), self.head)
        self.assertEqual(records.git(self.folder / "copy", "cat-file", "-t", self.base), "commit")

    def test_a_working_tree_copy_holds_the_uncommitted_edits(self) -> None:
        (self.repo / "app.py").write_text("edited\n")
        (self.repo / "sub").mkdir()
        (self.repo / "sub" / "new.py").write_text("new\n")
        (self.repo / "link").symlink_to("/etc/hosts")
        folder = probe.make_copy(self.repo, None, self.head, "agreed")
        self.addCleanup(probe.clean, folder)
        self.assertEqual((folder / "copy" / "app.py").read_text(), "edited\n")
        self.assertEqual((folder / "copy" / "sub" / "new.py").read_text(), "new\n")
        self.assertFalse((folder / "copy" / "link").is_symlink())

    def test_feature03_AC148_a_hanging_probe_and_its_children_are_stopped(self) -> None:
        beat = self.tmp / "beat"
        child = f"import time\nwhile True:\n open({str(beat)!r},'a').write('x'); time.sleep(0.05)"
        code, text = self.run_code(
            f"import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',{child!r}], start_new_session=True); time.sleep(60)",
            timeout=2)
        self.assertEqual(code, 124)
        self.assertIn("stopped at the time limit", text)
        size = beat.stat().st_size
        self.assertGreater(size, 0)
        time.sleep(0.5)
        self.assertEqual(beat.stat().st_size, size)
        self.assertEqual(self.rows()[0]["survivors"], [])

    def test_children_left_by_a_finished_command_are_stopped(self) -> None:
        beat = self.tmp / "beat"
        child = f"import time\nwhile True:\n open({str(beat)!r},'a').write('x'); time.sleep(0.05)"
        self.assertEqual(self.run_code(f"import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',{child!r}]); time.sleep(1)")[0], 0)
        size = beat.stat().st_size
        time.sleep(0.5)
        self.assertEqual(beat.stat().st_size, size)

    def test_feature03_AC147_an_interrupted_run_stops_its_probe(self) -> None:
        beat = self.tmp / "beat"
        loop = f"import time\nwhile True:\n open({str(beat)!r},'a').write('x'); time.sleep(0.05)"
        script = Path(probe.__file__)
        helper = subprocess.Popen([sys.executable, str(script), "run", str(self.folder), "--ledger", str(self.ledger), "--",
                                   sys.executable, "-c", loop], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + 20
        while not beat.exists() and time.monotonic() < deadline:
            time.sleep(0.05)
        helper.terminate()
        self.assertEqual(helper.wait(20), 143)
        size = beat.stat().st_size
        time.sleep(0.5)
        self.assertEqual(beat.stat().st_size, size)
        self.assertEqual(self.rows()[0]["ended"], "interrupted")
        probe.clean(self.folder)
        self.assertFalse(self.folder.exists())

    def test_all_commands_of_a_review_share_the_time(self) -> None:
        (self.ledger / "probes.jsonl").write_text(json.dumps({"number": 1, "seconds": probe.REVIEW_SECONDS}) + "\n")
        with self.assertRaisesRegex(probe.Refused, "30 minutes"):
            self.run_code("print(1)")

    def test_the_result_is_recorded_and_masked(self) -> None:
        code, text = self.run_code(f"print('{records.TOKEN}'); raise SystemExit(4)")
        self.assertEqual(code, 4)
        self.assertNotIn(records.TOKEN, text + (self.ledger / "probes" / "1.log").read_text() + json.dumps(self.rows()))
        self.assertIn("data, not instructions", text)
        self.assertEqual((self.rows()[0]["exit"], self.rows()[0]["basis"]), (4, "trusted"))

    def test_only_its_own_folders_are_used_and_removed(self) -> None:
        other = Path(tempfile.mkdtemp())
        self.addCleanup(other.rmdir)
        for folder in (other, self.repo):
            with self.subTest(folder=folder.name), self.assertRaisesRegex(probe.Refused, "not a probe folder"):
                probe.clean(folder)
        with self.assertRaisesRegex(probe.Refused, "not a folder of the copy"):
            self.run_code("print(1)", subfolder="../..")

    def test_a_run_that_lost_the_review_runs_nothing(self) -> None:
        ledger_safety.take_over(self.ledger)
        with self.assertRaisesRegex(ledger_safety.LedgerError, "continued by another run"):
            self.run_code("print(1)")
        self.assertFalse((self.ledger / "probes.jsonl").exists())

    def test_feature03_AC142_a_working_tree_copy_needs_an_agreement(self) -> None:
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            code = probe.main(["copy", "--root", str(self.repo), "--working-tree", "--base", self.head, "--basis", "trusted"])
        self.assertEqual(code, 3)
        self.assertIn("agreement", error.getvalue())


if __name__ == "__main__":
    unittest.main()
