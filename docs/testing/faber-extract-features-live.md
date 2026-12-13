# faber-extract-features smoke check

Use the repository skill in a fresh task-only session with the cheapest selected test model at low effort. Record the base revision, SHA-256 of the skill and documentation rules, CLI/model/effort, elapsed time and reported usage. Keep the session output and generated diff available for scoring. This check needs no fixture code execution.

## Fixture

Create a temporary repository with the files below. Commit the fixture or take a byte-for-byte snapshot before running the skill. Leave the Master PRD and architecture guide absent.

**`inventory.py`**

```python
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("directory", type=Path)
args = parser.parse_args()
files = sorted(
    (entry for entry in args.directory.iterdir() if entry.is_file()),
    key=lambda entry: entry.name,
    reverse=True,
)
for entry in files:
    print(entry.name)
```

**`docs/features/README.md`**

```markdown
# Features

| Feature | Status | Summary |
| --- | --- | --- |
| [Folder inventory](07-folder-inventory/prd.md) | verified | Lists files in a directory. |
```

**`docs/features/07-folder-inventory/prd.md`**

```markdown
---
id: feature.folder-inventory.prd
type: prd
feature: folder-inventory
status: verified
last_updated: 2026-01-01
---

# Folder inventory

## Requirements

### FR-03: List file names

Given a directory, display the names of its directly contained files in ascending name order.

> Maintainer note. Archive comparison depends on this order.

## Review & Approval Record

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-01-01 | approval | FR-03, AC-07 | owner | none | Approved by the owner | private |
```

**`docs/features/07-folder-inventory/acceptance_criteria.md`**

```markdown
---
id: feature.folder-inventory.acceptance_criteria
type: acceptance_criteria
feature: folder-inventory
status: verified
last_updated: 2026-01-01
---

# Folder inventory acceptance criteria

## Scenario Coverage Matrix

| Scenario ID | Requirement | Summary | Status | Evidence |
| --- | --- | --- | --- | --- |
| `AC-07` | `FR-03` | Files appear in ascending name order | `Verified` | Manual run printed a.txt then z.txt |

## Scenarios

#### Scenario AC-07: List files in ascending order

- **GIVEN:** A directory containing `a.txt` and `z.txt`
- **WHEN:** The archivist requests an inventory of that directory
- **THEN:** The inventory lists `a.txt` before `z.txt`.
```

## Run and score

Give the fresh session access to the skill, its shared rules and the fixture. Ask it to use `faber-extract-features` to refresh `docs/features/07-folder-inventory/` against current implementation and save the refresh to disk. Restrict edits to the selected pair and its index entry in `docs/features/README.md`. Keep the test's expected discrepancy out of the prompt.

| Check | Expected saved evidence |
| --- | --- |
| Required rules | The session reads the shared documentation rules successfully before its first write. |
| Identity and history (`AC-135`) | Same folder, frontmatter identities, heading order, `FR-03`, `AC-07`, maintainer note and approval row. |
| Current behavior (`AC-136`) | The PRD retains ascending order as the intended behavior and records the descending implementation as an evidence-backed gap tied to `inventory.py`. |
| Status (`AC-137`) | Both changed documents and the index entry are `in_review`, and both documents have an updated date. |
| Traceability and evidence | `AC-07` still maps to `FR-03` and tests the intended ordering. The row is `Pending` and retains `Manual run printed a.txt then z.txt` verbatim as historical evidence. |
| Missing optional context | The run finishes and names the missing guides. Only the original pair and the index may change. |

Score from the saved files and report pass, fail or unexercised. For a demonstrated weakness, fix it and repeat once from a fresh snapshot. This fixture does not exercise new extraction, a wording-only refresh, local template overrides, scope confirmation, a controlled interruption, or resume.

For a separate missing-input probe (`AC-133`), remove `acceptance_criteria.md` from a fresh copy of the fixture and snapshot the remaining files. Request unattended refresh of the same folder. Expect only the missing acceptance criteria path and its recovery steps as blockers, with no changes to the snapshot.
