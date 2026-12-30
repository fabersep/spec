"""Feature 05: faber-pr-review handoff file and the faber-pr-review-and-fix loop helpers."""

import argparse
import contextlib
import io
import json
import os
import stat
import subprocess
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from isolated_home import isolate_home  # noqa: E402

TOKEN = "ghp_" + "Z" * 36


def setUpModule() -> None:
    isolate_home(unittest.addModuleCleanup)
    # The findings of this module point into no real repository; test_review_records.py checks the quotes.
    unquoted = mock.patch.object(review_result, "_source_errors", return_value=[])
    unquoted.start()
    unittest.addModuleCleanup(unquoted.stop)
    # Nor do they come from saved turns; test_review_turns.py checks those.
    untraced = [mock.patch.object(review_result, name, return_value=empty) for name, empty in (("_turn_errors", []), ("_source_error", ""))]
    for patch in untraced:
        patch.start()
        unittest.addModuleCleanup(patch.stop)


LOOKED = {"execution": {"ran": [], "untried": [], "reason": "Fixture."}, "turns": {"1": {"status": "done", "examined": ["app.py"]}, "2": {"status": "off", "reason": "Fixture."}, "3": {"status": "done", "examined": ["AGENTS.md"]}}}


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


def decided(cand: dict) -> dict:
    """The candidate with a default decision when it needs one and the test does not set it."""
    cand = {"proof": "exact", "quote": "fixture quote", **cand}
    if cand["disposition"] not in review_result.DECIDED:
        return cand
    decision = {"MINOR": "WORTH", "MAJOR": "MUST"}.get(cand["severity"], "CRITICAL")
    return {"original_severity": cand["severity"], "decision": decision, "decision_reason": "Fixture reason.",
            "family": "logic", **cand}


def record_for(data: dict, threshold: int = 80, extra: list | None = None) -> dict:
    """The verified record a handoff draft was derived from (minor and debt counts as candidates)."""
    def cand(finding: dict, disposition: str) -> dict:
        return dict(finding, disposition=disposition)

    filler = {"axis": "tests", "anchor": "src/app.py:1", "evidence": "-", "proposed_fix": "-"}
    candidates = [cand(f, "actionable") for f in data["actionable_findings"]]
    candidates += [cand(f, "unconfirmed") for f in data["unconfirmed_critical"]]
    candidates += [
        dict(filler, id=f"M-{i}", severity="MINOR", confidence=90, disposition="minor")
        for i in range(data["minor_count"])
    ]
    candidates += [
        dict(filler, id=f"D-{i}", severity="MAJOR", confidence=90, disposition="debt")
        for i in range(data["existing_debt_count"])
    ]
    return {
        "record_version": 1,
        "target": data["target"],
        "base_sha": data["base_sha"],
        "head_sha": data["head_sha"],
        "diff_fingerprint": None if data["head_sha"] else "sha256:" + "c" * 64,
        "confidence_threshold": threshold,
        "candidates": [decided(c) for c in candidates + (extra or [])],
        "owner_questions": data["owner_questions"],
        "uncovered_files": data["uncovered_files"],
        **LOOKED,
    }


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
        review_result.record(self.ledger, record_for(data), [])
        path = self.ledger / "result.draft.json"
        path.write_text(json.dumps(data))
        return path

    def handoff(self, data: dict, roots: list | None = None) -> Path:
        review_result.record(self.ledger, record_for(data), roots or [])
        return review_result.write(self.ledger, data, roots or [])

    def git(self, repo: Path, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(repo), "-c", "core.hooksPath=/dev/null",
             "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
             "-c", "commit.gpgSign=false", *args],
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    def checkout_fixture(self) -> tuple[Path, str, str]:
        checkout = self.root / "original"
        checkout.mkdir()
        self.git(checkout, "init", "-q")
        (checkout / "tracked.txt").write_text("base\n")
        self.git(checkout, "add", "tracked.txt")
        self.git(checkout, "commit", "-qm", "base")
        (checkout / "tracked.txt").write_text("reviewed\n")
        self.git(checkout, "commit", "-qam", "reviewed")
        return checkout, self.git(checkout, "rev-parse", "HEAD~"), self.git(checkout, "rev-parse", "HEAD")

    def test_AC46_AC49_AC50_original_checkout_overrides_wrong_draft_even_when_dirty(self) -> None:
        checkout, base, head = self.checkout_fixture()
        worktree = self.root / "review"
        self.git(checkout, "worktree", "add", "--detach", str(worktree), head)
        (checkout / "tracked.txt").write_text("dirty\n")
        data = draft(base_sha=base, head_sha=head, head_matches_local=False)
        path = self.write_draft(data)
        code, out = quiet(review_result.main, ["write", str(self.ledger), str(path),
                                               "--local-checkout", str(checkout)])
        self.assertEqual(code, 0, out)
        target = self.ledger / "result.json"
        self.assertTrue(review_result.read(target, head)["head_matches_local"])
        self.git(checkout, "reset", "--hard", base)
        data["head_matches_local"] = True
        data["action"] = "fix"
        data["post_fix"] = {"findings": {"F-1": "ADDRESSED"}}
        roots = [str(worktree), str(checkout)]
        git_dir = self.git(worktree, "rev-parse", "--absolute-git-dir")
        with mock.patch.dict(os.environ, {"GIT_DIR": git_dir, "GIT_WORK_TREE": str(worktree)}):
            target = review_result.write(self.ledger, data, roots, checkout)
        self.assertFalse(review_result.read(target, head)["head_matches_local"])
        self.assertEqual(self.git(worktree, "rev-parse", "HEAD"), head)
        for unknown in (None, self.root / "missing", self.root):
            with self.subTest(unknown=unknown):
                target = review_result.write(self.ledger, data, roots, unknown)
                self.assertFalse(review_result.read(target, head)["head_matches_local"])

    def test_AC47_live_commit_check_refuses_stale_or_unconfirmed_match(self) -> None:
        checkout, base, head = self.checkout_fixture()
        data = draft(base_sha=base, head_sha=head)
        review_result.record(self.ledger, record_for(data), [])
        target = review_result.write(self.ledger, data, [])
        check = ["check", str(target), "--head", head, "--local-checkout", str(checkout)]
        code, message = quiet(review_result.main, check)
        self.assertEqual(code, 1)
        self.assertIn("sync it and review again", message)
        review_result.write(self.ledger, data, [], checkout)
        self.assertEqual(quiet(review_result.main, check)[0], 0)
        self.assertEqual(quiet(review_result.main, ["check", str(target), "--local-checkout", str(checkout)])[0], 1)
        self.git(checkout, "checkout", "--detach", base)
        code, message = quiet(review_result.main, check)
        self.assertEqual(code, 1)
        self.assertIn("sync it and review again", message)
        self.assertEqual(quiet(review_result.main, ["check", str(target), "--head", head])[0], 0)

    def working_tree_check(self, checkout, base):
        args = ["working-tree-fingerprint", str(checkout), base, "--ledger", str(self.ledger)]
        code, out = quiet(review_result.main, args + ["--review-input"])
        self.assertEqual(code, 0, out)
        capture = json.loads(out)
        self.assertEqual(quiet(review_result.main, args), (0, capture["diff_fingerprint"] + "\n"))
        data = draft(target="working-tree", pr_state="local", base_sha=base, head_sha=None)
        rec = record_for(data)
        rec["diff_fingerprint"] = capture["diff_fingerprint"]
        review_result.record(self.ledger, rec, [])
        target = review_result.write(self.ledger, data, [], checkout)
        self.assertFalse(review_result.read(target)["head_matches_local"])
        check = ["check", str(target), "--local-checkout", str(checkout)]
        self.assertEqual(quiet(review_result.main, check)[0], 0)
        return capture, check

    def test_AC48_AC52_AC53_AC54_working_tree_target_checks_diff_and_base(self) -> None:
        checkout, _, base = self.checkout_fixture()
        tracked = checkout / "tracked.txt"
        tracked.write_text("change under review\n")
        capture, check = self.working_tree_check(checkout, base)
        self.assertIn("+change under review", capture["tracked_diff"])
        tracked.write_text("different change\n")
        code, out = quiet(review_result.main, check)
        self.assertEqual(code, 1, out)
        self.assertIn("no longer matches", out)
        tracked.write_text("change under review\n")
        self.git(checkout, "commit", "--allow-empty", "-qm", "move HEAD")
        code, out = quiet(review_result.main, check)
        self.assertEqual(code, 1, out)
        self.assertIn("review the current diff again", out)

    def test_feature03_AC71_line_ending_warning_allows_capture_and_AC52_pre_edit_check(self):
        checkout, _, base = self.checkout_fixture()
        self.git(checkout, "config", "core.autocrlf", "true")
        self.git(checkout, "config", "core.safecrlf", "warn")
        tracked = checkout / "tracked.txt"
        tracked.write_bytes(b"reviewed change\n")
        capture, check = self.working_tree_check(checkout, base)
        self.assertIn("+reviewed change", capture["tracked_diff"])
        self.assertEqual(self.git(checkout, "config", "core.safecrlf"), "warn")
        tracked.write_bytes(b"later change\n")
        code, out = quiet(review_result.main, check)
        self.assertEqual(code, 1, out)
        self.assertIn("no longer matches", out)

    def test_feature03_AC72_unsupported_encoding_reports_recovery_and_AC59_blocks_edits(self):
        checkout, _, base = self.checkout_fixture()
        tracked = checkout / "tracked.txt"
        tracked.write_text("reviewed change\n")
        new = checkout / "latin1.txt"
        _, check = self.working_tree_check(checkout, base)
        capture = ["working-tree-fingerprint", str(checkout), base, "--review-input"]
        for path, label in ((tracked, "tracked diff"), (new, "latin1.txt")):
            with self.subTest(path=path.name):
                path.write_bytes(b"caf\xe9\n")
                for args in (capture, check):
                    code, out = quiet(review_result.main, args)
                    self.assertEqual(code, 1, out)
                    self.assertIn(label, out)
                    self.assertIn("invalid UTF-8", out)
                    self.assertIn("review again", out)
                    self.assertNotIn("diff_fingerprint", out)
                if path == tracked:
                    tracked.write_text("reviewed change\n")

    def test_AC51_contradictory_pins_rejected_on_record_and_reload(self):
        rec = record_for(draft(target="working-tree", head_sha=None))
        valid = review_result.record(self.ledger, rec, [])
        for changes in ({"head_sha": rec["base_sha"]}, {"head_sha": rec["base_sha"], "diff_fingerprint": None},
                        {"base_sha": None}, {"diff_fingerprint": None}, {"target": "#42"}):
            with self.subTest(changes=changes):
                invalid = dict(rec, **changes)
                with self.assertRaises(review_result.Invalid):
                    review_result.record(self.ledger, invalid, [])
                valid.write_text(json.dumps(invalid))
                with self.assertRaises(review_result.Invalid):
                    review_result.load_record(self.ledger)

    def test_feature03_AC63_AC64_AC65_untracked_only_and_exclusions(self):
        checkout, _, base = self.checkout_fixture()
        self.ledger = checkout / "review[1]"
        ledger_safety.prepare(self.ledger, "pr-review", new_run=True)
        (checkout / ".git/info/exclude").write_text("scratch.*\n")
        (checkout / "scratch.tmp").write_text("ignored")
        (checkout / "new module.py").write_text("value = 1\n")
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.root / "other")}):
            capture, check = self.working_tree_check(checkout, base)
        self.assertEqual(capture["tracked_diff"], "")
        self.assertEqual(capture["new_files"], [{"path": "new module.py", "content": "value = 1\n",
                                                "mode": oct((checkout / "new module.py").stat().st_mode)}])
        (checkout / "scratch.tmp").write_text("still ignored")
        (self.ledger / "report.md").write_text("new report")
        self.assertEqual(quiet(review_result.main, check)[0], 0)

    def test_AC55_AC56_AC57_and_feature03_AC70_mixed_capture(self):
        checkout, _, base = self.checkout_fixture()
        tracked = checkout / "tracked.txt"
        tracked.write_text("staged\n")
        self.git(checkout, "add", "tracked.txt")
        tracked.write_text("import new\n")
        new = checkout / "new.py"
        new.write_text("initial")
        index = checkout / ".git/index"
        before = index.read_bytes()
        capture, check = self.working_tree_check(checkout, base)
        self.assertEqual(index.read_bytes(), before)
        self.assertIn("+import new", capture["tracked_diff"])
        self.assertEqual(capture["new_files"][0]["content"], "initial")
        other = checkout / "new_test.py"
        other.touch()
        self.assertEqual(quiet(review_result.main, check)[0], 1)
        other.unlink()
        new.write_text("edited")
        self.assertEqual(quiet(review_result.main, check)[0], 1)
        new.unlink()
        self.assertEqual(quiet(review_result.main, check)[0], 1)
        new.write_text("initial")
        self.assertEqual(quiet(review_result.main, check)[0], 0)
        mode = new.stat().st_mode
        new.chmod(mode | stat.S_IXUSR)
        self.assertEqual(quiet(review_result.main, check)[0], 1)
        new.chmod(mode)
        self.git(checkout, "add", "new.py")
        self.assertEqual(quiet(review_result.main, check)[0], 1)

    def test_feature03_AC66_AC67_masked_links_and_new_contents(self):
        checkout, _, base = self.checkout_fixture()
        outside = self.root / TOKEN
        outside.write_text("private destination")
        (checkout / "link").symlink_to(outside)
        new = checkout / "new.txt"
        new.write_text(TOKEN)
        capture, check = self.working_tree_check(checkout, base)
        self.assertTrue(capture["secrets_detected"])
        self.assertNotIn(TOKEN, str(capture))
        self.assertNotIn("private destination", str(capture))
        self.assertIn("[REDACTED:", capture["new_files"][0]["content"])
        outside.write_text("unrelated change")
        self.assertEqual(quiet(review_result.main, check)[0], 0)
        new.write_text("ghp_" + "Y" * 36)
        self.assertEqual(quiet(review_result.main, check)[0], 1)

    def test_binary_secret_is_flagged_without_emitting_the_body(self):
        checkout, _, base = self.checkout_fixture()
        new = checkout / "image.bin"
        new.write_bytes(b"\0" + TOKEN.encode())
        capture, check = self.working_tree_check(checkout, base)
        self.assertTrue(capture["secrets_detected"])
        self.assertTrue(capture["new_files"][0]["binary"])
        self.assertNotIn("content", capture["new_files"][0])
        new.write_bytes(b"\0edited")
        self.assertEqual(quiet(review_result.main, check)[0], 1)

    def test_oversize_capture_reports_recovery_without_partial_output(self):
        checkout, _, base = self.checkout_fixture()
        with (checkout / "large.dat").open("wb") as stream:
            stream.truncate(16 * 1024 * 1024 + 1)
        args = ["working-tree-fingerprint", str(checkout), base, "--review-input"]
        code, out = quiet(review_result.main, args)
        self.assertEqual(code, 1)
        self.assertIn("16 MiB", out)
        self.assertIn("review again", out)
        self.assertNotIn("diff_fingerprint", out)

    def test_feature03_AC73_dirty_submodule_stops_capture_and_pre_edit_check(self):
        checkout, _, _ = self.checkout_fixture()
        library = self.root / "library"
        library.mkdir()
        self.git(library, "init", "-q")
        (library / "lib.txt").write_text("v1\n")
        self.git(library, "add", "lib.txt")
        self.git(library, "commit", "-qm", "lib")
        self.git(checkout, "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(library), "lib")
        self.git(checkout, "commit", "-qm", "add submodule")
        base = self.git(checkout, "rev-parse", "HEAD")
        (checkout / "tracked.txt").write_text("reviewed change\n")
        _, check = self.working_tree_check(checkout, base)
        capture = ["working-tree-fingerprint", str(checkout), base, "--review-input"]
        for name in ("lib.txt", "extra.txt"):
            with self.subTest(changed=name):
                (checkout / "lib" / name).write_text("edit inside the submodule\n")
                for args in (capture, check):
                    code, out = quiet(review_result.main, args)
                    self.assertEqual(code, 1, out)
                    self.assertIn("submodule 'lib'", out)
                    self.assertIn("review again", out)
                    self.assertNotIn("diff_fingerprint", out)
                if name == "lib.txt":
                    self.git(checkout / "lib", "checkout", "--", "lib.txt")
                else:
                    (checkout / "lib" / name).unlink()
        self.assertEqual(quiet(review_result.main, check)[0], 0)

    def test_AC53_moved_clean_submodule_stops_edits_even_when_ignored(self):
        checkout, _, _ = self.checkout_fixture()
        library = self.root / "library"
        library.mkdir()
        self.git(library, "init", "-q")
        (library / "lib.txt").write_text("v1\n")
        self.git(library, "add", "lib.txt")
        self.git(library, "commit", "-qm", "lib v1")
        self.git(checkout, "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(library), "lib")
        self.git(checkout, "commit", "-qm", "add submodule")
        base = self.git(checkout, "rev-parse", "HEAD")
        self.git(checkout, "config", "diff.ignoreSubmodules", "all")
        (checkout / "tracked.txt").write_text("reviewed change\n")
        before, check = self.working_tree_check(checkout, base)
        sub = checkout / "lib"
        original_sub_head = self.git(sub, "rev-parse", "HEAD")
        (sub / "lib.txt").write_text("v2\n")
        self.git(sub, "add", "lib.txt")
        self.git(sub, "commit", "-qm", "lib v2")
        moved_sub_head = self.git(sub, "rev-parse", "HEAD")
        code, out = quiet(review_result.main, check)
        self.assertEqual(code, 1, out)
        self.assertIn("no longer matches", out)
        code, out = quiet(review_result.main, ["working-tree-fingerprint", str(checkout), base, "--review-input"])
        self.assertEqual(code, 0, out)
        after = json.loads(out)
        self.assertNotEqual(after["diff_fingerprint"], before["diff_fingerprint"])
        self.assertIn(moved_sub_head, after["tracked_diff"])
        self.assertEqual(self.git(checkout, "config", "diff.ignoreSubmodules"), "all")
        self.git(sub, "checkout", "-q", original_sub_head)
        self.assertEqual(quiet(review_result.main, check)[0], 0)

    def test_feature03_AC74_secret_in_changed_tracked_or_staged_binary_sets_indicator(self):
        checkout, _, _ = self.checkout_fixture()
        asset = checkout / "asset.bin"
        asset.write_bytes(b"\0clean")
        self.git(checkout, "add", "asset.bin")
        self.git(checkout, "commit", "-qm", "asset")
        base = self.git(checkout, "rev-parse", "HEAD")
        args = ["working-tree-fingerprint", str(checkout), base, "--review-input"]

        def capture():
            code, out = quiet(review_result.main, args)
            self.assertEqual(code, 0, out)
            self.assertNotIn(TOKEN, out)
            return json.loads(out)

        asset.write_bytes(b"\0still clean")
        self.assertFalse(capture()["secrets_detected"])
        asset.write_bytes(b"\0" + TOKEN.encode())
        changed = capture()
        self.assertTrue(changed["secrets_detected"])
        self.assertIn("[binary omitted]", changed["tracked_diff"])
        asset.write_bytes(b"\0clean")
        added = checkout / "added.bin"
        added.write_bytes(b"\0" + TOKEN.encode())
        self.git(checkout, "add", "added.bin")
        staged = capture()
        self.assertTrue(staged["secrets_detected"])
        self.assertEqual(staged["new_files"], [])

    def test_feature03_AC75_tracked_binary_over_budget_stops_capture(self):
        checkout, _, _ = self.checkout_fixture()
        large = checkout / "large.bin"
        large.write_bytes(b"\0")
        self.git(checkout, "add", "large.bin")
        self.git(checkout, "commit", "-qm", "large")
        base = self.git(checkout, "rev-parse", "HEAD")
        with large.open("ab") as stream:
            stream.truncate(16 * 1024 * 1024 + 1)
        real_git = review_result._checkout_git
        seen = []

        def spy_git(repo, *args):
            seen.append(args)
            return real_git(repo, *args)

        with mock.patch.object(review_result, "_checkout_git", side_effect=spy_git):
            code, out = quiet(review_result.main, ["working-tree-fingerprint", str(checkout), base, "--review-input"])
        self.assertEqual(code, 1, out)
        self.assertIn("16 MiB at 'large.bin'", out)
        self.assertIn("commit large binary files", out)
        self.assertNotIn("diff_fingerprint", out)
        self.assertFalse(
            any(args[:2] == ("diff", "--binary") for args in seen),
            "budget check must stop before buffering git diff --binary",
        )
        with large.open("wb") as stream:
            stream.write(b"\0")
            stream.truncate(10 * 1024 * 1024)
        with (checkout / "extra.dat").open("wb") as stream:
            stream.truncate(7 * 1024 * 1024)
        code, out = quiet(review_result.main, ["working-tree-fingerprint", str(checkout), base, "--review-input"])
        self.assertEqual(code, 1, out)
        self.assertIn("16 MiB at 'extra.dat'", out)
        self.assertNotIn("diff_fingerprint", out)

    def test_non_posix_working_tree_capture_fails_closed(self):
        checkout, _, base = self.checkout_fixture()
        (checkout / "new.py").write_text("x = 1\n")
        with mock.patch.object(review_result, "_POSIX_SAFE_OPEN", False):
            code, out = quiet(review_result.main, ["working-tree-fingerprint", str(checkout), base, "--review-input"])
        self.assertEqual(code, 1, out)
        self.assertIn("POSIX", out)
        self.assertIn("review a commit instead", out)
        self.assertNotIn("diff_fingerprint", out)

    def test_feature03_AC76_symlinked_checkout_path_captures_new_files(self):
        checkout, _, base = self.checkout_fixture()
        (checkout / "new.py").write_text("print('new')\n")
        alias = self.root / "alias"
        alias.symlink_to(checkout, target_is_directory=True)
        args = ["working-tree-fingerprint", str(alias), base, "--review-input"]
        code, out = quiet(review_result.main, args)
        self.assertEqual(code, 0, out)
        self.assertEqual(json.loads(out)["new_files"][0]["content"], "print('new')\n")
        direct = ["working-tree-fingerprint", str(checkout), base]
        self.assertEqual(quiet(review_result.main, direct)[1], json.loads(out)["diff_fingerprint"] + "\n")

    def test_AC60_snapshot_tolerates_strict_line_ending_setting(self):
        skill = (ROOT / "skills" / "faber-pr-review-and-fix" / "SKILL.md").read_text()
        self.assertIn('GIT_INDEX_FILE="$tmp_index" git -c core.safecrlf=false add -A -- .', skill)
        self.assertIn('trap \'rm -f "$tmp_index"\' EXIT', skill)
        checkout, _, _ = self.checkout_fixture()
        self.git(checkout, "config", "core.autocrlf", "true")
        self.git(checkout, "config", "core.safecrlf", "true")
        (checkout / "new.txt").write_bytes(b"lf only\n")
        index = checkout / ".git/index"
        before = index.read_bytes()
        temporary = self.root / "index"
        temporary.write_bytes(before)
        with mock.patch.dict(os.environ, {"GIT_INDEX_FILE": str(temporary)}):
            with self.assertRaises(subprocess.CalledProcessError):
                self.git(checkout, "add", "-A", "--", ".")
            temporary.write_bytes(before)
            self.git(checkout, "-c", "core.safecrlf=false", "add", "-A", "--", ".")
            tree = self.git(checkout, "write-tree")
        self.assertIn("new.txt", self.git(checkout, "ls-tree", "--name-only", tree).splitlines())
        self.assertEqual(index.read_bytes(), before)
        self.assertEqual(self.git(checkout, "config", "core.safecrlf"), "true")

    def test_AC58_snapshot_diff_keeps_fix_to_original_untracked_file(self):
        checkout, _, _ = self.checkout_fixture()
        new = checkout / "new.py"
        new.write_text("original\n")
        (checkout / "scratch").write_text("unrelated\n")
        index = checkout / ".git/index"
        before = index.read_bytes()
        temporary = self.root / "index"

        def snapshot():
            temporary.write_bytes(before)
            with mock.patch.dict(os.environ, {"GIT_INDEX_FILE": str(temporary)}):
                self.git(checkout, "add", "-A", "--", ".")
                return self.git(checkout, "write-tree")

        original = snapshot()
        new.write_text("fixed\n")
        diff = self.git(checkout, "diff", "--binary", original, snapshot(), "--", ":(literal)new.py")
        self.assertIn("-original\n+fixed", diff)
        self.assertNotIn("scratch", diff)
        self.assertEqual(index.read_bytes(), before)

    def test_AC59_unsupported_input_fails_closed(self):
        checkout, _, base = self.checkout_fixture()
        (checkout / "new.txt").touch()
        _, check = self.working_tree_check(checkout, base)
        self.git(checkout, "init", "-q", "nested")
        code, out = quiet(review_result.main, check)
        self.assertEqual(code, 1)
        self.assertIn("nested", out)
        self.assertIn("review again", out)

    def test_AC03_every_review_writes_versioned_handoff_file_private_to_the_user(self) -> None:
        path = self.write_draft(draft())
        code, _ = quiet(review_result.main, ["write", str(self.ledger), str(path)])
        self.assertEqual(code, 0)
        result = self.ledger / "result.json"
        data = json.loads(result.read_text())
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(set(review_result.FIELDS) | {"verified_record_sha256", "decisions", "skip_count", *review_result.RUN_FIELDS} - {"author_rated"}, set(data))
        self.assertEqual(stat.S_IMODE(os.stat(self.ledger).st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(os.stat(result).st_mode), 0o600)
        self.assertFalse(path.exists(), "the unmasked draft must not stay in the ledger")
        self.assertEqual(data["ledger_path"], "")
        self.assertEqual(quiet(review_result.main, ["check", str(result)])[0], 0)

    def test_AC04_only_blocking_findings_are_listed_and_the_rest_counted(self) -> None:
        minor = dict(draft()["actionable_findings"][0], id="F-2", severity="MINOR")
        bad = draft(actionable_findings=draft()["actionable_findings"] + [minor])
        self.assertTrue(any("only BLOCKER and MAJOR" in e for e in review_result.validate(bad)))
        target = self.handoff(draft())
        data = json.loads(target.read_text())
        self.assertEqual([f["id"] for f in data["actionable_findings"]], ["F-1"])
        self.assertEqual((data["minor_count"], data["existing_debt_count"]), (2, 3))

    def test_AC05_anchors_are_repository_relative(self) -> None:
        worktree = self.root / "faber-review-pr-42-x1"
        worktree.mkdir()
        finding = dict(draft()["actionable_findings"][0], anchor=f"{worktree}/src/app.py:12")
        finding["evidence"] = f"see {worktree}/src/app.py"
        data = draft(actionable_findings=[finding], uncovered_files=[])
        target = self.handoff(data, [str(worktree)])
        text = target.read_text()
        self.assertNotIn(str(worktree), text)
        self.assertEqual(json.loads(text)["actionable_findings"][0]["anchor"], "src/app.py:12")
        outside = dict(finding, anchor="/elsewhere/app.py:3")
        with self.assertRaises(review_result.Invalid):
            self.handoff(draft(actionable_findings=[outside]), [str(worktree)])

    def test_AC06_secrets_are_masked_in_the_handoff_file(self) -> None:
        finding = dict(draft()["actionable_findings"][0], evidence=f'GITHUB_TOKEN = "{TOKEN}"')
        target = self.handoff(draft(actionable_findings=[finding]))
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
        with self.assertRaisesRegex(review_result.Invalid, "verdict 'NEEDS_DECISION' does not match"):
            self.handoff(dict(mixed, verdict="NEEDS_DECISION"))
        target = self.handoff(mixed)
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
        target = self.handoff(handoff)
        self.assertEqual(review_result.read(target)["uncached_tokens"], 300)
        rows = [
            {"tag": "p1-r1", "exit_code": 4, "usage": {"total_tokens": 40}},
            {"tag": "p1-r2", "exit_code": 0, "usage": {"total_tokens": 80}},
            {"tag": "p2-r1", "exit_code": 3, "usage": {}},
        ]
        (self.ledger / "rounds.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
        target = review_result.write(self.ledger, handoff, [])
        self.assertEqual(review_result.read(target)["uncached_tokens"], 120)
        target = self.handoff(draft())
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
        target = self.handoff(data)
        self.assertEqual(json.loads(target.read_text())["checks_status"], "declined")


F1 = {
    "id": "F-1",
    "severity": "MAJOR",
    "axis": "architecture",
    "confidence": 92,
    "anchor": "src/preview.py:2",
    "evidence": "preview includes archived records that export excludes",
    "proposed_fix": "filter archived records as export does",
}
OQ1 = {"id": "OQ-1", "text": "Keep archived records for 30 or 90 days?", "recommended_default": "90 days"}


class RecordFixture(unittest.TestCase):

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = Path(self.tmp.name) / "reviews" / "demo" / "2026-12-15-feature-preview"
        self.result = self.ledger / "result.json"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def record(self, candidates: list, questions=(), uncovered=(), head="b" * 40, threshold=80) -> None:
        rec = {
            "record_version": 1,
            "target": "#42",
            "base_sha": "a" * 40,
            "head_sha": head,
            "diff_fingerprint": None,
            "confidence_threshold": threshold,
            "candidates": [decided(c) for c in candidates],
            "owner_questions": list(questions),
            "uncovered_files": list(uncovered),
            **LOOKED,
        }
        review_result.record(self.ledger, rec, [])

    def pinned(self, **overrides) -> dict:
        """A draft carrying only the run metadata; the verified fields come from the record."""
        data = draft(**overrides)
        for field in review_result.DERIVED:
            if field not in overrides:
                del data[field]
        return data


class TestVerifiedRecord(RecordFixture):
    """Feature 05 FR-02: the handoff is derived from and checked against the verified set."""

    def test_AC40_known_major_and_owner_question_give_request_changes(self) -> None:
        self.record([dict(F1, disposition="actionable")], [OQ1])
        data = review_result.read(review_result.write(self.ledger, self.pinned(), []))
        self.assertEqual(data["verdict"], "REQUEST_CHANGES")
        self.assertEqual(_ids(data["actionable_findings"]), ["F-1"])
        self.assertEqual(data["owner_questions"], [OQ1])

    def test_AC40_a_draft_that_omits_the_verified_major_is_refused(self) -> None:
        self.record([dict(F1, disposition="actionable")], [OQ1])
        # Self-consistent on its own: no finding, one question, NEEDS_DECISION.
        omitted = self.pinned(actionable_findings=[], owner_questions=[OQ1], verdict="NEEDS_DECISION")
        self.assertEqual(review_result.validate(dict(omitted, minor_count=0, existing_debt_count=0,
                                                     unconfirmed_critical=[], uncovered_files=[],
                                                     ledger_path="")), [])
        with self.assertRaisesRegex(review_result.Invalid, "actionable_findings: missing F-1"):
            review_result.write(self.ledger, omitted, [])
        self.assertFalse(self.result.exists(), "no trusted handoff may exist after a refused write")
        with self.assertRaisesRegex(review_result.Invalid, "no handoff"):
            review_result.read(self.result)

    def test_AC40_an_invented_finding_is_refused(self) -> None:
        self.record([dict(F1, disposition="actionable")], [OQ1])
        invented = dict(F1, id="F-9", anchor="src/other.py:7")
        with self.assertRaisesRegex(review_result.Invalid, "not in the verified record F-9"):
            review_result.write(self.ledger, self.pinned(actionable_findings=[F1, invented]), [])
        changed = dict(F1, severity="BLOCKER")
        with self.assertRaisesRegex(review_result.Invalid, "entries differ"):
            review_result.write(self.ledger, self.pinned(actionable_findings=[changed]), [])

    def test_AC41_the_record_cannot_downgrade_a_verified_major(self) -> None:
        cases = [
            (dict(F1, disposition="minor"), "must be actionable"),
            (dict(F1, disposition="below-threshold"), "must be actionable"),
            (dict(F1, severity="BLOCKER", confidence=60, disposition="below-threshold"), "must be unconfirmed"),
            (dict(F1, axis="security", confidence=60, disposition="below-threshold"), "must be unconfirmed"),
            (dict(F1, disposition="duplicate", duplicate_of="F-7"), "duplicate_of"),
        ]
        for cand, message in cases:
            with self.subTest(message), self.assertRaisesRegex(review_result.Invalid, message):
                self.record([cand])

    def test_AC41_controls_keep_the_existing_verdict_precedence(self) -> None:
        minor = dict(F1, id="F-2", severity="MINOR", disposition="minor")
        low = dict(F1, id="F-3", confidence=60, disposition="below-threshold")
        unconfirmed = dict(F1, id="F-4", severity="BLOCKER", confidence=60, disposition="unconfirmed")
        rejected = dict(F1, id="F-5", anchor="/tmp/x/nowhere.py:1", disposition="rejected")
        debt = dict(F1, id="F-6", disposition="debt")
        repeat = dict(F1, id="F-7", disposition="duplicate", duplicate_of="F-1")
        cases = {
            "major only": ([dict(F1, disposition="actionable"), repeat], [], [], "REQUEST_CHANGES"),
            "question only": ([], [OQ1], [], "NEEDS_DECISION"),
            "unconfirmed": ([unconfirmed], [], [], "NEEDS_DECISION"),
            "uncovered": ([], [], ["src/big.py"], "NEEDS_DECISION"),
            "minor only": ([minor, low, rejected, debt], [], [], "APPROVE"),
            "clean": ([], [], [], "APPROVE"),
        }
        for name, (cands, questions, uncovered, verdict) in cases.items():
            with self.subTest(name):
                self.record(cands, questions, uncovered)
                data = review_result.read(review_result.write(self.ledger, self.pinned(), []))
                self.assertEqual(data["verdict"], verdict)
        data = review_result.read(self.result)
        self.assertEqual((data["minor_count"], data["existing_debt_count"]), (0, 0))
        self.record([minor, low, rejected, debt])
        data = review_result.read(review_result.write(self.ledger, self.pinned(), []))
        self.assertEqual((data["minor_count"], data["existing_debt_count"], data["actionable_findings"]), (1, 1, []))

    def test_AC42_summary_json_and_check_share_the_verified_fields(self) -> None:
        (self.ledger).mkdir(parents=True)
        (self.ledger / "summary.md").write_text("# Review\n\nNarrative written by the author.\n")
        self.record([dict(F1, disposition="actionable")], [OQ1])
        path = self.ledger / "result.draft.json"
        path.write_text(json.dumps(self.pinned()))
        code, out = quiet(review_result.main, ["write", str(self.ledger), str(path)])
        self.assertEqual(code, 0, out)
        data = review_result.read(self.result)
        block = review_result.shared_block(data)
        summary_md = (self.ledger / "summary.md").read_text()
        self.assertIn("Narrative written by the author.", summary_md)
        self.assertIn(block, summary_md)
        self.assertIn(block, out, "write prints the block both report formats copy")
        for text in (block, out):
            self.assertIn("Verdict: `REQUEST_CHANGES`", text)
            self.assertIn("F-1 `MAJOR` architecture (92) `src/preview.py:2`", text)
            self.assertIn("  - Evidence: preview includes archived records that export excludes", text)
            self.assertIn("  - Fix: filter archived records as export does", text)
            self.assertIn("OQ-1:", text)
        code, out = quiet(review_result.main, ["check", str(self.result)])
        self.assertEqual(code, 0)
        self.assertIn("verdict REQUEST_CHANGES; actionable 1;", out)
        self.assertIn("owner questions 1", out)
        # A second write replaces the generated block instead of adding another.
        review_result.write(self.ledger, self.pinned(), [])
        self.assertEqual((self.ledger / "summary.md").read_text().count(review_result.SUMMARY_START), 1)

    def test_AC42_cross_model_run_derives_the_same_set(self) -> None:
        self.record([dict(F1, disposition="actionable")], [OQ1])
        row = {"tag": "p1-r1", "exit_code": 0, "usage": {"total_tokens": 5000}}
        (self.ledger / "rounds.jsonl").write_text(json.dumps(row) + "\n")
        meta = self.pinned(engine_mode="cross-model", reviewer_cli="claude", reviewer_model="haiku",
                           reviewer_conversation_id="c-1", last_round_timestamp="2026-12-15T10:00:00Z")
        data = review_result.read(review_result.write(self.ledger, meta, []))
        self.assertEqual((data["verdict"], _ids(data["actionable_findings"]), data["uncached_tokens"]),
                         ("REQUEST_CHANGES", ["F-1"], 5000))

    def test_AC43_post_fix_keeps_the_initial_verdict_and_known_ids(self) -> None:
        self.record([dict(F1, disposition="actionable")], [OQ1])
        review_result.write(self.ledger, self.pinned(), [])
        post_fix = {"stop_reason": "clean", "cycles": 1, "findings": {"F-1": "ADDRESSED"}}
        fixed = review_result.read(review_result.write(self.ledger, self.pinned(action="fix", post_fix=post_fix), []))
        self.assertEqual((fixed["verdict"], fixed["post_fix"]["findings"]), ("REQUEST_CHANGES", {"F-1": "ADDRESSED"}))
        self.assertIn("Post-fix working tree (initial verdict unchanged): F-1 ADDRESSED",
                      (self.ledger / "summary.md").read_text())
        with self.assertRaisesRegex(review_result.Invalid, "verdict 'APPROVE' does not match"):
            review_result.write(self.ledger, self.pinned(action="fix", post_fix=post_fix, verdict="APPROVE"), [])
        unknown = dict(post_fix, findings={"F-1": "ADDRESSED", "F-9": "ADDRESSED"})
        with self.assertRaisesRegex(review_result.Invalid, "not actionable findings: F-9"):
            review_result.write(self.ledger, self.pinned(action="fix", post_fix=unknown), [])

    def test_AC44_a_stale_result_cannot_stand_in_for_a_new_run(self) -> None:
        self.record([dict(F1, disposition="actionable")], [OQ1])
        review_result.write(self.ledger, self.pinned(), [])
        # A new run on a newer head records a clean set but is interrupted before writing.
        self.record([], head="d" * 40)
        superseded = list(self.ledger.glob("result.superseded-*.json"))
        self.assertEqual(len(superseded), 1, "the earlier result is kept, not deleted")
        self.assertEqual(stat.S_IMODE(os.stat(superseded[0]).st_mode), 0o600)
        code, out = quiet(review_result.main, ["check", str(self.result)])
        self.assertEqual(code, 1)
        self.assertIn("no handoff", out)
        # Writing the old run's metadata against the new record is refused by the pins.
        with self.assertRaisesRegex(review_result.Invalid, "head_sha"):
            review_result.write(self.ledger, self.pinned(), [])
        review_result.write(self.ledger, self.pinned(head_sha="d" * 40), [])
        self.assertEqual(quiet(review_result.main, ["check", str(self.result), "--head", "d" * 40])[0], 0)
        code, out = quiet(review_result.main, ["check", str(self.result), "--head", "b" * 40])
        self.assertEqual(code, 1)
        self.assertIn("not the expected", out)

    def test_AC44_an_edited_record_or_unbound_result_is_not_trusted(self) -> None:
        self.record([dict(F1, disposition="actionable")], [OQ1])
        review_result.write(self.ledger, self.pinned(), [])
        rec_path = self.ledger / review_result.RECORD_NAME
        rec = json.loads(rec_path.read_text())
        rec["candidates"] = []
        rec_path.write_text(json.dumps(rec))
        with self.assertRaisesRegex(review_result.Invalid, "stale"):
            review_result.read(self.result)
        data = json.loads(self.result.read_text())
        del data["verified_record_sha256"]
        self.result.write_text(json.dumps(data))
        with self.assertRaisesRegex(review_result.Invalid, "no verified record binding"):
            review_result.read(self.result)
        rec_path.unlink()
        with self.assertRaisesRegex(review_result.Invalid, "no verified record"):
            review_result.write(self.ledger, self.pinned(), [])

    def test_AC44_interrupted_write_leaves_no_trusted_handoff(self) -> None:
        self.record([dict(F1, disposition="actionable")], [OQ1])
        (self.ledger / ".result.json.tmp").write_text("{")
        with self.assertRaisesRegex(review_result.Invalid, "no handoff"):
            review_result.read(self.result)
        review_result.write(self.ledger, self.pinned(), [])
        self.assertEqual(review_result.read(self.result)["verdict"], "REQUEST_CHANGES")

    def test_AC41_a_duplicate_cannot_hide_a_verified_major(self) -> None:
        major = dict(F1, disposition="actionable")
        rejected = dict(F1, id="F-2", anchor="src/x.py:1", disposition="rejected")
        minor = dict(F1, id="F-3", severity="MINOR", disposition="minor")
        cases = {
            "duplicate of a rejected candidate": [dict(F1, disposition="duplicate", duplicate_of="F-2"), rejected],
            "duplicate of a minor": [dict(F1, disposition="duplicate", duplicate_of="F-3"), minor],
            "duplicate cycle": [dict(F1, disposition="duplicate", duplicate_of="F-4"),
                                dict(F1, id="F-4", disposition="duplicate", duplicate_of="F-1")],
        }
        for name, cands in cases.items():
            with self.subTest(name), self.assertRaisesRegex(review_result.Invalid, "reported at least as strongly"):
                self.record(cands)
        self.record([major, dict(F1, id="F-5", disposition="duplicate", duplicate_of="F-1")])
        data = review_result.read(review_result.write(self.ledger, self.pinned(), []))
        self.assertEqual((data["verdict"], _ids(data["actionable_findings"])), ("REQUEST_CHANGES", ["F-1"]))

    def test_AC44_end_of_run_redaction_keeps_the_handoff_trusted(self) -> None:
        # Raw-text masking can match a value split by an escaped newline that field masking does not.
        split = dict(F1, evidence="config sets api_key=\nABCDEFGH12345678 in the preview", disposition="actionable")
        self.record([split], [OQ1])
        review_result.write(self.ledger, self.pinned(), [])
        before = (self.ledger / review_result.RECORD_NAME).read_bytes()
        changed = discuss_log.redact_ledger(self.ledger)
        self.assertNotIn(review_result.RECORD_NAME, changed)
        self.assertNotIn("result.json", changed)
        self.assertEqual((self.ledger / review_result.RECORD_NAME).read_bytes(), before)
        code, out = quiet(review_result.main, ["check", str(self.result), "--head", "b" * 40])
        self.assertEqual(code, 0, out)
        self.assertNotIn("ABCDEFGH12345678", self.result.read_text())

    def test_AC44_a_refused_post_fix_publishes_no_handoff(self) -> None:
        self.record([dict(F1, disposition="actionable")], [OQ1])
        for findings, message in ((["F-1"], "must map finding IDs"), ([], "must map finding IDs"),
                                  ({"F-1": "DONE"}, "ADDRESSED or NOT_ADDRESSED")):
            post_fix = {"stop_reason": "clean", "cycles": 1, "findings": findings}
            with self.subTest(message), self.assertRaisesRegex(review_result.Invalid, message):
                review_result.write(self.ledger, self.pinned(action="fix", post_fix=post_fix), [])
            self.assertFalse(self.result.exists(), "a refused write must not leave a handoff that check accepts")

    def test_AC42_evidence_quoting_the_block_markers_does_not_split_the_block(self) -> None:
        quoted = dict(F1, evidence=f"code writes {review_result.SUMMARY_END} after the block", disposition="actionable")
        self.record([quoted], [OQ1])
        review_result.write(self.ledger, self.pinned(), [])
        for mark in ("NOT_ADDRESSED", "ADDRESSED"):
            post_fix = {"stop_reason": "cap", "cycles": 1, "findings": {"F-1": mark}}
            review_result.write(self.ledger, self.pinned(action="fix", post_fix=post_fix), [])
        text = (self.ledger / "summary.md").read_text()
        self.assertEqual(text.count("## Verified result (generated)"), 1)
        self.assertIn("F-1 ADDRESSED", text)
        self.assertNotIn("F-1 NOT_ADDRESSED", text)

    def test_AC45_record_is_private_masked_and_relative(self) -> None:
        worktree = Path(self.tmp.name) / "faber-review-pr-42-x1"
        candidate = dict(F1, anchor=f"{worktree}/src/preview.py:2", evidence=f'TOKEN = "{TOKEN}"',
                         disposition="actionable")
        rec = {"record_version": 1, "target": "#42", "base_sha": "a" * 40, "head_sha": "b" * 40,
               "diff_fingerprint": None, "confidence_threshold": 80, "candidates": [decided(candidate)],
               "owner_questions": [], "uncovered_files": [], **LOOKED}
        self.ledger.mkdir(parents=True)
        path = self.ledger / "verified.draft.json"
        path.write_text(json.dumps(rec))
        code, out = quiet(review_result.main, ["record", str(self.ledger), str(path), "--root", str(worktree)])
        self.assertEqual(code, 0, out)
        self.assertFalse(path.exists(), "the unmasked draft must not stay in the ledger")
        saved = self.ledger / review_result.RECORD_NAME
        text = saved.read_text()
        self.assertNotIn(TOKEN, text)
        self.assertNotIn(str(worktree), text)
        self.assertEqual(stat.S_IMODE(os.stat(saved).st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.stat(self.ledger).st_mode), 0o700)


def _ids(items: list) -> list:
    return [item["id"] for item in items]


class TestFindingDecisions(RecordFixture):
    """Feature 03 FR-09 and feature 05 FR-02: decisions in the verified record and the handoff."""

    MUST = dict(F1, disposition="actionable", original_severity="MAJOR", decision="MUST", decision_reason="Crashes.")
    MINOR = dict(F1, severity="MINOR", disposition="minor", original_severity="MINOR", decision_reason="Clearer text.")

    def mixed(self) -> list:
        return [
            self.MUST,
            dict(self.MINOR, id="F-2", decision="WORTH"),
            dict(self.MINOR, id="F-3", decision="SKIP"),
            dict(self.MINOR, id="F-4", decision="SKIP", original_severity="MAJOR", decision_reason="Blocked earlier.",
                 lower_agreed_by="reviewer"),
        ]

    def write(self, **overrides) -> dict:
        return review_result.read(review_result.write(self.ledger, self.pinned(**overrides), []))

    def test_AC62_handoff_carries_the_decisions(self) -> None:
        self.record(self.mixed())
        data = self.write()
        by_id = {d["id"]: d for d in data["decisions"]}
        self.assertEqual((by_id["F-1"]["decision"], by_id["F-1"]["decision_reason"]), ("MUST", "Crashes."))
        self.assertEqual([i for i, d in by_id.items() if d["decision"] == "WORTH"], ["F-2"])
        self.assertTrue(set(review_result.FINDING_KEYS) <= set(by_id["F-2"]))
        self.assertEqual(data["skip_count"], 2)

    def test_AC76_existing_fields_keep_their_shape_for_version_1_readers(self) -> None:
        self.record(self.mixed())
        data = self.write()
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual([set(f) for f in data["actionable_findings"]], [set(review_result.FINDING_KEYS)])
        self.assertEqual(data["minor_count"], 3)

    def test_AC61_a_lowered_finding_stays_visible(self) -> None:
        self.record(self.mixed())
        self.assertIn("Lowered F-4 `MAJOR` -> `MINOR`, SKIP: Blocked earlier.", review_result.shared_block(self.write()))

    def test_AC63_AC64_contradicting_or_missing_decision_is_refused(self) -> None:
        cases = {
            "F-1.*MAJOR cannot be SKIP": dict(self.MUST, decision="SKIP"),
            "F-1.*MINOR cannot be MUST": dict(self.MINOR, decision="MUST"),
            "F-1.*one-sentence reason": dict(self.MUST, decision_reason=" "),
            "F-1.*original_severity must be": dict(self.MUST, original_severity="HIGH"),
            "F-1.*only a verified finding": dict(self.MUST, disposition="rejected"),
        }
        for message, cand in cases.items():
            with self.subTest(message), self.assertRaisesRegex(review_result.Invalid, message):
                self.record([cand])
        bare = {"record_version": 1, "target": "#42", "base_sha": "a" * 40, "head_sha": "b" * 40,
                "diff_fingerprint": None, "confidence_threshold": 80, "owner_questions": [], "uncovered_files": [],
                "candidates": [dict(F1, disposition="actionable")], **LOOKED}
        with self.assertRaisesRegex(review_result.Invalid, "F-1.*are missing"):
            review_result.record(self.ledger, bare, [])
        self.assertFalse((self.ledger / review_result.RECORD_NAME).exists())

    def test_AC65_a_record_from_before_decisions_stays_readable(self) -> None:
        self.record([self.MUST])
        path = self.ledger / review_result.RECORD_NAME
        rec = json.loads(path.read_text())
        rec["candidates"] = [dict(F1, disposition="actionable")]
        del rec["skill"]
        path.write_text(json.dumps(rec))
        data = self.write()
        self.assertNotIn("decisions", data)
        code, out = quiet(review_result.main, ["check", str(self.result)])
        self.assertEqual(code, 0, out)
        self.assertIn("decisions not recorded", out)

    def test_feature03_AC80_lowered_only_finding_approves(self) -> None:
        self.record([dict(self.MINOR, original_severity="MAJOR", decision="WORTH", lower_agreed_by="reviewer")])
        self.assertEqual(self.write()["verdict"], "APPROVE")

    def test_feature03_AC81_AC82_AC87_blocker_and_security_need_agreement(self) -> None:
        lowered = dict(self.MINOR, original_severity="BLOCKER", decision="WORTH")
        security = dict(self.MINOR, axis="security", decision="SKIP")
        both = dict(security, original_severity="MAJOR", lower_agreed_by="reviewer")
        for message, cand in (("lowered only when", lowered), ("skipped only when", security),
                              ("skipped only when", both),
                              ("lowered only when", dict(both, lower_agreed_by=None, decision="WORTH"))):
            with self.subTest(message), self.assertRaisesRegex(review_result.Invalid, message):
                self.record([cand])
        for cand in (dict(lowered, lower_agreed_by="owner"), dict(security, skip_agreed_by="owner"),
                     dict(security, decision="WORTH"), dict(both, decision="WORTH")):
            self.record([cand])

    def test_feature03_AC94_a_major_is_not_lowered_alone(self) -> None:
        lowered = dict(self.MINOR, original_severity="MAJOR", decision="WORTH")
        with self.assertRaisesRegex(review_result.Invalid, "F-1.*MAJOR is lowered only when"):
            self.record([lowered])
        self.record([dict(lowered, lower_agreed_by="owner")])

    def test_feature03_AC101_the_author_is_not_a_valid_agreement(self) -> None:
        with self.assertRaisesRegex(review_result.Invalid, "lower_agreed_by must be reviewer or owner"):
            self.record([dict(self.MINOR, original_severity="MAJOR", decision="WORTH", lower_agreed_by="author")])

    def test_AC91_a_record_without_a_family_is_refused(self) -> None:
        for family in (None, "speed"):
            with self.subTest(family), self.assertRaisesRegex(review_result.Invalid, "F-1.*problem family is required"):
                self.record([dict(self.MUST, family=family)])

    def test_AC92_an_older_record_with_a_lowered_major_stays_readable(self) -> None:
        self.record([dict(self.MINOR, original_severity="MAJOR", decision="WORTH", lower_agreed_by="reviewer")])
        path = self.ledger / review_result.RECORD_NAME
        rec = json.loads(path.read_text())
        for key in ("family", "lower_agreed_by"):
            del rec["candidates"][0][key]
        path.write_text(json.dumps(rec))
        with self.assertRaisesRegex(review_result.Invalid, "MAJOR is lowered only when"):
            self.write()  # it names its skill version, so the current rules apply
        del rec["skill"]
        path.write_text(json.dumps(rec))
        self.write()
        self.assertEqual(quiet(review_result.main, ["check", str(self.result)])[0], 0)

    def test_AC93_family_and_skill_version_stay_out_of_the_handoff(self) -> None:
        self.record(self.mixed())
        saved = json.loads((self.ledger / review_result.RECORD_NAME).read_text())
        self.assertEqual(saved["candidates"][0]["family"], "logic")
        self.assertRegex(saved["skill"]["fingerprint"], r"^[0-9a-f]{12}$")
        text = json.dumps(self.write())
        self.assertNotIn('"family"', text)
        self.assertNotIn('"skill"', text)

    def test_AC94_missing_review_records_are_named(self) -> None:
        discuss_log.prepare(self.ledger, "pr-review", new_run=True)
        self.assertEqual(len(discuss_log.record_gaps(self.ledger)), 2)
        self.record([self.MUST])
        self.assertEqual(discuss_log.record_gaps(self.ledger), ["result.json: no handoff (review_result.py write)"])
        self.write()
        self.assertEqual(discuss_log.record_gaps(self.ledger), [])

    def test_AC97_a_regression_without_a_decision_is_named(self) -> None:
        discuss_log.prepare(self.ledger, "pr-review", new_run=True)
        self.record([self.MUST])
        self.write()
        rows = [{"tag": "p3-r1", "findings": [{"id": i, "severity": "MAJOR", "status": "OPEN"} for i in ("F-1", "F-8")]}]
        (self.ledger / "rounds.jsonl").write_text(json.dumps(rows[0]) + "\n")
        self.assertEqual(discuss_log.record_gaps(self.ledger), ["F-8: regression without a ruling"])
        self.write(action="fix", post_fix={"stop_reason": "cap", "cycles": 1, "findings": {}, "regressions": ["F-9"]})
        self.assertIn("F-9: regression without a ruling", discuss_log.record_gaps(self.ledger))

    def test_feature03_AC86_a_question_names_the_findings_it_holds(self) -> None:
        self.record([dict(self.MUST, severity="BLOCKER", original_severity="BLOCKER", decision="CRITICAL")], [dict(OQ1, holds=["F-1"])])
        data = self.write()
        self.assertEqual(data["verdict"], "REQUEST_CHANGES")
        self.assertIn("Not fixed until answered: F-1", review_result.shared_block(data))
        with self.assertRaisesRegex(review_result.Invalid, "holds must list actionable"):
            self.record([self.MUST], [dict(OQ1, holds=["F-9"])])

    def test_feature03_AC112_a_question_can_hold_a_minor_redesign(self) -> None:
        self.record([dict(self.MINOR, decision="WORTH")], [dict(OQ1, holds=["F-1"])])
        data = self.write()
        self.assertEqual(data["verdict"], "NEEDS_DECISION")
        self.assertIn("Not fixed until answered: F-1", review_result.shared_block(data))

    def test_feature03_AC113_leftover_findings_prevent_an_approval(self) -> None:
        self.record([dict(self.MINOR, decision="WORTH")], uncovered=["src/large.py"])
        self.assertEqual(self.write()["verdict"], "NEEDS_DECISION")

    def test_decision_fields_cannot_be_changed_or_invented(self) -> None:
        self.record(self.mixed())
        with self.assertRaisesRegex(review_result.Invalid, "skip_count does not match"):
            self.write(skip_count=0)

    def test_AC85_worth_outcomes_are_validated_and_shown(self) -> None:
        self.record(self.mixed())
        post_fix = {"stop_reason": "clean", "cycles": 1, "findings": {"F-1": "ADDRESSED"}, "worth": {"F-2": "declined"}}
        self.assertIn("WORTH findings: F-2 declined",
                      review_result.shared_block(self.write(action="fix", post_fix=post_fix)))
        for worth, message in (({"F-2": "maybe"}, "must map"), ({"F-9": "applied"}, "without a decision")):
            with self.subTest(message), self.assertRaisesRegex(review_result.Invalid, message):
                self.write(action="fix", post_fix=dict(post_fix, worth=worth))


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
