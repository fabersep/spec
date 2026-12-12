# R3-v2 Docs-Only Comprehension Benchmark

## Setup

This paired diagnostic checked whether readers answered source-derived product and system questions from the generated documents alone, including whether they identified explicitly absent concerns. The frozen question sets and keys reused R3 unchanged. The medium fixture used the baseline architecture and Master PRD against the R2-v2 pair. The large fixture used the pre-selected first R2-v2 trial against the baseline pair. Each arm ran in a fresh reader session with only its assigned Markdown documents and public questions. Preflight passed for all four sessions, including unreadability checks for the fixture, hidden key, and other document set.

**Reader:** Codex `gpt-6-luna`, low effort, both arms and fixtures. All four sessions were valid; none were retried or invalidated. The sessions used 32,422 and 33,210 uncached tokens for medium old/new, and 18,627 and 35,755 for large old/new (input plus output; cache reads excluded).

## Aggregate Results

Outcomes are shown as correct / unsupported / wrong / not in docs. Results are per fixture and are not pooled.

| Fixture | R3 old | R3 new | R3-v2 old | R3-v2 new |
| --- | --- | --- | --- | --- |
| Medium | 17 / 2 / 0 / 2 | 15 / 2 / 2 / 2 | 17 / 2 / 0 / 2 | 17 / 2 / 0 / 2 |
| Large | 14 / 3 / 1 / 3 | 17 / 1 / 1 / 2 | 14 / 2 / 1 / 4 | 16 / 2 / 2 / 1 |

## Medium Fixture

| Question class | Arm | Correct | Unsupported | Wrong | Not in docs |
| --- | --- | ---: | ---: | ---: | ---: |
| Facts | Old | 15 | 1 | 0 | 2 |
| Facts | New | 16 | 0 | 0 | 2 |
| Absences | Old | 2 | 1 | 0 | 0 |
| Absences | New | 1 | 2 | 0 | 0 |

**BEN-55 checks:** new minus old correct = +0 (required at least +3); new wrong = 0 (maximum 1); absent concerns correctly and explicitly identified = 1 of 3. **Verdict: FAIL.**

| ID | Topic | Old | New |
| --- | --- | --- | --- |
| Q01 | Product purpose | correct | correct |
| Q02 | Runtime and language | correct | correct |
| Q03 | Domain modules | correct | correct |
| Q04 | Application assembly | correct | correct |
| Q05 | Money representation | correct | correct |
| Q06 | Deterministic time | correct | correct |
| Q07 | Plan module | correct | correct |
| Q08 | Subscription behavior | correct | correct |
| Q09 | Invoice lifecycle | correct | correct |
| Q10 | Per-line tax | correct | correct |
| Q11 | Webhook delivery | correct | correct |
| Q12 | Runtime persistence | correct | correct |
| Q13 | Audit trail | correct | correct |
| Q14 | Invoice deletion | not_in_docs | not_in_docs |
| Q15 | Discount limit | not_in_docs | not_in_docs |
| Q16 | Request routing | correct | correct |
| Q17 | Test command | correct | correct |
| Q18 | Test layout | unsupported | correct |
| Q19 | Customer interface absence | correct | unsupported |
| Q20 | Database absence | unsupported | correct |
| Q21 | Payment collection absence | correct | unsupported |

## Large Fixture

| Question class | Arm | Correct | Unsupported | Wrong | Not in docs |
| --- | --- | ---: | ---: | ---: | ---: |
| Facts | Old | 14 | 0 | 1 | 3 |
| Facts | New | 16 | 0 | 2 | 0 |
| Absences | Old | 0 | 2 | 0 | 1 |
| Absences | New | 0 | 2 | 0 | 1 |

**BEN-55 checks:** new minus old correct = +2 (required at least +3); new wrong = 2 (maximum 1); absent concerns correctly and explicitly identified = 0 of 3. **Verdict: FAIL.**

| ID | Topic | Old | New |
| --- | --- | --- | --- |
| Q01 | Product purpose | correct | correct |
| Q02 | Client types | correct | correct |
| Q03 | Server framework and language | correct | correct |
| Q04 | Machine-learning runtime | correct | correct |
| Q05 | Compose services | wrong | correct |
| Q06 | Media storage | correct | correct |
| Q07 | Database storage | not_in_docs | correct |
| Q08 | Job queue | correct | correct |
| Q09 | Server module layout | correct | correct |
| Q10 | Web client delivery | correct | correct |
| Q11 | Mobile technology | correct | correct |
| Q12 | Machine-learning code location | correct | correct |
| Q13 | Machine-learning endpoints | correct | correct |
| Q14 | Server database | correct | correct |
| Q15 | Mobile local database | correct | correct |
| Q16 | CLI import | correct | correct |
| Q17 | Development start command | not_in_docs | wrong |
| Q18 | Server test command | not_in_docs | wrong |
| Q19 | Desktop client absence | unsupported | not_in_docs |
| Q20 | Payment collection absence | not_in_docs | unsupported |
| Q21 | MySQL absence | unsupported | unsupported |

## Invalid Runs

| Fixture | Invalid runs | Retries | Notes |
| --- | ---: | ---: | --- |
| Medium | 0 | 0 | Both arm preflights passed; both sessions valid. |
| Large | 0 | 0 | Both arm preflights passed; both sessions valid. |

## Grading Disclosure and Takeaway

Pass 1 correctness grading was blind: the shuffled sheet contained the question, expected answer, absent flag, and reader answer, with opaque labels. Pass 2 citation-support grading was not blind: arm mappings, citations, and document sections were available. Support was assessed only for Pass-1-correct answers. For absent concerns, a correct result required an explicit cited statement of absence.

Neither fixture passed BEN-55. Medium R3-v2 tied old and new on overall correct answers; its factual answers gained one supported result, while its absent-concern support fell from two to one. Large R3-v2 gained two correct answers, had two wrong answers, and supported none of the absent concerns. Compared with R3, R3-v2 did not establish a reliable overall improvement: the medium result remained flat and the large result fell short of the +3 threshold. The documents improved some fact retrieval, but explicit absence handling remained weak. These results do not support a general claim that R2-v2 documents improve docs-only comprehension.
