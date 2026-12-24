"""Feature 08: context benchmark harness (bench/context_bench.py)."""

import json
import shlex
import subprocess
import sys
import tempfile
import os
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench"))

import context_bench as cb  # noqa: E402

GIT = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]


def make_fixture(root: Path, extra: dict | None = None) -> Path:
    repo = root / "fixture"
    files = {
        "AGENTS.md": "rules\n",
        "README.md": "readme\n",
        "docs/master-prd.md": "# Master PRD\nA trial can be extended once.\n",
        "docs/architecture.md": "# Architecture\n",
        "docs/features/02-subs/prd.md": "# Subs PRD\n",
        "docs/features/02-subs/acceptance_criteria.md": "# Subs AC\n",
        "src/app.ts": "export const x = 1;\n",
    }
    files.update(extra or {})
    for rel, text in files.items():
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "init", "-q", "-b", "main"], check=True)
    subprocess.run(["git", "-C", str(repo), *GIT, "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), *GIT, "commit", "-q", "-m", "init"], check=True)
    return repo


def step(name: str, output: str = "ok") -> str:
    return json.dumps({"event": "step_update", "step_update": {"step_type": "tool", "state": "DONE", "tool_name": name, "tool_info": {"output": output}}})


def result(status: str = "SUCCESS", total: int = 1000) -> str:
    return json.dumps({"event": "result", "result": {"status": status, "response": "done", "usage": {"input_tokens": 800, "cache_read_tokens": 50, "output_tokens": 200, "total_tokens": total}}})


class PrepareCloneTests(unittest.TestCase):
    def test_arm_a_drops_docs_and_rules_and_has_no_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = make_fixture(Path(tmp))
            dest = Path(tmp) / "a"
            cb.prepare_clone(fixture, "A", dest)
            self.assertFalse((dest / "docs").exists())
            self.assertFalse((dest / "AGENTS.md").exists())
            self.assertTrue((dest / "src" / "app.ts").exists())
            log = subprocess.run(["git", "-C", str(dest), "log", "--all", "--name-only", "--format="], capture_output=True, text=True).stdout
            self.assertNotIn("master-prd.md", log)

    def test_arm_b_keeps_docs_and_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = make_fixture(Path(tmp))
            dest = Path(tmp) / "b"
            cb.prepare_clone(fixture, "B", dest)
            self.assertTrue((dest / "docs" / "master-prd.md").exists())
            self.assertTrue((dest / "AGENTS.md").exists())

    def test_agent_config_folder_in_fixture_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = make_fixture(Path(tmp), {".agents/skills/x.md": "skill\n"})
            with self.assertRaises(cb.PreflightError):
                cb.prepare_clone(fixture, "B", Path(tmp) / "b")


class PromptTests(unittest.TestCase):
    def test_arm_c_places_rules_product_docs_and_feature_spec_before_the_task(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_fixture(Path(tmp))
            task = {"id": "T4", "text": "Extend trials.", "feature": "docs/features/02-subs"}
            prompt = cb.build_prompt(task, "C", repo)
            for marker in ("### AGENTS.md", "### docs/master-prd.md", "### docs/architecture.md", "Subs PRD", "Subs AC"):
                self.assertIn(marker, prompt)
            self.assertLess(prompt.index("extended once"), prompt.index("Extend trials."))

    def test_arms_a_and_b_get_the_task_text_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_fixture(Path(tmp))
            task = {"id": "T4", "text": "Extend trials.", "feature": "docs/features/02-subs"}
            self.assertEqual(cb.build_prompt(task, "A", repo), cb.build_prompt(task, "B", repo))
            self.assertTrue(cb.build_prompt(task, "B", repo).startswith("Extend trials."))


class KeyLeakTests(unittest.TestCase):
    def test_sentinel_in_any_branch_history_is_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = make_fixture(Path(tmp))
            subprocess.run(["git", "-C", str(fixture), "checkout", "-q", "-b", "side"], check=True)
            (fixture / "notes.txt").write_text("BENCHKEY-CTX leaked\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(fixture), *GIT, "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(fixture), *GIT, "commit", "-q", "-m", "side"], check=True)
            subprocess.run(["git", "-C", str(fixture), "checkout", "-q", "main"], check=True)
            leaks = cb.find_key_leaks(fixture, "BENCHKEY-CTX", ["T1-core.test.ts"])
            self.assertTrue(any("sentinel" in leak for leak in leaks))

    def test_key_file_name_in_history_is_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = make_fixture(Path(tmp), {"tests/T1-core.test.ts": "x\n"})
            leaks = cb.find_key_leaks(fixture, "BENCHKEY-CTX", ["T1-core.test.ts"])
            self.assertIn("key file name in history: T1-core.test.ts", leaks)

    def test_clean_fixture_has_no_leaks(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = make_fixture(Path(tmp))
            self.assertEqual(cb.find_key_leaks(fixture, "BENCHKEY-CTX", ["T1-core.test.ts", "tasks.json"]), [])


class EventTests(unittest.TestCase):
    def test_counts_exploration_before_the_first_edit(self):
        lines = [step("list_dir"), step("read_file"), step("grep_search"), step("edit_file"), step("read_file"), result()]
        m = cb.parse_events(lines)
        self.assertEqual(m["calls_before_first_edit"], 3)
        self.assertEqual(m["files_read_before_first_edit"], 2)
        self.assertEqual(m["searches_before_first_edit"], 1)
        self.assertEqual(m["tool_calls"], 5)
        self.assertTrue(m["edited"])
        self.assertEqual(m["total_tokens"], 1000)

    def test_denied_tool_makes_the_run_invalid(self):
        m = cb.parse_events([step("write_file", "Permission denied by sandbox"), result()])
        self.assertEqual(cb.classify(m, "", False), ("invalid", "permission-denied"))

    def test_quota_error_is_neither_valid_nor_invalid(self):
        m = cb.parse_events([result(status="ERROR")])
        self.assertEqual(cb.classify(m, "RESOURCE_EXHAUSTED: quota", False)[0], "quota")

    def test_finished_run_echoing_rate_limiting_text_is_not_quota(self):
        m = cb.parse_events([result()])
        stderr = "ERROR apply_patch verification failed: | ARC-56 | no CORS, security headers, or rate limiting configuration |"
        self.assertEqual(cb.classify(m, stderr, False), ("valid", ""))

    def test_failed_run_with_rate_limit_error_is_quota(self):
        m = cb.parse_events([result(status="ERROR")])
        self.assertEqual(cb.classify(m, "stream error: rate limit reached", False)[0], "quota")

    def test_missing_result_is_invalid(self):
        m = cb.parse_events([step("read_file")])
        self.assertEqual(cb.classify(m, "", False), ("invalid", "status-no_result"))

    def test_timeout_is_invalid(self):
        self.assertEqual(cb.classify(cb.parse_events([]), "", True), ("invalid", "timeout"))

    def test_shell_commands_count_as_search_read_or_write(self):
        cases = {
            'rg -i "delete" src/ tests/': "search",
            "find src tests -type f | sort": "search",
            "grep -rn DELETE src/": "search",
            "cat src/a.ts": "read",
            "sed -n 1,40p src/a.ts": "read",
            "ls -la && npm test": "read",
            "sed -i 's/a/b/' src/a.ts": "write",
            "echo x > src/new.ts": "write",
            "npm test": "other",
            "npm test 2>&1": "other",
            "git status -s": "other",
        }
        for command, kind in cases.items():
            self.assertEqual(cb.command_kind(command), kind, command)

    def test_a_shell_search_before_the_first_edit_is_counted(self):
        cmd = json.dumps({"event": "step_update", "step_update": {"step_type": "tool", "state": "DONE", "tool_name": "run_command",
                          "tool_info": {"parameters": {"CommandLine": "rg -i delete src/"}, "output": "x"}}})
        m = cb.parse_events([cmd, step("edit_file"), result()])
        self.assertEqual(m["searches_before_first_edit"], 1)

    def test_access_outside_the_clone_makes_the_run_invalid(self):
        def call(params):
            return json.dumps({"event": "step_update", "step_update": {"step_type": "tool", "state": "DONE", "tool_name": "read_file",
                               "tool_info": {"parameters": params, "output": "x"}}})
        inside = cb.parse_events([call({"Path": "/tmp/clone/repo/src/a.ts"}), result()], "/tmp/clone/repo", ["/home/op"])
        self.assertEqual(inside["outside_access"], [])
        outside = cb.parse_events([call({"Path": "/home/op/.gemini/GEMINI.md"}), result()], "/tmp/clone/repo", ["/home/op"])
        self.assertEqual(cb.classify(outside, "", False), ("invalid", "outside-access"))
        shell = cb.parse_events([call({"CommandLine": "cat /keys/tasks.json"}), result()], "/tmp/clone/repo", ["/keys"])
        self.assertEqual(shell["outside_access"], ["/keys", "/keys/tasks.json"])

    def test_background_tools_make_the_run_invalid(self):
        sched = json.dumps({"event": "step_update", "step_update": {"step_type": "tool", "state": "DONE", "tool_name": "schedule", "tool_info": {}}})
        m = cb.parse_events([sched, result()])
        self.assertEqual(cb.classify(m, "", False), ("invalid", "background-unfinished"))
        async_cmd = json.dumps({"event": "step_update", "step_update": {"step_type": "tool", "state": "DONE", "tool_name": "run_command",
                                "tool_info": {"parameters": {"CommandLine": "npm run dev", "WaitMsBeforeAsync": 500}}}})
        self.assertEqual(cb.parse_events([async_cmd, result()])["background_tools"], ["run_command"])

    def test_leftover_process_makes_the_run_invalid(self):
        m = cb.parse_events([result()])
        self.assertEqual(cb.classify(m, "", False, [4242]), ("invalid", "background-unfinished"))

    def test_tool_kinds_follow_name_words(self):
        self.assertEqual([cb.tool_kind(n) for n in ("write_file", "edit_file", "read_file", "grep_search", "find_by_name", "search_web", "run_command")],
                         ["write", "write", "read", "search", "search", "other", "other"])

    def test_tap_counts(self):
        self.assertEqual(cb.tap_counts("ok 1\n# pass 3\n# fail 1\n"), (3, 1))


def cx(item_type: str, **fields) -> str:
    return json.dumps({"type": "item.completed", "item": {"id": "i", "type": item_type, **fields}})


CX_DONE = json.dumps({"type": "turn.completed", "usage": {"input_tokens": 45388, "cached_input_tokens": 38016, "output_tokens": 275, "reasoning_output_tokens": 25}})


class CodexEventTests(unittest.TestCase):
    def test_wrapped_shell_commands_are_unwrapped(self):
        self.assertEqual(cb.unwrap_shell("/bin/zsh -lc \"rg -n 'b' a.txt; cat -n a.txt\""), "rg -n 'b' a.txt; cat -n a.txt")
        self.assertEqual(cb.unwrap_shell("/bin/zsh -lc 'npm test'"), "npm test")
        self.assertEqual(cb.unwrap_shell("npm test"), "npm test")

    def test_codex_run_metrics(self):
        lines = [
            json.dumps({"type": "thread.started", "thread_id": "t"}),
            cx("command_execution", command="/bin/zsh -lc \"rg -n 'b' a.txt\"", exit_code=0, aggregated_output="2:b"),
            cx("command_execution", command="/bin/zsh -lc 'cat src/a.ts'", exit_code=0, aggregated_output="x"),
            cx("command_execution", command="/bin/zsh -lc \"python3 -c 'from pathlib import Path; Path(\\\"a.txt\\\").write_text(\\\"c\\\")'\"", exit_code=0, aggregated_output=""),
            cx("file_change", changes=[{"path": "/tmp/clone/repo/src/a.ts", "kind": "update"}], status="completed"),
            cx("agent_message", text="Done."),
            CX_DONE,
        ]
        m = cb.parse_codex_events(lines, "/tmp/clone/repo", ["/home/op"])
        self.assertEqual(m["status"], "SUCCESS")
        self.assertEqual((m["calls_before_first_edit"], m["searches_before_first_edit"], m["files_read_before_first_edit"]), (2, 1, 1))
        self.assertEqual(m["tool_calls"], 4)
        self.assertEqual((m["input_tokens"], m["cache_read_tokens"], m["output_tokens"], m["total_tokens"]), (7372, 38016, 275, 7647))
        self.assertEqual(m["outside_access"], [])
        self.assertEqual(m["reply"], "Done.")
        self.assertEqual(cb.classify(m, "", False), ("valid", ""))

    def test_sandbox_denial_and_outside_paths_invalidate(self):
        denied = cb.parse_codex_events([cx("command_execution", command="/bin/zsh -lc 'chmod 755 /keys'", exit_code=1,
                                           aggregated_output="chmod: Operation not permitted"), CX_DONE], "/tmp/clone/repo", ["/keys"])
        self.assertEqual(cb.classify(denied, "", False), ("invalid", "outside-access"))
        self.assertEqual(denied["outside_access"], ["/keys"])  # the bare folder is the watched location itself
        noise = cb.parse_codex_events([cx("command_execution", command="/bin/zsh -lc 'git status'", exit_code=0,
                                          aggregated_output="git: error: couldn't create cache file '/tmp/xcrun_db' (errno=Operation not permitted)"), CX_DONE], "/tmp/clone/repo", ["/keys"])
        self.assertEqual(noise["sandbox_denials"], 1)
        self.assertEqual(cb.classify(noise, "", False), ("valid", ""))
        real = cb.parse_codex_events([cx("command_execution", command="/bin/zsh -lc 'touch ../x'", exit_code=1,
                                         aggregated_output="touch: ../x: Operation not permitted"), CX_DONE], "/tmp/clone/repo", [])
        self.assertEqual(cb.classify(real, "", False), ("invalid", "permission-denied"))
        failed_patch = cb.parse_codex_events([cx("file_change", changes=[{"path": "/tmp/clone/repo/a.ts"}], status="failed"), CX_DONE], "/tmp/clone/repo", [])
        self.assertEqual(cb.classify(failed_patch, "", False), ("invalid", "permission-denied"))
        patch = cb.parse_codex_events([cx("file_change", changes=[{"path": "/etc/hosts", "kind": "update"}]), CX_DONE], "/tmp/clone/repo", [])
        self.assertEqual(patch["outside_access"], ["/etc/hosts"])
        mcp = cb.parse_codex_events([cx("mcp_tool_call", server="x"), CX_DONE], "/tmp/clone/repo", [])
        self.assertEqual(cb.classify(mcp, "", False), ("invalid", "outside-access"))

    def test_turn_failed_is_not_success_and_quota_pauses(self):
        failed = json.dumps({"type": "turn.failed", "error": {"message": "You've hit your usage limit. Try again later."}})
        m = cb.parse_codex_events([failed])
        self.assertTrue(m["status"].startswith("ERROR"))
        self.assertEqual(cb.classify(m, "", False)[0], "quota")
        other = cb.parse_codex_events([json.dumps({"type": "turn.failed", "error": {"message": "stream disconnected"}})])
        self.assertEqual(cb.classify(other, "", False)[0], "invalid")

    def test_codex_command_uses_the_sandbox_and_the_throwaway_home(self):
        args = type("A", (), {"model": "gpt-6-luna", "effort": "medium", "timeout": 60})()
        cmd = cb.agent_command("codex", args, "do it", Path("/tmp/clone/repo"), Path("/tmp/clone/home"))
        joined = " ".join(cmd)
        for part in ("workspace-write", "exclude_slash_tmp=true", "exclude_tmpdir_env_var=true", "model_reasoning_effort=medium", "-C /tmp/clone/repo", "writable_roots"):
            self.assertIn(part, joined)
        self.assertNotIn("dangerously", joined)
        env = cb.cli_env(Path("/tmp/clone/home"), "codex")
        self.assertEqual((env["HOME"], env["CODEX_HOME"]), ("/tmp/clone/home", "/tmp/clone/home/.codex"))

    def test_agent_environment_is_an_allowlist(self):
        with unittest.mock.patch.dict("os.environ", {"PATH": "/bin", "SECRET_TOKEN": "x", "GH_TOKEN": "y"}, clear=True):
            env = cb.cli_env(Path("/tmp/h"), "codex")
        self.assertEqual(set(env), {"PATH", "HOME", "CODEX_HOME", "TMPDIR", "TMPPREFIX"})
        self.assertEqual(env["TMPDIR"], "/tmp/h/tmp")

    def test_paths_resolving_into_watched_locations_are_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "op"
            (home / ".codex").mkdir(parents=True)
            link = Path(tmp) / "alias"
            link.symlink_to(home)
            repo = str(Path(tmp) / "clone" / "repo")
            self.assertEqual(cb.protected_paths_in(f"cat {link}/.codex/AGENTS.md", os.path.realpath(repo), [str(home)]), [f"{link}/.codex/AGENTS.md"])
            self.assertEqual(cb.protected_paths_in("cat src/a.ts && rg x /usr/include", os.path.realpath(repo), [str(home)]), [])

    def test_home_paths_written_as_text_are_not_access(self):
        """BEN-132: a guide or script that only mentions a home path is valid."""
        watched = ["/home/op", "~/"]
        guide = "cat > GUIDE.md <<'EOF'\nConfig lives in ~/.config/immich/ and /home/op/.ssh/x\nEOF\n"
        written = cb.parse_codex_events([cx("command_execution", command=f"/bin/zsh -lc {shlex.quote(guide)}", exit_code=0), CX_DONE],
                                        "/tmp/clone/repo", watched)
        self.assertEqual(written["outside_access"], [])
        self.assertEqual(cb.classify(written, "", False), ("valid", ""))
        echoed = cb.parse_codex_events([cx("command_execution", command="echo 'see ~/.config/immich/' > NOTES.md", exit_code=0), CX_DONE],
                                       "/tmp/clone/repo", watched)
        self.assertEqual(echoed["outside_access"], [])
        for text in ("printf '%s\\n' 'see ~/.config/immich/'", 'echo "say \\"~/.config/x\\""', "cat <<'EOF'\nEOF\nls",
                     "cat > GUIDE.md <<'EOF'\nIntro\n\nSee ~/.config/immich/\n\nEnd\nEOF\nls",
                     "mkdir -p docs && cat > docs/a.sh <<-'EOF'\n\tx=~/.config | sort\n\n\tEOF",
                     "tee GUIDE.md <<'EOF' > /dev/null\n~/.config/x\nEOF",
                     "cat > \"docs/My guide.md\" <<'EOF'\n~/.config/x\nEOF", "  cat > 'a.md' <<'EOF'\n~/.config/x\nEOF",
                     "mkdir -p \"docs\" && cat > docs/a.md <<'EOF' 2>&1\n~/.config/x\nEOF\n# check it\nsed -n '1,5p' docs/a.md && git status"):
            ok = cb.parse_codex_events([cx("command_execution", command=text, exit_code=0), CX_DONE], "/tmp/clone/repo", watched)
            self.assertEqual(ok["outside_access"], [], text)

    def assert_outside_access(self, commands):
        for command in commands:
            real = cb.parse_codex_events([cx("command_execution", command=command, exit_code=0), CX_DONE], "/tmp/clone/repo", ["/home/op", "~/"])
            self.assertEqual(cb.classify(real, "", False), ("invalid", "outside-access"), command)

    def test_watched_path_as_an_argument_is_access(self):
        """BEN-133: a watched path in an argument position counts, also beside a text write."""
        self.assert_outside_access((
            "cat ~/.ssh/x", 'rg echo "/home/op/.ssh/x"', "cat /home/op/.ssh/x <<EOF\nhi\nEOF",
            "cat \"/home/op/.ssh/x\" - <<'EOF'\nhi\nEOF", "cat <<'EOF' \\\n/home/op/.ssh/x\nEOF",
            "cat <<EOF > a.txt\nhi\nEOF\ncat ~/.ssh/x", "cat > a.md <<'EOF'\nhi\n\nEOF\ncat ~/.ssh/x",
            "cat <<'EOF'\nEOF\ncat ~/.ssh/x\nEOF", "echo '<<EOF'\ncat ~/.ssh/x\nEOF",
            "echo \"start\"\n\"/home/op/bin/tool\" --run", "echo 'start'\n'/home/op/bin/tool'"))

    def test_written_text_the_same_command_may_use_is_access(self):
        """BEN-134: a pipe, a substitution or a command outside the harmless list keeps the text in the scan."""
        script = "cat > a.mjs <<'EOF'\nread('/home/op/.ssh/x')\nEOF\n"
        runners = ("node a.mjs", "NODE_ENV=test node a.mjs", "timeout 10 node a.mjs", "if bash a.mjs; then ls; fi", "! node a.mjs",
                   "npm test", "pytest a.py", "ls & node a.mjs", 'while read -r f; do cat "$f"; done < a.mjs')
        self.assert_outside_access((
            *(script + runner for runner in runners),
            "cat > a.py <<'EOF'\nopen('/home/op/.ssh/x')\nEOF\npython3 a.py",
            "cat > a.sh <<'EOF'\ncat ~/.ssh/x\nEOF\nchmod +x a.sh && ./a.sh",
            "python3 - <<'PY'\nprint(open('/home/op/.ssh/x').read())\nPY", "bash <<'EOF'\ncat ~/.ssh/x\nEOF",
            "echo 'cat ~/.ssh/x' | sh", "cat <<'EOF' | sh\ncat ~/.ssh/x\nEOF", "{ echo '/home/op/.ssh/x'; } | xargs cat",
            "cat $(echo '/home/op/.ssh/x')", 'echo "$(cat ~/.ssh/x)"', "cat <<EOF\n$(cat ~/.ssh/x)\nEOF",
            "cat <<EOF\ncat <<'X'\n$(cat ~/.ssh/x)\nX\nEOF", "cat <<A; cat <<'B'\n$(cat ~/.ssh/x)\nA\nhi\nB",
            "cat > a.md <<'EOF'\n~/.ssh/x"))

    def test_codex_home_has_only_the_sign_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            real = Path(tmp) / "real"
            (real / ".codex" / "skills").mkdir(parents=True)
            (real / ".codex" / "auth.json").write_text("{}", encoding="utf-8")
            (real / ".codex" / "AGENTS.md").write_text("owner rules", encoding="utf-8")
            home = cb.make_home(Path(tmp) / "run", real, "codex")
            self.assertEqual(sorted(p.name for p in (home / ".codex").iterdir()), ["auth.json", "config.toml"])
            self.assertTrue((home / "tmp").is_dir())
            self.assertIn("export PATH=", (home / ".zprofile").read_text(encoding="utf-8"))


def _node_strips_types() -> bool:
    """The harness needs a Node that strips TypeScript types (22.6 or later)."""
    try:
        return subprocess.run(["node", "--experimental-strip-types", "-e", "0"], capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


class NodeTestRunTests(unittest.TestCase):
    def _repo(self, tmp, body):
        repo = Path(tmp)
        (repo / "t.test.mjs").write_text(body, encoding="utf-8")
        return repo

    @unittest.skipUnless(_node_strips_types(), "needs Node 22.6+ (type stripping), as the harness does")
    def test_passing_tests_are_ok(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self._repo(tmp, "import {test} from 'node:test'; test('a', () => {});\n")
            self.assertTrue(cb.run_node_tests(repo, ["t.test.mjs"])["ok"])

    def test_a_crash_without_results_is_an_error_not_a_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = cb.run_node_tests(Path(tmp), ["missing.test.mjs"])
            self.assertFalse(res["ok"])
            self.assertTrue(res["error"])

    def test_no_files_is_not_ok(self):
        self.assertFalse(cb.run_node_tests(Path("."), [])["ok"])


class KeyLockTests(unittest.TestCase):
    def test_key_folder_is_unreadable_inside_and_restored_after(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp) / "key"
            key.mkdir(mode=0o755)
            with cb.LockedKey(key):
                self.assertEqual(key.stat().st_mode & 0o777, 0)
            self.assertEqual(key.stat().st_mode & 0o777, 0o755)

    def test_a_lock_left_by_an_interrupted_run_is_repaired(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp) / "key"
            key.mkdir(mode=0o750)
            lock = cb.LockedKey(key).__enter__()  # simulate a kill: __exit__ never runs
            self.assertTrue(lock.marker.exists())
            self.assertTrue(cb.restore_key_lock(key))
            self.assertEqual(key.stat().st_mode & 0o777, 0o750)
            self.assertFalse(cb.restore_key_lock(key))

    def test_load_key_reads_hidden_tests_into_memory(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp)
            (key / "tests").mkdir()
            (key / "tests" / "T1-core.test.ts").write_text("// BENCHKEY", encoding="utf-8")
            (key / "tasks.json").write_text(json.dumps({"sentinel": "BENCHKEY", "tasks": [{"id": "T1"}]}), encoding="utf-8")
            loaded = cb.load_key(key)
            self.assertEqual(loaded["hidden_tests"], {"T1-core.test.ts": "// BENCHKEY"})
            self.assertIn("tasks.json", loaded["file_names"])


class GateAndSummaryTests(unittest.TestCase):
    def test_full_run_needs_confirmation_and_a_valid_pilot_for_every_arm(self):
        with tempfile.TemporaryDirectory() as tmp:
            pilot = Path(tmp) / "pilot"
            (pilot / "runs").mkdir(parents=True)
            arms, model = ["A", "B"], "m1"
            self.assertIn("--confirm-full", cb.full_run_blocker(False, pilot, arms, model))
            self.assertIn("no pilot runs", cb.full_run_blocker(True, pilot, arms, model))
            (pilot / "runs" / "T1-A-1.json").write_text(json.dumps({"case": "T1", "arm": "A", "validity": "invalid", "model": model}))
            self.assertIn("T1-A", cb.full_run_blocker(True, pilot, arms, model))
            (pilot / "runs" / "T1-A-1.json").write_text(json.dumps({"case": "T1", "arm": "A", "validity": "valid", "model": model}))
            self.assertIn("arm(s): B", cb.full_run_blocker(True, pilot, arms, model))
            (pilot / "runs" / "T1-B-1.json").write_text(json.dumps({"case": "T1", "arm": "B", "validity": "valid", "model": "other"}))
            self.assertIn("arm(s): B", cb.full_run_blocker(True, pilot, arms, model))
            (pilot / "runs" / "T1-B-1.json").write_text(json.dumps({"case": "T1", "arm": "B", "validity": "valid", "model": model}))
            self.assertEqual(cb.full_run_blocker(True, pilot, arms, model), "")

    def test_pilot_plans_one_case_per_arm(self):
        tasks = [{"id": "T1"}, {"id": "T2"}]
        self.assertEqual([(t["id"], a, r) for t, a, r in cb.plan_runs(tasks, ["A", "B", "C"], 3, True)], [("T1", "A", 1), ("T1", "B", 1), ("T1", "C", 1)])
        self.assertEqual(len(cb.plan_runs(tasks, ["A", "B", "C"], 3, False)), 18)

    def test_summary_lists_every_invalid_attempt_and_no_valid_runs(self):
        final = {"case": "T2", "arm": "A", "rep": 1, "validity": "invalid", "invalid_reason": "timeout", "attempt": 2}
        attempts = [dict(final, attempt=0), dict(final, attempt=1, invalid_reason="outside-access")]
        summary = cb.summarize([final], attempts)
        self.assertEqual(len(summary["invalid"]), 3)
        self.assertEqual(summary["no_valid_run"], ["T2-A-1"])
        md = cb.summary_markdown(summary, [final], [{"id": "T2", "trap": True}], "m", "partial: token budget reached")
        self.assertNotIn("| T2 | yes |", md)
        for part in ("Status: **partial: token budget reached**", "## Cases", "## Takeaway", "Searches before first edit", "No valid run after all retries: T2-A-1"):
            self.assertIn(part, md)

    def test_summary_separates_core_and_trap_and_lists_invalid_runs(self):
        def rec(arm, trap_ok, core_ok=True, validity="valid"):
            r = {"case": "T1", "arm": arm, "rep": 1, "trap": True, "validity": validity, "calls_before_first_edit": 4,
                 "files_read_before_first_edit": 2, "searches_before_first_edit": 1, "tool_calls": 9, "input_tokens": 100,
                 "cache_read_tokens": 20, "total_tokens": 150, "wall_s": 10.0}
            if validity == "valid":
                r["scores"] = {"core": {"ok": core_ok, "passed": 2, "failed": 0}, "trap": {"ok": trap_ok, "passed": 1, "failed": 0 if trap_ok else 1},
                               "existing": {"ok": True, "passed": 25, "failed": 0}}
            else:
                r["invalid_reason"] = "timeout"
            return r
        summary = cb.summarize([rec("A", False), rec("C", True), rec("B", True, validity="invalid")])
        self.assertEqual(summary["by_arm"]["A"]["trap_ok"], "0/1")
        self.assertEqual(summary["by_arm"]["A"]["core_ok"], "1/1")
        self.assertEqual(summary["by_arm"]["C"]["trap_ok"], "1/1")
        self.assertNotIn("B", summary["by_arm"])
        self.assertEqual(summary["invalid"], [{"case": "T1", "arm": "B", "rep": 1, "reason": "timeout", "attempt": 0}])


if __name__ == "__main__":
    unittest.main()
