"""BEN-38 checks must fail on missing links, traceability, and leaked identifiers."""

from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
from extract_features_check import (
    copied_example_values, document_shape, example_values, find_placeholders, index_coverage, scenario_coverage, score,
)


class ExtractFeaturesCheckTests(unittest.TestCase):
    def test_index_requires_link_status_and_description_per_folder(self):
        index = """| Feature | Status | Description |
| --- | --- | --- |
| [Example](./01-example/) | `draft` | Perform a task |
| [Missing](./02-unknown/) | `draft` | Perform another task |
| [Duplicate](./01-example/) | `draft` | — |
| No link | `draft` | Perform a task |
"""
        result = index_coverage(index, {"01-example", "02-missing"})
        self.assertEqual(result["listed_once"], 0)
        self.assertEqual(result["missing"], ["02-missing"])
        self.assertEqual(result["duplicate"], ["01-example"])
        self.assertEqual(result["broken_links"], ["./02-unknown/"])
        self.assertEqual(result["incomplete_rows"], 3)

    def test_requirement_needs_a_real_complete_scenario(self):
        prd = """### FR-01: A behavior
### FR-02: Another behavior
### FR-03: A third behavior
"""
        bdd = """| `AC-01` | `FR-01` | Happy Path | A behavior | `Pending` | — |
| `AC-02` | `FR-02` | Happy Path | Another behavior | `Pending` | — |
| `AC-03` | `FR-03` | Edge Case | A third behavior | `Deprecated` | — |

#### Scenario AC-01: A behavior
- **GIVEN:** an account
- **WHEN:** the caller requests `/items/internalName`
- **THEN:** the service calls `internalName`

#### Scenario AC-03: A third behavior
- **GIVEN:** an account
- **WHEN:** the caller makes a request
- **THEN:** the service responds

```markdown
#### Scenario AC-02: Not a real scenario
- **GIVEN:** an account
- **WHEN:** the caller makes a request
- **THEN:** the service responds
```
"""
        result = scenario_coverage(prd, bdd, {"internalName"})
        self.assertEqual(result["unmapped_requirements"], ["FR-02", "FR-03"])
        self.assertEqual(result["complete_scenarios"], 2)
        self.assertEqual(result["code_identifiers"], {"internalName": 1})
        self.assertFalse(result["coverage_complete"])

    def test_traceability_reports_missing_duplicate_and_dangling_requirements(self):
        bdd = """| AC-01 | FR-01 | Happy Path | A behavior | Pending | — |

#### Scenario AC-01: A behavior
- GIVEN: An account
- WHEN: A caller makes a request
- THEN: The service responds
"""
        missing = scenario_coverage("No requirements.", bdd, set())
        self.assertFalse(missing["coverage_complete"])
        self.assertEqual(missing["dangling_requirement_refs"], ["FR-01"])

        duplicate = scenario_coverage("### FR-01: First\n### FR-01: Second\n", bdd, set())
        self.assertFalse(duplicate["coverage_complete"])
        self.assertEqual(duplicate["duplicate_requirements"], ["FR-01"])

    def test_document_shape_ignores_headings_inside_template_examples(self):
        template = "<!--\n## 8. Comment\n-->\n```md\n## 9. Example\n```\n## 1. Required\n"
        document = "---\nid: feature.sample.prd\ntype: prd\nfeature: sample\nstatus: draft\nlast_updated: 2026-12-07\n---\n"
        result = document_shape(document + "## 1. Required\n", template, "sample", "prd")
        self.assertTrue(result["sections_in_order"])
        self.assertEqual(result["missing_or_invalid_frontmatter"], [])

        missing = document_shape(document.replace("2026-12-07", "2026-02-31"), template, "sample", "prd")
        self.assertEqual(missing["missing_sections"], ["Required"])
        self.assertEqual(missing["missing_or_invalid_frontmatter"], ["last_updated"])

    def test_score_reports_nonconforming_entries_without_following_symlinks(self):
        with TemporaryDirectory() as directory:
            features = Path(directory)
            (features / "unnumbered").mkdir()
            (features / "01-linked").symlink_to(features / "unnumbered", target_is_directory=True)
            (features / "README.md").symlink_to(features / "missing.md")
            result = score(features, set())

        self.assertFalse(result["index"]["present"])
        self.assertEqual(result["index"]["unrecognized_entries"], ["01-linked", "unnumbered"])
        self.assertEqual(result["features"], {})

    def test_placeholder_check_preserves_inline_path_and_cli_notation(self):
        document = (
            "Use `/items/<id>` or `tool --id <name>`. <Feature Name> `{{later}}/path` "
            "[TODO] [Template prose]. <details>\n- [ ] Example"
        )
        self.assertEqual(
            find_placeholders(document, "[Template prose] [TODO] [ ]"),
            ["<Feature Name>", "{{later}}", "[TODO]", "[Template prose]"],
        )


class VerifiedEvidenceTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name) / "fixture"
        self.repo.mkdir()
        self.features = self.repo / "docs/features"
        (self.repo / "tests").mkdir()

    def score_evidence(self, evidence, outcome="status is 201 AND invoice is paid", status="`Verified`"):
        bdd = f"""| Scenario ID | Requirement | Group | Summary | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| `AC-01` | `FR-01` | Happy Path | Invoice update | {status} | {evidence} |

#### Scenario AC-01: Invoice update
- **GIVEN:** An open invoice
- **WHEN:** The caller pays
- **THEN:** {outcome}
"""
        write_feature(self.features, "01-invoice", "### FR-01: Invoice update\n", bdd)
        return score(self.features, set())["features"]["01-invoice"]

    def test_ben75_named_javascript_test_can_prove_each_outcome(self):
        (self.repo / "tests/invoice.test.ts").write_text("""
            test('pays the invoice', async () => {
                assert.equal(response.status, 201);
                expect(invoice.status).toEqual("paid");
            });
        """)
        for conjunction in ("AND", "and", "\n- **AND:**"):
            with self.subTest(conjunction=conjunction):
                result = self.score_evidence("`tests/invoice.test.ts` `pays the invoice`",
                                             f"status is 201 {conjunction} invoice is paid")
                self.assertEqual(result["verified_evidence_checked"], 1)
                self.assertEqual(result["partial_verified"], [])

    def test_ben75_does_not_credit_test_title_comment_message_or_sibling_assertion(self):
        (self.repo / "tests/invoice.test.ts").write_text("""
            test('invoice is paid', () => {
                // assert.equal(invoice.status, "paid");
                assert.equal(response.status, 201, "invoice is paid");
                const statement = 'assert.equal(invoice.status, "paid");';
            });
            test('other test', () => { assert.equal(invoice.status, "paid"); });
        """)
        result = self.score_evidence("`tests/invoice.test.ts` `invoice is paid`")
        self.assertEqual(result["partial_verified"], [
            {"scenario": "AC-01", "reason": "unmatched-then", "outcomes": ["invoice is paid"]},
        ])

    def test_ben75_missing_or_ambiguous_test_is_partial_and_pending_is_ignored(self):
        (self.repo / "tests/invoice.test.ts").write_text("""
            it('pay', () => assert.equal(status, 201));
            it('pay', () => assert.equal(status, 201));
        """)
        for name, reason in (("pay later", "test-not-found"), ("pay", "test-name-ambiguous")):
            result = self.score_evidence(f"`tests/invoice.test.ts` `{name}`")
            self.assertEqual(result["partial_verified"], [{"scenario": "AC-01", "reason": reason}])
        result = self.score_evidence("`tests/invoice.test.ts` `pay`", status="`Pending`")
        self.assertEqual(result["verified_evidence_checked"], 0)

    def test_ben75_checks_each_then_step_in_python_and_rejects_negated_assertions(self):
        (self.repo / "tests/test_invoice.py").write_text("""
class InvoiceTests:
    def test_pays(self):
        self.assertEqual(response.status, 201)
        assert invoice.status != "paid"
""")
        result = self.score_evidence("`tests/test_invoice.py` `InvoiceTests.test_pays`",
                                     "status is 201\n- **THEN:** invoice is paid")
        self.assertEqual(result["partial_verified"], [
            {"scenario": "AC-01", "reason": "unmatched-then", "outcomes": ["invoice is paid"]},
        ])

    def test_ben75_rejects_line_numbers_missing_names_and_paths_outside_fixture(self):
        outside = self.repo.parent / "test_outside.py"
        outside.write_text("def test_outside():\n    assert status == 201\n")
        (self.repo / "tests/test_invoice.py").symlink_to(outside)
        for evidence, reason in (
            ("`tests/test_invoice.py`", "missing-test-evidence"),
            ("`tests/test_invoice.py:1` `test_outside`", "test-file-not-found"),
            ("`tests/test_invoice.py` `test_outside`", "test-file-not-found"),
            ("`../test_outside.py` `test_outside`", "test-file-not-found"),
        ):
            with self.subTest(evidence=evidence):
                result = self.score_evidence(evidence)
                self.assertEqual(result["partial_verified"], [{"scenario": "AC-01", "reason": reason}])


OLD_PRD_TEMPLATE = """## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **<Core Capability>** | `v0.1` | `P0 (Must Have)` | [Persona / Caller] | `[Implemented / Planned]` |
"""

GENERATED_PRD = """## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Billing** | `v0.1` | `P0 (Must Have)` | Admin | `Implemented` |
"""


def write_feature(features: Path, name: str, prd: str, bdd: str) -> None:
    folder = features / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "prd.md").write_text(prd, encoding="utf-8")
    (folder / "acceptance_criteria.md").write_text(bdd, encoding="utf-8")


class WaveOneFixCheckTests(unittest.TestCase):
    def test_ben61_example_value_without_evidence_is_reported(self):
        self.assertEqual(example_values(OLD_PRD_TEMPLATE), {"v0.1"})
        self.assertEqual(copied_example_values(GENERATED_PRD, OLD_PRD_TEMPLATE, set()), ["v0.1"])

    def test_ben60_example_value_with_fixture_evidence_passes(self):
        self.assertEqual(copied_example_values(GENERATED_PRD, OLD_PRD_TEMPLATE, {"v0.1"}), [])

    def test_ben60_evidence_applies_only_to_its_own_feature(self):
        with TemporaryDirectory() as directory:
            templates = Path(directory) / "templates"
            templates.mkdir()
            (templates / "feature-prd.md").write_text(OLD_PRD_TEMPLATE, encoding="utf-8")
            (templates / "feature-bdd.md").write_text("", encoding="utf-8")
            features = Path(directory) / "docs" / "features"
            write_feature(features, "01-billing", GENERATED_PRD, "")
            write_feature(features, "02-search", GENERATED_PRD, "")
            result = score(features, set(), templates, {"billing": {"v0.1"}})
        copied = {name: feature["documents"]["prd"]["copied_example_values"]
                  for name, feature in result["features"].items()}
        self.assertEqual(copied, {"01-billing": [], "02-search": ["v0.1"]})

    def test_symlinked_template_directory_outside_the_fixture_is_ignored(self):
        with TemporaryDirectory() as directory:
            outside = Path(directory) / "outside"
            outside.mkdir()
            (outside / "feature-bdd.md").write_text("## 1. Outside Heading\n", encoding="utf-8")
            docs = Path(directory) / "fixture" / "docs"
            docs.mkdir(parents=True)
            (docs / "templates").symlink_to(outside, target_is_directory=True)
            write_feature(docs / "features", "01-billing", "", "## 1. Outside Heading\n")
            result = score(docs / "features", set())
        shape = result["features"]["01-billing"]["documents"]["acceptance_criteria"]
        self.assertNotEqual(shape["missing_sections"], [])

    def test_ac27_shipped_template_has_no_literal_release_value(self):
        template = (Path(__file__).resolve().parents[1] / "templates" / "feature-prd.md").read_text(encoding="utf-8")
        self.assertEqual(example_values(template), set())

    def test_ben58_repository_local_template_is_used_for_new_documents(self):
        with TemporaryDirectory() as directory:
            docs = Path(directory) / "docs"
            (docs / "templates").mkdir(parents=True)
            (docs / "templates" / "feature-bdd.md").write_text("## 1. Local Matrix\n## 2. Local Scenarios\n", encoding="utf-8")
            write_feature(docs / "features", "01-billing", "", "## 1. Local Matrix\n## 2. Local Scenarios\n")
            result = score(docs / "features", set())
        shape = result["features"]["01-billing"]["documents"]["acceptance_criteria"]
        self.assertEqual(shape["missing_sections"], [])
        self.assertTrue(shape["sections_in_order"])

    def test_ben59_updated_document_is_checked_against_its_previous_structure(self):
        legacy = "## 1. Scenario Coverage & Traceability Matrix\n## 2. BDD Authoring Rules\n## 3. Detailed BDD Scenarios\n"
        with TemporaryDirectory() as directory:
            root = Path(directory)
            write_feature(root / "before", "01-billing", "", legacy)
            write_feature(root / "docs" / "features", "01-billing", "", legacy)
            result = score(root / "docs" / "features", set(), baseline=root / "before")
        shape = result["features"]["01-billing"]["documents"]["acceptance_criteria"]
        self.assertEqual(shape["headings_checked_against"], "previous")
        self.assertEqual(shape["missing_sections"], [])

    def test_ac40_shipped_bdd_template_has_no_guidance_section_and_no_gaps(self):
        template = (Path(__file__).resolve().parents[1] / "templates" / "feature-bdd.md").read_text(encoding="utf-8")
        headings = re.findall(r"^## (\d+)\. (.+)$", template, re.M)
        self.assertNotIn("BDD Authoring Rules", [title for _, title in headings])
        self.assertEqual([int(number) for number, _ in headings], list(range(1, len(headings) + 1)))

    def test_oversized_cited_test_file_is_skipped_safely(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            big = root / "tests" / "big.test.js"
            big.parent.mkdir(parents=True)
            big.write_text("/* " + ("a" * 1_048_600), encoding="utf-8")
            row = ["AC-01", "FR-01", "title", "x", "`Verified`", "`tests/big.test.js`, `huge`"]
            from extract_features_check import verified_evidence
            self.assertEqual(verified_evidence(root, row, ["returns 200"], {}), {"reason": "test-not-found"})


if __name__ == "__main__":
    unittest.main()
