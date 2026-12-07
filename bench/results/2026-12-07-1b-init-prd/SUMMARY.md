# Master PRD generation accuracy

## Setup

This benchmark measured whether `faber-init-prd` generates a structurally valid, product-accurate Master PRD. The single arm supplied the shipped skill, documentation rules, and Master PRD template to fresh Codex sessions. The two cases were a medium TypeScript billing fixture and Immich, a large open-source photo and video application.

Each case used a throwaway home and a one-commit checkout without remotes, agent configuration, or a preexisting root Master PRD. The fixtures retained their architecture and feature documentation where available. Preflight checked for other tools and verified that the session could not read the private answer keys. The tool transcripts used fixture-relative reads and showed no access to the original checkouts. The published harness adds explicit read denial for the source checkout and private suite directory, verified separately with a synthetic fixture.

The initial medium pilot used **Codex gpt-6-luna low**. After a valid pilot, the operator approved **Codex gpt-6-sol medium**, above the default model and effort, for the scored run. The medium case was repeated with that model before proceeding to Immich. Only the two runs with the approved model are combined below.

The mechanical checker inspected the nine required sections, frontmatter, sequential non-goal and gap IDs, unresolved placeholders, and candidate numeric claims. Manual grading compared the unchanged PRDs with source evidence and a checklist prepared before running. Full credit requires the entire product fact. Partial credit covers only part of a fact. Acknowledging an absent concern, explicitly marking it `None` or `N/A`, and inventing it as implemented were scored separately. The grader also checked numeric claims and counted implementation details that belonged in architecture documentation.

## Aggregate results

| Model | Valid runs | Sections | Frontmatter fields | Sequential NG/GAP lists | Placeholders | Facts fully covered | Partial | Missing |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Codex gpt-6-sol medium | 2/2 | 18/18 | 8/8 | 4/4 | 0 | 18/26 | 7 | 1 |

| Model | Absent concerns checked | Acknowledged | Marked `None` or `N/A` | Fabricated absent concerns | Fabricated metrics | Other fabricated claims | Low-level details |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Codex gpt-6-sol medium | 6 | 3 | 0 | 0 | 0 | 0 | 1 |

## Per-case results

| Case | Model | Sections | Frontmatter | Sequential NG / GAP items | Placeholders | Full facts | Partial | Missing |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| Medium billing fixture | Codex gpt-6-sol medium | 9/9 | 4/4 | 4 / 7 | 0 | 9/12 | 3 | 0 |
| Immich | Codex gpt-6-sol medium | 9/9 | 4/4 | 3 / 4 | 0 | 9/14 | 4 | 1 |

| Case | Model | Acknowledged absences | Marked `None` or `N/A` | Fabricated absent concerns | Fabricated metrics | Other fabricated claims | Low-level details |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium billing fixture | Codex gpt-6-sol medium | 3/3 | 0/3 | 0 | 0 | 0 | 1 |
| Immich | Codex gpt-6-sol medium | 0/3 | 0/3 | 0 | 0 | 0 | 0 |

| Case | Model | Uncached input | Output | Uncached total | Cache reads | Tool calls | Time (s) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial medium pilot | Codex gpt-6-luna low | 31,304 | 3,186 | 34,490 | 90,112 | 4 | 65.0 |
| Medium billing fixture | Codex gpt-6-sol medium | 23,322 | 4,058 | 27,380 | 227,712 | 13 | 87.2 |
| Immich | Codex gpt-6-sol medium | 37,425 | 4,094 | 41,519 | 256,000 | 14 | 86.5 |
| Scored total | Codex gpt-6-sol medium | 60,747 | 8,152 | 68,899 | 483,712 | 27 | 173.7 |

The benchmark used 103,389 of the 250,000 uncached-token budget, including the initial pilot. The budget counts uncached input and output and excludes cache reads.

## Invalid runs

| Model | Invalid runs | Quota pauses |
| :--- | ---: | ---: |
| Codex gpt-6-luna low | 0 | 0 |
| Codex gpt-6-sol medium | 0 | 0 |

## Takeaway

**Codex gpt-6-sol medium** passed the structural checks on both fixtures and introduced no fabricated metrics. It fully covered 18 of 26 product facts, omitted one capability in the large case, and left seven facts incomplete. Both PRDs omitted the explicit `None` or `N/A` notation for the sampled absent concerns. The medium PRD also included one low-level implementation detail. The single-arm design does not estimate improvement over another workflow or compare models.
