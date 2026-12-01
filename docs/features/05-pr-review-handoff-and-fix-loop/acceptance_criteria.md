---
id: feature.pr-review-handoff-and-fix-loop.acceptance_criteria
type: acceptance_criteria
feature: pr-review-handoff-and-fix-loop
status: draft
last_updated: 2026-12-01
---

# PR Review Handoff & Iterative Fix Loop (`faber-pr-review-and-fix`) — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for `faber-pr-review` compact output, `result.json` handoff, and the `faber-pr-review-and-fix` orchestration skill using atomic **GIVEN / WHEN / THEN** scenarios.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `AC-01` | `FR-01` | Happy Path | `output=compact` prints only verdict, verified `BLOCKER`/`MAJOR`, unconfirmed criticals, `OQ-n`, and ledger path | `Pending` |
| `AC-02` | `FR-01` | Happy Path | `output=full` remains the default when `output` is omitted | `Pending` |
| `AC-03` | `FR-02` | Happy Path | Every `faber-pr-review` run writes a valid, secret-redacted `result.json` in its `0700` ledger directory | `Pending` |
| `AC-04` | `FR-03` | Happy Path | `faber-pr-review-and-fix` exits immediately with zero edits when `result.json` reports `APPROVE` | `Pending` |
| `AC-05` | `FR-03` | Boundary | `faber-pr-review-and-fix` exits without editing and lists only `OQ-n`/unconfirmed items when verdict is `NEEDS_DECISION` | `Pending` |
| `AC-06` | `FR-04` | Happy Path | Disputed `BLOCKER`/`MAJOR` findings in `cross-model` mode resume the warm `reviewer_conversation_id` via `discuss_round.py` for up to `debate_rounds` | `Pending` |
| `AC-07` | `FR-04` | Boundary | Alignment rounds are skipped automatically when the active agent agrees with all verified findings | `Pending` |
| `AC-08` | `FR-04` | Boundary | Any disputed finding still open after the author's second `REJECT` becomes `STALEMATE` (`OQ-n`) and is never auto-fixed | `Pending` |
| `AC-09` | `FR-05` | Happy Path | Iterative fix loop patches settled `BLOCKER`/`MAJOR` findings, verifies pure fix diff on the warm session, and stops early once all are `ADDRESSED` | `Pending` |
| `AC-10` | `FR-05` | Boundary | Fix loop stops immediately on zero progress (0 new findings addressed), at `max_fix_cycles`, or when `budget` is exhausted | `Pending` |
| `AC-11` | `FR-05` | Error Handling | Closed/merged PRs or lagging local `HEAD` complete read-only review and refuse the fix phase clearly | `Pending` |
| `AC-12` | `FR-05` | Error Handling | Dirty working tree or pre-existing uncommitted edits require explicit confirmation and never alter the user's git stash | `Pending` |
| `AC-13` | `FR-06` | Happy Path | `faber-pr-review-and-fix` installs across all supported AI tools via `faber-spec init` and appears in `faber-spec status` | `Pending` |

---

## 2. BDD Authoring Rules

1. **Behavior Over Implementation:** Describe observable user, CLI, file, or agent outcomes — never internal variable or function names.
2. **Atomic Scenarios:** Each scenario verifies **one** concrete outcome.
3. **Observable Assertions:** Every `THEN` clause states a concrete, verifiable result.

---

## 3. Detailed BDD Scenarios

### Group A: Compact Output & Machine-Readable Handoff (`FR-01`, `FR-02`)

#### Scenario AC-01: Compact output omits non-actionable noise
- **GIVEN:** A pull request review discovers one verified `MAJOR` defect, two `MINOR` suggestions, and three pre-existing `Existing Debt` items.
- **WHEN:** The user runs `faber-pr-review` with `output=compact`.
- **THEN:** The terminal report prints the verdict (`REQUEST_CHANGES`), the single verified `MAJOR` finding, and the ledger path, while omitting `MINOR` suggestions and `Existing Debt` (which remain recorded in the ledger).

#### Scenario AC-02: Full output remains the default
- **GIVEN:** A user invokes `faber-pr-review` without specifying an `output` option.
- **WHEN:** The review completes.
- **THEN:** The terminal report prints the full eight-section review format unchanged from `v0.3.0`.

#### Scenario AC-03: Every review writes a secret-redacted `result.json` handoff file
- **GIVEN:** A pull request diff containing a verified defect and a hardcoded secret token.
- **WHEN:** `faber-pr-review` completes in either `standalone` or `cross-model` mode.
- **THEN:** A valid `result.json` file exists inside the `0700`-permission ledger directory containing the schema version, resolved commit hashes, final verdict, structured actionable findings, unconfirmed critical items, owner questions, uncovered files, checks status, and ledger path, with the plaintext secret masked.

---

### Group B: Orchestration Fast-Path & Cross-Model Alignment (`FR-03`, `FR-04`)

#### Scenario AC-04: Fast-path exit on clean `APPROVE`
- **GIVEN:** A local branch with zero verified `BLOCKER`/`MAJOR` findings, zero open `OQ-n` items, and full diff coverage.
- **WHEN:** The user invokes `faber-pr-review-and-fix`.
- **THEN:** The skill invokes `faber-pr-review` with `output=compact`, reads `verdict: APPROVE` from `result.json`, reports that no actionable issues were found, and exits immediately with zero working-tree edits and zero follow-up model calls.

#### Scenario AC-05: Safe stop on `NEEDS_DECISION`
- **GIVEN:** A pull request whose `result.json` returns `verdict: NEEDS_DECISION` with two open owner questions (`OQ-1`, `OQ-2`) and zero verified `BLOCKER`/`MAJOR` defects.
- **WHEN:** The user invokes `faber-pr-review-and-fix`.
- **THEN:** The skill makes zero working-tree edits and presents only the numbered `OQ-1` and `OQ-2` questions with recommended defaults.

#### Scenario AC-06: Warm-cache cross-model alignment on disputed findings
- **GIVEN:** `faber-pr-review-and-fix` runs in `cross-model` mode with default `debate_rounds=5`, `result.json` reports `REQUEST_CHANGES` with `reviewer_conversation_id` and two `MAJOR` findings, and the active agent verifies on disk that one finding is a false positive.
- **WHEN:** The alignment phase runs within the 7-minute warm cache window.
- **THEN:** The active agent resumes the exact `reviewer_conversation_id` via `discuss_round.py` and `discuss_log.py`, sends only the disputed finding and disk evidence, records the settled outcome (`ACCEPT` / `REJECT` / `PARTIAL`), and proceeds to fix only accepted findings.

#### Scenario AC-07: Zero debate calls when all findings are agreed
- **GIVEN:** `faber-pr-review-and-fix` runs in `cross-model` mode and the active agent confirms every verified `BLOCKER`/`MAJOR` finding on disk without disagreement.
- **WHEN:** The skill transitions from review to fixing.
- **THEN:** Zero alignment rounds are sent to the external reviewer and the skill proceeds directly to the first fix cycle.

#### Scenario AC-08: Second `REJECT` escalates to `STALEMATE` (`OQ-n`)
- **GIVEN:** A disputed `MAJOR` finding remains `OPEN` after the active agent's second `REJECT` ruling during alignment.
- **WHEN:** The ruling is logged.
- **THEN:** The finding is marked `STALEMATE`, moved to the numbered `OQ-n` owner questions list, and excluded from automatic code edits.

---

### Group C: Iterative Fix Cycles, Safety Guards & Packaging (`FR-05`, `FR-06`)

#### Scenario AC-09: Early stop once all settled findings are addressed
- **GIVEN:** `faber-pr-review-and-fix` runs with default `max_fix_cycles=5` on a branch with one settled `MAJOR` defect.
- **WHEN:** Fix cycle 1 patches the defect, user-confirmed checks pass, and verification (resuming the warm reviewer session in `cross-model` mode) marks the finding `ADDRESSED` with zero new regressions.
- **THEN:** The skill stops immediately after cycle 1 without starting cycle 2, leaves edits uncommitted in the working tree, and prints the compact post-fix summary.

#### Scenario AC-10: Zero-progress, cycle-cap, and budget stop enforcement
- **GIVEN:** `faber-pr-review-and-fix` runs a fix cycle where zero remaining `BLOCKER`/`MAJOR` findings transition to `ADDRESSED` (or `max_fix_cycles` / uncached token `budget` is reached).
- **WHEN:** Verification for that cycle completes.
- **THEN:** The skill terminates immediately without starting another cycle, reports the remaining `NOT_ADDRESSED` findings honestly, and never commits or pushes changes.

#### Scenario AC-11: Fix phase refused on closed PR or lagging local checkout
- **GIVEN:** A remote PR that is already merged, or an open PR whose remote head commit differs from the user's local `HEAD`.
- **WHEN:** The user invokes `faber-pr-review-and-fix`.
- **THEN:** The read-only review completes and writes `result.json`, and the fix phase stops without modifying any files while explaining clearly why fixing was refused and how to sync the branch.

#### Scenario AC-12: Non-destructive dirty-tree protection
- **GIVEN:** A local branch with uncommitted user edits in the working tree.
- **WHEN:** `faber-pr-review-and-fix` enters the fix phase.
- **THEN:** The skill pauses for explicit user confirmation before editing, records a pre-fix snapshot without modifying the user's git stash, and asks again if a planned patch must touch a file that already has uncommitted user edits.

#### Scenario AC-13: Multi-agent installation and status reporting
- **GIVEN:** A developer machine with supported AI coding tools installed.
- **WHEN:** The developer runs `faber-spec init --yes` followed by `faber-spec status`.
- **THEN:** `faber-pr-review-and-fix` is installed alongside the other `faber-*` skills, listed by `faber-spec status`, and adds zero always-on global rules.
