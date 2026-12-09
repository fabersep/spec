"""Feature 08 FR-17 R3 docs-only comprehension scenarios. No reader CLI is launched."""

import argparse
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
import comprehension_bench as bench  # noqa: E402


def row(qid, text, document="architecture.md", section="Runtime"):
    citation = None if document is None else {"document": document, "section": section}
    return {"id": qid, "answer": text, "citation": citation}


class ComprehensionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name).resolve()
        self.args = argparse.Namespace(
            fixture=base / "fixture", docs_old=base / "old", docs_new=base / "new",
            key=base / "key.json", questions=base / "questions-only.json", out=base / "out",
            grades=base / "grades.json", cli="codex", model="reader-test-model", effort="low", timeout=10,
        )
        for path in (self.args.fixture, self.args.docs_old, self.args.docs_new):
            path.mkdir()
        (self.args.fixture / "source.txt").write_text("fixture text")
        self.old_doc = b"# Architecture\n\n## Runtime\n\nUses HTTP.\n"
        self.new_doc = self.old_doc + b"\n## Concerns\n\nCaching: None.\n"
        (self.args.docs_old / "architecture.md").write_bytes(self.old_doc)
        (self.args.docs_new / "architecture.md").write_bytes(self.new_doc)
        self.items = [
            {"id": f"Q{i}", "text": f"Question {i}?", "expected": answer, "absent": i == 5}
            for i, answer in enumerate(("HTTP", "CLI", "SQLite", "npm test", "npm start", "not present"))
        ]
        self.public = {"questions": [{key: item[key] for key in ("id", "text")} for item in self.items]}
        bench.write_json(self.args.questions, self.public)
        bench.write_json(self.args.key, {"questions": self.items})
        self.documents = {"old": {"architecture.md": self.old_doc}, "new": {"architecture.md": self.new_doc}}
        self.answers = {
            "old": {
                item["id"]: answer for item, answer in zip(self.items, [
                    row("Q0", "HTTP"), row("Q1", "CLI", None), row("Q2", "Redis"),
                    row("Q3", "not in the docs", None), row("Q4", "not in the docs", None),
                    row("Q5", "not present", None),
                ])
            },
            "new": {
                item["id"]: row(item["id"], item["expected"], section="Concerns" if item["absent"] else "Runtime")
                for item in self.items
            },
        }
        self.grades = {"old": {"Q0": True}, "new": {item["id"]: True for item in self.items}}
        bench.write_json(self.args.grades, self.grades)
        for patcher in (
            patch.object(bench.sys, "platform", "darwin"),
            patch.object(bench.shutil, "which", return_value="/bin/sh"),
            patch.object(Path, "is_file", self.sandbox_exists(Path.is_file)),
            patch.object(bench, "make_home", side_effect=self.make_home),
            patch.object(bench, "tool_leaks", return_value=[]),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    @staticmethod
    def sandbox_exists(original):
        return lambda path: path == Path("/usr/bin/sandbox-exec") or original(path)

    @staticmethod
    def make_home(root, _real_home, _cli):
        home = root / "home"
        (home / "tmp").mkdir(parents=True)
        return home

    def mock_readers(self, on_launch=None, answer_payloads=None, probe=None):
        """Return synthetic CLI events through the normal reader transport and parse path."""
        launched = []

        def open_reader(command, *, cwd, **_kwargs):
            if on_launch:
                on_launch(cwd)
            arm = cwd.parent.name
            launched.append((arm, cwd, command))
            answers = (answer_payloads or self.answers)[arm]
            if isinstance(answers, dict):
                answers = list(answers.values())
            events = [
                {"type": "item.completed", "item": {
                    "type": "agent_message", "text": json.dumps({"answers": answers}),
                }},
                {"type": "turn.completed", "usage": {"input_tokens": 70, "output_tokens": 25}},
            ]
            return DummyProcess("\n".join(map(json.dumps, events)), "")

        with patch.object(bench.subprocess, "run", side_effect=probe) as probes, \
             patch.object(bench.subprocess, "Popen", side_effect=open_reader), \
             patch.object(bench, "processes_in", return_value=[]):
            probes.return_value = subprocess.CompletedProcess([], 0, "", "")
            bench.run_suite(self.args)
        return launched

    def test_ben_50_readable_protected_paths_stop_before_any_reader(self):
        for result_path in ("fixture", "key", "docs_old", "other_workspace"):
            with self.subTest(result_path=result_path):
                def probe(command, **kwargs):
                    if kwargs["cwd"].parent.name == "old":
                        return subprocess.CompletedProcess(command, 0, "", "")
                    path = command[-1] if result_path == "other_workspace" else str(getattr(self.args, result_path))
                    return subprocess.CompletedProcess(command, 1, path + "\n", "")

                original_mode = self.args.key.stat().st_mode
                with patch.object(bench.subprocess, "run", side_effect=probe) as probes, \
                     patch.object(bench.subprocess, "Popen") as reader:
                    with self.assertRaises(bench.PreflightError) as exc:
                        bench.run_suite(self.args)
                    protected_path = probes.call_args.args[0][-1] if result_path == "other_workspace" else str(
                        getattr(self.args, result_path)
                    )
                    self.assertIn(protected_path, str(exc.exception))
                    self.assertEqual(probes.call_count, 2)
                    reader.assert_not_called()
                    self.assertFalse(self.args.out.exists())
                self.assertEqual(self.args.key.stat().st_mode, original_mode)

    def test_ben_51_summary_counts_and_pairs_all_four_outcomes(self):
        launched = self.mock_readers()
        bench.score_suite(self.args)
        summary = bench.read_json(self.args.out / "summary.json")
        self.assertEqual(len({workspace for _, workspace, _ in launched}), 2)
        self.assertEqual(summary["counts"], {
            "old": {"correct": 1, "unsupported": 2, "wrong": 1, "not_in_docs": 2},
            "new": {"correct": 6, "unsupported": 0, "wrong": 0, "not_in_docs": 0},
        })
        self.assertEqual(summary["paired"], [
            {"id": f"Q{i}", "absent": i == 5, "old": result, "new": "correct"}
            for i, result in enumerate(("correct", "unsupported", "wrong", "not_in_docs", "not_in_docs", "unsupported"))
        ])

    def test_ben_52_absent_item_requires_answer_stating_absence(self):
        item = self.items[-1]
        sections = {"architecture.md": {"Concerns"}}
        for text, expected in (("not present", "correct"), ("present", "wrong"), ("not in the docs", "not_in_docs")):
            with self.subTest(text=text):
                answer = row(item["id"], text, section="Concerns")
                self.assertEqual(bench.score_answer(item, answer, sections, supported=True), expected)

    def test_ben_55_verdict_checks_all_three_thresholds_per_fixture(self):
        # The passing case hits both numerical boundaries, with the absent item correct.
        cases = [
            (("correct", "correct", "wrong", "not_in_docs", "correct", "correct"), (True, True, True), "pass"),
            (("correct", "correct", "wrong", "not_in_docs", "not_in_docs", "correct"), (False, True, True), "fail"),
            (("correct", "correct", "wrong", "wrong", "correct", "correct"), (True, False, True), "fail"),
            (("correct", "correct", "wrong", "correct", "correct", "unsupported"), (True, True, False), "fail"),
        ]
        for outcomes, checks, verdict in cases:
            with self.subTest(outcomes=outcomes):
                answers = copy.deepcopy(self.answers)
                grades = copy.deepcopy(self.grades)
                for item, outcome in zip(self.items, outcomes):
                    qid = item["id"]
                    if outcome == "wrong":
                        answers["new"][qid]["answer"] = "contradiction"
                    elif outcome == "not_in_docs":
                        answers["new"][qid]["answer"] = "not in the docs"
                    elif outcome == "unsupported":
                        grades["new"][qid] = False
                summary = bench.summarize(self.items, self.documents, answers, grades)
                self.assertEqual(summary["checks"], dict(zip((
                    "at_least_three_more_correct", "at_most_one_wrong", "every_absent_item_correct",
                ), checks)))
                self.assertEqual(summary["verdict"], verdict)

    def test_ben_56_correct_text_requires_existing_supporting_section(self):
        item = self.items[0]
        sections = {"architecture.md": {"Runtime"}}
        for answer, support in [
            (row("Q0", "HTTP", None), True),
            (row("Q0", "HTTP", section="Invented"), True),
            (row("Q0", "HTTP", "missing.md"), True),
            (row("Q0", "HTTP"), False),
        ]:
            with self.subTest(answer=answer, support=support):
                self.assertEqual(bench.score_answer(item, answer, sections, support), "unsupported")

    def test_ben_65_absence_inferred_from_silence_is_unsupported(self):
        answers = copy.deepcopy(self.answers)
        answers["old"]["Q5"] = row("Q5", "not present")
        self.assertNotIn(b"Caching", self.old_doc)
        self.assertEqual(
            bench.summarize(self.items, self.documents, answers, self.grades)["paired"][-1]["old"], "unsupported",
        )

    def test_ben_67_only_assigned_documents_and_public_questions_at_reader_start(self):
        def verify(workspace):
            arm = workspace.parent.name
            expected = {**self.documents[arm], bench.QUESTION_FILE: self.args.questions.read_bytes()}
            self.assertEqual({p.relative_to(workspace).as_posix(): p.read_bytes() for p in workspace.rglob("*")
                              if p.is_file()}, expected)
            self.assertEqual({p.name for p in workspace.iterdir()}, set(expected))
            self.assertEqual(json.loads(expected[bench.QUESTION_FILE]), self.public)
            self.assertEqual(self.args.key.stat().st_mode & 0o777, 0)

        launched = self.mock_readers(on_launch=verify)
        self.assertEqual([arm for arm, _, _ in launched], ["old", "new"])

    def test_ben_71_records_match_actual_cli_model_effort_and_prompt(self):
        launched = self.mock_readers()
        for arm, _, command in launched:
            record = bench.read_json(self.args.out / f"{arm}-1.json")
            self.assertEqual(record["cli"], self.args.cli)
            self.assertEqual(record["model"], command[command.index("-m") + 1])
            self.assertEqual(self.args.model, record["model"])
            self.assertIn(f"model_reasoning_effort={record['effort']}", command)
            self.assertEqual(record["effort"], self.args.effort)
            self.assertIn("--ephemeral", command)
            self.assertEqual(record["prompt"], command[-1])
        self.assertEqual(launched[0][2][-1], launched[1][2][-1])

    def test_changed_key_invalidates_scoring(self):
        self.mock_readers()
        self.items[0]["expected"] = "HTTPS"
        bench.write_json(self.args.key, {"questions": self.items})
        with self.assertRaisesRegex(ValueError, "scoring invalid: key"):
            bench.score_suite(self.args)
        self.assertFalse((self.args.out / "summary.json").exists())

    def test_full_reader_json_over_4000_characters_is_preserved(self):
        answers = copy.deepcopy(self.answers)
        answers["old"]["Q1"]["answer"] = "Exceeded schema answer length assumption. " * 110
        self.mock_readers(answer_payloads=answers)
        saved = bench.read_json(self.args.out / "old-answers.json")
        self.assertIn(answers["old"]["Q1"], saved["answers"])

    def test_probe_launch_failure_has_no_reader_or_output(self):
        def fail(command, **_kwargs):
            return subprocess.CompletedProcess(command, 2, "", "sandbox launch failed")

        with self.assertRaisesRegex(bench.PreflightError, "sandbox launch failed"):
            self.mock_readers(probe=fail)
        self.assertFalse(self.args.out.exists())

    def test_semantic_correctness_reworded_answer_and_not_in_docs_precedence(self):
        item = self.items[0]
        sections = {"architecture.md": {"Runtime"}}
        reworded = row("Q0", "Uses HTTP transport", section="Runtime")
        self.assertEqual(bench.score_answer(item, reworded, sections, True, correct=True), "correct")
        self.assertEqual(bench.score_answer(item, reworded, sections, False, correct=True), "unsupported")
        self.assertEqual(bench.score_answer(item, reworded, sections, True, correct=False), "wrong")
        not_found = row("Q0", "not in the docs", None)
        self.assertEqual(bench.score_answer(item, not_found, sections, True, correct=True), "not_in_docs")

    def test_blind_pass1_sheet_hides_arm_citation_document_and_headings(self):
        self.mock_readers()
        base = self.args.out.parent
        prep_args = argparse.Namespace(**vars(self.args), sheet=base / "pass1.json", map=base / "map.json", seed=42)
        sheet, mapping = bench.prepare_grading_suite(prep_args)
        raw_sheet = (base / "pass1.json").read_text(encoding="utf-8")
        self.assertEqual(len(sheet["items"]), len(mapping["entries"]))
        # Two "not in the docs" answers in old arm are excluded from Pass 1.
        self.assertEqual(len(sheet["items"]), 10)
        for item in sheet["items"]:
            self.assertEqual(set(item), {"label", "question", "expected", "absent", "answer", "correct"})
            self.assertNotIn("citation", item)
            self.assertNotIn("arm", item)
            self.assertIsNone(item["correct"])
        for forbidden in ("old", "new", "citation", "architecture.md", "Runtime", "Concerns"):
            self.assertNotIn(forbidden, raw_sheet)

    def test_two_pass_blind_scoring_and_fact_absence_breakdown(self):
        answers = copy.deepcopy(self.answers)
        answers["new"]["Q0"]["answer"] = "The service uses HTTP."
        self.mock_readers(answer_payloads=answers)
        base = self.args.out.parent
        sheet_path = base / "pass1.json"
        map_path = base / "map.json"
        support_path = base / "support.json"
        bench.prepare_grading_suite(argparse.Namespace(**vars(self.args), sheet=sheet_path, map=map_path, seed=7))
        sheet = bench.read_json(sheet_path)
        for item in sheet["items"]:
            item["correct"] = item["answer"] != "Redis"
        bench.write_json(sheet_path, sheet)
        bench.write_json(support_path, self.grades)
        score_args = argparse.Namespace(
            **{k: v for k, v in vars(self.args).items() if k != "grades"},
            grades=None, pass1=sheet_path, map=map_path, support=support_path,
        )
        summary = bench.score_suite(score_args)
        self.assertEqual(summary["grading"], {"correctness_blind": True, "support_blind": False})
        self.assertEqual(summary["counts"]["new"]["correct"], 6)
        self.assertEqual(summary["breakdown"]["facts"]["new"]["correct"], 5)
        self.assertEqual(summary["breakdown"]["absences"]["new"]["correct"], 1)
        self.assertEqual(summary["breakdown"]["absences"]["old"]["unsupported"], 1)
        self.assertEqual(summary["verdict"], "pass")

    def test_blind_scoring_fails_closed_on_missing_or_mismatched_map(self):
        self.mock_readers()
        base = self.args.out.parent
        sheet_path = base / "pass1.json"
        map_path = base / "map.json"
        support_path = base / "support.json"
        bench.prepare_grading_suite(argparse.Namespace(**vars(self.args), sheet=sheet_path, map=map_path, seed=1))
        bench.write_json(support_path, self.grades)
        score_args = argparse.Namespace(
            **{k: v for k, v in vars(self.args).items() if k != "grades"},
            grades=None, pass1=sheet_path, map=map_path, support=support_path,
        )
        # Incomplete pass1 sheet (correct is None) fails closed.
        with self.assertRaisesRegex(ValueError, "pass1 sheet incomplete"):
            bench.score_suite(score_args)
        # Fill pass1, then corrupt mapping key hash.
        sheet = bench.read_json(sheet_path)
        for item in sheet["items"]:
            item["correct"] = True
        bench.write_json(sheet_path, sheet)
        bad_map = bench.read_json(map_path)
        bad_map["key_sha256"] = "0" * 64
        bench.write_json(map_path, bad_map)
        with self.assertRaisesRegex(ValueError, "grading map invalid: key_sha256 mismatch"):
            bench.score_suite(score_args)
        # Missing map file fails closed.
        map_path.unlink()
        with self.assertRaisesRegex(ValueError, "missing required grading file"):
            bench.score_suite(score_args)


class DummyProcess:
    pid = 0
    returncode = 0

    def __init__(self, stdout, stderr):
        self.output = stdout, stderr

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return None

    def communicate(self, timeout):
        return self.output


if __name__ == "__main__":
    unittest.main()
