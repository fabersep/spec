"""Feature 08 regressions for the architecture benchmark."""

import argparse
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_context_bench import make_fixture

import arch_bench as bench


class MechanicalTests(unittest.TestCase):
    def test_ben_36_distinguishes_placeholders_from_documented_syntax(self):
        doc = """
Flow: A <--> B and x <= 5 or y >= 3.
Label: first<br/>second.
Path: `docs/features/<NN>-<slug>/`.
Type: `Box<Value>`.
Unfilled: <Project Name>, `<path>`, {{name}}, [TBD].
"""
        self.assertEqual(
            bench.unresolved_placeholders(doc),
            ["<Project Name>", "<path>", "{{name}}", "[TBD]"],
        )

    def test_ben_36_separates_missing_commands_from_unsupported_syntax(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = make_fixture(Path(temp), {
                "server/package.json": '{"scripts": {"build": "nest build"}}',
                "compose.yaml": "services: {}\n",
            })
            (repo / bench.ARCH).write_text("""```sh
  # install dependencies first
cd server && npm run build
cd server && npm run absent
docker compose up
pnpm --filter server build
flutter test
```
""")
            result = bench.mechanical(repo, "")
            self.assertEqual(result["commands_verified"], 2)
            self.assertEqual(result["commands_total"], 3)
            self.assertEqual(result["unverified_commands"], ["cd server && npm run absent"])
            self.assertEqual(result["unchecked_commands"], ["flutter test", "pnpm --filter server build"])
            self.assertIsNone(bench.command_line_verified("cd .. && npm test", repo))

    def test_ben_01_archive_removes_root_and_nested_agent_instructions(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            fixture = make_fixture(root, {"nested/AGENTS.md": "rules", "nested/SKILL.md": "skill"})
            clone = root / "clone"
            bench.prepare_clone(fixture, "A", clone, exclude=bench.ARCHIVE_EXCLUDES)
            self.assertFalse((clone / "AGENTS.md").exists())
            self.assertFalse((clone / "nested").exists())
            self.assertTrue((clone / "src/app.ts").is_file())


class ResumeTests(unittest.TestCase):
    def test_ben_30_resume_preserves_quota_and_interrupted_attempts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "attempt-1").mkdir()
            args = argparse.Namespace(out=root, budget=100)
            expected = {"case": "large", "cli": "codex"}
            quota = {**expected, "validity": "quota", "total_tokens": 7}
            valid = {**expected, "validity": "valid", "total_tokens": 11}
            with patch.object(bench, "run_attempt", side_effect=[quota, valid]):
                self.assertEqual(bench.run_case(args, root, root, "", "", 50, expected), 5)
                self.assertEqual(bench.run_case(args, root, root, "", "", 50, expected), 0)
                self.assertEqual(bench.run_case(args, root, root, "", "", 50, expected), 0)

            def read(index):
                return json.loads((root / f"attempt-{index}/record.json").read_text())

            self.assertEqual(read(2)["validity"], "quota")
            self.assertEqual(read(3)["tokens_used"], 68)

    def test_ben_29_resume_stops_at_cumulative_budget(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            args = argparse.Namespace(out=root, budget=100)
            quota = {"validity": "quota", "total_tokens": 15}
            with patch.object(bench, "run_attempt", return_value=quota) as run:
                self.assertEqual(bench.run_case(args, root, root, "", "", 90, {}), 5)
                self.assertEqual(bench.run_case(args, root, root, "", "", 90, {}), 4)
                self.assertEqual(run.call_count, 1)
