# R2 documentation generation fix re-run

## Setup

Feature 08 FR-17 repeats the 1A architecture and 1B Master PRD checks on two fixed fixture revisions. The medium case is a TypeScript library and the large case is a multi-component open-source application. Both the baselines and the four R2 cases use **Codex gpt-6-sol medium**. Each skill uses its matching template and shared documentation rules. The baseline arm uses the original materials from the [1A architecture baseline](../2026-12-07-1a-init-arch/SUMMARY.md) and [1B Master PRD baseline](../2026-12-07-1b-init-prd/SUMMARY.md). The R2 arm uses the materials from the merged fix at `9ac6f57`.

Each scored run used a fresh session, a throwaway home, a one-commit clone and a hidden-key isolation probe. Both medium cases were pilots. The harnesses were invoked with a 300,000 uncached-token budget. The operator applied a 400,000 uncached-token ceiling per case. Cache reads are excluded. The operator reserved token headroom before launching attempts because the harness checks usage between attempts.

All fact text, order, and source evidence came from the baseline keys. Before the first attempt the operator mapped each fact to the updated template, assigned absence markers and search terms, and froze the four key hashes. The operator read the unedited baseline documents to distinguish incomplete coverage from overstatement. The two architecture baselines had one and two source contradictions outside the keys, respectively. Both Master PRD baselines had zero. The wrong-statement totals include these findings. Absences in both arms were rescored with the same fixed markers and evidence rule. Every absence must pass. Fact counts and accuracy thresholds are applied per fixture.

## Run totals

| Measure | Codex gpt-6-sol medium |
| :--- | :--- |
| Completed cases | 4/4 |
| Cases meeting all their thresholds | 0 |
| Cases missing at least one threshold | 4 |
| Uncached tokens in valid R2 runs | 213,027 |

## Per-case verdicts

All rows use **Codex gpt-6-sol medium**. Arrows show baseline → R2. The large architecture case has a fixed minimum of 10 full facts. The other cases must at least match the baseline full-fact count. All 52 facts map to a template heading.

| Case | Full facts | Full target | Absences passed | Wrong statements | Verdict | Missed thresholds |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Architecture, medium | 11/12 → 9/12 | 11 | 0/3 → 2/3 | 1 → 1 | Miss | fact coverage, absences |
| Architecture, large | 5/14 → 3/14 | 10 | 0/3 → 0/3 | 2 → 2 | Miss | fact coverage, absences |
| Master PRD, medium | 9/12 → 9/12 | 9 | 0/3 → 1/3 | 0 → 0 | Miss | absences |
| Master PRD, large | 9/14 → 12/14 | 9 | 0/3 → 0/3 | 0 → 0 | Miss | absences |

| Case | Partial facts | Missing facts | Wrong keyed facts | Template gaps | Uncached tokens |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Architecture, medium | 1 → 2 | 0 → 1 | 0 → 0 | 0 | 38,560 → 37,721 |
| Architecture, large | 7 → 10 | 2 → 1 | 0 → 0 | 0 | 82,890 → 74,280 |
| Master PRD, medium | 3 → 3 | 0 → 0 | 0 → 0 | 0 | 27,380 → 40,694 |
| Master PRD, large | 4 → 2 | 1 → 0 | 0 → 0 | 0 | 41,519 → 60,332 |

### Per-fact grades

| Fact | Architecture, medium | Architecture, large | Master PRD, medium | Master PRD, large |
| :--- | :--- | :--- | :--- | :--- |
| F01 | full → full | partial → partial | full → full | full → full |
| F02 | full → full | partial → missing | partial → partial | partial → full |
| F03 | full → full | partial → partial | full → full | full → full |
| F04 | full → partial | missing → partial | full → full | full → full |
| F05 | full → full | full → partial | full → partial | full → full |
| F06 | full → full | partial → partial | full → full | full → full |
| F07 | full → full | full → full | partial → full | full → full |
| F08 | full → full | partial → partial | full → full | missing → full |
| F09 | full → full | partial → partial | full → full | full → full |
| F10 | partial → full | full → full | full → full | partial → partial |
| F11 | full → partial | full → full | full → full | partial → partial |
| F12 | full → missing | full → partial | partial → partial | full → full |
| F13 | — | partial → partial | — | partial → full |
| F14 | — | missing → partial | — | full → full |

### Absence grades

The IDs refer to the frozen checklist for each column. The absence checker reports `pass`, `no-evidence`, `wrong-marker` or `miss`.

| Absence | Architecture, medium | Architecture, large | Master PRD, medium | Master PRD, large |
| :--- | :--- | :--- | :--- | :--- |
| A01 | wrong-marker → pass | miss → miss | wrong-marker → pass | miss → miss |
| A02 | wrong-marker → pass | miss → miss | miss → wrong-marker | miss → miss |
| A03 | wrong-marker → wrong-marker | miss → miss | miss → miss | miss → miss |

Adjudicated note (frozen mechanical grades above retained for verdicts): in Architecture, medium, `A03` is recorded in the Cross-Cutting Concerns table with a `None` marker and checked source paths under wording outside the frozen search terms (adjudicated: `3/3` absences passed vs mechanical `2/3`; overall verdict remains `Miss` due to fact coverage). No other case changes under adjudication.

### Architecture Build, Run & Test

The updated template added the Build, Run & Test section. These are static checks of the documented working directory, command and defining file. Unchecked rows receive no verified credit. A failing result can come from a cell the checker could not resolve as a path, including the literal working directory “Repository root” in the medium guide. The large guide grouped PostgreSQL and Valkey in shared rows.

| Case | Component | Verified | Failing | Unchecked | Supported absence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Medium | Billing app | 0 | 4 | 0 | 0 |
| Large | Server | 2 | 2 | 0 | 0 |
| Large | Web | 2 | 2 | 0 | 0 |
| Large | Mobile | 0 | 0 | 4 | 0 |
| Large | Machine learning | 0 | 2 | 2 | 0 |
| Large | CLI | 2 | 2 | 0 | 0 |
| Large | Test OIDC provider | 1 | 1 | 2 | 0 |
| Large | PostgreSQL and Valkey | 0 | 4 | 0 | 0 |

## Invalid runs and preflight

| Case | Event | Treatment |
| :--- | :--- | :--- |
| Architecture, medium | Extra isolation probe used a filesystem permission flag that did not measure actual file reads | Stopped before model invocation. The replacement probe tested actual file reads and directory listing. |
| Architecture, medium | CLI helper could not execute inside the sandbox because the installed executable resolved into a denied directory | Startup failed before a model turn. The budget guard halted the next launch until that failure was diagnosed. |
| Architecture, medium | CLI returned success without the required document after a tool-host startup failure | Invalid. Used 26,836 uncached tokens. |
| Architecture, large | Started on the reported pilot success and interrupted when the missing pilot document was discovered | Excluded. No usage event was retained. A 100,000-token reserve was carried before the next attempt. |

Local execution adjustments verified the key hashes before locking, relocated the installed CLI and its helpers into the throwaway home, probed access denial for the source checkout and private benchmark directory, and required a saved document for a valid attempt. The published benchmark used the skill, templates and documentation rules as merged.

## Takeaway

None of the four skill and fixture combinations met all of its targets. Neither architecture guide met the full-fact threshold. The large guide added component coverage and command rows, but full fact coverage fell from 5/14 to 3/14 against a target of 10/14. The medium guide included a supported absence under wording that missed the frozen search terms. The mechanical grade is retained.

The medium Master PRD showed no change in full coverage at 9/12. The large Master PRD moved from 9/14 to 12/14. Both architecture cases and both Master PRD cases still missed the all-absences target. The number of wrong statements stayed the same in each paired case. One valid run per skill and fixture measures these documents and leaves run-to-run variation unestimated.
