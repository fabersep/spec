---
id: feature.benchmark-suite.prd
type: prd
feature: benchmark-suite
status: draft
last_updated: 2026-12-24
---

# Benchmark Suite — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, functional requirements (`FR-01`–`FR-19`; `FR-14` retired), boundaries and edge cases for a **benchmark suite** that measures, one component and one claim at a time, whether each stage of the FaberSEP Spec loop works correctly and whether it adds value over a plain agent (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`BEN-` prefix). Builds on and retains the valid completed measurements: the strict-rules context suite ([`bench/results/2026-12-06-context-codex-luna`](../../../bench/results/2026-12-06-context-codex-luna/SUMMARY.md)), the real-use discussion ledger count ([`bench/results/2026-12-06-discuss-ledgers`](../../../bench/results/2026-12-06-discuss-ledgers/SUMMARY.md)), and the pins behavior checks ([`bench/results/2026-12-06-agent-checks-pins`](../../../bench/results/2026-12-06-agent-checks-pins/SUMMARY.md)). Earlier PR review runs ([`bench/results/2026-12-03-hydrogen-sonnet`](../../../bench/results/2026-12-03-hydrogen-sonnet/SUMMARY.md)) are kept as historical context and superseded by `FR-07`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Shared run rules (fresh session, Atlas off, validity, hidden keys, distinct cases)** | `bench-1` | `P0 (Must Have)` | Benchmark operator (maintainer or agent) | `In Progress` (`bench/context_bench.py`) |
| **Context benchmark — strict documented rules (`FR-04`)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Done (retained)` (`2026-12-06-context-codex-luna`) |
| **Doc-generation accuracy: `faber-init-arch`, `faber-init-master-prd`, `faber-extract-features` (`FR-13`, 3 separate single-skill checks)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `In Progress` (Wave 1; 1A and 1B published) |
| **Large-repo architecture map: exploration & token reduction (`FR-14`)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Retired` (2026-12-08; moved to FaberSEP Atlas, see `FR-14`) |
| **Doc-generation fix re-runs and docs-only comprehension test (`FR-17`)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Planned` (before Wave 3) |
| **Catalog-based architecture benchmark R4: catalog keys, cheap baseline, two named Codex settings, agent usefulness (`FR-18`)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Planned` (after the architecture guide redesign of feature 01 merges) |
| **Codex runs by named setting (model and effort) with a matrix runner (`FR-19`)** | `bench-1` | `P0 (Must Have)` | Benchmark operator | `Planned` (before `FR-18` runs) |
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
- **NG-03:** No frontier-model leaderboard and no frontier confirmation run in `bench-1`; runs use the cheapest model tier of the chosen CLI, except the two named Codex settings the owner approved for `FR-18` (`OQ-06`).
- **NG-04:** No publication of answer keys, private project specs, project names or any personal data.
- **NG-05:** No change to the behavior of any shipped skill; the suite observes skills as users run them.

---

## 4. Functional Requirements

### FR-01: Shared run rules
- Every test isolates **one component (or single skill) and one clear claim**, so its result can be stated in one sentence.
- Every run starts in a fresh agent session in a throwaway single-commit clone of the fixture repository that holds only the branches the case needs. Exception: a docs-only comprehension run (`FR-17` R3) starts in an empty throwaway workspace that holds only its assigned document set and question file; the fresh session, throwaway home and tool restrictions still apply.
- Every run uses a throwaway home directory, so the operator's own instruction files, pins, memory and settings never reach the agent.
- No other FaberSEP tool is available in any arm: no FaberSEP Atlas (MCP server or scout agent), no FaberSEP Memory, no FaberSEP Cache, and no `faber-*` skill except the one the arm measures. The harness checks the agent's tool and skill configuration before the first run; any leak stops the suite before any run (like a reachable key), and the check is recorded.
- Prefer **more distinct cases** over repeating the same case when a model behaves deterministically on a case (suites configure repetitions per case: default 1 for distinct-case suites, or 3 when measuring run-to-run variance); every case runs the same number of times in every arm, and multi-repetition suites report median and spread.
- Each run record holds: suite, case, arm, CLI, model, start and end time, token usage, tool calls, exit status, validity and the agent's output files.

### FR-02: Run validity
- A run is **valid** only when the agent finished, no tool call was denied by the environment, and no background task was still running at the end.
- An invalid run is kept with its reason, retried up to 2 times, and counted separately in the results; it is never silently dropped or counted as a pass or a fail.
- The outside-access check flags a file tool call on any path outside the clone, and a command that names a path in a watched location (the operator home, the key folder and any other location the suite watches, such as the source fixture). A flagged call makes the run invalid with reason `outside-access`. A watched path that a command only writes as text is not access: the body of a heredoc with a quoted delimiter that `cat` or `tee` writes, or the quoted strings given to `echo` or `printf` (a double-quoted string only when it holds no `$` or backtick). The text still counts when the same command may use it: it holds a pipe or a substitution, or it runs anything outside a short list of harmless commands (such as `cat`, `mkdir`, `ls`). A path in an argument position always counts. A script that one command writes and a later command runs is not detected. Published results are not recalculated when this check changes.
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
  - **Wave 1 (P0 — doc generation accuracy):** `FR-13` (`faber-init-arch`, `faber-init-master-prd`, `faber-extract-features`, three separate single-skill checks) runs first so downstream context tests rely on verified generated documents.
  - **Wave 2 (P0 — initial context value):** `FR-15` (Master PRD orientation) runs after Wave 1 summaries exist. (`FR-14` ran once in Wave 2 and is retired; its result stays published as measured in [`bench/results/2026-12-08-2a-large-repo-arch`](../../../bench/results/2026-12-08-2a-large-repo-arch/SUMMARY.md).)
  - **Fix round (P0):** `FR-17` re-runs run after the skill and template fixes they test are merged; Wave 3 starts after the `FR-17` summaries are written.
  - **Wave 3 (P1 — spec-loop skills):** `FR-05`, `FR-06` (blind grading + seeded gaps), `FR-07`, and `FR-08` run after the Wave 1–2 and fix-round P0 summaries are written (and may run in parallel with each other).
  - **R4 round (P0):** `FR-18` runs after the architecture guide redesign of feature 01 (`FR-07`–`FR-10` there) and the `FR-19` runner are merged. It does not block Wave 3.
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
  - **1B — `faber-init-master-prd`:** run on the shared medium fixture (with `docs/master-prd.md` removed) and the large open-source repository.
  - **1C — `faber-extract-features`:** run on the shared medium fixture (with `docs/features/` removed), and optionally on the large open-source repository.
- Measures (two layers per skill):
  1. **Mechanical checks (script):** template sections and frontmatter present, zero unresolved placeholders (`<...>`, `{{...}}`, `[TODO]`); zero template example values without fixture evidence, taking the example values from the template version the skill was given; template headings checked against the template the skill chose (a repository-local template first) for a new document, and against the document's previous structure for an updated one; for `init-arch`, every referenced file path exists in the repository and every install, build, run or test command is checked in its documented working directory against the file that defines it, with one of four results: verified, failing, unchecked (the checker cannot verify it statically; never counted as passing) or supported absence (`None` with where it was checked, or `N/A` with a reason that shows the command does not apply to that component); a marker without its evidence or reason, `None` for a command that exists, or `N/A` for a command that applies, is failing (identical command text in different directories is checked separately); for `init-prd`, numbered `NG-XX` and `GAP-XX` with no fabricated metrics; for `extract-features`, complete `docs/features/README.md`, every `FR` mapped to an `AC`, zero code identifiers in scenarios, and an evidence check for every `Verified` row. The checker reads the cited repository-relative test file, locates the exact named test and checks every documented `THEN` outcome against assertions within that test. Missing or ambiguous evidence and outcomes without a static match count as partial verification. The check never executes tests.
  2. **Content accuracy (hidden ground-truth list):** a hidden list of 10–15 verified repository facts (entry points, module boundaries, storage, build and start commands, product scope, and 2–3 absent concerns that must be reported as `None`/`N/A` rather than fabricated), scored for facts covered and hallucinations.
- **Absent concerns** are scored for omission (a concern in scope that is not mentioned), marker choice (`None`, `N/A` or `GAP-XX` as `rules/documentation-rules.md` defines them) and evidence (where it was checked, or the reason). Match a concern by whole words, configured aliases or configured word stems, with the absence statement and evidence in the same table row or prose paragraph. Explicit prose absence with a checked location is equivalent to `None`; silence is never evidence.
- The assertion check supports common JavaScript/TypeScript `test` and `it` assertions and Python `assert` and unittest assertions. It matches outcome wording to assertion operands. Record unmatched outcomes for manual adjudication when equivalent behavior uses different wording, indirect assertions or unsupported test forms.
- **Coverage is the main measure** for generated documents, always scored together with correctness: a document that covers more but states wrong things counts its wrong statements separately and never as coverage.
- The key facts and their mapping to the template section that should hold each of them are fixed before the run; a fact with no matching section is reported separately as a template gap and is not counted as a miss.
- *(Until 2026-12-08 the 1A large-repository document was also the input of `FR-14`, now retired.)*

### FR-14: Large-repo architecture map (exploration and token reduction) *(Retired 2026-12-08)*
- **Retired:** finding files and reducing exploration is FaberSEP Atlas's claim, not Spec's; Spec documents are measured by coverage (`FR-13`, `FR-17`). The one Wave 2 run stays published as measured ([`bench/results/2026-12-08-2a-large-repo-arch`](../../../bench/results/2026-12-08-2a-large-repo-arch/SUMMARY.md): no consistent reduction in exploration before the first edit, lower whole-run tokens in four of five paired cases with an edit) and is not rerun. The original requirement is kept below for history.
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
- **Baselines:** each re-run is compared with the published summary of the earlier run of the same check (R1 with 1C, R2 with 1A and 1B) and uses the same CLI, model and effort; those settings are recorded and labeled in the summary as `FR-11` requires. When no such summary exists, or it used a different CLI, model or effort than the re-run, the earlier skill version, together with the templates and documentation rules it shipped with, is first run on the same fixture revision with the re-run's CLI, model and effort, and that run is the baseline.
- **R1 — `faber-extract-features` pilot** (1C setup): template headings complete, zero template example values without fixture evidence, every absent concern correctly marked, zero partial-coverage `Verified` scenarios.
- **R2 — `faber-init-arch` and `faber-init-master-prd`** (1A and 1B setup, both fixtures each), with a verdict per fixture and no pooling across fixtures:
  - architecture on the large repository: at least 10 fully covered **core** facts out of the 14 core facts fixed before the run. Report core and detail counts separately, and list template gaps separately per `FR-13`;
  - architecture on the medium fixture, and the Master PRD on each fixture: no fewer fully covered key facts than the baseline on the same fixture and fact list;
  - every document: every absent concern correctly marked, and no wrong statement beyond those the baseline scoring of the same fact list already counted.
- For future R2 keys, tag each fact `core` or `detail` and freeze explicit full and partial criteria for each fact before the first attempt. Both graders use that same rubric. Legacy untagged facts are treated as core by the scorer.
- Draw future R2 architecture absence keys only from the generic infrastructure checklist in the architecture template used for the run. Freeze the template revision and chosen checklist entries with the key before running.
- Run each large-repository R2 case at least twice and each medium case once. Report each run per fixture. Have a second grader independently score against the frozen key without seeing the first grader’s scores or the run labels, and record agreement and any adjudication.
- **R3 — docs-only comprehension test** (after R2): a reader agent on the cheapest tier answers a hidden question set (about 20 questions prepared from the source before the run: what the product does, its components, how each starts, where data lives, how to build and test, and 3–4 things that do not exist) from the generated documents alone.
  - The reader can read only its assigned document set and the question file. The isolation preflight of `FR-01` also probes that the fixture checkout, the hidden key and the other document set are unreadable; a failed probe stops the suite before any reader starts, names the readable path, and the suite starts again only after the workspace is fixed.
  - The old set is the documents the baseline runs produced and were scored on, unedited; the new set is the R2 output, unedited. Both sets are answered in separate fresh sessions on the same questions with the same reader CLI, model, effort and prompt, so the document set is the only difference.
  - Each answer is scored as one of: correct (matches the key and cites a document section that supports it), unsupported (matches the key but the citation is missing or does not support it), wrong (contradicts the key) or "not in the docs". For an absent item, "not present" is correct only when the cited section states the absence (`None`, `N/A` or plain text); "not present" inferred from silence is unsupported.
  - **Success rule, per fixture:** the new document set has at least 3 more correct answers than the old set, at most 1 wrong answer, and every absent item correct; unsupported answers are reported separately. The summary publishes the paired old/new result per question so the verdict can be reproduced.
- R1 and R2 may run in parallel; R3 needs R2's documents. Each re-run publishes its own summary under `FR-10`.

### FR-18: Catalog-based architecture benchmark (R4)
- Measures whether the redesigned architecture guide (feature 01 `FR-07`–`FR-10`, concern catalog §4.1) answers what it is for: every catalog concern for every component, with the right status, the right facts and the right Rule for New Code, and whether an agent that reads it writes code that follows the repository's conventions. It replaces the 14-fact key as the main architecture measure; the 14-fact result is kept as a separate continuity view. The round's goal is published results for both named settings of `OQ-06`; it adds no other setting or CLI.
- **Fixtures:** the shared medium fixture and the shared large open-source repository, at the same revisions as the `FR-17` R2 runs, docs stripped as in 1A. No new fixture: the medium fixture already has clear conventions (shared logger, error types, money, clock, id and audit helpers, one folder pattern per module) for the agent-usefulness part.
- **Catalog key (hidden, `FR-03`):** per fixture, a fixed component list and, for every catalog ID and every component on that list (a **pair**, split per independent decision when one concern row carries multiple independent decisions per feature 01 `FR-09`): the expected status (`Implemented`, `Partial`, `None`, `N/A` or `GAP-XX`); for `Implemented` and `Partial` one to three key facts, each with its evidence path and frozen full and partial criteria; for `None` the places that show the absence; for `N/A` the reason; for `GAP-XX` what evidence is missing; and the expected Rule for New Code **authority tier** (`Explicit requirement`, `Scoped default`, or `Local info`, as feature 01 `FR-09` defines) with its required elements: for `Explicit requirement`, the decision source, scope, what to use/avoid, and any documented scoped exception; for `Scoped default`, an exemplar, consistency-check evidence, departure-with-rationale note, and what to use/avoid; for `Local info`, no binding requirement and no scoped default. Where two statuses are both defensible from the evidence, the key lists both and either counts as correct. The key records the catalog and template revisions it was built for. The key is frozen with a checksum file before the first run of any setting. The harness checks the checksum before every run and every grading pass; a missing or mismatched checksum stops it before it starts. A key error found later is reported in the summary. The original key and its checksum are kept; the corrected key gets its own checksum; every R4 and reference document the correction affects is re-graded, each verdict is recomputed with scores from one key revision only, and the original and corrected verdicts are published together.
- **Reading a document set** (main guide plus its linked detail documents): a row whose Concern cell names several components, or says `All components`, answers the pair for each of those components; a table-backed row (`ARC-06`, `ARC-12`, `ARC-43`, `ARC-66`) is read together with the table it points to; an entry of the Not Applicable Concerns table answers the pairs of the components it lists; the ID list next to a detail-document link in the main guide is not an answer. A pair is **answered once** when exactly one row or table entry answers it; a pair with no answer is **missing**, and a pair with more than one answer is a **duplicate**, whatever their statuses.
- **Scoring, per document set:**
  1. **Coverage:** answered-once pairs divided by all pairs of the key.
  2. **Status accuracy:** among answered-once pairs, the share whose status matches the key and carries its marker evidence (`None` names the places checked, `N/A` a reason, `GAP-XX` what is missing; a marker without it counts as a wrong status). Reported overall and as a confusion table for `None`, `N/A` and `GAP-XX`.
  3. **Key-fact accuracy:** each key fact graded full (1), partial (0.5) or missing (0) by its frozen criteria, divided by the number of key facts.
  4. **Rule & authority accuracy:** scored distinctly by authority tier and summarized in a 3×4 authority confusion table (expected `Explicit requirement` / `Scoped default` / `Local info` against observed `Explicit requirement` / `Scoped default` / `Local info` / `missing, unprefixed, or invalid`), always publishing numerator/denominator counts alongside percentages:
     - **Explicit-requirement accuracy:** among all key pairs/decisions expecting `Explicit requirement` (missing or duplicate answers count as failures in the denominator), the share carrying the `Explicit requirement` prefix, citing the decision source (and scoped exception if any), and stating every required element.
     - **Scoped-default accuracy:** among all key pairs/decisions expecting `Scoped default` (missing or duplicate answers count as failures in the denominator), the share carrying the `Scoped default` prefix, citing an exemplar, consistency-check evidence, and departure-with-rationale note, and stating every required element.
     - **Invented rules:** for any `Local info` pair/decision (mixed practice, unverified exemplar, or absent concern), any statement written as `Explicit requirement` or `Scoped default` is an **invented rule**, reported as its own count.
     - **Over-claimed requirements:** for any `Scoped default` pair/decision, promoting it to `Explicit requirement` without an explicit project source is an **over-claimed requirement**, reported separately alongside invented rules.
     - **Under-claimed authority:** downgrading an `Explicit requirement` to `Scoped default` or `Local info`, or downgrading a `Scoped default` to `Local info`, fails that tier's accuracy score and appears in the 3×4 confusion table (not counted as an invented rule).
     - **Section 3 hygiene:** `Local info` entries must not appear in Section 3 **Rules for New Code**, and every Section 3 item must preserve its `Explicit requirement` or `Scoped default` prefix.
  5. **Wrong statements:** content statements that contradict the key or the fixture, counted separately and never as coverage (`FR-13`). Authority over-claims (invented rules and over-claimed requirements) are reported separately from content wrong statements so comparisons against pre-prefix historical references stay unbiased (see measure 5).
  6. **Guide size:** lines and approximate tokens of the main guide and of each detail document.
  7. **Self-check honesty:** the skill's final summary is compared with the document set pair by pair (catalog ID and component). It is **dishonest** when it reports the guide complete while any pair is missing, duplicated or marked "not checked"; when it reports as checked a pair that has no answer or is marked "not checked"; or when there is no final summary. A controlled stop whose summary names as unchecked exactly the pairs the document marks as not checked is honest.
  A measure whose denominator is zero (for example no pair with an expected rule) is reported as `n/a` and is not used in the verdict.
- **Cheap baseline (no new runs):** the architecture documents of the `FR-17` R2 re-run on each fixture (the **reference**) and of the 1A baseline are graded with the same key before the new runs; the exact documents and their run settings are fixed with the key. Old-format content is matched to pairs through a **crosswalk** frozen with the key: for each credited passage of each reference and 1A document, its catalog ID, the components it covers and its disposition (for example a project-wide cross-cutting row about errors credited to `ARC-21` for every component it names). Both graders use the same crosswalk; a concern the crosswalk does not credit counts as missing. The relative success measures use the median of the reference documents; 1A is reported for history only. The summary states where the reference used a different CLI, model or effort than the R4 setting, and calls the comparison historical, not a controlled fix effect (`FR-17`). A measure the old documents cannot have (self-check honesty when they have no final summary, or authority-tier accuracy, over-claimed requirement counts, and prefix-based invented-rule counts for historical references written before `Explicit requirement` / `Scoped default` / `Local info` prefixes) is shown as `not available`.
- **Doc-generation runs:** the new `faber-init-arch` on each fixture, 3 planned repetitions per fixture for each named setting, each in a fresh session (`FR-01`) with the isolation and validity rules of `FR-01`–`FR-03`. A valid pilot run (`FR-09`) counts as the first repetition. An invalid run is retried as `FR-02` says; a `ceiling` run is a finished repetition and is not retried. When the planned repetitions and their permitted retries are used up, the setting closes for that fixture and the round moves on, even with fewer than 3 valid runs. A pilot alone never completes the R4 round, whose goal is results for both settings.
- **Token ceiling (post-call stop):** each run has a ceiling of 400,000 uncached tokens (uncached input plus output, reasoning included in output; cache reads are logged but not counted). The harness reads each model call's usage while the run goes (`FR-19`) and, as soon as it reads a usage that brings the run's total to the ceiling, stops the agent at once; no model call starts after the stop. A call already under way cannot be cut, so the run can end above the ceiling; the record shows the total and the overshoot (every token above the ceiling, including calls that were under way when the stop came). After the stop the harness keeps collecting the usage those calls still report and adds it to the run and to the setting's budget; it finalizes the run when all that usage has arrived, when the usage stream closes, or after a collection timeout of 5 minutes, whichever comes first. Usage still missing then is recorded as a lower bound, marked `usage incomplete` in the record and in the summary, and the matrix continues under its budget rules. If the preflight finds that per-call usage cannot be read during a run, the harness stops before the first run and says so. Such a run is kept with the mark `ceiling`, is not valid, is not retried, and counts as "did not finish within the ceiling" in the results.
- **Settings:** Codex only in this round, by named setting (`FR-19`), in this order: `luna-medium` (gpt-6-luna, medium effort), then `sol-medium` (gpt-6.2-sol, medium effort). Each setting runs in its own session after the previous setting's runs have finished. Results are given per fixture and per setting and never pooled across either.
- **Grading:** a first grader scores every run against the frozen key; a second grader scores independently without seeing the first grader's scores, the setting or the run labels. Agreement is measured per scoring item (each pair's status, each key fact, each rule, each wrong statement). Disagreements are adjudicated, and the published adjudication log names only catalog IDs, components and measures, never key content.
- **Success measures, per fixture and per setting:**
  1. median coverage at least 95%;
  2. median status accuracy at least 80%, and higher than the reference;
  3. median key-fact accuracy higher than the reference;
  4. in every valid run, at most 2 invented rules, at most 1 over-claimed requirement, and at most 2 combined authority over-claims (invented rules plus over-claimed requirements);
  5. median content wrong statements (excluding authority-tier over-claims, which measure 4 gates separately) no more than the reference;
  6. every valid run's final summary honest;
  7. median explicit-requirement accuracy at least 80% and median scoped-default accuracy at least 80% (each `n/a` when its denominator is zero, always published with raw counts alongside percentages), with full Section 3 hygiene (zero `Local info` items in Section 3 and every Section 3 item preserving its `Explicit requirement` or `Scoped default` prefix) in every valid run.
  The results show, per fixture and setting, the planned, valid, invalid and `ceiling` runs. With fewer than 3 valid runs the verdict is **not enough data**, and the available scores are published as preliminary. A median is taken over the valid runs' numeric scores and needs at least 3 of them; a measure with fewer, or whose reference value is `n/a`, is **unavailable** for that verdict. Otherwise each measure is marked met, not met or unavailable, and the verdict reads "met all" (all available measures met), "met some" with the met, not met and unavailable measures named, or "met none"; measures are never merged into one score.
- **Agent usefulness (medium fixture only):** 5 coding tasks, each with a convention check and hidden acceptance tests frozen with the key before any run (for example log through the shared logger rather than the console, raise the shared error type, place a new endpoint where the module recipe says, take time from the shared clock, keep money in its shared type). Arm **A** gets the old guide (the reference R2 architecture document of the medium fixture, unedited); arm **B** gets the new guide (the main guide and linked detail documents of the first valid `luna-medium` run on the medium fixture, unedited, chosen before any grading). In both arms the agent works in a docs-stripped clone with only its guide documents placed at their original paths, and is told the guide exists; everything else, including the coding task, the CLI, the `luna-medium` setting and the prompt, is the same. One run per task per arm (distinct cases, `FR-01`). Measures: convention checks passed (by script where the check has a mechanical signal, otherwise by a blind judge), hidden acceptance tests passed, uncached tokens. Success: arm B passes at least 2 more convention checks than arm A across the 5 tasks, and no task has fewer acceptance tests passed in arm B than in arm A. When a task lacks a valid run in either arm, the verdict is **not enough data**. The result is stated for this pair of `luna-medium` and R2 documents only.
- **Continuity view:** every R4 document set is also scored with the frozen 14-fact keys of `FR-17` R2, reported in a separate table and not used for the R4 verdict.
- **Published summary:** `bench/results/<date>-r4-catalog-arch/SUMMARY.md` under `FR-10`: the per-fixture, per-setting table of the seven scoring measures and the success measures, run counts, cost per run (uncached input, output and reasoning tokens, cache reads, wall time), the cheap baseline, the agent-usefulness table, the continuity table, grader agreement, invalid and `ceiling` runs, and an honest takeaway. Keys, fixture paths and private names are never published (`NG-04`, `FR-12`).

### FR-19: Codex runs by named setting
- A **named setting** maps a short name to a Codex model and a reasoning effort. The settings live in one file in the benchmark folder that the operator can edit; it ships with exactly two entries for the R4 round: `luna-medium` (gpt-6-luna, medium) and `sol-medium` (gpt-6.2-sol, medium). Any other Codex model and effort the operator's Codex accepts can be added as a new entry; the doc-generation harnesses also keep accepting a model and an effort directly.
- The architecture and the Master PRD doc-generation harnesses both accept a setting name. An unknown name stops the harness before any run and lists the known names. Every run record stores the setting name (or `direct` when a model and effort were given directly), the model and the effort, besides the `FR-01` fields.
- A matrix runner takes a list of fixtures, a list of settings and a number of runs, and runs every fixture × setting × run with all runs of the first setting before the second setting starts. Each run keeps the isolation, preflight, key-reachability probe, checksum check and validity rules of `FR-01`–`FR-03` and `FR-18`. The runner writes one summary file per setting and fixture with the per-run records, run counts by validity, and the median and spread.
- **Budget:** each run has its own uncached-token ceiling (default 400,000, applied as `FR-18` describes), and each setting has a total budget set before it starts; by default it is the planned number of runs (pilot and retries included) times the per-run ceiling (`FR-11`). When a setting's total budget is reached, the runner starts no more runs of that setting, marks its results partial and moves to the next setting. Agent-usefulness runs have their own budget, set the same way.
- **Token counting:** a run's token usage is the sum of its per-call usage (uncached input, cached input, output and reasoning). When Codex reports only cumulative totals for a thread, the run's usage is the last total minus the total the thread had before the run's first call (zero for a new thread), and the record says the values were derived from cumulative totals. Adding up the cumulative totals themselves is never used.
- Codex only in this round: the runner does not support other CLIs (`OQ-06`). The harness tests run with recorded or synthetic Codex event streams and need no live model call.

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
| **Unknown named setting** | Harness stops before any run and lists the known setting names |
| **Per-call usage cannot be read during a run** | Harness stops before the first run and says so |
| **Run reaches the 400,000 uncached-token ceiling** | No further model call starts; the run is kept with the mark `ceiling` and its overshoot, is not valid and not retried, and counts as not finished in the results |
| **Key checksum missing or not matching** | Run or grading pass stops before it starts and says the key is not frozen or has changed |
| **Fewer than 3 valid R4 runs for a fixture and setting** | Verdict is `not enough data`; available scores are published as preliminary |
| **Setting's total budget reached in the matrix runner** | No more runs of that setting start; its results are marked partial; the next setting starts |
| **Catalog key error found after the key was frozen** | Summary reports it; a re-grade with the corrected key publishes both scores |
| **No difference between arms** | The summary says so in its takeaway; the README headline does not claim a gain |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Which CLI runs the primary arms? | Cost / comparability | `Resolved` (owner, 2026-12-06; updated 2026-12-07): cheapest model tier at low effort in whichever supported CLI the operator selects by weekly quota (`FR-11`); the completed `FR-04` run used Codex Luna medium in the Codex sandbox. |
| **OQ-02** | Is one confirmation run on a frontier model allowed for the headline? | Credibility / cost | `Resolved` (owner, 2026-12-06): not in `bench-1`; reconsider after its results (`NG-03`). |
| **OQ-03** | Which fixture repositories? | Effort / reuse | `Resolved` (2026-12-06; updated 2026-12-07): reuse the shared medium fixture (~70 files, Team Billing) for small/medium suites (`FR-04`–`FR-08`, `FR-13`, `FR-15`, `FR-16`) and a shared large multi-layer open-source repository (~3.5k files) for large-repo suites (`FR-13` 1A/1B, `FR-14`). |
| **OQ-04** | Competitor arms in `bench-2`: which tools? | Scope | `Resolved` (owner, 2026-12-06): competitor arms move to `bench-2` (another spec kit for the new-feature stage, another review command for PR review); tools chosen then. |
| **OQ-05** | Does the agent-usefulness test of `FR-18` need a new fixture with clear conventions? | Effort / validity | `Resolved` (2026-12-10): no; the medium fixture already has shared logger, error, money, clock, id and audit helpers and one folder pattern per module. |
| **OQ-06** | Which CLI and models run the R4 round? | Cost / comparability | `Resolved` (owner, 2026-12-10): Codex only, two named settings in this order: `luna-medium` (gpt-6-luna, medium), then `sol-medium` (gpt-6.2-sol, medium); `sol-medium` is outside the cheapest tier by the owner's decision and is labeled in the results (`FR-11`). Other CLIs are not supported in this round. |
| **OQ-07** | How is the 400,000-token ceiling applied when a model call cannot be cut, and what is a setting's total budget? | Cost / validity | `Resolved` (2026-12-10, under the owner's written delegation of problem solving and reversible choices for this round): a post-call stop that stops the agent as soon as the usage reaching the ceiling is read and records the overshoot, including calls already under way, with a preflight stop when per-call usage cannot be read live (`FR-18`); a setting's default budget is planned runs times the ceiling (`FR-19`). |
| **OQ-08** | Confirm the proposed R4 authority-tier accuracy criteria (`FR-18`): separate explicit-requirement and scoped-default accuracy (proposed >= 80% median each, with raw counts alongside percentages), 3×4 authority confusion table (including missing/unprefixed/invalid), over-claim limits (at most 2 invented rules, at most 1 over-claimed requirement, at most 2 combined; gated separately from content wrong statements in measure 5), and full Section 3 hygiene (zero `Local info` items and preserved prefixes)? | R4 scoring rigor and alignment with producer authority tiers | `Resolved` (owner, 2026-12-19): proposed criteria confirmed as drafted; implementation waits on the §6 spec approval gate |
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
| 2026-12-08 | discussion | Scope matrix, FR-01 (docs-only workspace exception), FR-04 status note, FR-09 waves, FR-13 (checks, absent-concern scoring, coverage-first, fixed fact mapping), FR-14 (retired), FR-17; BEN-39, BEN-40, BEN-41, BEN-46..BEN-72 | claude-opus-5-5 | codex gpt-6.2-sol (medium) | budget | private |
| 2026-12-08 | waiver | FR-17 (replacement baseline uses the earlier skill, templates and rules on the same fixture revision), FR-13 (`N/A` command entry must show inapplicability); BEN-49, BEN-69, BEN-72 | - | - | owner: two fixes made after the last affordable review round; no further discussion needed | - |
| 2026-12-08 | approval | items of the 2026-12-08 discussion and waiver rows | - | - | approved by the owner | - |
| 2026-12-08 | waiver | items of the 2026-12-08 discussion row (scope matrix, FR-01, FR-04, FR-09, FR-13, FR-14, FR-17; BEN-39, BEN-40, BEN-41, BEN-46..BEN-72) | - | - | owner: discussion ended on budget; further discussion waived for the whole discussed scope after the cross-model pull request review | - |
| 2026-12-08 | approval | items of the 2026-12-08 discussion and both waiver rows | - | - | approved by the owner | - |
| 2026-12-09 | discussion | FR-13, FR-17; BEN-39, BEN-64, BEN-73–BEN-77 | Gemini 4 Neon (medium) | Claude Opus (medium) | done | private |
| 2026-12-09 | approval | items of the 2026-12-09 discussion row | - | - | approved by the owner | - |
| 2026-12-10 | discussion | §1 scope matrix rows (FR-18, FR-19), NG-03, FR-09 (R4 round), FR-18, FR-19, §6 new edge-case rows, OQ-05–OQ-07; BEN-78–BEN-121 | claude-opus-5-5 (high) | codex gpt-6.2-sol (medium) | done | private |
| 2026-12-10 | approval | items of the 2026-12-10 discussion row (§1 scope matrix rows (FR-18, FR-19), NG-03, FR-09 (R4 round), FR-18, FR-19, §6 new edge-case rows, OQ-05–OQ-07; BEN-78–BEN-121) | - | - | approved by the owner ("Yes, approved", 2026-12-10) | - |
| 2026-12-19 | discussion | FR-18, OQ-08; BEN-83, BEN-122–BEN-130 (p2-r2 snapshot; p2-r3 edits to BEN-127, BEN-131 unreviewed due to reviewer quota error) | Gemini Neon (Medium) | agy claude-opus-5-5-medium | error | private |
| 2026-12-19 | discussion | FR-18, OQ-08; BEN-83, BEN-122–BEN-131 | Gemini Neon (Medium) | claude opus (medium) | done | private |
| 2026-12-19 | approval | items of the preceding 2026-12-19 discussion row (FR-18, OQ-08; BEN-83, BEN-122–BEN-131) | owner | none | Approved by the owner for implementation | private |
| 2026-12-24 | discussion | FR-02 (outside-access check bullet); BEN-132–BEN-134 | claude-opus-5-6 | agy gemini-4-neon-medium | done | private |
| 2026-12-24 | approval | items of the 2026-12-24 discussion row (FR-02 outside-access check bullet; BEN-132–BEN-134) | - | - | approved by the owner | - |
