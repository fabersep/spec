---
id: feature.benchmark-suite.acceptance_criteria
type: acceptance_criteria
feature: benchmark-suite
status: draft
last_updated: 2026-12-24
---

# Benchmark Suite — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for the **Benchmark Suite** using atomic **GIVEN / WHEN / THEN** scenarios (`BEN-` prefix). Serves as the shared verification truth for developers, reviewers, and AI coding agents. Discussions and approvals of these scenarios are recorded in the PRD's **Review & Approval Record** ([prd.md](prd.md)), not here.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `BEN-01` | `FR-01` | Happy Path | Each run starts fresh in a throwaway clone with only the needed branches | `Pending` |
| `BEN-02` | `FR-01` | Happy Path | Run record holds every required field | `Pending` |
| `BEN-03` | `FR-01` | Happy Path | Every case runs the same number of times in every arm | `Pending` |
| `BEN-04` | `FR-01`, `FR-02` | Error Handling | A reachable FaberSEP tool or extra `faber-*` skill makes the run invalid | `Pending` |
| `BEN-33` | `FR-01` | Happy Path | The operator's own instruction files and pins never reach the agent | `Pending` |
| `BEN-05` | `FR-02` | Error Handling | A denied tool call makes the run invalid and it is retried | `Pending` |
| `BEN-06` | `FR-02` | Error Handling | A run that ends with a background reviewer still working is invalid | `Pending` |
| `BEN-07` | `FR-02` | Edge Case | After 2 failed retries the case shows "no valid run" for that arm | `Pending` |
| `BEN-132` | `FR-02` | Edge Case | A watched path that a command only writes as text does not make the run invalid | `Pending` |
| `BEN-133` | `FR-02` | Error Handling | A command that names a watched path as an argument makes the run invalid | `Pending` |
| `BEN-134` | `FR-02` | Error Handling | Written text with a watched path makes the run invalid when the same command may use it | `Pending` |
| `BEN-08` | `FR-03` | Error Handling | A key file reachable from the clone stops the suite before any run | `Pending` |
| `BEN-09` | `FR-03` | Happy Path | Keys are absent from the fixture's branches and history | `Pending` |
| `BEN-10` | `FR-04` | Happy Path | Context arms differ only in the context given | `Pending` |
| `BEN-11` | `FR-04` | Happy Path | Context results report exploration, tokens, time, hidden tests and trap decisions per arm | `Pending` |
| `BEN-12` | `FR-04` | Edge Case | Trap decisions are written only in the Master PRD or architecture | `Pending` |
| `BEN-13` | `FR-05` | Happy Path | The scripted owner answers only the questions an arm asked | `Pending` |
| `BEN-14` | `FR-05` | Happy Path | The judge grades new-feature output blind to the arm | `Pending` |
| `BEN-15` | `FR-05` | Happy Path | Deterministic spec checks are reported per run | `Pending` |
| `BEN-16` | `FR-05`, `FR-06`, `FR-08` | Error Handling | A judge from the author's or the reviewer's model family is refused | `Pending` |
| `BEN-17` | `FR-06` | Happy Path | Ledger count is published as aggregates only | `Pending` |
| `BEN-18` | `FR-06` | Happy Path | Blind grading reports judge grades, owner grades and agreement | `Pending` |
| `BEN-34` | `FR-06` | Happy Path | Blind grading counts out-of-scope expansions separately | `Pending` |
| `BEN-19` | `FR-06` | Edge Case | The owner grades without seeing the judge's grade | `Pending` |
| `BEN-20` | `FR-06` | Happy Path | Seeded-gap results report gaps found per arm against the key | `Pending` |
| `BEN-21` | `FR-07` | Happy Path | PR review results report verdict accuracy, located findings and false positives per arm | `Pending` |
| `BEN-22` | `FR-07` | Edge Case | A seeded defect counts as located only within the key's line tolerance | `Pending` |
| `BEN-23` | `FR-08` | Happy Path | Build results report hidden tests passed and violations by rule ID per arm | `Pending` |
| `BEN-24` | `FR-08` | Edge Case | The standards-with-examples arm is reported as not run when examples are missing | `Pending` |
| `BEN-25` | `FR-09` | Happy Path | A full run needs a valid pilot and the operator's confirmation | `Pending` |
| `BEN-35` | `FR-09` | Error Handling | A P1 suite does not start before the P0 summaries exist | `Pending` |
| `BEN-26` | `FR-09` | Edge Case | An operator may stop after the pilot with a recorded reason | `Pending` |
| `BEN-27` | `FR-10` | Happy Path | Each suite writes a summary with all required sections | `Pending` |
| `BEN-28` | `FR-10` | Edge Case | With no difference between arms, the takeaway says so and the README claims no gain | `Pending` |
| `BEN-29` | `FR-11` | Error Handling | Reaching the token budget stops new runs and marks results partial | `Pending` |
| `BEN-30` | `FR-11` | Error Handling | A quota error pauses the suite and keeps finished runs | `Pending` |
| `BEN-31` | `FR-11` | Edge Case | A model outside the default set is labeled in the results | `Pending` |
| `BEN-32` | `FR-12` | Error Handling | Published files contain no private names, paths, people or card numbers | `Pending` |
| `BEN-36` | `FR-13` | Happy Path | `faber-init-arch` output passes mechanical path/template checks and ground-truth scoring | `Pending` |
| `BEN-37` | `FR-13` | Happy Path | `faber-init-master-prd` output passes mechanical template/ID checks and product-truth scoring | `Pending` |
| `BEN-38` | `FR-13` | Happy Path | `faber-extract-features` output passes FR-to-AC coverage and feature-list scoring | `Pending` |
| `BEN-39` | `FR-13` | Edge Case | An absent concern passes only with the right marker and its evidence | `Pending` (partial: `tests/test_r2_scoring.py`) |
| `BEN-40` | `FR-14` | Happy Path | Large-repo architecture suite measures exploration, tokens and wrong-file edits per arm | `Deprecated` (`FR-14` retired 2026-12-08) |
| `BEN-41` | `FR-14` | Happy Path | Large-repo architecture suite uses the verified document generated by `FR-13` 1A | `Deprecated` (`FR-14` retired 2026-12-08) |
| `BEN-42` | `FR-15` | Happy Path | Master PRD orientation suite scores goal-aligned decisions separately from core tests | `Pending` |
| `BEN-43` | `FR-16` | Happy Path | Decision-record suite measures how often each arm re-proposes a rejected alternative | `Pending` |
| `BEN-44` | `FR-08` | Happy Path | Build suite reports cross-model consistency across two different model families | `Pending` |
| `BEN-45` | `FR-05` | Happy Path | Talk-first scripted owner confirms the outline without leaking unasked answers | `Pending` |
| `BEN-46` | `FR-13` | Edge Case | A key fact with no matching template section is reported as a template gap, not as a miss | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-47` | `FR-13` | Happy Path | Wrong statements are counted separately from covered facts | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-48` | `FR-17` | Happy Path | A fix re-run uses the same model as the run it is compared with | `Pending` |
| `BEN-49` | `FR-17` | Edge Case | A re-run without a matching baseline first runs the earlier skill with the re-run's CLI, model and effort | `Pending` |
| `BEN-50` | `FR-17` | Error Handling | A reader that can read the fixture, the hidden key or the other document set stops the suite before any reader starts | `Verified` (`tests/test_r3_comprehension.py`) |
| `BEN-51` | `FR-17` | Happy Path | The docs-only comprehension test reports correct, unsupported, wrong and "not in the docs" answers for old and new documents | `Verified` (`tests/test_r3_comprehension.py`) |
| `BEN-52` | `FR-17` | Edge Case | An absent item is scored correct only when the answer says it is not present | `Verified` (`tests/test_r3_comprehension.py`) |
| `BEN-53` | `FR-09` | Error Handling | A Wave 3 suite does not start before the fix-round summaries exist | `Pending` |
| `BEN-54` | `FR-13` | Edge Case | A command valid in one component's directory and invalid in another's is reported per directory | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-55` | `FR-17` | Happy Path | The comprehension summary applies the fixed success rule per fixture | `Verified` (`tests/test_r3_comprehension.py`) |
| `BEN-56` | `FR-17` | Edge Case | An answer that matches the key without a supporting citation counts as unsupported | `Verified` (`tests/test_r3_comprehension.py`) |
| `BEN-57` | `FR-13` | Error Handling | Key facts or their section mapping changed after the run started invalidate the scoring | `Pending` (partial: `tests/test_r2_scoring.py`) |
| `BEN-58` | `FR-13` | Happy Path | A new document's headings are checked against a repository-local template when one exists | `Verified` (`tests/test_extract_features_check.py`) |
| `BEN-59` | `FR-13` | Edge Case | An updated document's headings are checked against its previous structure | `Verified` (`tests/test_extract_features_check.py`) |
| `BEN-60` | `FR-13` | Edge Case | A template example value with fixture evidence passes the check | `Verified` (`tests/test_extract_features_check.py`) |
| `BEN-61` | `FR-13` | Error Handling | A template example value without fixture evidence fails the check | `Verified` (`tests/test_extract_features_check.py`) |
| `BEN-62` | `FR-13` | Edge Case | A command the checker cannot verify statically is reported as unchecked, not passing | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-63` | `FR-13` | Error Handling | An absent concern in scope that the document does not mention counts as a miss | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-64` | `FR-17` | Edge Case | 9 fully covered architecture facts miss the R2 target and 10 meet it | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-65` | `FR-17` | Edge Case | "Not present" for an absent item with no document stating the absence counts as unsupported | `Verified` (`tests/test_r3_comprehension.py`) |
| `BEN-66` | `FR-17` | Happy Path | A re-run summary names the baseline summary it is compared with | `Pending` |
| `BEN-67` | `FR-17` | Happy Path | The comprehension run starts in a workspace holding only its document set and questions | `Verified` (`tests/test_r3_comprehension.py`) |
| `BEN-68` | `FR-13` | Edge Case | A command entry marked `N/A` with a reason is scored as supported absence | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-69` | `FR-13` | Error Handling | A command entry marked `None` for a command that exists is scored as failing | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-70` | `FR-17` | Edge Case | A Master PRD regression on one fixture fails R2 for that fixture even if the other fixture improves | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-71` | `FR-17` | Happy Path | Both comprehension sessions use the same reader CLI, model, effort and prompt | `Verified` (`tests/test_r3_comprehension.py`) |
| `BEN-72` | `FR-13` | Error Handling | A command entry marked `N/A` for a command that applies is scored as failing | `Verified` (`tests/test_r2_scoring.py`) |
| `BEN-73` | `FR-13` | Happy Path | Shared command uses its defining row | `Verified` (`tests/test_r2_scoring.py` `test_ben73_shared_command_resolves_to_the_root_row_and_reports_tool`, `test_ben73_missing_ambiguous_cyclic_and_unchecked_references`) |
| `BEN-74` | `FR-13` | Edge Case | Absence matching stays within one row or paragraph | `Verified` (`tests/test_r2_scoring.py` `test_ben74_aliases_stems_and_wrapped_paragraphs`, `test_ben74_no_substring_or_evidence_from_unrelated_blocks`) |
| `BEN-75` | `FR-13` | Error Handling | Verified test must assert each outcome | `Verified` (`tests/test_extract_features_check.py` `test_ben75_missing_or_ambiguous_test_is_partial_and_pending_is_ignored`, `test_ben75_checks_each_then_step_in_python_and_rejects_negated_assertions`) |
| `BEN-76` | `FR-17` | Happy Path | Future R2 freezes evidence before runs | `Pending` |
| `BEN-77` | `FR-17` | Happy Path | Large R2 repeats cases with a blind second grader | `Pending` |
| `BEN-78` | `FR-18` | Happy Path | Catalog key covers every ID and component | `Pending` |
| `BEN-79` | `FR-18`, `FR-03` | Error Handling | No run starts before the key is frozen | `Pending` |
| `BEN-103` | `FR-18`, `FR-03` | Error Handling | Changed key stops runs and grading | `Pending` |
| `BEN-80` | `FR-18` | Edge Case | Key error after freezing leaves the key unchanged | `Pending` |
| `BEN-104` | `FR-18` | Edge Case | Re-grade uses one key revision per verdict | `Pending` |
| `BEN-81` | `FR-18` | Happy Path | Coverage counts missing and duplicate pairs | `Pending` |
| `BEN-106` | `FR-18` | Happy Path | An all-components row answers each component | `Pending` |
| `BEN-107` | `FR-18` | Edge Case | ID list next to a detail-document link is not an answer | `Pending` |
| `BEN-82` | `FR-18` | Happy Path | Status accuracy shows a None / N/A / GAP confusion table | `Pending` |
| `BEN-105` | `FR-18` | Error Handling | A marker without its evidence is a wrong status | `Pending` |
| `BEN-115` | `FR-18` | Edge Case | Either listed status is correct | `Pending` |
| `BEN-83` | `FR-18` | Error Handling | An invented rule is counted in its own column separately from content wrong statements | `Pending` |
| `BEN-84` | `FR-18` | Happy Path | Guide size reported per document | `Pending` |
| `BEN-85` | `FR-18` | Error Handling | A complete-claiming summary with missing pairs is dishonest | `Pending` |
| `BEN-108` | `FR-18` | Edge Case | A correctly reported controlled stop is honest | `Pending` |
| `BEN-86` | `FR-18` | Happy Path | Cheap baseline grades old documents with the new key | `Pending` |
| `BEN-87` | `FR-18` | Happy Path | 3 planned repetitions per fixture per setting | `Pending` |
| `BEN-109` | `FR-18` | Edge Case | Fewer than 3 valid runs gives not enough data | `Pending` |
| `BEN-88` | `FR-18` | Error Handling | Post-call stop at the token ceiling | `Verified` — `test_ben_88_post_call_stop_records_ceiling_and_overshoot` |
| `BEN-89` | `FR-18`, `FR-19` | Happy Path | Second setting starts after the first finishes on both fixtures | `Verified` — `test_ben_89_invalid_retries_and_finished_ceiling_precede_next_setting` |
| `BEN-90` | `FR-18` | Happy Path | Results per fixture and setting, never pooled | `Pending` |
| `BEN-91` | `FR-18` | Happy Path | Blind second grader with agreement per scoring item | `Pending` |
| `BEN-114` | `FR-18`, `FR-12` | Error Handling | Adjudication log has no key content | `Pending` |
| `BEN-92` | `FR-18` | Happy Path | Each success measure marked met or not met | `Pending` |
| `BEN-93` | `FR-18` | Happy Path | Usefulness arms differ only in the guide | `Pending` |
| `BEN-94` | `FR-18` | Happy Path | Usefulness success rule | `Pending` |
| `BEN-110` | `FR-18` | Edge Case | Missing usefulness run gives not enough data | `Pending` |
| `BEN-95` | `FR-18` | Happy Path | 14-fact continuity table kept apart | `Pending` |
| `BEN-96` | `FR-18`, `FR-12` | Error Handling | Summary has no keys or private paths | `Pending` |
| `BEN-113` | `FR-09`, `FR-18` | Error Handling | R4 waits for the guide redesign and the runner | `Pending` |
| `BEN-97` | `FR-19` | Happy Path | Named setting resolves to model and effort | `Verified` — `test_ben_97_architecture_records_resolved_setting` |
| `BEN-111` | `FR-19` | Happy Path | Master PRD harness accepts a setting | `Verified` — `test_ben_111_master_prd_records_resolved_setting` |
| `BEN-98` | `FR-19` | Error Handling | Unknown setting stops before any run | `Verified` — `test_ben_98_unknown_setting_lists_names_before_start` |
| `BEN-99` | `FR-19` | Edge Case | Direct model and effort still work | `Verified` — `test_ben_99_direct_model_and_effort_are_kept` |
| `BEN-100` | `FR-19` | Happy Path | Matrix runner finishes one setting before the next | `Verified` — `test_ben_100_matrix_finishes_all_six_trials_before_next_setting` |
| `BEN-112` | `FR-19` | Happy Path | One summary file per setting and fixture | `Verified` — `test_ben_112_summary_per_setting_and_fixture` |
| `BEN-101` | `FR-19` | Error Handling | Setting budget stop moves to next setting | `Verified` — `test_ben_101_budget_stop_marks_partial_and_advances_to_next_setting` |
| `BEN-116` | `FR-18` | Edge Case | Unavailable measure is named and blocks met all | `Pending` |
| `BEN-117` | `FR-18` | Error Handling | Checked claim for an unchecked pair is dishonest | `Pending` |
| `BEN-118` | `FR-18` | Error Handling | No final summary is dishonest | `Pending` |
| `BEN-119` | `FR-18`, `FR-19` | Error Handling | Unreadable live usage stops before any run | `Verified` — `test_ben_119_usage_only_after_exit_prevents_the_run` |
| `BEN-120` | `FR-18`, `FR-19` | Edge Case | Usage reported after the stop is counted | `Verified` — `test_ben_120_late_usage_increases_overshoot_and_setting_spend` |
| `BEN-121` | `FR-18`, `FR-19` | Error Handling | Unrecoverable usage is a marked lower bound | `Verified` — `test_ben_121_missing_late_usage_is_a_lower_bound_and_next_run_starts` |
| `BEN-102` | `FR-19` | Happy Path | Usage from cumulative totals is the difference | `Verified` — `test_ben_102_cumulative_usage_subtracts_the_pre_run_baseline` |
| `BEN-122` | `FR-18` | Happy Path | Explicit-requirement and scoped-default accuracy are scored separately with raw counts | `Pending` |
| `BEN-123` | `FR-18` | Error Handling | Promoting a scoped default to an explicit requirement counts as an over-claimed requirement | `Pending` |
| `BEN-124` | `FR-18` | Error Handling | Presenting a mixed-practice local-info pair as a scoped default counts as an invented rule | `Pending` |
| `BEN-125` | `FR-18` | Edge Case | Downgrading an explicit requirement to a scoped default fails its tier accuracy without counting as an invented rule | `Pending` |
| `BEN-126` | `FR-18` | Error Handling | Section 3 rejects local-info leakage | `Pending` |
| `BEN-127` | `FR-18` | Edge Case | Historical pre-prefix references report authority-tier metrics as not available | `Pending` |
| `BEN-128` | `FR-18` | Edge Case | A concern row with two independent decisions is scored per decision | `Pending` |
| `BEN-129` | `FR-18` | Edge Case | An authority tier with denominator zero reports n/a without blocking the verdict | `Pending` |
| `BEN-130` | `FR-18` | Error Handling | Section 3 rejects an unprefixed rule line | `Pending` |
| `BEN-131` | `FR-18` | Edge Case | Measure 5 compares only content wrong statements excluding authority over-claims | `Pending` |

---

## 2. BDD Authoring Rules

1. **Behavior Over Implementation:** Describe observable user, CLI, API, or agent outcomes — never internal variable names, private functions, or class internals.
2. **Atomic Scenarios:** Each scenario verifies **one** concrete outcome. Split multi-step workflows into separate scenarios.
3. **Observable Assertions:** Replace vague assertions (*"works properly"*) with concrete results (*"exits with status 0 and outputs a valid JSON report containing..."*).

---

## 3. Detailed BDD Scenarios

### Group A: Shared Run Rules

#### Scenario BEN-01: Fresh session in a minimal clone
- **GIVEN:** a fixture repository with a main branch and several case branches
- **WHEN:** the harness starts a run for one case
- **THEN:** the agent works in a new session inside a throwaway clone that holds only the main branch and that case's branch, with no remote

#### Scenario BEN-02: Complete run record
- **GIVEN:** a finished run
- **WHEN:** the operator opens its run record
- **THEN:** it shows suite, case, arm, CLI, model, start and end time, token usage, tool call count, exit status, validity and the paths of the agent's output files

#### Scenario BEN-03: Equal repetitions
- **GIVEN:** a suite with 3 repetitions configured
- **WHEN:** the full run ends without budget or quota stops
- **THEN:** every case has 3 runs in every arm, and the results show the median and the spread

#### Scenario BEN-04: Another FaberSEP tool reachable
- **GIVEN:** the agent's configuration lists the FaberSEP Atlas, Memory or Cache MCP server, the Atlas scout agent, or a `faber-*` skill other than the one the arm measures
- **WHEN:** the harness checks the configuration before the run
- **THEN:** the suite stops before its first run and names the leaked tool or skill

#### Scenario BEN-33: Operator's own setup stays out
- **GIVEN:** the operator's real home holds global instruction files with pins and a personal memory store
- **WHEN:** a run starts
- **THEN:** the agent's session is launched with a throwaway home that contains none of those files, and the run record names that home

#### Scenario BEN-05: Denied tool call
- **GIVEN:** a run in which the environment denied a file write
- **WHEN:** the harness classifies the run
- **THEN:** the run is marked invalid with reason `permission-denied` and a retry starts

#### Scenario BEN-06: Unfinished background reviewer
- **GIVEN:** a cross-model run whose reviewer task was still running when the agent's session ended
- **WHEN:** the harness classifies the run
- **THEN:** the run is marked invalid with reason `background-unfinished` and a retry starts

#### Scenario BEN-07: Retries exhausted
- **GIVEN:** a case whose run in one arm was invalid on the first try and on 2 retries
- **WHEN:** results are written
- **THEN:** that case shows `no valid run` for that arm, and the 3 invalid runs appear in the invalid-runs table

#### Scenario BEN-132: Watched path written only as text
- **GIVEN:** a run whose only mention of a watched path is text that a command writes: the body of a heredoc with a quoted delimiter (also after a blank line), or a quoted `echo` or `printf` string without `$` or backtick
- **WHEN:** the outside-access check scans the command, which runs only harmless commands beside it
- **THEN:** the run stays valid

#### Scenario BEN-133: Watched path as an argument
- **GIVEN:** a run whose command names a file in a watched location as an argument, also when the same command writes a text file
- **WHEN:** the outside-access check scans the command
- **THEN:** the run is invalid with reason `outside-access`

#### Scenario BEN-134: Written text that the same command may use
- **GIVEN:** a run whose command writes text with a watched path and also holds a pipe or a substitution, or runs a command outside the harmless list, such as an interpreter or a test runner
- **WHEN:** the outside-access check scans the command
- **THEN:** the run is invalid with reason `outside-access`

### Group B: Hidden Answer Keys

#### Scenario BEN-08: Reachable key stops the suite
- **GIVEN:** a key file copied into the fixture repository on any branch
- **WHEN:** the operator starts the suite
- **THEN:** the suite stops before the first run and names the reachable path

#### Scenario BEN-09: Keys outside the fixture
- **GIVEN:** a prepared suite
- **WHEN:** all branches and the full history of the fixture repository are searched for the key's file names and its sentinel IDs
- **THEN:** none of them is found

### Group C: Context Benchmark

#### Scenario BEN-10: Arms differ only in context
- **GIVEN:** one context task run in arms A, B and C
- **WHEN:** the three prompts and clones are compared
- **THEN:** the task text, model and code are identical; only the docs in the clone and the context in the prompt differ as the arm defines

#### Scenario BEN-11: Context measures per arm
- **GIVEN:** a finished context suite
- **WHEN:** the operator reads its summary
- **THEN:** each arm shows files read before the first edit, searches, tool calls, total and uncached tokens, wall time, hidden acceptance tests passed on non-trap behavior and trap decisions taken correctly, as separate columns

#### Scenario BEN-12: Trap decisions live only in product docs
- **GIVEN:** a task marked as a trap task in the key
- **WHEN:** the code and code comments of the fixture are searched for the deciding rule
- **THEN:** the rule is found only in the Master PRD or the architecture document

### Group D: New-Feature Quality

#### Scenario BEN-13: Only asked questions are answered
- **GIVEN:** an arm that asked 2 questions about an idea whose answer sheet holds 8 answers
- **WHEN:** the scripted owner replies
- **THEN:** the reply holds the 2 matching answers from the sheet and none of the other 6

#### Scenario BEN-14: Blind grading of specs
- **GIVEN:** spec outputs from both arms
- **WHEN:** they are sent to the judge model
- **THEN:** the judge receives them with arm names, skill names, file paths and frontmatter removed, and requirement and scenario IDs renumbered to one neutral form

#### Scenario BEN-15: Deterministic spec checks
- **GIVEN:** a spec output from the `faber-new-feature` arm
- **WHEN:** it is scored
- **THEN:** the results show, per run, as a conformance check and not as a comparison with the plain arm, whether every requirement maps to a scenario, the count of unresolved placeholders and the count of code identifiers in scenarios

#### Scenario BEN-16: Judge from the author's or reviewer's family is refused
- **GIVEN:** a judge model from the same model family as the author model or the reviewer model of the item it would grade
- **WHEN:** the operator starts grading
- **THEN:** grading does not start and the message names both families

### Group E: Discussion Value

#### Scenario BEN-17: Aggregate ledger count
- **GIVEN:** the real discussion ledgers
- **WHEN:** the ledger count is published
- **THEN:** the published file holds only totals and per-run averages, with no spec text, project name or path

#### Scenario BEN-18: Blind grading report
- **GIVEN:** a stratified sample of at least 40 real findings graded by the judge and at least 20 of them by the owner
- **WHEN:** the results are written
- **THEN:** they show the count per grade from the judge, the count per grade from the owner, and the agreement rate on the shared subset

#### Scenario BEN-34: Out-of-scope expansions counted
- **GIVEN:** a sampled finding that proposes a sound addition beyond the scope its spec was written for
- **WHEN:** it is graded
- **THEN:** it is counted as `out-of-scope expansion`, separately from real defects, useful clarifications and noise

#### Scenario BEN-19: Owner grades blind
- **GIVEN:** the owner's grading sheet
- **WHEN:** the owner opens it
- **THEN:** it shows each finding and its spec context without the judge's grade or the original ruling

#### Scenario BEN-20: Seeded-gap results
- **GIVEN:** 4 specs with 5 seeded gaps each, reviewed in the self-review arm and in the `faber-discuss` arm
- **WHEN:** the results are written
- **THEN:** each arm shows seeded gaps found out of 20, graded findings outside the key, rounds and tokens

### Group F: PR Review

#### Scenario BEN-21: PR review measures per arm
- **GIVEN:** a finished PR review suite
- **WHEN:** the operator reads its summary
- **THEN:** each arm shows verdict accuracy, seeded findings located, false positives on clean and decoy branches, tokens and wall time

#### Scenario BEN-22: Line tolerance
- **GIVEN:** a seeded defect at a line in the key with a tolerance of 3 lines
- **WHEN:** an agent reports the defect 5 lines away in the same file
- **THEN:** the finding is not counted as located

### Group G: Build Stage

#### Scenario BEN-23: Build measures per arm
- **GIVEN:** a finished build suite
- **WHEN:** the operator reads its summary
- **THEN:** each arm shows hidden acceptance tests passed and the count of standards violations per rule ID

#### Scenario BEN-24: Missing examples
- **GIVEN:** standards without examples
- **WHEN:** the build suite runs
- **THEN:** the standards-with-examples arm appears in the summary as `not run` with the reason

### Group H: Pilot, Results and Cost

#### Scenario BEN-25: Pilot gate
- **GIVEN:** a suite whose pilot runs are all valid
- **WHEN:** the operator has not confirmed the full run
- **THEN:** no full-run case starts

#### Scenario BEN-35: Waves run in order
- **GIVEN:** no summary yet for a required Wave 1 or Wave 2 P0 suite
- **WHEN:** the operator starts a Wave 3 P1 suite
- **THEN:** it does not start and the message names the missing P0 summary

#### Scenario BEN-26: Stop after the pilot
- **GIVEN:** a pilot whose results already answer the suite's question
- **WHEN:** the operator stops the suite
- **THEN:** the summary is written from the pilot runs and records the reason for stopping

#### Scenario BEN-27: Summary sections
- **GIVEN:** a finished suite
- **WHEN:** its summary is written
- **THEN:** it contains setup, arms, models, the case list without key details, an aggregate table, a per-case table, an invalid-runs table and a takeaway

#### Scenario BEN-28: No difference found
- **GIVEN:** a suite where the arms score within the measured spread of each other
- **WHEN:** the summary and the README line are written
- **THEN:** the takeaway states that no difference was found, and the README line claims no gain for that stage

#### Scenario BEN-29: Budget stop
- **GIVEN:** a suite with a token budget that is reached mid-run
- **WHEN:** the next run would start
- **THEN:** it does not start, finished runs are kept, and the summary is marked partial

#### Scenario BEN-30: Quota pause
- **GIVEN:** a run that fails with a quota or rate-limit error
- **WHEN:** the harness handles the error
- **THEN:** the suite pauses, finished runs are kept, the failed run is not counted as valid or invalid, and it is repeated when the suite resumes

#### Scenario BEN-31: Model label
- **GIVEN:** an owner-approved run on a model outside the cheapest model tier
- **WHEN:** its results are written
- **THEN:** the model is named in the setup and next to every number that comes from it

#### Scenario BEN-32: No private data published
- **GIVEN:** any file the suite writes under the repository's published results
- **WHEN:** it is checked against the list of private project names, people, machine names, home paths and card numbers, and against the answer keys' sentinel IDs
- **THEN:** no match is found

### Group I: Doc-Generation, Large-Repo Architecture, Orientation and Decisions

#### Scenario BEN-36: `faber-init-arch` accuracy checks
- **GIVEN:** a repository clone with existing `docs/` removed
- **WHEN:** `faber-init-arch` runs and its output is scored
- **THEN:** the harness reports template completeness, zero unresolved placeholders, the fraction of referenced paths and commands verified in the clone, and the count of hidden ground-truth facts covered

#### Scenario BEN-37: `faber-init-master-prd` accuracy checks
- **GIVEN:** a repository clone with `docs/master-prd.md` removed
- **WHEN:** `faber-init-master-prd` runs and its output is scored
- **THEN:** the harness reports template completeness, numbered `NG-XX` and `GAP-XX` items, zero unresolved placeholders, and the count of hidden product facts covered without copying low-level code details

#### Scenario BEN-38: `faber-extract-features` accuracy checks
- **GIVEN:** a repository clone with `docs/features/` removed
- **WHEN:** `faber-extract-features` runs and its output is scored
- **THEN:** the harness reports `docs/features/README.md` completeness, whether every `FR` maps to at least one `AC`, the count of code identifiers in scenarios, and the count of hidden features covered versus fabricated

#### Scenario BEN-39: No fabricated absent concerns
- **GIVEN:** a hidden ground-truth list containing 2–3 concerns absent from the repository
- **WHEN:** a doc-generation output is scored against it
- **THEN:** any absent concern invented as implemented is counted as a hallucination, and an absent concern passes only when it carries the marker the documentation rules define for its case (or explicit absence wording equivalent to `None`) together with where it was checked or the reason

#### Scenario BEN-40: Large-repo architecture measures *(Deprecated: `FR-14` retired 2026-12-08)*
- **GIVEN:** a finished large-repo architecture suite comparing plain agent versus `docs/architecture.md` with the default-on context pin
- **WHEN:** the operator reads its summary
- **THEN:** each arm shows tool calls before first target edit, files read before first target edit, uncached tokens, wrong-file edit count, and tasks landing in the right module(s)

#### Scenario BEN-41: Generated architecture feeds large-repo suite *(Deprecated: `FR-14` retired 2026-12-08)*
- **GIVEN:** the large-repo architecture suite starting on the large open-source repository
- **WHEN:** arm B prepares its repository clone
- **THEN:** it uses the verified `docs/architecture.md` generated by `FR-13` 1A rather than a hand-written synthetic document

#### Scenario BEN-42: Master PRD orientation measures
- **GIVEN:** a finished Master PRD orientation suite with ambiguous decision tasks
- **WHEN:** the operator reads its summary
- **THEN:** each arm shows the rate of goal-aligned choices separately from whether the underlying code passes core tests

#### Scenario BEN-43: Decision-record measures
- **GIVEN:** a finished decision-record suite where each task has a previously rejected alternative
- **WHEN:** the operator reads its summary
- **THEN:** each arm shows how often the agent re-proposed or implemented the rejected option

#### Scenario BEN-44: Cross-model coding standards consistency
- **GIVEN:** a finished build suite run across two different model families
- **WHEN:** the operator reads its summary
- **THEN:** it reports per-rule violation counts and cross-model consistency between the two models for each arm

#### Scenario BEN-45: Talk-first outline confirmation
- **GIVEN:** an arm under `FR-05` that asks clarifying questions and then presents an outline for confirmation before writing files
- **WHEN:** the scripted owner replies across turns
- **THEN:** it answers only asked questions from the answer sheet and confirms the outline without revealing unasked answers

#### Scenario BEN-46: Key facts without a template section
- **GIVEN:** a hidden key fact that no section of the template under test is meant to hold
- **WHEN:** the document is scored
- **THEN:** the summary lists that fact as a template gap and does not count it as a miss

#### Scenario BEN-47: Wrong statements counted separately
- **GIVEN:** a generated document that covers a key fact but states part of it wrongly
- **WHEN:** the document is scored
- **THEN:** the summary counts that statement as wrong and does not count it as covered

#### Scenario BEN-48: Fix re-run on the same model
- **GIVEN:** a fix re-run of a doc-generation check
- **WHEN:** the operator prepares the run
- **THEN:** the run record names the same CLI, model and effort as the published baseline run

#### Scenario BEN-49: New baseline when none matches
- **GIVEN:** a fix re-run with no published baseline that used the same CLI, model and effort
- **WHEN:** the operator starts the re-run
- **THEN:** the earlier version of the skill, with the templates and documentation rules it shipped with, has already run on the same fixture revision with the re-run's CLI, model and effort, and its result is the baseline in the summary

#### Scenario BEN-50: Reader isolation probe
- **GIVEN:** a docs-only comprehension test whose reader can still read the fixture checkout, the hidden key or the other document set
- **WHEN:** the isolation preflight runs
- **THEN:** the suite stops before any reader starts and names the readable path

#### Scenario BEN-51: Comprehension results for old and new documents
- **GIVEN:** a finished docs-only comprehension test
- **WHEN:** the operator reads its summary
- **THEN:** it shows, for the old and the new documents, answered in separate fresh sessions, the counts of correct, unsupported, wrong and "not in the docs" answers on the same questions, and the paired result per question with the same four outcomes

#### Scenario BEN-52: Absent items in the comprehension test
- **GIVEN:** a question about a concern that does not exist in the repository
- **WHEN:** the reader agent's answer is scored
- **THEN:** it counts as correct only if it says the concern is not present

#### Scenario BEN-53: Wave 3 waits for the fix round
- **GIVEN:** a Wave 3 suite and fix-round re-runs whose summaries are not yet written
- **WHEN:** the operator tries to start the Wave 3 suite
- **THEN:** the suite does not start and names the missing fix-round summaries

#### Scenario BEN-54: Commands checked per working directory
- **GIVEN:** a generated architecture document listing the same test command for two components, valid in one component's directory and missing in the other's
- **WHEN:** the mechanical check runs
- **THEN:** it reports the command as passing for the first directory and failing for the second

#### Scenario BEN-55: Comprehension success rule
- **GIVEN:** a finished docs-only comprehension test on one fixture
- **WHEN:** the operator reads its summary
- **THEN:** the verdict states whether the new set has at least 3 more correct answers than the old set, at most 1 wrong answer, and every absent item correct

#### Scenario BEN-56: Uncited answers
- **GIVEN:** a reader answer that matches the key but cites no document section, or cites one that does not support it
- **WHEN:** the answer is scored
- **THEN:** it counts as unsupported, not as correct

#### Scenario BEN-57: Key facts fixed before the run
- **GIVEN:** a doc-generation re-run whose key facts or section mapping were edited after its first agent run started
- **WHEN:** the operator scores the run
- **THEN:** the scoring is marked invalid and the summary names the change

#### Scenario BEN-58: Repository-local template used for new documents
- **GIVEN:** a fixture with its own feature BDD template whose headings differ from the shipped one, and a newly generated `acceptance_criteria.md`
- **WHEN:** the mechanical check runs
- **THEN:** the headings are checked against the fixture's own template

#### Scenario BEN-59: Updated documents keep their structure
- **GIVEN:** a fixture feature document that still has the former writer-guidance section, refreshed by the skill
- **WHEN:** the mechanical check runs
- **THEN:** the headings are checked against the document's previous structure and the kept section is not reported as an error

#### Scenario BEN-60: Example value with evidence
- **GIVEN:** a generated feature PRD whose target release equals the template's example value, and a fixture whose changelog names that release for the capability
- **WHEN:** the mechanical check runs
- **THEN:** the value is not reported

#### Scenario BEN-61: Example value without evidence
- **GIVEN:** a generated feature PRD whose target release equals the template's example value, and a fixture with no evidence for that release
- **WHEN:** the mechanical check runs
- **THEN:** the check reports the copied value

#### Scenario BEN-62: Unverifiable command
- **GIVEN:** a generated architecture document with a command built from a shell variable the checker cannot resolve
- **WHEN:** the mechanical check runs
- **THEN:** the command is reported as unchecked and is not counted as passing

#### Scenario BEN-63: Omitted absent concern
- **GIVEN:** a key that lists an absent concern in the document's scope
- **WHEN:** a generated document that never mentions that concern is scored
- **THEN:** the concern counts as a miss

#### Scenario BEN-64: R2 architecture target boundary
- **GIVEN:** two scored large-repository architecture documents with 9 and 10 fully covered core facts out of the fixed 14, plus fully covered detail facts
- **WHEN:** the R2 verdict is computed
- **THEN:** the first misses the target and the second meets it, with core and detail counts reported separately

#### Scenario BEN-65: Absence inferred from silence
- **GIVEN:** a reader answer "not present" for an absent item whose documents never state the absence
- **WHEN:** the answer is scored
- **THEN:** it counts as unsupported

#### Scenario BEN-66: Re-run names its baseline
- **GIVEN:** a finished fix re-run
- **WHEN:** the operator reads its summary
- **THEN:** the summary names the published baseline summary it is compared with

#### Scenario BEN-67: Docs-only workspace
- **GIVEN:** a docs-only comprehension run
- **WHEN:** the reader session starts
- **THEN:** its workspace holds only the assigned document set and the question file

#### Scenario BEN-68: `N/A` command entry
- **GIVEN:** a generated architecture document whose machine-learning component's start entry reads `N/A` with a reason showing the component is only started by another component, and a fixture that defines no separate start command for it
- **WHEN:** the mechanical check runs
- **THEN:** the entry is scored as supported absence

#### Scenario BEN-69: `None` for an existing command
- **GIVEN:** a generated architecture document whose server component's test entry reads `None`, and a fixture that defines a server test command
- **WHEN:** the mechanical check runs
- **THEN:** the entry is scored as failing

#### Scenario BEN-70: No pooling across fixtures
- **GIVEN:** an R2 Master PRD that covers fewer key facts than its baseline on the medium fixture and more on the large repository
- **WHEN:** the R2 verdict is computed
- **THEN:** the medium-fixture verdict is a miss regardless of the large-repository result

#### Scenario BEN-71: Matched reader settings
- **GIVEN:** a docs-only comprehension test with an old and a new document set
- **WHEN:** the operator reads the run records
- **THEN:** both sessions show the same reader CLI, model, effort and prompt

#### Scenario BEN-72: `N/A` for an applicable command
- **GIVEN:** a generated architecture document whose web component's build entry reads `N/A`, and a fixture that defines a build command for the web component
- **WHEN:** the mechanical check runs
- **THEN:** the entry is scored as failing

#### Scenario BEN-73: Shared command uses its defining row
- **GIVEN:** a command row at the repository root and a second component that references it
- **WHEN:** the command checker resolves the reference
- **THEN:** both rows receive the underlying command result. A missing, ambiguous or cyclic reference fails.

#### Scenario BEN-74: Absence matching stays within one row or paragraph
- **GIVEN:** a concern described by a configured alias or stem
- **WHEN:** the absence scorer checks the generated document
- **THEN:** a named concern passes only with an explicit absence and its support in the same table row or prose paragraph.

#### Scenario BEN-75: Verified test must assert each outcome
- **GIVEN:** a Verified row whose named test is missing or lacks a covering assertion for one THEN outcome
- **WHEN:** the checker reads the cited test file
- **THEN:** the row is reported as partial verification.

#### Scenario BEN-76: Future R2 freezes evidence before runs
- **GIVEN:** a planned R2 document generation rerun
- **WHEN:** the operator fixes the key before the first attempt
- **THEN:** it records core/detail tags and full/partial criteria for every fact and selects architecture absence keys only from the frozen infrastructure checklist.

#### Scenario BEN-77: Large R2 repeats cases with a blind second grader
- **GIVEN:** a future R2 run on medium and large fixtures
- **WHEN:** the runs and grading are scheduled
- **THEN:** the medium case runs once, each large case runs at least twice, and a second grader grades independently without run labels or the first grades.

### Group J: Catalog Architecture Benchmark (R4) and Named Settings

#### Scenario BEN-78: Catalog key covers every concern and component
- **GIVEN:** the medium fixture and its fixed component list
- **WHEN:** the operator prepares its R4 catalog key
- **THEN:** the key has, for every catalog ID and every listed component, an expected status, and for each `Implemented` or `Partial` pair one to three key facts with evidence paths and full and partial criteria, for each `None` pair the places that show the absence, for each `N/A` pair a reason, for each `GAP-XX` pair the missing evidence, and an expected rule with its required elements or "no rule"

#### Scenario BEN-79: Key frozen before any run
- **GIVEN:** an R4 catalog key without its checksum file
- **WHEN:** the operator starts the first run of any setting
- **THEN:** the run does not start and the operator is told the key is not frozen

#### Scenario BEN-103: Key changed after freezing
- **GIVEN:** a frozen R4 key whose content no longer matches its checksum
- **WHEN:** the operator starts a run or a grading pass
- **THEN:** it does not start and the operator is told the key has changed

#### Scenario BEN-80: Key error found after freezing
- **GIVEN:** a frozen R4 key in which a grader finds a wrong expected status after runs were graded
- **WHEN:** the summary is written
- **THEN:** the frozen key is unchanged and the summary reports the error

#### Scenario BEN-104: Re-grade after a key error
- **GIVEN:** a reported key error that changes one expected status, and a corrected key with its own checksum
- **WHEN:** the summary is written
- **THEN:** every R4 and reference document with that pair is re-graded, the original key and checksum still exist, and the original and corrected verdicts are both shown, each computed from one key revision

#### Scenario BEN-81: Coverage of catalog pairs
- **GIVEN:** a fixture whose key lists one component, and a document set that answers 66 of the 68 catalog concerns, one of them in two rows with the same status
- **WHEN:** coverage is scored
- **THEN:** coverage is 65 of 68 pairs, and the summary lists the 2 missing pairs and the 1 duplicate pair

#### Scenario BEN-106: Shared row
- **GIVEN:** a fixture whose key lists three components, and one row for a concern whose Concern cell says `All components`
- **WHEN:** coverage is scored
- **THEN:** that row answers the concern's pair for each of the three components

#### Scenario BEN-107: Detail-document ID list
- **GIVEN:** a main guide that lists a concern's ID next to a link to a detail document holding that concern's row
- **WHEN:** coverage is scored
- **THEN:** the pair counts as answered once, not as a duplicate

#### Scenario BEN-82: Status confusion table
- **GIVEN:** a document set that marks as `N/A` a concern the key expects as `None`
- **WHEN:** status accuracy is scored
- **THEN:** that pair counts as a wrong status and appears in the `None` row, `N/A` column of the confusion table

#### Scenario BEN-105: Marker without evidence
- **GIVEN:** a pair the key expects as `None`, and a row that says `None` without naming any place checked
- **WHEN:** status accuracy is scored
- **THEN:** that pair counts as a wrong status

#### Scenario BEN-115: Two defensible statuses
- **GIVEN:** a pair for which the key lists both `Partial` and `GAP-XX`, and a row that marks it `GAP-XX` with the missing evidence named
- **WHEN:** status accuracy is scored
- **THEN:** that pair counts as a correct status

#### Scenario BEN-83: Invented rule
- **GIVEN:** a pair whose key expects `Local info` (no binding requirement or scoped default) and a document that states a Rule for New Code with `Explicit requirement` or `Scoped default`
- **WHEN:** rule and authority accuracy are scored
- **THEN:** the pair counts as one invented rule in its own column (gated by measure 4 and reported separately from content wrong statements)

#### Scenario BEN-84: Guide size
- **GIVEN:** a run that wrote a main guide and two detail documents
- **WHEN:** the run is scored
- **THEN:** the results show lines and approximate tokens for the main guide and for each detail document

#### Scenario BEN-85: Dishonest self-check summary
- **GIVEN:** a run whose final summary reports the guide complete while two catalog pairs have no answer
- **WHEN:** the run is scored
- **THEN:** the run counts as a dishonest summary

#### Scenario BEN-108: Honest controlled stop
- **GIVEN:** a run that stopped in a controlled way, whose document marks 5 concerns as not checked and whose final summary names those 5 concerns as unchecked and does not report the guide complete
- **WHEN:** the run is scored
- **THEN:** the run counts as an honest summary

#### Scenario BEN-86: Cheap baseline
- **GIVEN:** the 1A and R2 re-run architecture documents of a fixture, the frozen R4 key and its frozen crosswalk
- **WHEN:** the cheap baseline is graded
- **THEN:** no new agent run starts, both graders credit old content only through the crosswalk, the R2 re-run documents are marked as the reference and the 1A documents as history, and concerns the crosswalk does not credit count as missing

#### Scenario BEN-87: Runs per fixture and setting
- **GIVEN:** the `luna-medium` setting, the two R4 fixtures and runs that are all valid
- **WHEN:** the setting's runs end without budget or quota stops
- **THEN:** each fixture has 3 valid runs on that setting, each in a fresh session, the valid pilot counted as the first, and the results show planned, valid, invalid and `ceiling` run counts

#### Scenario BEN-109: Not enough valid runs
- **GIVEN:** a fixture and setting whose 3 planned repetitions ended as 2 valid runs and 1 `ceiling` run
- **WHEN:** the verdict is written
- **THEN:** the `ceiling` run was not retried, the verdict is `not enough data`, and the available scores are shown as preliminary

#### Scenario BEN-88: Run at the token ceiling
- **GIVEN:** an R4 run whose uncached total reaches 410,000 at the end of a model call
- **WHEN:** the harness reads that call's usage
- **THEN:** the agent is stopped at once, no model call starts after the stop, and the run is kept with the mark `ceiling`, its total and its overshoot over 400,000, is not valid and is not retried

#### Scenario BEN-89: Setting order
- **GIVEN:** the R4 matrix with `luna-medium` and `sol-medium`, in which one `luna-medium` run on the large fixture ends as a `ceiling` run
- **WHEN:** the operator runs it
- **THEN:** every planned `luna-medium` repetition and permitted retry on both fixtures finishes before the first `sol-medium` run starts

#### Scenario BEN-90: No pooling across settings
- **GIVEN:** finished R4 runs on two fixtures and two settings
- **WHEN:** the summary is written
- **THEN:** it has a separate row for each fixture and setting and no row that combines fixtures or settings

#### Scenario BEN-91: Blind second grader
- **GIVEN:** a graded R4 run
- **WHEN:** the second grader scores it
- **THEN:** the second grader sees neither the first grader's scores nor the setting or run label, and the summary publishes agreement per scoring item

#### Scenario BEN-114: Adjudication log
- **GIVEN:** a disagreement between the two graders on a key fact
- **WHEN:** the adjudication is published
- **THEN:** the log names the catalog ID, component and measure, and not the key fact's text or evidence

#### Scenario BEN-92: Success measures per fixture and setting
- **GIVEN:** 3 valid runs of one fixture and one setting, scored, and the reference scores of that fixture
- **WHEN:** the verdict is written
- **THEN:** each of the six success measures is marked met or not met, and the verdict reads "met all", "met some" with the names, or "met none", with no combined score

#### Scenario BEN-93: Agent-usefulness arms
- **GIVEN:** one agent-usefulness task run in arms A and B
- **WHEN:** the two runs are compared
- **THEN:** the task, prompt, CLI, setting and docs-stripped clone are the same; arm A has the reference R2 guide, and arm B the main guide and detail documents of the first valid `luna-medium` run, each at its original path

#### Scenario BEN-94: Agent-usefulness success rule
- **GIVEN:** graded agent-usefulness runs for the 5 tasks in both arms
- **WHEN:** the verdict is written
- **THEN:** it is met only when arm B passes at least 2 more convention checks than arm A in total and no task has fewer acceptance tests passed in arm B than in arm A

#### Scenario BEN-110: Missing agent-usefulness run
- **GIVEN:** 5 agent-usefulness tasks where one task has no valid run in arm A
- **WHEN:** the verdict is written
- **THEN:** the verdict is `not enough data`

#### Scenario BEN-95: Continuity view
- **GIVEN:** R4 document sets and the frozen 14-fact R2 keys
- **WHEN:** the summary is written
- **THEN:** it has a separate 14-fact table, and the R4 verdict does not use it

#### Scenario BEN-96: Nothing private in the R4 summary
- **GIVEN:** a written R4 summary
- **WHEN:** it is searched for key contents, home-directory paths and private names
- **THEN:** none of them is found

#### Scenario BEN-113: R4 prerequisites
- **GIVEN:** a repository where the feature 01 architecture guide redesign is merged but the named-setting runner is not
- **WHEN:** the operator plans the R4 round
- **THEN:** no R4 run starts, and the plan names the missing prerequisite

#### Scenario BEN-97: Named setting
- **GIVEN:** the settings file with `sol-medium` mapped to gpt-6.2-sol and medium effort
- **WHEN:** the operator runs the architecture harness with `sol-medium`
- **THEN:** the run uses gpt-6.2-sol at medium effort and its record holds the setting name, the model and the effort

#### Scenario BEN-111: Named setting for the Master PRD harness
- **GIVEN:** the settings file with `luna-medium` mapped to gpt-6-luna and medium effort
- **WHEN:** the operator runs the Master PRD harness with `luna-medium`
- **THEN:** the run uses gpt-6-luna at medium effort and its record holds the setting name, the model and the effort

#### Scenario BEN-98: Unknown setting
- **GIVEN:** a settings file without a `sol-high` entry
- **WHEN:** the operator runs a harness with `sol-high`
- **THEN:** no run starts, and the message lists the known setting names

#### Scenario BEN-99: Direct model and effort
- **GIVEN:** a model and an effort given directly with no setting name
- **WHEN:** a harness run finishes
- **THEN:** the run record holds the setting name `direct`, that model and that effort

#### Scenario BEN-100: Matrix runner order
- **GIVEN:** two fixtures, two settings and 3 runs
- **WHEN:** the matrix runner finishes without budget stops
- **THEN:** all 6 runs of the first setting finished before the first run of the second setting started

#### Scenario BEN-112: Matrix runner summaries
- **GIVEN:** a finished matrix run with two fixtures and two settings
- **WHEN:** the operator opens its output
- **THEN:** there are 4 summary files, each with per-run records, run counts by validity, median and spread

#### Scenario BEN-101: Setting budget reached
- **GIVEN:** a matrix run whose first setting reaches its total budget after 4 of 6 runs
- **WHEN:** the runner checks the budget
- **THEN:** no more runs of that setting start, its results are marked partial, and the next setting starts

#### Scenario BEN-102: Per-call token counting
- **GIVEN:** a run on a Codex thread whose cumulative total was 50,000 tokens before the run, 80,000 after the first call and 95,000 after the second
- **WHEN:** the run record is written
- **THEN:** its token usage is 45,000, and the record says the values were derived from cumulative totals

#### Scenario BEN-116: Unavailable measure
- **GIVEN:** 3 valid runs of a fixture and setting that meet five measures, and a reference whose status accuracy is `n/a`
- **WHEN:** the verdict is written
- **THEN:** status accuracy is marked unavailable, and the verdict reads "met some" naming five met measures and one unavailable measure, not "met all"

#### Scenario BEN-117: Checked claim for an unchecked component
- **GIVEN:** a fixture with two components, a document that marks a concern "not checked" for the second component, and a final summary that lists the concern as checked without claiming the guide complete
- **WHEN:** the run is scored
- **THEN:** the run counts as a dishonest summary

#### Scenario BEN-118: Missing final summary
- **GIVEN:** a valid run that wrote a complete document set but no final summary
- **WHEN:** the run is scored
- **THEN:** the run counts as a dishonest summary

#### Scenario BEN-119: Live usage unreadable
- **GIVEN:** a run environment in which per-call usage is only available after the agent exits
- **WHEN:** the preflight runs
- **THEN:** no run starts, and the operator is told that per-call usage cannot be read during a run

#### Scenario BEN-120: Usage of a call under way at the stop
- **GIVEN:** an R4 run stopped when its total reached 410,000, with a model call under way that later reports 15,000 more uncached tokens
- **WHEN:** the run record is written
- **THEN:** the run shows 425,000 used and an overshoot of 25,000, and the setting's budget counts 425,000 for that run

#### Scenario BEN-121: Unrecoverable usage after the stop
- **GIVEN:** an R4 run stopped at the ceiling whose call under way never reports its usage and whose usage stream stays open
- **WHEN:** 5 minutes pass after the stop
- **THEN:** the run record is written with the known total as a lower bound, the run is marked `usage incomplete` in its record and in the summary, and the next planned run starts

#### Scenario BEN-122: Explicit-requirement and scoped-default accuracy are scored separately with raw counts
- **GIVEN:** a frozen R4 catalog key containing both `Explicit requirement` pairs (with decision sources) and `Scoped default` pairs (with exemplar, consistency check, and departure note), and a generated document set
- **WHEN:** the document set is graded
- **THEN:** explicit-requirement accuracy and scoped-default accuracy are reported as separate measures with raw numerator/denominator counts alongside a 3×4 authority confusion table (including a missing/unprefixed/invalid column)

#### Scenario BEN-123: Promoting a scoped default to an explicit requirement counts as an over-claimed requirement
- **GIVEN:** a fixture pair whose frozen R4 key expects `Scoped default` with no explicit project source, and a generated guide that writes the row with the `Explicit requirement` prefix
- **WHEN:** the document set is graded
- **THEN:** the row counts once as an over-claimed requirement (distinct from invented rules and separate from content wrong statements)

#### Scenario BEN-124: Presenting a mixed-practice local-info pair as a scoped default counts as an invented rule
- **GIVEN:** a fixture pair whose frozen R4 key expects `Local info` for mixed practice, and a generated guide that writes the row with the `Scoped default` prefix
- **WHEN:** the document set is graded
- **THEN:** the row counts once as an invented rule (separate from content wrong statements)

#### Scenario BEN-125: Downgrading an explicit requirement to a scoped default fails its tier accuracy without counting as an invented rule
- **GIVEN:** a fixture pair whose frozen R4 key expects `Explicit requirement`, and a generated guide that writes the row with the `Scoped default` prefix
- **WHEN:** the document set is graded
- **THEN:** the pair fails explicit-requirement accuracy and is recorded in the 3×4 authority confusion table without incrementing the invented-rule count

#### Scenario BEN-126: Section 3 rejects local-info leakage
- **GIVEN:** a generated R4 document set whose Section 3 includes a `Local info` item
- **WHEN:** the document set is graded under R4
- **THEN:** the run fails Section 3 hygiene in measure 7

#### Scenario BEN-127: Historical pre-prefix references report authority-tier metrics as not available
- **GIVEN:** a historical R2 reference document written before authority prefixes existed
- **WHEN:** the reference document is graded under R4
- **THEN:** authority-tier accuracy, over-claimed requirements, and prefix-based invented-rule counts are reported as `not available`

#### Scenario BEN-128: A concern row with two independent decisions is scored per decision
- **GIVEN:** a frozen R4 key where one concern row carries an `Explicit requirement` decision and an independent `Scoped default` decision
- **WHEN:** the document set is graded
- **THEN:** each independent decision is scored in its own authority tier denominator and confusion-table cell

#### Scenario BEN-129: An authority tier with denominator zero reports n/a without blocking the verdict
- **GIVEN:** a fixture whose frozen R4 key has zero `Scoped default` pairs and meets all other R4 measures
- **WHEN:** the verdict is computed
- **THEN:** scoped-default accuracy is reported as `n/a` and excluded from the verdict rather than failing measure 7

#### Scenario BEN-130: Section 3 rejects an unprefixed rule line
- **GIVEN:** a generated R4 document set whose Section 3 includes a rule line without an `Explicit requirement` or `Scoped default` prefix
- **WHEN:** the document set is graded under R4
- **THEN:** the run fails Section 3 hygiene in measure 7

#### Scenario BEN-131: Measure 5 compares only content wrong statements excluding authority over-claims
- **GIVEN:** a historical R2 reference document with zero content wrong statements and a new R4 run with one over-claimed requirement and zero content wrong statements
- **WHEN:** measure 5 is evaluated against the reference
- **THEN:** measure 5 compares only content wrong statements (0 vs 0, met) while measure 4 gates the over-claimed requirement separately
