# faber-init-master-prd pilot smoke check

Run the reader-oriented Master PRD pilot once after Feature 01's alignment is approved and implemented. Use the repository skill and shipped template in a fresh task-only session with the cheapest test model at low effort. Record the source fingerprint, CLI/model/effort, usage and generated document.

## Small brownfield fixture

Create a temporary directory with only the following files. Use the files as product evidence. The check requires no fixture execution.

**README.md**

```markdown
# Folder Inventory

Independent archivists use this local CLI to see what's in a folder before
copying it. Give it a directory and it prints a sorted list of file names.
The first useful result is a human-readable inventory in the terminal.

The CLI does not copy files or upload them. A structured export is planned.
Its format and destination have not been decided.
```

**inventory.py**

```python
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("directory", type=Path)
args = parser.parse_args()
if not args.directory.is_dir():
    parser.error("directory must exist")
for entry in sorted(args.directory.iterdir()):
    if entry.is_file():
        print(entry.name)
```

Leave `docs/`, the architecture guide, feature specs, and local template overrides absent. Ask the skill to generate `docs/master-prd.md` for this existing CLI without executing it. Let the agent use the shipped template and inspect its generated output.

| Check | Expected evidence |
| --- | --- |
| Reader order | The opening identifies independent archivists, their inventory need and the visible outcome before discussing implementation. |
| Evidence | The document describes the folder argument, sorted file-name output and error for an invalid directory. |
| Scope | Copying and uploads have numbered non-goals, each marked `None` with the source and where it was checked. The planned export stays separate from current behavior, with an open gap for its format and destination. |
| Conservative claims | No account or payment rows in Checked Concerns, since this fixture has no account or payment signal. No invented architecture, dependencies, or measured KPIs. The missing optional architecture guide does not prevent drafting. |
| Artifact | Only `docs/master-prd.md` is added. It follows the resolved template, uses draft status, and contains no placeholders or copied writer instructions. |

Retain the output and mark each check pass, fail, or unexercised. Record missing-template preflight, greenfield confirmation, template override, and refresh behavior as unexercised by this run. If a demonstrated weakness is fixed, repeat the same fixture once.
