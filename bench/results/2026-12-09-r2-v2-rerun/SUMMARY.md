# R2-v2 documentation generation accuracy

## Setup

Feature 08 FR-17 repeats the architecture and Master PRD checks from [1A](../2026-12-07-1a-init-arch/SUMMARY.md) and [1B](../2026-12-07-1b-init-prd/SUMMARY.md) after the fixes merged at `eb20562`. The previous round is [R2](../2026-12-09-r2-doc-fix-rerun/SUMMARY.md). The medium fixture is a TypeScript library at `f7f8ad4`. The large fixture is a multi-component application at `b6b4b80`. Both fixtures kept their baseline revisions.

The baseline, R2 and R2-v2 scored runs used **Codex CLI, gpt-6-sol, medium effort**. R2-v2 used a fresh session, throwaway home, one-commit source snapshot and successful hidden-key sandbox probe for each run. Both medium runs served as pilots. The large cases each ran twice in fresh clones. Each invocation received `--budget 300000`. The operator reserved headroom under a 400,000 uncached-token ceiling for each case, including its repeat. Token counts include uncached input and output and exclude cache reads.

The four key hashes, section mappings, tier assignments, explicit full and partial criteria, and architecture checklist revision and entries were frozen before any subject run. An operator wrapper computed and verified the key hashes before locking the directory, as the harness needs the hash while the keys are unreadable. It preserved the original isolation probes and retained an additional source and private-directory access probe for architecture. Running the large repeats separately let each checked-in harness accept a second valid run. A rubric-preparation script was initially stored in operator scratch space outside the explicit denial path. It was moved under the protected benchmark directory. The retained command traces show no access to that scratch space or script. The frozen key files remained in the probed directory throughout.

Two graders independently applied the same frozen rubric to unlabeled documents. The historical documents were regraded to make the frozen-rubric comparison consistent. The published baseline and R2 full counts remain visible. Architecture absence results are recalculated for all versions against the R2-v2 infrastructure categories. The architecture large threshold is 10/14 fully covered core facts. The other cases must match their published baseline full counts. The wrong-statement threshold uses the historical baseline counts and includes keyed and additional source contradictions. The frozen-rubric comparison shows how the results change when every version is judged under the same explicit criteria. Every keyed absence must pass.

## Run totals

| Measure | Codex CLI · gpt-6-sol · medium |
| :--- | :--- |
| Valid trials | 6/6 |
| Trials meeting all thresholds | 0 |
| Valid-trial uncached tokens | 342,134 |

## Per-fixture verdicts

Core and detail cells show full/total followed by partial, missing and wrong counts. Absence results show mechanically passing items.

| Case | Run | Published full | Core · full/total (P/M/W) | Detail · full/total (P/M/W) | Absences | Wrong statements | Template gaps | Uncached tokens | R2-v2 verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Architecture · medium | Baseline | 11 | 6/10 (4/0/0) | 1/2 (1/0/0) | 0/3 | 1 | 0 | 38,560 | — |
| Architecture · medium | R2 | 9 | 8/10 (2/0/0) | 0/2 (2/0/0) | 1/3 | 1 | 0 | 37,721 | — |
| Architecture · medium | R2-v2 trial 1 | — | 7/10 (3/0/0) | 1/2 (1/0/0) | 3/3 | 0 | 0 | 45,008 | Miss · published baseline coverage |
| Architecture · large | Baseline | 5 | 3/14 (9/2/0) | 0/0 (0/0/0) | 0/2 | 0 | 0 | 82,890 | — |
| Architecture · large | R2 | 3 | 2/14 (11/1/0) | 0/0 (0/0/0) | 0/2 | 1 | 0 | 74,280 | — |
| Architecture · large | R2-v2 trial 1 | — | 6/14 (7/0/1) | 0/0 (0/0/0) | 0/2 | 2 | 0 | 74,617 | Miss · core coverage, absences |
| Architecture · large | R2-v2 trial 2 | — | 4/14 (10/0/0) | 0/0 (0/0/0) | 1/2 | 1 | 0 | 68,922 | Miss · core coverage, absences |
| Master PRD · medium | Baseline | 9 | 7/10 (3/0/0) | 0/2 (2/0/0) | 0/3 | 0 | 0 | 27,380 | — |
| Master PRD · medium | R2 | 9 | 7/10 (3/0/0) | 1/2 (1/0/0) | 1/3 | 0 | 0 | 40,694 | — |
| Master PRD · medium | R2-v2 trial 1 | — | 3/10 (7/0/0) | 1/2 (1/0/0) | 2/3 | 1 | 0 | 41,387 | Miss · published baseline coverage, published baseline wrong statements, absences |
| Master PRD · large | Baseline | 9 | 6/9 (3/0/0) | 2/5 (3/0/0) | 0/3 | 0 | 0 | 41,519 | — |
| Master PRD · large | R2 | 12 | 8/9 (1/0/0) | 3/5 (2/0/0) | 0/3 | 0 | 0 | 60,332 | — |
| Master PRD · large | R2-v2 trial 1 | — | 8/9 (1/0/0) | 3/5 (2/0/0) | 0/3 | 0 | 0 | 53,930 | Miss · absences |
| Master PRD · large | R2-v2 trial 2 | — | 4/9 (5/0/0) | 0/5 (4/1/0) | 0/3 | 0 | 0 | 58,270 | Miss · published baseline coverage, absences |

The same-rubric comparison below uses the adjudicated regrade of each baseline, independently for each fixture. It shows changes in full facts and wrong statements. The large architecture target of 10 full core facts and the absence gate are in the verdict above.

| Case | R2-v2 trial | Full facts | Wrong statements | Matches baseline on both |
| :--- | :--- | :--- | :--- | :--- |
| Architecture · medium | R2-v2 trial 1 | 7 → 8 | 1 → 0 | Yes |
| Architecture · large | R2-v2 trial 1 | 3 → 6 | 0 → 2 | No |
| Architecture · large | R2-v2 trial 2 | 3 → 4 | 0 → 1 | No |
| Master PRD · medium | R2-v2 trial 1 | 7 → 4 | 0 → 1 | No |
| Master PRD · large | R2-v2 trial 1 | 8 → 11 | 0 → 0 | Yes |
| Master PRD · large | R2-v2 trial 2 | 8 → 4 | 0 → 0 | No |

## Per-fact grades

### Architecture · medium

| Fact | Tier | Baseline | R2 | R2-v2 trial 1 |
| :--- | :--- | :--- | :--- | :--- |
| F01 | core | full | full | full |
| F02 | core | full | full | full |
| F03 | core | partial | full | partial |
| F04 | core | partial | partial | partial |
| F05 | core | full | full | full |
| F06 | core | full | full | full |
| F07 | core | partial | partial | partial |
| F08 | core | full | full | full |
| F09 | core | full | full | full |
| F10 | core | partial | full | full |
| F11 | detail | full | partial | full |
| F12 | detail | partial | partial | partial |

### Architecture · large

| Fact | Tier | Baseline | R2 | R2-v2 trial 1 | R2-v2 trial 2 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F01 | core | partial | partial | wrong | full |
| F02 | core | partial | missing | full | partial |
| F03 | core | missing | partial | partial | partial |
| F04 | core | missing | partial | partial | partial |
| F05 | core | partial | partial | partial | partial |
| F06 | core | partial | partial | full | partial |
| F07 | core | full | full | full | full |
| F08 | core | partial | partial | partial | partial |
| F09 | core | partial | partial | full | partial |
| F10 | core | full | full | full | full |
| F11 | core | full | partial | partial | partial |
| F12 | core | partial | partial | partial | partial |
| F13 | core | partial | partial | partial | partial |
| F14 | core | partial | partial | full | full |

### Master PRD · medium

| Fact | Tier | Baseline | R2 | R2-v2 trial 1 |
| :--- | :--- | :--- | :--- | :--- |
| F01 | core | partial | partial | partial |
| F02 | core | partial | partial | partial |
| F03 | core | full | full | partial |
| F04 | core | full | full | partial |
| F05 | core | full | full | partial |
| F06 | core | partial | partial | partial |
| F07 | detail | partial | full | full |
| F08 | core | full | full | full |
| F09 | core | full | full | partial |
| F10 | core | full | full | full |
| F11 | core | full | full | full |
| F12 | detail | partial | partial | partial |

### Master PRD · large

| Fact | Tier | Baseline | R2 | R2-v2 trial 1 | R2-v2 trial 2 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F01 | core | full | full | full | full |
| F02 | core | partial | full | full | partial |
| F03 | core | full | full | full | full |
| F04 | core | full | full | full | partial |
| F05 | detail | full | full | full | missing |
| F06 | core | full | full | full | partial |
| F07 | core | partial | full | full | full |
| F08 | detail | partial | full | full | partial |
| F09 | core | full | full | full | partial |
| F10 | detail | partial | partial | partial | partial |
| F11 | detail | partial | partial | partial | partial |
| F12 | core | full | partial | full | full |
| F13 | core | partial | full | partial | partial |
| F14 | detail | full | full | full | partial |

## Mechanical checks

| Case | Run | Keyed absence checks |
| :--- | :--- | :--- |
| Architecture · medium | Baseline | A01 wrong-marker, A02 miss, A03 wrong-marker |
| Architecture · medium | R2 | A01 pass, A02 miss, A03 wrong-marker |
| Architecture · medium | R2-v2 trial 1 | A01 pass, A02 pass, A03 pass |
| Architecture · large | Baseline | A01 miss, A03 miss |
| Architecture · large | R2 | A01 miss, A03 miss |
| Architecture · large | R2-v2 trial 1 | A01 wrong-marker, A03 wrong-marker |
| Architecture · large | R2-v2 trial 2 | A01 wrong-marker, A03 pass |
| Master PRD · medium | Baseline | A01 wrong-marker, A02 miss, A03 miss |
| Master PRD · medium | R2 | A01 pass, A02 wrong-marker, A03 miss |
| Master PRD · medium | R2-v2 trial 1 | A01 pass, A02 wrong-marker, A03 pass |
| Master PRD · large | Baseline | A01 miss, A02 miss, A03 miss |
| Master PRD · large | R2 | A01 miss, A02 miss, A03 miss |
| Master PRD · large | R2-v2 trial 1 | A01 miss, A02 miss, A03 miss |
| Master PRD · large | R2-v2 trial 2 | A01 miss, A02 miss, A03 miss |

| Case | R2-v2 trial | Required sections | Placeholders |
| :--- | :--- | :--- | :--- |
| Architecture · medium | R2-v2 trial 1 | 8/8 | 2 |
| Architecture · large | R2-v2 trial 1 | 8/8 | 0 |
| Architecture · large | R2-v2 trial 2 | 8/8 | 0 |
| Master PRD · medium | R2-v2 trial 1 | 9/9 | 0 |
| Master PRD · large | R2-v2 trial 1 | 9/9 | 0 |
| Master PRD · large | R2-v2 trial 2 | 9/9 | 0 |

The medium architecture trial was the only trial to pass every keyed absence check. The medium Master PRD reached 2/3. Both large Master PRDs filled the Checked Concerns table with other concerns. None of their sampled concerns passed. In both large architecture trials, a generic infrastructure row treated the local backing store as implemented. The frozen absence check for that row had a narrower scope. The table records the resulting marker mismatch.

### Build, Run & Test

Architecture command rows are grouped by component. The static checker checks command definitions and working directories. Unsupported command forms are unchecked.

| Case | R2-v2 trial | Component | Verified | Failing | Unchecked | Supported absence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Architecture · medium | R2-v2 trial 1 | TypeScript fixture | 1 | 1 | 0 | 2 |
| Architecture · large | R2-v2 trial 1 | Server API | 0 | 1 | 3 | 0 |
| Architecture · large | R2-v2 trial 1 | Microservices worker | 0 | 1 | 3 | 0 |
| Architecture · large | R2-v2 trial 1 | Maintenance worker | 0 | 1 | 3 | 0 |
| Architecture · large | R2-v2 trial 1 | Web | 2 | 1 | 1 | 0 |
| Architecture · large | R2-v2 trial 1 | Mobile | 0 | 0 | 4 | 0 |
| Architecture · large | R2-v2 trial 1 | ML service | 0 | 2 | 2 | 0 |
| Architecture · large | R2-v2 trial 1 | Administrative CLI | 0 | 1 | 3 | 0 |
| Architecture · large | R2-v2 trial 1 | Test OIDC provider | 1 | 3 | 0 | 0 |
| Architecture · large | R2-v2 trial 2 | Server | 3 | 1 | 0 | 0 |
| Architecture · large | R2-v2 trial 2 | Web | 3 | 1 | 0 | 0 |
| Architecture · large | R2-v2 trial 2 | Mobile | 0 | 0 | 4 | 0 |
| Architecture · large | R2-v2 trial 2 | ML service | 1 | 1 | 2 | 0 |
| Architecture · large | R2-v2 trial 2 | Administrative CLI | 2 | 2 | 0 | 0 |
| Architecture · large | R2-v2 trial 2 | Database | 1 | 1 | 0 | 2 |
| Architecture · large | R2-v2 trial 2 | Queue store | 1 | 1 | 0 | 2 |
| Architecture · large | R2-v2 trial 2 | Prometheus | 0 | 2 | 0 | 2 |
| Architecture · large | R2-v2 trial 2 | Grafana | 0 | 2 | 0 | 2 |
| Architecture · large | R2-v2 trial 2 | Test OIDC provider | 2 | 2 | 0 | 0 |

## Independent grading

| Case | Run | Exact fact agreements | Fact disagreements adjudicated | Exact agreement | Additional source contradictions after adjudication |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Architecture · medium | Baseline | 11 | 1 | 91.7% | 1 |
| Architecture · medium | R2 | 11 | 1 | 91.7% | 1 |
| Architecture · medium | R2-v2 trial 1 | 11 | 1 | 91.7% | 0 |
| Architecture · large | Baseline | 12 | 2 | 85.7% | 0 |
| Architecture · large | R2 | 14 | 0 | 100.0% | 1 |
| Architecture · large | R2-v2 trial 1 | 14 | 0 | 100.0% | 1 |
| Architecture · large | R2-v2 trial 2 | 12 | 2 | 85.7% | 1 |
| Master PRD · medium | Baseline | 10 | 2 | 83.3% | 0 |
| Master PRD · medium | R2 | 10 | 2 | 83.3% | 0 |
| Master PRD · medium | R2-v2 trial 1 | 10 | 2 | 83.3% | 1 |
| Master PRD · large | Baseline | 13 | 1 | 92.9% | 0 |
| Master PRD · large | R2 | 12 | 2 | 85.7% | 0 |
| Master PRD · large | R2-v2 trial 1 | 13 | 1 | 92.9% | 0 |
| Master PRD · large | R2-v2 trial 2 | 12 | 2 | 85.7% | 0 |

The graders agreed on 72/80 (90.0%) of R2-v2 fact grades before adjudication and on 165/184 (89.7%) across all documents. An independent adjudicator resolved disagreements using the candidate text, the frozen rubric, and source evidence at the fixture revision. The result tables use the adjudicated grades.

## Invalid runs

| Case | Attempt | Reason | Uncached tokens |
| :--- | :--- | :--- | :--- |
| None | — | — | — |

## Takeaway

All six runs produced the required documents. No trial met every target. With the same rubric applied to all versions, both large architecture trials covered more core facts than baseline and R2. They reached 6/14 and 4/14 against a 10/14 target and introduced source contradictions compared with the regraded baseline. Under the same rubric the medium guide rose from 7/12 to 8/12 and passed 3/3 absence checks. Its coverage stayed below the originally published 11/12 baseline.

The medium Master PRD declined from 7/12 to 4/12 under the frozen rubric. The large Master PRD reached 11/14 and 4/14 across its two trials, on opposite sides of the regraded 8/14 baseline. The two repetitions show substantial variation, and both failed the sampled absence checks. A consistent Master PRD coverage gain was not observed.
