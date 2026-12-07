"""BEN-38 checks must fail on missing links, traceability, and leaked identifiers."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
from extract_features_check import document_shape, find_placeholders, index_coverage, scenario_coverage, score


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


if __name__ == "__main__":
    unittest.main()
