"""Feature 02 FR-04: private discussion records (AC-77..AC-89, AC-106, AC-107, AC-116, AC-117) and
unknown reviewer usage (AC-90..AC-104, AC-108..AC-115). Synthetic ledgers and fake reviewers only."""

import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "faber-discuss"
sys.path.insert(0, str(SKILL_DIR))

import discuss_log  # noqa: E402
import discuss_round  # noqa: E402
import ledger_safety  # noqa: E402
import usage_ledger  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from isolated_home import isolate_home  # noqa: E402

LOG = SKILL_DIR / "discuss_log.py"
RUNNER = SKILL_DIR / "discuss_round.py"


def setUpModule() -> None:
    isolate_home(unittest.addModuleCleanup)


def mode(path: Path) -> int:
    return stat.S_IMODE(path.lstat().st_mode)


def snapshot_tree(root: Path) -> dict:
    """Every entry under root with its mode, link target and bytes, without following links."""
    state = {}
    for path in sorted([root, *root.rglob("*")]):
        info = path.lstat()
        entry = {"mode": stat.S_IMODE(info.st_mode)}
        if stat.S_ISLNK(info.st_mode):
            entry["link"] = os.readlink(path)
        elif stat.S_ISREG(info.st_mode):
            entry["bytes"] = path.read_bytes()
        state[str(path)] = entry
    return state


@contextmanager
def umask(value: int):
    old = os.umask(value)
    try:
        yield
    finally:
        os.umask(old)


def log(*args: str) -> tuple[int, str]:
    """Run discuss_log.py in-process and return (exit code, stdout + stderr)."""
    output = io.StringIO()
    with mock.patch.object(sys, "argv", ["discuss_log.py", *map(str, args)]), \
            redirect_stdout(output), redirect_stderr(output):
        code = discuss_log.main()
    return code, output.getvalue()


def init(ledger: Path, budget: int = 100_000, *extra: str) -> tuple[int, str]:
    return log("init", ledger, "--topic", "t", "--author-model", "a", "--reviewer-model", "r",
               "--budget", str(budget), "--phase", "discuss", *extra)


def claude_reply(total: int | None = 0, text: str = "VERDICT: DONE") -> mock.Mock:
    payload = {"session_id": "s-1", "result": text, "is_error": False}
    if total is not None:
        payload["usage"] = {"input_tokens": total, "output_tokens": 0}
    return mock.Mock(stdout=json.dumps(payload), stderr="", returncode=0)


def codex_reply(counters: tuple[int, int, int], thread: str = "th-1") -> mock.Mock:
    inp, cached, out = counters
    events = [
        {"type": "thread.started", "thread_id": thread},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "VERDICT: DONE"}},
        {"type": "turn.completed", "usage": {"input_tokens": inp, "cached_input_tokens": cached, "output_tokens": out}},
    ]
    return mock.Mock(stdout="\n".join(map(json.dumps, events)), stderr="", returncode=0)


def launch(ledger: Path, tag: str, outcome, *extra: str, cli: str = "claude") -> tuple[int, str, mock.Mock]:
    """Run one round through the real runner with a fake reviewer process."""
    prompt = ledger / f"{tag}-prompt.md"
    if not prompt.exists():
        prompt.write_text("Review the synthetic spec.")
    if outcome == "timeout":
        effect = {"side_effect": subprocess.TimeoutExpired("reviewer", 1)}
    elif outcome == "missing":
        effect = {"side_effect": FileNotFoundError("reviewer")}
    else:
        effect = {"return_value": outcome}
    output = io.StringIO()
    with mock.patch.object(discuss_round.subprocess, "run", **effect) as run, \
            redirect_stdout(output), redirect_stderr(output):
        code = discuss_round.main([str(ledger), tag, "--cli", cli, "--test", *extra])
    return code, output.getvalue(), run


class Base(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def discussion(self, budget: int = 100_000, *extra: str) -> Path:
        ledger = self.root / "ledger"
        code, output = init(ledger, budget, *extra)
        self.assertEqual(code, 0, output)
        return ledger


class PrivateRecords(Base):
    def test_ac77_first_write_is_owner_only_under_any_umask(self) -> None:
        for value in (0o022, 0o077):
            with self.subTest(umask=oct(value)), umask(value):
                ledger = self.root / f"ledger-{value:o}"
                self.assertEqual(init(ledger)[0], 0)
                self.assertEqual(mode(ledger), 0o700)
                self.assertEqual(mode(ledger / "run.json") & 0o077, 0)
                self.assertEqual(os.listdir(ledger), ["run.json"])

    def test_ac78_created_parents_are_owner_only(self) -> None:
        with umask(0o022):
            ledger = self.root / "reviews" / "repo" / "ledger"
            self.assertEqual(init(ledger)[0], 0)
        for folder in (self.root / "reviews", self.root / "reviews" / "repo", ledger):
            self.assertEqual(mode(folder), 0o700, folder)

    def test_ac79_helper_records_owner_only_and_snapshots_read_only(self) -> None:
        with umask(0o022):
            ledger = self.discussion()
            prd, bdd = self.root / "prd.md", self.root / "bdd.md"
            prd.write_text("# Spec")
            bdd.write_text("# Scenarios")
            self.assertEqual(log("snapshot", ledger, "p2-r1", prd, bdd)[0], 0)
            self.assertEqual(launch(ledger, "p1-r1", claude_reply(10), "--estimate", "100")[0], 0)
            self.assertEqual(log("rule", ledger, "p1-r1", "F-1", "--ruling", "REJECT")[0], 0)
            self.assertEqual(log("stats", ledger)[0], 0)
        self.assertEqual(mode(ledger / "snapshots"), 0o700)
        for path in ledger.rglob("*"):
            if path.parent.name == "snapshots":
                self.assertEqual(mode(path), 0o400, path)
            elif path.is_file():
                self.assertEqual(mode(path) & 0o077, 0, path)

    def test_ac80_author_records_tightened_before_reviewer_starts(self) -> None:
        ledger = self.discussion()
        for name in ("README.md", "brief.md", "p1-r1-prompt.md"):
            (ledger / name).write_text("author record")
            (ledger / name).chmod(0o644)
        seen = {}

        def reviewer(*args, **kwargs):
            seen.update({name: mode(ledger / name) for name in ("README.md", "brief.md", "p1-r1-prompt.md")})
            return claude_reply(5)

        with mock.patch.object(discuss_round.subprocess, "run", side_effect=reviewer), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(discuss_round.main([str(ledger), "p1-r1", "--cli", "claude", "--test",
                                                 "--estimate", "10"]), 0)
        self.assertEqual(seen, {"README.md": 0o600, "brief.md": 0o600, "p1-r1-prompt.md": 0o600})

    def test_ac81_interruption_leaves_ledger_owner_only(self) -> None:
        with umask(0o022):
            ledger = self.discussion()
            (ledger / "p1-r1-prompt.md").write_text("Review")
            with mock.patch.object(discuss_round.subprocess, "run", side_effect=KeyboardInterrupt), \
                    redirect_stdout(io.StringIO()), self.assertRaises(KeyboardInterrupt):
                discuss_round.main([str(ledger), "p1-r1", "--cli", "claude", "--test", "--estimate", "10"])
        self.assertEqual(mode(ledger), 0o700)
        for path in ledger.iterdir():
            self.assertEqual(mode(path) & 0o077, 0, path)

    def test_ac82_final_protect_covers_summary(self) -> None:
        ledger = self.discussion()
        self.assertEqual(log("stats", ledger)[0], 0)
        summary = ledger / "summary.md"
        summary.write_text("Summary written after statistics.")
        summary.chmod(0o644)
        self.assertEqual(log("protect", ledger)[0], 0)
        self.assertEqual(mode(summary), 0o600)
        self.assertEqual(summary.read_text(), "Summary written after statistics.")

    def test_ac83_unsafe_ledger_paths_refused_before_any_write(self) -> None:
        real = self.root / "real"
        real.mkdir(mode=0o700)
        link = self.root / "link"
        link.symlink_to(real)
        regular = self.root / "file"
        regular.write_text("plain")
        busy = self.root / "busy"
        busy.mkdir(mode=0o700)
        (busy / "notes.txt").write_text("unrelated")
        existing = self.root / "existing"
        self.assertEqual(init(existing)[0], 0)
        before = snapshot_tree(self.root)
        for path in (link, regular, busy, existing):
            with self.subTest(path=path.name):
                code, output = init(path)
                self.assertEqual(code, 3)
                self.assertRegex(output, "choose|continue|give the real")
        self.assertEqual(snapshot_tree(self.root), before)

    def test_ac84_path_component_safety(self) -> None:
        shared = self.root / "shared"
        shared.mkdir()
        shared.chmod(0o777)
        outer = self.root / "outer"
        (outer / "inner").mkdir(parents=True)
        outer.chmod(0o777)
        target = self.root / "target"
        target.mkdir(mode=0o700)
        (shared / "jump").symlink_to(target)
        sticky = self.root / "sticky"
        sticky.mkdir()
        sticky.chmod(0o1777)
        for path in (shared / "ledger", outer / "inner" / "ledger", shared / "jump" / "ledger"):
            with self.subTest(path=str(path.relative_to(self.root))):
                code, output = init(path)
                self.assertEqual(code, 3)
                self.assertIn("can be changed by other users", output)
                self.assertFalse(os.path.lexists(path))
        self.assertEqual(init(sticky / "ledger")[0], 0)
        self.assertEqual(mode(sticky / "ledger"), 0o700)

    def test_ac85_directory_ownership(self) -> None:
        foreign = self.root / "foreign"
        foreign.mkdir(mode=0o700)
        with mock.patch.object(ledger_safety, "_uid", return_value=os.getuid() + 4242):
            code, output = init(foreign)
        self.assertEqual(code, 3)
        self.assertIn("another user", output)
        self.assertEqual(os.listdir(foreign), [])
        parent = self.root / "parent"
        parent.mkdir()
        parent.chmod(0o755)
        own = parent / "own"
        own.mkdir()
        own.chmod(0o755)
        self.assertEqual(init(own)[0], 0)
        self.assertEqual(mode(own), 0o700)
        self.assertEqual(mode(parent), 0o755)

    def test_ac86_links_and_special_files_inside_a_ledger(self) -> None:
        outside = self.root / "outside.txt"
        outside.write_text("keep")
        outside.chmod(0o644)
        cases = {
            "symbolic link": lambda ledger: (ledger / "link.md").symlink_to(outside),
            "hard link": lambda ledger: os.link(outside, ledger / "hard.md"),
            "named pipe": lambda ledger: os.mkfifo(ledger / "pipe"),
        }
        for name, make in cases.items():
            with self.subTest(entry=name):
                ledger = self.root / name.replace(" ", "-")
                self.assertEqual(init(ledger)[0], 0)
                make(ledger)
                code, output = log("protect", ledger)
                self.assertEqual(code, 3)
                self.assertIn(str(ledger), output)
                self.assertEqual(mode(outside), 0o644)
                self.assertEqual(outside.read_text(), "keep")

    def test_ac87_older_ledger_tightened_without_rewriting(self) -> None:
        ledger = self.root / "older"
        ledger.mkdir()
        ledger.chmod(0o755)
        (ledger / "run.json").write_text(json.dumps({"budget": 1000, "phase": "both"}))
        (ledger / "rounds.jsonl").write_text(json.dumps({"tag": "p1-r1", "usage": {"total_tokens": 5}}) + "\n")
        for path in ledger.iterdir():
            path.chmod(0o644)
        before = {path.name: path.read_bytes() for path in ledger.iterdir()}
        self.assertEqual(log("protect", ledger)[0], 0)
        self.assertEqual(mode(ledger), 0o700)
        self.assertEqual({name: mode(ledger / name) for name in before}, {name: 0o600 for name in before})
        self.assertEqual({name: (ledger / name).read_bytes() for name in before}, before)
        self.assertEqual(log("continue", ledger, "--note", "go on")[0], 0)
        self.assertEqual({name: (ledger / name).read_bytes() for name in before}, before)

    def test_ac88_pull_request_review_ledgers(self) -> None:
        with umask(0o022):
            fresh = self.root / "reviews" / "pr-1"
            caller = self.root / "caller"
            caller.mkdir()
            (caller / "run.json").write_text(json.dumps({"phase": "review-fix"}))
            caller.chmod(0o755)
            checkpoint_only = self.root / "checkpoint-only"
            checkpoint_only.mkdir()
            (checkpoint_only / "fix-checkpoint.json").write_text("{}")
            checkpoint_only.chmod(0o755)
            before = snapshot_tree(checkpoint_only)
            self.assertEqual(log("prepare", checkpoint_only, "--kind", "pr-review")[0], 3)
            self.assertEqual(snapshot_tree(checkpoint_only), before)
            for ledger in (fresh, caller):
                with self.subTest(ledger=ledger.name):
                    self.assertEqual(log("prepare", ledger, "--kind", "pr-review")[0], 0)
                    self.assertEqual(mode(ledger), 0o700)
                    (ledger / "p1-r1-prompt.md").write_text("Review the pull request.")
                    code, _, _ = launch(ledger, "p1-r1", claude_reply(7), "--caller", "pr-review")
                    self.assertEqual(code, 0)
                    (ledger / "summary.md").write_text("standalone summary")
                    self.assertEqual(log("protect", ledger)[0], 0)
                    for path in ledger.iterdir():
                        self.assertEqual(mode(path) & 0o077, 0, path)

    def test_ac89_unconfirmable_owner_only_access_stops(self) -> None:
        ledger = self.root / "mounted"
        with mock.patch.object(ledger_safety, "_mode_of", return_value=stat.S_IFDIR | 0o755):
            code, output = init(ledger)
        self.assertEqual(code, 3)
        self.assertIn("local disk", output)
        self.assertFalse((ledger / "run.json").exists())

    def test_ac106_interrupted_initialization_leaves_owner_only_entries(self) -> None:
        real_mkdir = os.mkdir
        real_write = discuss_log.write_record
        for stop in ("parent", "ledger", "record"):
            with self.subTest(stop=stop), umask(0o022):
                parent = self.root / f"parent-{stop}"
                ledger = parent / "ledger"
                calls = []

                def mkdir(path, mode_bits=0o777, *args, **kwargs):
                    real_mkdir(path, mode_bits, *args, **kwargs)
                    calls.append(path)
                    if (stop, len(calls)) in (("parent", 1), ("ledger", 2)):
                        raise KeyboardInterrupt

                def write(path, data, **kwargs):
                    real_write(path, data, **kwargs)
                    raise KeyboardInterrupt

                with mock.patch.object(ledger_safety.os, "mkdir", side_effect=mkdir), \
                        mock.patch.object(discuss_log, "write_record", side_effect=write), \
                        self.assertRaises(KeyboardInterrupt):
                    init(ledger)
                for path in [parent, *parent.rglob("*")]:
                    expected = 0o700 if path.is_dir() else 0o600
                    self.assertEqual(mode(path) & ~expected, 0, path)

    def test_ac107_replaced_entry_is_refused(self) -> None:
        ledger = self.discussion()
        outside = self.root / "outside.md"
        outside.write_text("secret plan")
        outside.chmod(0o644)
        prompt = ledger / "p1-r1-prompt.md"
        prompt.write_text("Review")
        real = discuss_round.require_kind

        def swap(*args):
            real(*args)
            prompt.unlink()
            prompt.symlink_to(outside)

        with mock.patch.object(discuss_round, "require_kind", side_effect=swap), \
                mock.patch.object(discuss_round.subprocess, "run") as run, redirect_stderr(io.StringIO()) as err:
            code = discuss_round.main([str(ledger), "p1-r1", "--cli", "claude", "--test", "--estimate", "10"])
        self.assertEqual(code, 8)
        self.assertIn("p1-r1-prompt.md", err.getvalue())
        run.assert_not_called()
        self.assertEqual((mode(outside), outside.read_text()), (0o644, "secret plan"))

    def test_ac116_unrelated_caller_directory_refused_unchanged(self) -> None:
        folder = self.root / "project"
        folder.mkdir()
        (folder / "notes.txt").write_text("mine")
        (folder / "notes.txt").chmod(0o644)
        folder.chmod(0o755)
        before = snapshot_tree(folder)
        code, output = log("prepare", folder, "--kind", "pr-review")
        self.assertEqual(code, 3)
        self.assertIn("nothing was changed", output)
        self.assertEqual(snapshot_tree(folder), before)

    def test_ac117_legacy_review_ledger_on_continuation(self) -> None:
        base, head = "a" * 40, "b" * 40
        matching, other, prompt_only = self.root / "legacy", self.root / "other", self.root / "prompt-only"
        for folder, target in ((matching, "pr/7"), (other, "pr/70"), (prompt_only, "pr/7")):
            folder.mkdir()
            (folder / "p1-r1-prompt.md").write_text(f"Target {target} (see pr/7)\nBase {base}\nHead {head}\n")
            (folder / "p1-r1-prompt.md").chmod(0o644)
            if folder is not prompt_only:
                state = {"target": target, "base_sha": base, "head_sha": head}
                (folder / "result.json").write_text(json.dumps(state))
            folder.chmod(0o755)
        records = (matching / "p1-r1-prompt.md").read_bytes()
        before_other = snapshot_tree(other)
        before_prompt_only = snapshot_tree(prompt_only)
        args = ("--kind", "pr-review", "--target", "pr/7", "--base", base, "--head", head)
        self.assertEqual(log("prepare", matching, *args)[0], 0)
        self.assertEqual(mode(matching), 0o700)
        self.assertTrue((matching / ledger_safety.LEDGER_MARKER).exists())
        self.assertEqual((matching / "p1-r1-prompt.md").read_bytes(), records)
        self.assertEqual(log("prepare", other, *args)[0], 3)
        self.assertEqual(snapshot_tree(other), before_other)
        # Prompt text alone is not saved review state, even when it names the target and both commits.
        self.assertEqual(log("prepare", prompt_only, *args)[0], 3)
        self.assertEqual(snapshot_tree(prompt_only), before_prompt_only)

    def test_tag_outside_the_attempt_pattern_is_refused(self) -> None:
        ledger = self.discussion()
        for tag in ("p1-r0", "x1", "../p1-r1", "p1-r1/extra"):
            with self.subTest(tag=tag):
                output = io.StringIO()
                with mock.patch.object(discuss_round.subprocess, "run") as run, \
                        redirect_stdout(output), redirect_stderr(output):
                    code = discuss_round.main([str(ledger), tag, "--cli", "claude", "--test", "--estimate", "1"])
                self.assertEqual(code, 8)
                run.assert_not_called()
        self.assertEqual(usage_ledger.markers(ledger), {})

    def test_hard_linked_record_is_not_truncated(self) -> None:
        ledger = self.discussion()
        outside = self.root / "outside.txt"
        outside.write_text("keep")
        os.link(outside, ledger / "stats.md")
        with self.assertRaises(ledger_safety.LedgerError):
            ledger_safety.write_record(ledger / "stats.md", b"new")
        self.assertEqual(outside.read_text(), "keep")

    def test_special_lock_file_is_refused_without_blocking(self) -> None:
        ledger = self.discussion()
        os.mkfifo(ledger / ledger_safety.LOCK_NAME, 0o600)
        with self.assertRaises(ledger_safety.LedgerError):
            with ledger_safety.ledger_lock(ledger):
                pass


class UnknownUsage(Base):
    def reserved_timeout(self, budget: int = 100_000, estimate: int = 55_000) -> Path:
        ledger = self.discussion(budget)
        code, _, _ = launch(ledger, "p1-r1", "timeout", "--estimate", str(estimate))
        self.assertEqual(code, 3)
        return ledger

    def test_ac90_reservation_blocks_estimate_that_does_not_fit(self) -> None:
        ledger = self.reserved_timeout()
        code, output, run = launch(ledger, "p1-r2", None, "--estimate", "45001")
        self.assertEqual(code, 7)
        run.assert_not_called()
        self.assertFalse(os.path.lexists(ledger / "p1-r2-attempt"))
        self.assertIn("measured reviewer usage: 0", output)
        self.assertIn("reserved for unknown usage (estimate, not a provider charge): 55000", output)
        self.assertIn("remaining allowance: 45000 of 100000", output)

    def test_ac91_block_survives_continuation(self) -> None:
        ledger = self.reserved_timeout()
        self.assertEqual(log("continue", ledger, "--note", "resume")[0], 0)
        code, _, run = launch(ledger, "p1-r2", None, "--estimate", "45001")
        self.assertEqual(code, 7)
        run.assert_not_called()

    def test_ac92_equality_fits(self) -> None:
        ledger = self.reserved_timeout()
        code, _, run = launch(ledger, "p1-r2", claude_reply(1), "--estimate", "45000")
        self.assertEqual(code, 0)
        run.assert_called_once()

    def test_ac93_late_measurement_replaces_reservation(self) -> None:
        ledger = self.reserved_timeout()
        self.assertEqual(log("reconcile", ledger, "p1-r1", "--measured", "40000", "--source", "provider console")[0], 0)
        code, output = log("budget", ledger, "--estimate", "60000")
        self.assertEqual(code, 0, output)
        self.assertIn("measured reviewer usage: 40000", output)
        self.assertIn("(estimate, not a provider charge): 0", output)
        self.assertEqual(log("budget", ledger, "--estimate", "60001")[0], 1)

    def test_ac94_repeated_measurement_counts_once(self) -> None:
        ledger = self.reserved_timeout()
        for _ in range(2):
            self.assertEqual(log("reconcile", ledger, "p1-r1", "--measured", "40000", "--source", "console")[0], 0)
        self.assertIn("measured reviewer usage: 40000", log("budget", ledger, "--estimate", "1")[1])

    def test_ac95_provider_reported_zero_is_measured(self) -> None:
        ledger = self.discussion()
        self.assertEqual(launch(ledger, "p1-r1", claude_reply(0), "--estimate", "500")[0], 0)
        row = usage_ledger.read_jsonl(ledger / "rounds.jsonl")[0]
        self.assertEqual(row["usage_state"], "measured")
        usage = usage_ledger.attempt_usage(ledger)
        self.assertEqual((usage["measured"], usage["reserved"], usage["unknown"]), (0, 0, []))

    def test_ac96_missing_reviewer_program_is_not_dispatched(self) -> None:
        ledger = self.discussion()
        self.assertEqual(launch(ledger, "p1-r1", "missing", "--estimate", "500")[0], 2)
        usage = usage_ledger.attempt_usage(ledger)
        self.assertEqual(usage["states"], {"p1-r1": "not-dispatched"})
        self.assertEqual((usage["measured"], usage["reserved"]), (0, 0))

    def test_ac97_reply_without_counters_is_unknown(self) -> None:
        ledger = self.discussion()
        self.assertEqual(launch(ledger, "p1-r1", claude_reply(None), "--estimate", "30000")[0], 0)
        usage = usage_ledger.attempt_usage(ledger)
        self.assertEqual((usage["states"], usage["reserved"]), ({"p1-r1": "unknown"}, 30_000))

    def test_reply_with_null_counters_is_unknown(self) -> None:
        ledger = self.discussion()
        for tag, counters in (("p1-r1", {"input_tokens": None, "output_tokens": None}), ("p1-r2", {"metadata": 1})):
            payload = {"session_id": "s-1", "result": "VERDICT: DONE", "is_error": False, "usage": counters}
            reply = mock.Mock(stdout=json.dumps(payload), stderr="", returncode=0)
            self.assertEqual(launch(ledger, tag, reply, "--estimate", "30000")[0], 0)
        usage = usage_ledger.attempt_usage(ledger)
        self.assertEqual((usage["states"], usage["reserved"]), ({"p1-r1": "unknown", "p1-r2": "unknown"}, 60_000))

    def test_partial_marker_stops_accounting_even_when_measured(self) -> None:
        ledger = self.discussion()
        self.assertEqual(launch(ledger, "p1-r1", claude_reply(10), "--estimate", "10")[0], 0)
        marker = ledger / "p1-r1-attempt"
        marker.chmod(0o600)
        marker.write_text('{"estimate":')
        code, output = log("budget", ledger, "--estimate", "1")
        self.assertEqual(code, 3)
        self.assertIn("p1-r1-attempt", output)
        # The named recovery works: reconcile, then remove the damaged marker; the tag still counts once.
        self.assertEqual(log("reconcile", ledger, "p1-r1", "--measured", "10", "--source", "console")[0], 3)
        marker.unlink()
        self.assertEqual(log("budget", ledger, "--estimate", "1")[0], 0)
        self.assertEqual(usage_ledger.attempt_usage(ledger)["measured"], 10)

    def test_reconciled_unknown_attempt_counts_after_marker_removal(self) -> None:
        ledger = self.discussion()
        self.assertEqual(launch(ledger, "p1-r1", "timeout", "--estimate", "500")[0], 3)
        marker = ledger / "p1-r1-attempt"
        marker.chmod(0o600)
        marker.write_text('{"estimate":')
        self.assertEqual(log("reconcile", ledger, "p1-r1", "--reserve", "700", "--source", "estimate")[0], 0)
        marker.unlink()
        self.assertEqual(usage_ledger.attempt_usage(ledger)["reserved"], 700)
        # The reconciled tag stays used: a new launch cannot reuse it.
        code, _, run = launch(ledger, "p1-r1", claude_reply(1), "--estimate", "1")
        self.assertEqual(code, 4)
        run.assert_not_called()

    def test_duplicate_marker_names_are_all_validated(self) -> None:
        ledger = self.discussion()
        (ledger / "p1-r1-attempt").write_text('{"estimate":')
        (ledger / "p1-r1-attempt.json").write_text(json.dumps({"estimate": 5}))
        with self.assertRaises(usage_ledger.AccountingError):
            usage_ledger.attempt_usage(ledger)

    def test_ac98_unknown_attempt_without_estimate_stops_spending(self) -> None:
        empty_marker = self.discussion()
        (empty_marker / "p1-r1-attempt").write_text("")
        legacy = self.root / "legacy"
        self.assertEqual(init(legacy)[0], 0)
        (legacy / "rounds.jsonl").write_text(json.dumps({"tag": "p1-r1", "exit_code": 3, "usage": {}}) + "\n")
        for ledger in (empty_marker, legacy):
            with self.subTest(ledger=ledger.name):
                code, output = log("budget", ledger, "--estimate", "1")
                self.assertEqual(code, 3)
                self.assertIn("p1-r1", output)
                self.assertIn("discuss_log.py reconcile", output)
                code, output, run = launch(ledger, "p1-r2", None, "--estimate", "1")
                self.assertEqual(code, 8)
                self.assertIn("reconcile", output)
                run.assert_not_called()

    def test_ac99_launch_arguments_cannot_bypass_accounting(self) -> None:
        ledger = self.discussion()
        for extra in ([], ["--estimate", "0"], ["--budget", "200000", "--estimate", "10000"]):
            with self.subTest(extra=extra):
                code, _, run = launch(ledger, "p1-r1", None, *extra)
                self.assertEqual(code, 8)
                run.assert_not_called()
                self.assertFalse(os.path.lexists(ledger / "p1-r1-attempt"))

    def test_ac100_concurrent_launches_dispatch_once(self) -> None:
        ledger = self.discussion(50_000)
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        calls = self.root / "calls.txt"
        reviewer = bin_dir / "claude"
        reply = json.dumps({"session_id": "s", "result": "VERDICT: DONE", "usage": {"input_tokens": 1}})
        reviewer.write_text(textwrap.dedent(f"""\
            #!/bin/sh
            echo call >> '{calls}'
            sleep 1
            printf '%s\\n' '{reply}'
            """))
        reviewer.chmod(0o700)
        env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
        processes = []
        for tag in ("p1-r1", "p1-r2"):
            (ledger / f"{tag}-prompt.md").write_text("Review")
        for tag in ("p1-r1", "p1-r2"):
            processes.append(subprocess.Popen(
                [sys.executable, str(RUNNER), str(ledger), tag, "--cli", "claude", "--test", "--estimate", "30000"],
                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            ))
        results = sorted(process.wait(timeout=30) for process in processes)
        self.assertEqual(results, [0, 7], [p.stdout.read() for p in processes])
        self.assertEqual(calls.read_text().count("call"), 1)

    def cumulative(self, middle: str = "timeout", third_conversation: str = "th-1",
                   third: tuple[int, int, int] = (71_000, 600, 50), third_tag: str = "p1-r3") -> Path:
        ledger = self.discussion(500_000)
        self.assertEqual(launch(ledger, "p1-r1", codex_reply((1000, 600, 50)), "--estimate", "500", cli="codex")[0], 0)
        if middle == "timeout":
            code, _, _ = launch(ledger, "p1-r2", "timeout", "--estimate", "50000", "--conversation", "th-1",
                                cli="codex")
            self.assertEqual(code, 3)
        time.sleep(0.01)
        resume = ["--conversation", third_conversation] if third_conversation else []
        thread = third_conversation or "th-2"
        launch(ledger, third_tag, codex_reply(third, thread), "--estimate", "500", *resume, cli="codex")
        return ledger

    def test_ac101_cumulative_measurement_releases_included_reservation(self) -> None:
        ledger = self.cumulative()
        usage = usage_ledger.attempt_usage(ledger)
        self.assertEqual(usage["covered"], {"p1-r2": "p1-r3"})
        self.assertEqual((usage["measured"], usage["reserved"]), (450 + 70_000, 0))

    def test_ac102_new_conversation_or_reset_counters_keep_reservation(self) -> None:
        for name, options in (("new conversation", {"third_conversation": ""}),
                              ("counters decreased", {"third": (900, 600, 10)})):
            with self.subTest(case=name):
                ledger = self.cumulative(**options)
                self.assertEqual(usage_ledger.attempt_usage(ledger)["reserved"], 50_000)
                (self.root / "ledger").rename(self.root / f"done-{name.replace(' ', '-')}")

    def test_ac103_phase_ceiling_includes_reservations(self) -> None:
        ledger = self.discussion(500_000)
        self.assertEqual(launch(ledger, "p1-r1", claude_reply(20_000), "--estimate", "20000")[0], 0)
        self.assertEqual(launch(ledger, "p1-r2", "timeout", "--estimate", "30000")[0], 3)
        code, output = log("budget", ledger, "--phase", "p1", "--phase-ceiling", "60000", "--estimate", "10001")
        self.assertEqual(code, 1)
        self.assertIn("p1 ceiling", output)
        self.assertIn("p1: measured 20000, reserved 30000", output)
        self.assertEqual(log("budget", ledger, "--phase", "p1", "--phase-ceiling", "60000", "--estimate", "10000")[0], 0)

    def test_ac104_separate_reporting(self) -> None:
        ledger = self.discussion(60_000)
        self.assertEqual(launch(ledger, "p1-r1", claude_reply(20_000), "--estimate", "20000")[0], 0)
        self.assertEqual(launch(ledger, "p1-r2", "timeout", "--estimate", "30000")[0], 3)
        code, output, _ = launch(ledger, "p1-r3", None, "--estimate", "20000")
        self.assertEqual(code, 7)
        self.assertEqual(log("stats", ledger)[0], 0)
        stats = (ledger / "stats.md").read_text()
        for text in (output, stats):
            self.assertRegex(text, r"(?i)measured reviewer usage: 20000")
            self.assertRegex(text, r"(?i)reserved for unknown usage \(estimate, not a provider charge\): 30000")
            self.assertRegex(text, r"(?i)remaining allowance: 10000 of 60000")

    def test_ac108_partial_records_fail_closed(self) -> None:
        marker = self.discussion()
        (marker / "p1-r1-attempt").write_text('{"estim')
        rounds = self.root / "rounds"
        self.assertEqual(init(rounds)[0], 0)
        (rounds / "rounds.jsonl").write_text(json.dumps({"tag": "p1-r1", "usage": {"total_tokens": 5}}) + '\n{"tag": "p1')
        for ledger, name in ((marker, "p1-r1-attempt"), (rounds, "rounds.jsonl")):
            with self.subTest(file=name):
                code, output = log("budget", ledger, "--estimate", "1")
                self.assertEqual(code, 3)
                self.assertIn(name, output)
                code, _, run = launch(ledger, "p1-r2", None, "--estimate", "1")
                self.assertEqual(code, 8)
                run.assert_not_called()

    def test_ac109_interrupted_reservation(self) -> None:
        ledger = self.discussion()
        for tag in ("p1-r1", "p1-r2"):
            (ledger / f"{tag}-prompt.md").write_text("Review")
        real_unlink = os.unlink

        def unlink_then_stop(path):
            real_unlink(path)
            raise KeyboardInterrupt

        for tag, patch in (("p1-r1", mock.patch.object(ledger_safety.os, "link", side_effect=KeyboardInterrupt)),
                           ("p1-r2", mock.patch.object(ledger_safety.os, "unlink", side_effect=unlink_then_stop))):
            with patch, mock.patch.object(discuss_round.subprocess, "run") as run, \
                    self.assertRaises(KeyboardInterrupt):
                discuss_round.main([str(ledger), tag, "--cli", "claude", "--test", "--estimate", "100"])
            run.assert_not_called()
        self.assertFalse(os.path.lexists(ledger / "p1-r1-attempt"))
        self.assertEqual([path.name for path in ledger.iterdir() if path.name.endswith(".tmp")], [])
        self.assertEqual(usage_ledger.marker_estimate(ledger / "p1-r2-attempt"), 100)

    def test_ac110_covered_attempt_cannot_be_charged_again(self) -> None:
        ledger = self.cumulative()
        spent = usage_ledger.attempt_usage(ledger)["measured"]
        code, output = log("reconcile", ledger, "p1-r2", "--measured", "40000", "--source", "console")
        self.assertEqual(code, 3)
        self.assertIn("p1-r3", output)
        self.assertEqual(usage_ledger.attempt_usage(ledger)["measured"], spent)

    def test_ac111_cross_phase_coverage_keeps_reservation(self) -> None:
        ledger = self.cumulative(third_tag="p2-r1")
        usage = usage_ledger.attempt_usage(ledger)
        self.assertEqual(usage["covered"], {})
        self.assertEqual(usage["reserved"], 50_000)

    def test_ac112_saved_continuation_increment(self) -> None:
        ledger = self.reserved_timeout()
        self.assertEqual(log("continue", ledger, "--note", "more", "--add-budget", "20000")[0], 0)
        code, _, run = launch(ledger, "p1-r2", None, "--estimate", "65001")
        self.assertEqual(code, 7)
        run.assert_not_called()
        code, _, run = launch(ledger, "p1-r3", claude_reply(1), "--estimate", "65000")
        self.assertEqual(code, 0)
        run.assert_called_once()

    def test_ac113_attempt_cap_counts_unknown_attempts(self) -> None:
        ledger = self.discussion(500_000, "--rounds", "2")
        self.assertEqual(launch(ledger, "p1-r1", claude_reply(10), "--estimate", "10")[0], 0)
        self.assertEqual(launch(ledger, "p1-r2", "timeout", "--estimate", "10")[0], 3)
        code, output = log("budget", ledger, "--phase", "p1", "--estimate", "1")
        self.assertEqual(code, 1)
        self.assertIn("attempt cap 2", output)
        code, _, run = launch(ledger, "p1-r3", None, "--estimate", "1")
        self.assertEqual(code, 7)
        run.assert_not_called()

    def test_continuation_rounds_cap_an_uncapped_run_segment(self) -> None:
        ledger = self.discussion(500_000)
        self.assertEqual(launch(ledger, "p1-r1", claude_reply(10), "--estimate", "10")[0], 0)
        self.assertEqual(log("continue", ledger, "--note", "one more", "--add-rounds", "1", "--phase", "p1")[0], 0)
        self.assertEqual(launch(ledger, "p1-r2", claude_reply(10), "--estimate", "10")[0], 0)
        code, _, run = launch(ledger, "p1-r3", None, "--estimate", "10")
        self.assertEqual(code, 7)
        run.assert_not_called()

    def test_ac114_measurement_before_coverage_is_not_double_counted(self) -> None:
        ledger = self.discussion(500_000)
        self.assertEqual(launch(ledger, "p1-r1", codex_reply((1000, 600, 50)), "--estimate", "500", cli="codex")[0], 0)
        launch(ledger, "p1-r2", "timeout", "--estimate", "50000", "--conversation", "th-1", cli="codex")
        self.assertEqual(log("reconcile", ledger, "p1-r2", "--measured", "40000", "--source", "console")[0], 0)
        time.sleep(0.01)
        launch(ledger, "p1-r3", codex_reply((71_000, 600, 50)), "--estimate", "500", "--conversation", "th-1",
               cli="codex")
        usage = usage_ledger.attempt_usage(ledger)
        self.assertEqual(usage["states"]["p1-r2"], "covered")
        self.assertEqual(usage["measured"], 450 + 70_000)

    def test_ac115_missing_run_record_stops_discussion_launch(self) -> None:
        ledger = self.root / "no-run"
        ledger.mkdir(mode=0o700)
        (ledger / "p1-r1-attempt").write_text(json.dumps({"estimate": 55_000}))
        code, output, run = launch(ledger, "p1-r2", None, "--estimate", "1")
        self.assertEqual(code, 8)
        self.assertIn("run record", output)
        run.assert_not_called()
        self.assertFalse(os.path.lexists(ledger / "p1-r2-attempt"))


if __name__ == "__main__":
    unittest.main()
