# Docs-only Comprehension Benchmark (R3)

## Setup

This diagnostic measured whether a reader could answer product and system questions from generated documents alone, while identifying concerns the documents explicitly state are absent. Each fixture had 21 source-derived questions, including three absent concerns. Question sets and keys were fixed before any reader session. The medium source was at `f7f8ad42`; the large Immich source was at `b6b4b80d`.

For each fixture, the old set contained its baseline architecture and Master PRD; the new set contained its unedited R2 architecture and Master PRD. Each set was read in a separate fresh session. Both sessions used Codex `gpt-6-luna`, low effort, and the same prompt. Reader workspaces contained only the assigned Markdown documents and public questions. Isolation preflight passed for all four sessions, including checks that the fixture, hidden key, and other document set were unreadable. All sessions were valid; no invalid runs or retries occurred.

**Arms:** old baseline documents; new R2 documents. **Reader model:** Codex `gpt-6-luna`, low effort, for both arms and both fixtures.

| Fixture | Old uncached tokens | New uncached tokens | Reader sessions |
| --- | ---: | ---: | ---: |
| Medium | 14,602 | 22,477 | 2 valid |
| Large | 12,583 | 10,423 | 2 valid |

### Aggregate Checks by Fixture

The table summarizes each fixture separately; values are not pooled across fixtures.

| Fixture | Old correct | New correct | Delta | New wrong | New absent correct | BEN-55 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Medium | 17 | 15 | −2 | 2 | 1/3 | Fail |
| Large | 14 | 17 | +3 | 1 | 0/3 | Fail |

### Invalid Runs

| Fixture | Invalid reader runs | Retries | Notes |
| --- | ---: | ---: | --- |
| Medium | 0 | 0 | Both sessions valid; isolation preflight passed |
| Large | 0 | 0 | Both sessions valid; isolation preflight passed |

## Results by Fixture

Counts use four outcomes: `correct` means the answer matched the expected meaning and its cited section supported it; `unsupported` means the answer was correct but the citation did not support it; `wrong` means the answer did not match; `not in docs` means the reader declined to answer from the documents. Absence questions count as correct only when the reader says the concern is absent and cites a section that explicitly states that absence.

### Medium

| Arm | Correct | Unsupported | Wrong | Not in docs |
| --- | ---: | ---: | ---: | ---: |
| Old | 17 | 2 | 0 | 2 |
| New | 15 | 2 | 2 | 2 |

| Question class | Arm | Correct | Unsupported | Wrong | Not in docs |
| --- | --- | ---: | ---: | ---: | ---: |
| Facts | Old | 15 | 1 | 0 | 2 |
| Facts | New | 14 | 0 | 2 | 2 |
| Absences | Old | 2 | 1 | 0 | 0 |
| Absences | New | 1 | 2 | 0 | 0 |

**BEN-55 checks:** New minus old correct answers: **−2** (required at least +3); new wrong answers: **2** (maximum 1); absent items correct: **1 of 3** (all required). **Verdict: FAIL.**

| ID | Topic | Old | New |
| --- | --- | --- | --- |
| Q01 | Product purpose | correct | wrong |
| Q02 | Runtime and language | correct | correct |
| Q03 | Domain modules | correct | correct |
| Q04 | Application assembly | correct | correct |
| Q05 | Money representation | correct | correct |
| Q06 | Deterministic time | correct | correct |
| Q07 | Plan module | correct | correct |
| Q08 | Subscription behavior | correct | correct |
| Q09 | Invoice lifecycle | correct | correct |
| Q10 | Per-line tax | correct | correct |
| Q11 | Webhook delivery | correct | wrong |
| Q12 | Runtime persistence | correct | correct |
| Q13 | Audit trail | correct | correct |
| Q14 | Invoice deletion | not in docs | not in docs |
| Q15 | Discount limit | not in docs | not in docs |
| Q16 | Request routing | correct | correct |
| Q17 | Test command | correct | correct |
| Q18 | Test layout | unsupported | correct |
| Q19 | Customer interface absence | correct | unsupported |
| Q20 | Database absence | unsupported | correct |
| Q21 | Payment collection absence | correct | unsupported |

### Large (Immich)

| Arm | Correct | Unsupported | Wrong | Not in docs |
| --- | ---: | ---: | ---: | ---: |
| Old | 14 | 3 | 1 | 3 |
| New | 17 | 1 | 1 | 2 |

| Question class | Arm | Correct | Unsupported | Wrong | Not in docs |
| --- | --- | ---: | ---: | ---: | ---: |
| Facts | Old | 14 | 0 | 1 | 3 |
| Facts | New | 17 | 0 | 1 | 0 |
| Absences | Old | 0 | 3 | 0 | 0 |
| Absences | New | 0 | 1 | 0 | 2 |

**BEN-55 checks:** New minus old correct answers: **+3** (required at least +3); new wrong answers: **1** (maximum 1); absent items correct: **0 of 3** (all required). **Verdict: FAIL.**

| ID | Topic | Old | New |
| --- | --- | --- | --- |
| Q01 | Product purpose | correct | correct |
| Q02 | Client types | correct | correct |
| Q03 | Server framework and language | correct | wrong |
| Q04 | Machine-learning runtime | correct | correct |
| Q05 | Compose services | wrong | correct |
| Q06 | Media storage | correct | correct |
| Q07 | Database storage | not in docs | correct |
| Q08 | Job queue | correct | correct |
| Q09 | Server module layout | correct | correct |
| Q10 | Web client delivery | correct | correct |
| Q11 | Mobile technology | correct | correct |
| Q12 | Machine-learning code location | correct | correct |
| Q13 | Machine-learning endpoints | correct | correct |
| Q14 | Server database | correct | correct |
| Q15 | Mobile local database | correct | correct |
| Q16 | CLI import | correct | correct |
| Q17 | Development start command | not in docs | correct |
| Q18 | Server test command | not in docs | correct |
| Q19 | Desktop client absence | unsupported | not in docs |
| Q20 | Payment collection absence | unsupported | not in docs |
| Q21 | MySQL absence | unsupported | unsupported |

## Grading Disclosure and Takeaway

Pass 1 correctness grading was blind: its shuffled sheet showed only the question, expected answer, absent flag, and reader answer. Pass 2 citation-support grading was not blind: arm mappings, citations, and document sections were available. Support was checked only for Pass-1-correct answers. These results report one paired session per document set and fixture.

The large fixture gained three correct answers and met the first two BEN-55 thresholds, but none of its absent concerns passed the citation requirement. The medium fixture performed worse on all three BEN-55 checks. This run therefore does not support a general claim that R2 documents improve docs-only comprehension. Fact comprehension and explicit absence handling diverged and remain separate diagnostic signals; results were not pooled across fixtures.
