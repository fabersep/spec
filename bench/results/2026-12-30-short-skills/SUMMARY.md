# Short skills: one run each

Date: 2026-12-30. Question: do the shortened skills still do their job, and is a short text worse than the long one it replaces?

## Setup

- Project: a small sample billing service (about 2,600 lines of TypeScript, 25 tests), a fresh copy for each run.
- Model: Claude Haiku 5.5, our cheapest test model, without global instructions, plugins or MCP servers.
- One run per row. A difference between two single runs can be chance.

## Size

| Text | Words before | Words now |
| :--- | ---: | ---: |
| `faber-discuss` with the files it always reads | about 11,000 | about 1,100, plus the feature skill, rules and templates when it writes a spec |
| `faber-init-arch` | 2,358 | 723 |
| `faber-standards` | 1,858 | about 500 |
| `faber-new-feature` | 1,783 | 493 |
| `faber-init-master-prd` | 1,415 | 392 |
| `faber-extract-features` | 1,339 | 472 |
| `documentation-rules.md` | 1,873 | 778 |

`faber-init-arch` still reads a template (3,231 words) and a concern catalog (3,447 words). They were not shortened.

## Long against short

| Task | Long | Short |
| :--- | :--- | :--- |
| Extract feature specs | 4 features, 23 requirements, 45 scenarios; 173K uncached tokens | 4 features, 23 requirements, 49 scenarios; 152K |
| Architecture guide | 68 of 68 concerns, every cited path exists; 202K | 68 of 68 concerns, every cited path exists; 157K |
| Add a paged invoice list | Bounded read and answer, stable order, 7 new tests, spec updated; 93K | The same code quality, 8 new tests, spec **not** updated; 71K |

## What the runs changed

- The short extraction text first took the release from the package version and left template notes in the documents. One phrase in the skill and one in the rules fixed both in a second run.
- The short standards text lost the reminder to update the feature spec. One sentence brought it back in a second run (14 new tests, spec updated).
- In the second extraction, the eight webhook scenarios marked `Verified` were compared by hand with the tests they cite; all matched. The other rows were not checked.

## Short text only

- `faber-new-feature` stopped at the outline with four questions and wrote no file.
- `faber-init-master-prd` wrote a complete draft; missing features became gaps, not claims.
- `faber-discuss` with a `gemini-4-hydrogen-low` reviewer: three rounds until `DONE`, each finding of the first round with a recorded ruling, and the owner's questions kept open. Only a design was discussed; the spec part was not tried.

## Limits

One small project, one model, single runs, and no blind scoring. The runs show that the short texts work; they do not show that they are better.
