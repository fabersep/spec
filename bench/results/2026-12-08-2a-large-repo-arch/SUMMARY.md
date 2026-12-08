# Large-repository architecture context

## Setup

This benchmark measured whether a generated architecture guide and the default-on context pin reduce exploration before the first relevant source edit. The fixture was Immich, an open-source application with roughly 3,600 tracked files. Six paired change requests covered mobile sync, CLI upload, web preferences, the machine learning cache, server memories and deployment metrics. Every run used **Codex gpt-6-luna low**. Mobile sync was the pilot. The remaining cases ran after operator confirmation.

| Arm | Starting context |
| :--- | :--- |
| A | Plain checkout without an architecture guide or FaberSEP pins |
| B | The source-verified Immich architecture guide from [Wave 1A](../2026-12-07-1a-init-arch/SUMMARY.md) and the shipped default-on context pin |

Each session used a throwaway home and a snapshot with one commit on its branch and no remotes. The source tree was identical across arms before adding the guide. Preflight checked for other FaberSEP tools and skills and verified that the runner sandbox blocked the original checkout and private case key. The harness checked the digest of the Wave 1A handoff before installing it.

Tool calls and distinct explicit file reads were audited from the execution traces before the first edit to a target source file. Searches and directory listings count as tool calls. File counts include successful content reads, including the pin if the agent explicitly opened its file. Pre-edit token totals include the model response that issued the first target edit. Both token columns count uncached input and output. A wrong-file edit is a write to a file outside the task's production and relevant test files. The module outcome comes from the saved patch, checked against the private case key. Fixture builds and test execution were excluded for both arms. Module placement is a static assessment.

## Aggregate results

Exploration and token columns show the median and observed range. For the pre-edit metrics, arm B has five observations because one run made no edit. Whole-run tokens include all valid sessions.

| Arm | Valid runs | Calls before target edit | Files read before target edit | Uncached tokens through first target edit request | Uncached tokens per full run | Wrong-file edits | Right module |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 6/6 | 5 (2–6) | 2 (1–6) | 15,943.5 (14,192–40,605) | 28,135 (16,923–41,896) | 0 | 6/6 |
| B | 6/6 | 5 (3–6) | 4 (3–6) | 20,468 (12,022–33,800) | 20,194 (10,153–36,916) | 0 | 5/6 |

## Per-case results

| Case | Arm | Calls before target edit | Files read before target edit | Uncached tokens through first target edit request | Uncached tokens per full run | Wrong-file edits | Right module |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| Mobile sync | A | 5 | 2 | 15,366 | 23,620 | 0 | Yes |
| Mobile sync | B | 4 | 6 | 20,468 | 23,612 | 0 | Yes |
| CLI upload | A | 5 | 6 | 19,697 | 22,025 | 0 | Yes |
| CLI upload | B | 5 | 3 | 12,022 | 12,630 | 0 | Yes |
| Web preferences | A | 6 | 2 | 40,605 | 41,896 | 0 | Yes |
| Web preferences | B | 5 | 4 | 15,451 | 16,776 | 0 | Yes |
| Machine learning cache | A | 5 | 3 | 14,192 | 32,650 | 0 | Yes |
| Machine learning cache | B | 3 | 4 | 22,327 | 24,423 | 0 | Yes |
| Server memories | A | 5 | 2 | 15,794 | 34,104 | 0 | Yes |
| Server memories | B | 6 | 3 | 33,800 | 36,916 | 0 | Yes |
| Deployment metrics | A | 2 | 1 | 16,093 | 16,923 | 0 | Yes |
| Deployment metrics | B | — | — | — | 10,153 | 0 | No edit |

In the deployment case, arm B's final reply claimed the requested edit. The execution trace contained no write and the saved patch was empty. The session completed without an environment failure, so it counts as a valid run and a failed placement.

## Invalid and unscored attempts

| Case | Reason | Attempts |
| :--- | :--- | ---: |
| Mobile sync | The sandbox denied Flutter SDK cache writes during an earlier pair | 2 |
| Runner setup | CLI could not start a model session | 1 |
| Runner setup | Initial attempt had no usable log | 1 |
| Suite | Quota pauses | 0 |

The suite recorded **335,990 of 350,000 uncached tokens**, including the two discarded Flutter runs. Usage for the initial attempt with no usable log is unknown.

## Takeaway

This suite found no consistent reduction in exploration before the first target edit. Across the five cases where both arms edited a target file, the median call count was five in both arms. Arm B read more files in four of those five cases and used more pre-edit tokens in three. Neither arm edited a wrong file. The plain arm reached the right module in all six cases. The architecture arm did so in five.

Across the same five paired edits, median whole-run usage was 32,650 uncached tokens in A and 23,612 in B. B used fewer whole-run tokens in four pairs, with overlapping observed ranges. Each case had one run per arm, with A always run first. The lower whole-run token count is descriptive. The experiment cannot separate the guide's contribution from the pin's or establish that the token difference repeats.
