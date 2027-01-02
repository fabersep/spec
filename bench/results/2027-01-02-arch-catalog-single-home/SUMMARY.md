# Architecture concern catalog with one home: old text against new

Date: 2027-01-02. Question: does `faber-init-arch` write a worse guide when it reads a shorter template and catalog?

## In short

- **The guides are equally good on what we counted.** Every run answered 68 of 68 concerns. The project's own rules appear equally often: 10.3 of 13 on average for both texts.
- **The text is 29% shorter, a run only about 7% cheaper.** Reading the code and writing the guide cost most of the tokens. With three runs each, 7% is within the spread.

## Setup

- Project: a small sample billing service (about 2,600 lines of TypeScript, one component), a fresh copy for each run, without its architecture guide.
- Model: Claude Haiku 5.5, without global instructions, plugins or MCP servers.
- Three runs with the old files and three with the final ones.

## Size

| Text | Words before | Words now |
| :--- | ---: | ---: |
| `faber-init-arch` skill | 723 | 723 |
| `rules/documentation-rules.md` | 778 | 778 |
| `rules/architecture-concerns.md` | 3,447 | 2,430 |
| `templates/architecture.md` | 3,231 | 1,879 |
| **Together** | **8,179** | **5,810** |

The count includes the bars of the tables. The feature PRD also held a copy of the catalog; it now links to the file.

## Runs

| Text | Concerns | Project rules stated as binding | Uncached tokens |
| :--- | :--- | :--- | :--- |
| Old | 68, 68, 68 | 13, 8, 10 of 13 | 215K, 186K, 204K |
| New | 68, 68, 68 | 11, 9, 11 of 13 | 190K, 175K, 197K |

The 13 rules are the eight in the project's contributor file and five from its feature specs and tests. All six guides state the eight; the differences are in the other five. The rules were counted with a text search for an `Explicit requirement` that names them.

| Rule from the specs and tests | Old, runs of 3 | New, runs of 3 |
| :--- | ---: | ---: |
| An invoice is voided, never deleted | 1 | 0 (one run lists it as an invariant instead) |
| Webhook addresses use https | 1 | 2 |
| Which answers are retried | 2 | 3 |
| A repeated dispatch returns the first delivery | 1 | 1 |
| Signature format | 2 | 1 |

No rule that all old guides have is missing from the new ones.

## What the runs changed

- The first short template no longer said that a rule is written only when there is one. One run then wrote defaults that no code follows, such as a limit for new lists. The condition is back, and the three final runs show no such rule.
- Links from the rules go to the row of the concern in two of the three new guides and in none of the old ones, where they go to a section.

## Limits

One small project with one component, one model, three runs each. Whether each status and fact is right was read by hand for one pair of guides, not for all six, so `AC-205` stays open. A project with several components was not tried.
