"""BEN-38 checks must fail on missing links, traceability, and leaked identifiers."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
from extract_features_check import find_placeholders, index_coverage, scenario_coverage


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

    def test_placeholder_check_preserves_inline_path_and_cli_notation(self):
        document = "Use `/items/<id>` or `tool --id <name>`. <Feature Name> {{later}} [TODO] [Template prose]."
        self.assertEqual(
            find_placeholders(document, "[Template prose]"),
            ["<Feature Name>", "{{later}}", "[TODO]", "[Template prose]"],
        )


if __name__ == "__main__":
    unittest.main()
