---
id: feature.benchmark-suite.acceptance_criteria
type: acceptance_criteria
feature: benchmark-suite
status: draft
last_updated: 2026-12-06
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

#### Scenario BEN-35: P0 before P1
- **GIVEN:** no summary yet for one of the context, new-feature and discussion suites
- **WHEN:** the operator starts the PR review or build suite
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
- **GIVEN:** an owner-approved run on a model other than Antigravity Hydrogen medium or Codex Luna
- **WHEN:** its results are written
- **THEN:** the model is named in the setup and next to every number that comes from it

#### Scenario BEN-32: No private data published
- **GIVEN:** any file the suite writes under the repository's published results
- **WHEN:** it is checked against the list of private project names, people, machine names, home paths and card numbers, and against the answer keys' sentinel IDs
- **THEN:** no match is found
