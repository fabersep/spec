# Feature extraction accuracy

## Setup

The benchmark asked whether the shipped `faber-extract-features` skill can recover the implemented feature set and write a usable feature index, PRDs, and BDD scenarios. The single arm used **Codex gpt-6-luna low** on one medium TypeScript service fixture. The prompt supplied the shipped skill, documentation rules, and both templates verbatim and requested unattended extraction.

The subject ran in a fresh session with a throwaway home and a single-commit checkout without remotes. The checkout excluded the existing feature directory and agent configuration. It retained the Master PRD and architecture. Preflight checked for other tools and confirmed that the subject sandbox could write to the checkout but could not read the source checkout or the private scoring materials.

The mechanical checker assessed the index rows and links, template headings, frontmatter, placeholders, FR-to-AC traceability, and occurrences of internal source symbols in scenario titles and steps. For this run, the operator checked lexical matches against their context and removed four ordinary prose words from the symbol inventory. A separate manual review graded the unchanged output against the prewritten answer key and inspected cited tests against scenario assertions.

## Aggregate results

| Valid runs | Feature domains recovered | Index entries | PRD/BDD pairs | FRs mapped | Complete scenario bodies | Unresolved placeholders | Internal identifiers in scenarios |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1/1 | 4/4 | 4/4 | 4/4 | 13/13 | 25/25 | 0 | 0 |

| PRDs with exact section headings | BDDs with exact section headings | Valid frontmatter | Full capability facts | Partial | Missing | Fabricated features |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4/4 | 0/4 | 8/8 | 10/12 | 2 | 0 | 0 |

## Per-case results

| Case | Model | Feature domains | Full capability facts | Partial | Missing | Sampled absences acknowledged | Sampled absences marked `None` or `N/A` | Sampled absences fabricated |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium TypeScript service | Codex gpt-6-luna low | 4/4 | 10/12 | 2 | 0 | 2/3 | 0/3 | 0 |

All four BDDs omitted the authoring-rules section and renumbered the detailed scenarios. Several scenarios combined distinct actions or assertions. Some rows marked `Verified` cited tests that covered only part of the scenario. The PRDs also repeated a target release from the template without supporting release evidence. These defects require editorial review even though every requirement had a scenario and the run invented no feature domain.

| Case | Uncached input | Output | Uncached total | Cache reads | Tool calls | Wall time (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium TypeScript service | 33,644 | 8,610 | 42,254 | 212,096 | 8 | 166.6 |

The valid pilot used 42,254 of the 125,000-token budget. The budget counts uncached input and output and excludes cache reads.

## Invalid runs

One startup attempt exited before model execution because the sandbox blocked a CLI helper. It produced no usage event or output documents. The retry used the same model, prompt, and budget with the executable in a temporary location outside the denied directories. The workspace and scoring-material access restrictions remained in effect. There were no quota pauses.

## Takeaway

On this fixture, the skill found all four feature domains, avoided inventing additional features, and mapped every requirement to a BDD scenario. Fine-grained coverage and template conformance were incomplete. The pilot answered the medium-fixture question and exposed concrete quality gaps, so the optional large case was skipped. A single arm and one fixture provide no comparative or cross-repository estimate.
