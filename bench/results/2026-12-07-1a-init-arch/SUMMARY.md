# Architecture generation accuracy

## Setup

This single-arm benchmark measures whether `faber-init-arch` produces a structurally valid and factually accurate architecture guide from a source checkout. The owner approved **Codex gpt-6-sol medium** for architecture generation and downstream reuse of the large-case guide.

The harness pasted the complete skill, documentation rules and architecture template into the prompt. Each case used a fresh session, a temporary home and a one-commit clone with the source documentation and agent instructions removed. Preflight checked tool isolation and confirmed the session could not read the private answer key. The medium case was the pilot. The large case started after the operator's confirmation.

The cases were a medium TypeScript fixture and Immich, a large open-source application with web, server, mobile and machine learning components. Scoring combined automated checks for template structure, placeholders and references with a manual source comparison against a checklist prepared before each run. Full credit requires the details specified by a checklist item. Partial credit records which details are missing, and absent concerns receive explicit credit only when the guide marks them `None` or `N/A`. Unsupported command forms are reported separately from the verified fraction. The checks use the unedited outputs.

## Aggregate results

| Model | Valid runs | Template sections | Frontmatter fields | Unresolved placeholders | Existing paths | Verifiable commands | Facts fully covered | Partial facts | Missing facts |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Codex gpt-6-sol medium | 2/2 | 14/14 | 8/8 | 0 | 87/89 | 1/1 | 16/26 | 8 | 2 |

| Model | Absent concerns checked | Acknowledged as absent | Explicitly marked `None` or `N/A` | Fabricated implementations of absent concerns | Other overstatements |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Codex gpt-6-sol medium | 6 | 3 | 1 | 0 | 3 |

## Per-case results

| Case | Model | Sections | Frontmatter | Placeholders | Existing paths | Verifiable commands | Full facts | Partial | Missing | Absent explicitly marked | Absent fabricated |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium pilot | Codex gpt-6-sol medium | 7/7 | 4/4 | 0 | 33/33 | 1/1 | 11/12 | 1 | 0 | 1/3 | 0/3 |
| Immich | Codex gpt-6-sol medium | 7/7 | 4/4 | 0 | 54/56 | N/A (0 commands cited) | 5/14 | 7 | 2 | 0/3 | 0/3 |

The pilot was rescored after correcting how the checker handled dotted symbols and tracked basenames. For Immich, the **Codex gpt-6-sol medium** guide cited two generated outputs that are absent from the source clone. The source confirms both outputs are configured. They count as unresolved references for the checkout check. The guide also generalized an upload precheck and the API route prefix. The private downstream copy corrects those statements and clarifies the generated references. All reported scores come from the original guide.

| Case | Model | Uncached input | Output | Uncached total | Cache reads | Tool calls | Time (seconds) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium pilot | Codex gpt-6-sol medium | 34,022 | 4,538 | 38,560 | 235,008 | 23 | 93.4 |
| Immich | Codex gpt-6-sol medium | 76,128 | 6,762 | 82,890 | 873,856 | 64 | 140.0 |
| Total | Codex gpt-6-sol medium | 110,150 | 11,300 | 121,450 | 1,108,864 | 87 | 233.5 |

The **Codex gpt-6-sol medium** runs used 121,450 of the budgeted 250,000 uncached tokens. The budget counts uncached input and output and excludes cache reads.

## Invalid runs

| Model | Invalid runs | Quota pauses |
| :--- | ---: | ---: |
| Codex gpt-6-sol medium | 0 | 0 |

## Takeaway

**Codex gpt-6-sol medium** filled the architecture template on both fixtures. It fully covered 11/12 checked facts on the medium fixture and 5/14 on Immich. The Immich guide described the main system layers and data flows while leaving several startup, storage and build details incomplete. Both guides avoided inventing the checked absent capabilities, and only the pilot explicitly marked one as absent. Source review was needed before reusing the Immich guide. This suite had a single arm, so it supports no comparative gain claim.
