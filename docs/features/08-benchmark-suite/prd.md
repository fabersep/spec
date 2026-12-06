---
id: feature.benchmark-suite.prd
type: prd
feature: benchmark-suite
status: draft
last_updated: 2026-12-06
---

# Benchmark Suite — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, functional requirements (`FR-01`–`FR-12`), boundaries and edge cases for a **benchmark suite** that measures, stage by stage, whether the spec-driven loop of FaberSEP Spec works correctly and whether it adds value over a plain agent (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`BEN-` prefix). Builds on the Phase 1 and Phase 2 PR review benchmarks (`bench/run_pr_review_bench.py`, `bench/results/`) and the real-use ledger count in [`bench/results/2026-12-06-discuss-ledgers`](../../../bench/results/2026-12-06-discuss-ledgers/SUMMARY.md).

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Shared run rules (fresh session, Atlas off, validity, hidden keys, repetitions)** | `bench-1` | `P0 (Must Have)` | Benchmark operator (maintainer or agent) | `In Progress` (context suite) |
| **Context benchmark: no docs vs docs in repo vs context packet** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `In Progress` (harness: `bench/context_bench.py`) |
| **`faber-new-feature` quality vs a plain spec prompt** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Planned` |
| **`faber-discuss` value: ledger count, blind grading, seeded-gap specs** | `bench-1` | `P0 (Must Have)` | Benchmark operator, owner (spot check) | `In Progress` (ledger count done) |
| **PR review with innocent-looking diffs (spec-only defects)** | `bench-1` | `P1 (Should Have)` | Benchmark operator | `Planned` |
| **Build stage with and without coding standards** | `bench-1` | `P1 (Should Have)` | Benchmark operator | `Planned` |
| **Published results and honest takeaway per stage** | `bench-1` | `P0 (Must Have)` | Readers of the repository | `Planned` |
| **Competitor arms (another spec kit, another review command)** | `bench-2` | `P2 (Nice to Have)` | Benchmark operator | `Planned` |

---

## 2. Problem Statement & Value

### 2.1 Problem
AI coding agents are stateless: each session starts without the project's purpose, decisions or structure, so the user re-sends context and the agent re-explores the repository. FaberSEP Spec answers this with a spec-driven loop: rules first, then the Master PRD and architecture as a ready context, then `faber-new-feature`, `faber-discuss`, coding standards and `faber-pr-review`. The claims behind that loop are not yet measured. The two PR review benchmarks so far showed no detection advantage, because they measured only the last step on repositories where a frontier agent finds the docs and the defects on its own.

### 2.2 Expected Outcome
For each stage of the loop, a reproducible measurement with two answers: **(A) does the stage work correctly** (it produces the expected result on cases with a hidden answer key) and **(B) does it add value** over a plain agent given the same task (better results, less exploration, or both), with an honest takeaway when it does not.

---

## 3. Explicit Non-Goals

- **NG-01:** No measurement of the `faber-pr-review-and-fix` fix loop in `bench-1`; the owner decides on it later.
- **NG-02:** No FaberSEP Atlas, Memory or Cache in any arm, and no `faber-*` skill beyond the one under test; each of those tools is measured by its own benchmark.
- **NG-03:** No frontier-model leaderboard and no frontier confirmation run in `bench-1`; runs use the cheapest model tier of the chosen CLI.
- **NG-04:** No publication of answer keys, private project specs, project names or any personal data.
- **NG-05:** No change to the behavior of any shipped skill; the suite observes skills as users run them.

---

## 4. Functional Requirements

### FR-01: Shared run rules
- Every run starts in a fresh agent session in a throwaway clone of the fixture repository that holds only the branches the case needs.
- Every run uses a throwaway home directory, so the operator's own instruction files, pins, memory and settings never reach the agent.
- No other FaberSEP tool is available in any arm: no FaberSEP Atlas (MCP server or scout agent), no FaberSEP Memory, no FaberSEP Cache, and no `faber-*` skill except the one the arm measures. The harness checks the agent's tool and skill configuration before the first run; any leak stops the suite before any run (like a reachable key), and the check is recorded.
- Every case runs in every arm the same number of times (default 3); results report the median and the spread.
- Each run record holds: suite, case, arm, CLI, model, start and end time, token usage, tool calls, exit status, validity and the agent's output files.

### FR-02: Run validity
- A run is **valid** only when the agent finished, no tool call was denied by the environment, and no background task was still running at the end.
- An invalid run is kept with its reason, retried up to 2 times, and counted separately in the results; it is never silently dropped or counted as a pass or a fail.
- A run that fails with a quota or rate-limit error is neither valid nor invalid: the suite pauses and the run is repeated when the suite resumes.

### FR-03: Hidden answer keys
- Answer keys (expected verdicts, expected findings, must-cover checklists, hidden acceptance tests, trap decisions) live outside every fixture repository, outside its git history and outside any branch.
- Before a suite starts, the harness confirms that no key file is reachable from the throwaway clone; if one is, the suite stops before any run.

### FR-04: Context benchmark
- Fixture: a medium-size repository (at least 60 files) with a Master PRD, an architecture document, feature specs and an agent rules file, kept as the shared FaberSEP benchmark fixture (`OQ-03`).
- Tasks: at least 6 change requests; in at least 4 of them the right decision is written only in the Master PRD or the architecture document (for example a non-goal, a money format, a data-retention rule, a module boundary) and nowhere near the code to change.
- Arms: **A** code only (docs and rules file removed); **B** docs and rules file in the repository as in a normal checkout (the CLI may load the rules file on its own), the agent is not pointed to the docs; **C** context packet: rules, Master PRD, architecture and the matching feature spec placed in the prompt.
- Measures: exploration before the first edit (files read, searches, tool calls), total and uncached tokens, wall time, hidden acceptance tests passed on non-trap behavior, and trap decisions taken correctly, reported as separate columns. Arm A cannot see the trap decisions by design; its trap column shows what an agent without docs decides, and its non-trap column shows its code-change result.

### FR-05: `faber-new-feature` quality
- Ideas: at least 6 one-line feature ideas on the context fixture.
- Arms: **A** a plain prompt asking for a PRD and acceptance criteria; **B** `faber-new-feature`. Both arms may ask questions; a scripted owner answers, in one follow-up turn, only the questions the arm actually asked, each from the same fixed answer sheet; a question the sheet does not cover gets "no preference, decide and record it".
- Scoring: a hidden must-cover checklist per idea (8 to 12 items: callers and permissions, failures, edge cases, stored state, interfaces, non-goals, alignment with the Master PRD), graded by a judge model from a family different from the author's, blind to the arm. Before judging, frontmatter is stripped, requirement and scenario IDs are renumbered to a neutral form, and headings are normalized; the summary states that layout can still hint at the arm. Deterministic checks (every requirement maps to a scenario, no unresolved placeholders, no code identifiers in scenarios) are reported for arm B only, as question (A) conformance, not as a head-to-head score.

### FR-06: `faber-discuss` value
- **Real use:** the aggregate ledger count is published (done: 27 runs, 479 findings).
- **Blind grading:** a sample of at least 40 real findings, stratified by severity, is graded *real defect / useful clarification / out-of-scope expansion / noise* by a judge model whose family differs from both the author's and the reviewer's of that finding's run, against the scope the spec was written for (an out-of-scope expansion is a sound idea that grows the work beyond that scope); the owner grades a subset of at least 20 without seeing the judge's grade; the results report both grades and their agreement. Only grades and counts are published.
- **Seeded gaps:** at least 4 specs, each with 5 seeded gaps listed in the hidden key. Arm **A** a fresh session of the default model reviews the spec in one pass with a plain review prompt; arm **B** `faber-discuss` with the default model as author and a reviewer of another family. A finding counts as hitting a seeded gap when the blind judge matches it to that gap's description in the key. Measures: seeded gaps found, findings outside the key (graded as in the blind grading), rounds, tokens.

### FR-07: PR review with innocent-looking diffs
- At least 6 new PR branches on the context fixture whose diffs look correct on their own; the defect is visible only against the base-commit spec or rules (a changed acceptance criterion, a rule loosened in an earlier commit, a behavior that contradicts a non-goal), plus at least 1 clean and 1 decoy branch.
- Arms: **A** plain review prompt; **B** `faber-pr-review` standalone.
- Measures: verdict accuracy, seeded findings located (file and line within the key's tolerance), false positives on clean and decoy branches, tokens, wall time.

### FR-08: Build stage and coding standards
- At least 4 tasks with an approved spec and hidden acceptance tests.
- Arms: **A** no coding standards; **B** `faber-standards` loaded; **C** standards with examples, deferred until the examples exist (`DEP-01`); until then the arm is reported as not run.
- Measures: hidden acceptance tests passed and standards violations by rule ID (checked by script where a rule has a mechanical signal, otherwise by a blind judge model).

### FR-09: Order, and pilot before full runs
- The P0 suites (`FR-04`, `FR-05`, `FR-06`) run first; the P1 suites (`FR-07`, `FR-08`) start only after the P0 summaries are written.
- Every suite first runs one case per arm; the full run starts only when the pilot runs are valid and the operator confirms. If the pilot already answers the question, the operator may stop there and record why.

### FR-10: Published results
- Each suite writes `bench/results/<date>-<suite>/SUMMARY.md` with setup, arms, models, case list without key details, aggregate table, per-case table, invalid runs and an **honest takeaway** that states plainly where no difference was found.
- The README carries at most one headline line per stage, linking to its summary; the full method lives in the how-it-works or benchmark document.

### FR-11: Cost control
- Each suite has a token budget set before its run; the harness stops when the budget is reached and marks the results partial.
- The context suite's agent runs use Codex Luna (medium effort) inside the Codex workspace-write sandbox, with temporary folders not writable, so the agent cannot change the answer key's permissions or write outside its clone. Other agent runs default to Antigravity Hydrogen medium. Mechanical runs that need little reasoning (for example a scripted owner reply or a deterministic check that needs a model) may use Codex Luna. Any other model needs the owner's approval and is labeled in the results.

### FR-12: Fixtures and publication
- Fixture repositories stay local until results are in; publishing a fixture is the owner's decision. Answer keys are never published.
- Nothing published names private projects, people, machines, paths or board cards.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Operator picks a suite and a CLI"] --> B{"Keys hidden and other FaberSEP tools off?"}
    B -->|No| C["Stop before any run, with the reason"]
    B -->|Yes| D["Pilot: one case per arm"]
    D --> E{"Pilot runs valid?"}
    E -->|No| F["Fix the harness or the case, record why"]
    E -->|Yes| G["Full run: every case x every arm x repetitions"]
    G --> H["Score against the hidden key and blind judge"]
    H --> I["SUMMARY.md with aggregate, per-case, invalid runs, honest takeaway"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Answer key reachable from the clone** | Suite stops before any run and names the reachable path |
| **Another FaberSEP tool or an extra `faber-*` skill reachable by the agent** | Suite stops before any run and names the leaked tool or skill |
| **Tool call denied by the environment** | Run is marked invalid with reason `permission-denied` and retried |
| **Run ends while a background reviewer still works** | Run is marked invalid with reason `background-unfinished` and retried |
| **Model quota or rate limit** | Suite pauses; finished runs are kept; the failed run counts as neither valid nor invalid and is repeated on resume; results are marked partial if not resumed |
| **Token budget reached** | Harness stops starting new runs; results are marked partial |
| **Still invalid after 2 retries** | Case is reported as `no valid run` for that arm |
| **Judge model and owner disagree** | Both grades are published with the agreement rate; neither overrides the other |
| **No difference between arms** | The summary says so in its takeaway; the README headline does not claim a gain |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Which CLI runs the primary arms? | Cost / comparability | `Resolved` (owner, 2026-12-06): Antigravity Hydrogen medium; Codex Luna for mechanical runs that need little reasoning. Updated the same day: the context suite runs on Codex Luna medium in the Codex sandbox (`FR-11`). |
| **OQ-02** | Is one confirmation run on a frontier model allowed for the headline? | Credibility / cost | `Resolved` (owner, 2026-12-06): not in `bench-1`; reconsider after its results (`NG-03`). |
| **OQ-03** | Which fixture repository? | Effort / reuse | `Resolved` (2026-12-06): extend the existing medium fixture (Team Billing, 70 files) with a Master PRD and trap decisions into one shared FaberSEP benchmark fixture repository that other FaberSEP benchmarks may adopt later; earlier PR branches stay unchanged. |
| **OQ-04** | Competitor arms in `bench-2`: which tools? | Scope | `Resolved` (owner, 2026-12-06): competitor arms move to `bench-2` (another spec kit for the new-feature stage, another review command for PR review); tools chosen then. |
| **DEP-01** | Standards with examples (arm C of `FR-08`) need the examples to be written first. | `FR-08` arm C | `Open` |

---

## 8. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-06 | discussion | whole spec | claude-opus-5-5 | agy gemini-4-neon-medium | done | private |
| 2026-12-06 | approval | whole spec | - | - | approved by the owner | - |
| 2026-12-06 | waiver | FR-11 (context suite on Codex Luna medium in the Codex sandbox) | - | - | owner: sandbox test showed the Codex sandbox blocks unlocking the answer key; no separate discussion needed | - |
| 2026-12-06 | approval | FR-11 | - | - | approved by the owner | - |
