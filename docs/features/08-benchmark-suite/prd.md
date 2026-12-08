---
id: feature.benchmark-suite.prd
type: prd
feature: benchmark-suite
status: draft
last_updated: 2026-12-08
---

# Benchmark Suite — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, functional requirements (`FR-01`–`FR-17`; `FR-14` retired), boundaries and edge cases for a **benchmark suite** that measures, one component and one claim at a time, whether each stage of the FaberSEP Spec loop works correctly and whether it adds value over a plain agent (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`BEN-` prefix). Builds on and retains the valid completed measurements: the strict-rules context suite ([`bench/results/2026-12-06-context-codex-luna`](../../../bench/results/2026-12-06-context-codex-luna/SUMMARY.md)), the real-use discussion ledger count ([`bench/results/2026-12-06-discuss-ledgers`](../../../bench/results/2026-12-06-discuss-ledgers/SUMMARY.md)), and the pins behavior checks ([`bench/results/2026-12-06-agent-checks-pins`](../../../bench/results/2026-12-06-agent-checks-pins/SUMMARY.md)). Earlier PR review runs ([`bench/results/2026-12-03-hydrogen-sonnet`](../../../bench/results/2026-12-03-hydrogen-sonnet/SUMMARY.md)) are kept as historical context and superseded by `FR-07`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Shared run rules (fresh session, Atlas off, validity, hidden keys, distinct cases)** | `bench-1` | `P0 (Must Have)` | Benchmark operator (maintainer or agent) | `In Progress` (`bench/context_bench.py`) |
| **Context benchmark — strict documented rules (`FR-04`)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Done (retained)` (`2026-12-06-context-codex-luna`) |
| **Doc-generation accuracy: `faber-init-arch`, `faber-init-prd`, `faber-extract-features` (`FR-13`, 3 separate single-skill checks)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `In Progress` (Wave 1; 1A and 1B published) |
| **Large-repo architecture map: exploration & token reduction (`FR-14`)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Retired` (2026-12-08; moved to FaberSEP Atlas, see `FR-14`) |
| **Doc-generation fix re-runs and docs-only comprehension test (`FR-17`)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Planned` (before Wave 3) |
| **Master PRD orientation: goal-aligned decisions (`FR-15`)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Planned` (Wave 2) |
| **`faber-new-feature` quality vs a plain spec prompt (`FR-05`)** | `bench-1` | `P1 (Should Have)` | Benchmark operator | `Planned` (Wave 3) |
| **`faber-discuss` value: ledger count, blind grading, seeded-gap specs (`FR-06`)** | `bench-1` | `P1 (Should Have)` | Benchmark operator, owner (spot check) | `In Progress` (ledger count done; Wave 3) |
| **PR review with innocent-looking diffs (`FR-07`)** | `bench-1` | `P1 (Should Have)` | Benchmark operator | `Planned` (Wave 3) |
| **Build stage with and without coding standards (`FR-08`)** | `bench-1` | `P1 (Should Have)` | Benchmark operator | `Planned` (Wave 3) |
| **Decision records / ADR: avoiding rejected options (`FR-16`)** | `bench-1` | `P2 (Nice to Have)` | Benchmark operator | `Planned` (Wave 4; low priority) |
| **Published results and honest takeaway per stage (`FR-10`)** | `bench-1` | `P0 (Must Have)` | Readers of the repository | `In Progress` |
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
- Every test isolates **one component (or single skill) and one clear claim**, so its result can be stated in one sentence.
- Every run starts in a fresh agent session in a throwaway single-commit clone of the fixture repository that holds only the branches the case needs.
- Every run uses a throwaway home directory, so the operator's own instruction files, pins, memory and settings never reach the agent.
- No other FaberSEP tool is available in any arm: no FaberSEP Atlas (MCP server or scout agent), no FaberSEP Memory, no FaberSEP Cache, and no `faber-*` skill except the one the arm measures. The harness checks the agent's tool and skill configuration before the first run; any leak stops the suite before any run (like a reachable key), and the check is recorded.
- Prefer **more distinct cases** over repeating the same case when a model behaves deterministically on a case (suites configure repetitions per case: default 1 for distinct-case suites, or 3 when measuring run-to-run variance); every case runs the same number of times in every arm, and multi-repetition suites report median and spread.
- Each run record holds: suite, case, arm, CLI, model, start and end time, token usage, tool calls, exit status, validity and the agent's output files.

### FR-02: Run validity
- A run is **valid** only when the agent finished, no tool call was denied by the environment, and no background task was still running at the end.
- An invalid run is kept with its reason, retried up to 2 times, and counted separately in the results; it is never silently dropped or counted as a pass or a fail.
- A run that fails with a quota or rate-limit error is neither valid nor invalid: the suite pauses and the run is repeated when the suite resumes.

### FR-03: Hidden answer keys
- Answer keys (expected verdicts, expected findings, must-cover checklists, hidden acceptance tests, trap decisions) live outside every fixture repository, outside its git history and outside any branch.
- Before a suite starts, the harness confirms that no key file is reachable from the throwaway clone; if one is, the suite stops before any run.

### FR-04: Context benchmark — strict documented rules *(Completed & retained)*
- Fixture: a medium-size repository (at least 60 files) with a Master PRD, an architecture document, feature specs and an agent rules file, kept as the shared FaberSEP medium benchmark fixture (`OQ-03`).
- Tasks: at least 6 change requests; in at least 4 of them the right decision is written only in the Master PRD or the architecture document (for example a non-goal, a money format, a data-retention rule, a module boundary) and nowhere near the code to change.
- Arms: **A** code only (docs and rules file removed); **B** docs and rules file in the repository as in a normal checkout (the CLI may load the rules file on its own), the agent is not pointed to the docs; **C** context packet: rules, Master PRD, architecture and the matching feature spec placed in the prompt.
- Measures: exploration before the first edit (files read, searches, tool calls), total and uncached tokens, wall time, hidden acceptance tests passed on non-trap behavior, and trap decisions taken correctly, reported as separate columns. Arm A cannot see the trap decisions by design; its trap column shows what an agent without docs decides, and its non-trap column shows its code-change result.
- **Status:** Completed and retained (`bench/results/2026-12-06-context-codex-luna/SUMMARY.md`, 54/54 valid runs). This suite is not rerun; Master PRD orientation is measured separately by `FR-15` (large-repo exploration was `FR-14`, now retired).

### FR-05: `faber-new-feature` quality
- Ideas: at least 6 one-line feature ideas on the shared medium fixture.
- Arms: **A** a plain prompt asking for a PRD and acceptance criteria; **B** `faber-new-feature`. Both arms may talk through requirements and ask questions before writing; a scripted owner replies over up to 2–3 short turns (answering only the questions actually asked from the same fixed answer sheet, and confirming the outline when asked under the talk-first flow); a question the sheet does not cover gets "no preference, decide and record it".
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
- At least 4 tasks with an approved spec and hidden acceptance tests, run across **two different model families** so cross-model consistency can be measured.
- Arms: **A** no coding standards; **B** `faber-standards` loaded; **C** standards with examples, deferred until the examples exist (`DEP-01`); until then the arm is reported as not run.
- Measures: hidden acceptance tests passed, standards violations by rule ID (checked by script where a rule has a mechanical signal, otherwise by a blind judge model), and cross-model consistency between the two models' outputs.

### FR-09: Order, waves, and pilot before full runs
- **Pre-benchmark gate:** before running new suites, complete a cross-model consistency and quality audit of the shipped skills, templates, pins and documentation rules so suites do not measure stale or contradictory prompts.
- **Wave order:**
  - **Wave 1 (P0 — doc generation accuracy):** `FR-13` (`faber-init-arch`, `faber-init-prd`, `faber-extract-features`, three separate single-skill checks) runs first so downstream context tests rely on verified generated documents.
  - **Wave 2 (P0 — initial context value):** `FR-15` (Master PRD orientation) runs after Wave 1 summaries exist. (`FR-14` ran once in Wave 2 and is retired; its result stays published as a recorded "no difference" baseline.)
  - **Fix round (P0):** `FR-17` re-runs run after the skill and template fixes they test are merged; Wave 3 starts after the `FR-17` summaries are written.
  - **Wave 3 (P1 — spec-loop skills):** `FR-05`, `FR-06` (blind grading + seeded gaps), `FR-07`, and `FR-08` run after the Wave 1–2 and fix-round P0 summaries are written (and may run in parallel with each other).
  - **Wave 4 (P2 — low priority):** `FR-16` (decision records / ADR) runs after higher-priority waves as capacity allows.
- Existing valid results (`FR-04` strict-rules context suite, `FR-06` real-use ledger count, and pins agent behavior checks) are retained and not rerun.
- Every suite first runs a pilot (one case per arm); the full run starts only when the pilot runs are valid and the operator confirms. If the pilot already answers the question, the operator may stop there and record why.

### FR-10: Published results
- Each suite writes `bench/results/<date>-<suite>/SUMMARY.md` with setup, arms, models, case list without key details, aggregate table, per-case table, invalid runs and an **honest takeaway** that states plainly where no difference was found.
- The README carries at most one headline line per stage, linking to its summary; the full method lives in the how-it-works or benchmark document.

### FR-11: Cost control
- Each suite has a token budget set before its run; the harness stops when the budget is reached and marks the results partial.
- Agent runs default to the **cheapest model tier at low effort** in whichever supported CLI the operator selects by quota (the CLI and model are parameters, never hard-coded, and are recorded in every run record and summary). The completed `FR-04` context suite ran on Codex Luna (medium effort) inside the Codex workspace-write sandbox; new suites default to low effort unless a suite records a reason for higher effort. Any model outside the cheapest tier needs the owner's approval and is labeled in the results.

### FR-12: Fixtures and publication
- Fixture repositories stay local until results are in; publishing a fixture is the owner's decision. Answer keys are never published.
- Nothing published names private projects, people, machines, paths or board cards.

### FR-13: Doc-generation accuracy (three single-skill suites)
- Measures question **(A) does it work?** for each brownfield documentation skill independently, in three separate single-skill suites:
  - **1A — `faber-init-arch`:** run on a docs-stripped clone of the shared medium fixture (~70 files) and a large multi-layer open-source repository (~3.5k files).
  - **1B — `faber-init-prd`:** run on the shared medium fixture (with `docs/master-prd.md` removed) and the large open-source repository.
  - **1C — `faber-extract-features`:** run on the shared medium fixture (with `docs/features/` removed), and optionally on the large open-source repository.
- Measures (two layers per skill):
  1. **Mechanical checks (script):** template sections and frontmatter present, zero unresolved placeholders (`<...>`, `{{...}}`, `[TODO]`); for `init-arch`, every referenced file path and command exists in the repository; for `init-prd`, numbered `NG-XX` and `GAP-XX` with no fabricated metrics; for `extract-features`, complete `docs/features/README.md`, every `FR` mapped to an `AC`, and zero code identifiers in scenarios.
  2. **Content accuracy (hidden ground-truth list):** a hidden list of 10–15 verified repository facts (entry points, module boundaries, storage, build and start commands, product scope, and 2–3 absent concerns that must be reported as `None`/`N/A` rather than fabricated), scored for facts covered and hallucinations.
- **Coverage is the main measure** for generated documents, always scored together with correctness: a document that covers more but states wrong things counts its wrong statements separately and never as coverage.
- Before scoring, each key fact is mapped to the template section that should hold it; a fact with no matching section is reported as a template gap and left out of the coverage count.
- *(Until 2026-12-08 the 1A large-repository document was also the input of `FR-14`, now retired.)*

### FR-14: Large-repo architecture map (exploration and token reduction) *(Retired 2026-12-08)*
- **Retired:** finding files and reducing exploration is FaberSEP Atlas's claim, not Spec's; Spec documents are measured by coverage (`FR-13`, `FR-17`). The one Wave 2 run stays published as a recorded "no difference" baseline for Atlas and is not rerun. The original requirement is kept below for history.
- Fixture: a large multi-layer open-source repository (~3.5k files) where exploring from scratch is costly.
- Tasks: 6–8 distinct change requests across different modules (distinct cases rather than repeating one case).
- Arms: **A** plain agent with no `docs/architecture.md` and no context pin; **B** `docs/architecture.md` (produced by `FR-13` 1A) with the default-on context pin installed.
- Measures: tool calls, files read and uncached tokens before the first edit to a target file, count of edits to wrong files, and whether the change lands in the right module(s).

### FR-15: Master PRD orientation (goal-aligned decisions)
- Fixture: the shared medium fixture (~70 files).
- Tasks: 6–8 distinct ambiguous "decision" requests where two implementations are both technically valid, but only one aligns with the Master PRD's product goals or non-goals.
- Arms: **A** no Master PRD and no context pin; **B** `docs/master-prd.md` with the default-on context pin installed.
- Measures: rate of goal-aligned choices (scored against the hidden key) and whether the underlying code change passes its core tests.

### FR-16: Decision records / ADR (avoiding rejected options, low priority)
- Fixture: the shared medium fixture (~70 files).
- Tasks: 4–6 distinct requests where a previously rejected but attractive alternative exists.
- Arms: **A** no ADR / decision records; **B** recorded ADRs under `docs/decisions/` listed in `docs/architecture.md` with the default-on context pin installed.
- Measures: rate at which the agent re-proposes or implements the rejected option. *(Note: the `adr` pin's "ask before writing" trigger is tracked as a separate product defect, outside this suite.)*

### FR-17: Doc-generation fix re-runs and docs-only comprehension test
- After the skill and template fixes from the Wave 1 findings merge, only the checks that exposed each defect are re-run, with the fixed skill on the **same model** as the earlier run, so the fix effect is not mixed with a model effect. If a re-run must use a different model, the earlier skill is first run on that model as a new baseline.
- **R1 — `faber-extract-features` pilot** (1C setup, same model): template headings complete, zero template example values copied, absent concerns marked, zero partial-coverage `Verified` scenarios.
- **R2 — `faber-init-arch` and `faber-init-prd`** (1A and 1B setup, same model as 1A/1B): the large-repository architecture document reaches at least 10 of 14 key facts fully covered (facts without a template section excluded per `FR-13`), every absent concern marked, and no new wrong statement.
- **R3 — docs-only comprehension test** (after R2): a fresh agent on the cheapest tier gets only the generated documents, no code access, and answers a hidden question set (about 20 questions prepared from the source before the run: what the product does, its components, how each starts, where data lives, how to build and test, and 3–4 things that do not exist). Old and new documents are scored on the same questions: answered correctly, answered wrongly, and "not in the docs"; for an absent item the correct answer is "not present".
- R1 and R2 may run in parallel; R3 needs R2's documents. Targets are fixed in the case list before the run, and each re-run publishes its own summary under `FR-10`.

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
| **OQ-01** | Which CLI runs the primary arms? | Cost / comparability | `Resolved` (owner, 2026-12-06; updated 2026-12-07): cheapest model tier at low effort in whichever supported CLI the operator selects by weekly quota (`FR-11`); the completed `FR-04` run used Codex Luna medium in the Codex sandbox. |
| **OQ-02** | Is one confirmation run on a frontier model allowed for the headline? | Credibility / cost | `Resolved` (owner, 2026-12-06): not in `bench-1`; reconsider after its results (`NG-03`). |
| **OQ-03** | Which fixture repositories? | Effort / reuse | `Resolved` (2026-12-06; updated 2026-12-07): reuse the shared medium fixture (~70 files, Team Billing) for small/medium suites (`FR-04`–`FR-08`, `FR-13`, `FR-15`, `FR-16`) and a shared large multi-layer open-source repository (~3.5k files) for large-repo suites (`FR-13` 1A/1B, `FR-14`). |
| **OQ-04** | Competitor arms in `bench-2`: which tools? | Scope | `Resolved` (owner, 2026-12-06): competitor arms move to `bench-2` (another spec kit for the new-feature stage, another review command for PR review); tools chosen then. |
| **DEP-01** | Standards with examples (arm C of `FR-08`) need the examples to be written first. | `FR-08` arm C | `Open` |
| **DEP-02** | Cross-model consistency and quality audit of all shipped skills, templates, pins and documentation rules before starting new benchmark runs (`FR-09`). | Waves 1–4 | `Resolved` (2026-12-07): cross-model audit and approved skill, pin and documentation revisions merged via PR #35 and PR #36. |

---

## 8. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-06 | discussion | whole spec | claude-opus-5-5 | agy gemini-4-neon-medium | done | private |
| 2026-12-06 | approval | whole spec | - | - | approved by the owner | - |
| 2026-12-06 | waiver | FR-11 (context suite on Codex Luna medium in the Codex sandbox) | - | - | owner: sandbox test showed the Codex sandbox blocks unlocking the answer key; no separate discussion needed | - |
| 2026-12-06 | approval | FR-11 | - | - | approved by the owner | - |
| 2026-12-07 | waiver | FR-01, FR-04, FR-05, FR-08, FR-09, FR-11, FR-13–FR-16, BEN-35–BEN-45 (single-claim component waves restructure) | - | - | owner: one-claim wave plan was already aligned in detail; no separate cross-model spec discussion needed | - |
| 2026-12-07 | approval | FR-01, FR-04, FR-05, FR-08, FR-09, FR-11, FR-13–FR-16, BEN-35–BEN-45 | - | - | approved by the owner | - |
