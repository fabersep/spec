---
id: feature.pr-review-handoff-and-fix-loop.prd
type: prd
feature: pr-review-handoff-and-fix-loop
status: draft
last_updated: 2026-12-01
---

# PR Review Handoff & Iterative Fix Loop (`faber-pr-review-and-fix`) — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, functional requirements (`FR-01`–`FR-06`), boundaries, and edge cases for adding a compact output mode and machine-readable handoff file to `faber-pr-review`, plus a dedicated orchestration skill (`faber-pr-review-and-fix`) that chains review, optional cross-model finding alignment, and bounded iterative fixing (**WHAT** and **WHY**). Verification scenarios live in `acceptance_criteria.md`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **`faber-pr-review` Compact Output Mode (`output=compact`)** | `v0.4.0` | `P0 (Must Have)` | Developer / Orchestration skill needing only actionable defects | `Planned` |
| **Machine-Readable Handoff File (`result.json`)** | `v0.4.0` | `P0 (Must Have)` | Downstream skills or local scripts reading review results | `Planned` |
| **Orchestration Skill (`faber-pr-review-and-fix`) with Fast-Path Exit** | `v0.4.0` | `P0 (Must Have)` | Developer wanting end-to-end review + fix only when issues exist | `Planned` |
| **Bounded Cross-Model Alignment Before Fixing (`debate_rounds`)** | `v0.4.0` | `P1 (Should Have)` | Developer using two models to settle disputed PR findings before editing | `Planned` |
| **Bounded Iterative Surgical Fix & Verify Cycles (`max_fix_cycles`)** | `v0.4.0` | `P0 (Must Have)` | Developer resolving multiple `BLOCKER`/`MAJOR` defects cleanly | `Planned` |
| **Multi-Agent Packaging & Per-Skill Reference Docs** | `v0.4.0` | `P0 (Must Have)` | Developer running `faber-spec init` across supported AI tools | `Planned` |

---

## 2. Problem Statement & Value

### 2.1 Problem
`faber-pr-review` is intentionally bounded to a single review pass (plus at most one short verification pass in `fix` mode) and always prints a full eight-section Markdown report including non-blocking `Existing Debt` and verbose prose. When a developer wants a two-model workflow where a reviewer inspects a PR, both models briefly align on disputed findings (as in `faber-discuss`), and the primary coding agent iterates until verified `BLOCKER`/`MAJOR` issues are resolved — or wants a downstream skill to consume only the actionable defects without noise — two gaps exist:
1. `faber-pr-review` has no compact/actionable-only output setting and no structured handoff file for another skill to consume cleanly.
2. There is no separate orchestration skill that chains `faber-pr-review` into a bounded align-and-fix loop while exiting immediately with zero extra cost when the PR is already clean.

### 2.2 Expected Outcome
`faber-pr-review` remains fast, deterministic, and unchanged in its core `1+1` guarantee, while gaining an optional `output=compact` mode and a secret-redacted `result.json` handoff file in its ledger directory. A new sibling skill, `faber-pr-review-and-fix`, invokes `faber-pr-review`, stops immediately when `verdict` is `APPROVE`, escalates owner questions when `verdict` is `NEEDS_DECISION`, and runs a strictly bounded alignment + surgical fix + verification loop only when verified `BLOCKER` or `MAJOR` issues require code changes.

---

## 3. Explicit Non-Goals

- **NG-01 (No Change to `faber-pr-review` Core `1+1` Cap):** `faber-pr-review` itself never runs multi-round debate loops or more than 2 passes; multi-round alignment and iterative fix cycles live exclusively in `faber-pr-review-and-fix`.
- **NG-02 (No Automatic Commit, Push, Merge, or Release):** Neither skill ever commits, pushes, merges pull requests, or triggers deployments automatically.
- **NG-03 (No Auto-Fixing `MINOR`, `Existing Debt`, or `OQ-n`):** Only settled, disk-verified technical `BLOCKER` and `MAJOR` findings trigger code edits.
- **NG-04 (No Unbounded Token Burn or Infinite Loops):** Although round defaults are generous (`5` for debate and `5` for fix cycles, user-configurable) because warm prompt caches make follow-up rounds cheap, every run enforces a strict shared uncached token `budget` (default `500000`), automatic `STALEMATE` escalation after a second `REJECT` on the same finding, and an automatic zero-progress stop if a fix cycle addresses no new findings.
- **NG-05 (No Unconfirmed Execution of Untrusted Tests or Scripts):** Local test/lint/build commands always require explicit user confirmation before running.

---

## 4. Functional Requirements

### FR-01: Compact Output Mode in `faber-pr-review` (`output=full|compact`)
- `faber-pr-review` accepts an optional `output` setting with values `full` (default, existing behavior) and `compact`.
- When `output=compact` is selected, the terminal report includes **only**:
  1. Final verdict (`APPROVE` | `REQUEST_CHANGES` | `NEEDS_DECISION`),
  2. Verified actionable `BLOCKER` and `MAJOR` findings (ID, severity, axis, confidence, anchor, evidence, minimal proposed fix),
  3. Unconfirmed `BLOCKER`/`security` items (if any),
  4. Numbered owner questions (`OQ-n`, if any),
  5. Uncovered/truncated source files warning (if any),
  6. Ledger path (and token/model summary in `cross-model` mode).
- `output=compact` omits `Existing Debt`, `MINOR` findings, and verbose narrative prose from the terminal report while still recording the full details in the ledger directory.

### FR-02: Secret-Redacted Machine-Readable Handoff File (`result.json`)
- Every `faber-pr-review` run (in both `standalone` and `cross-model` modes, and in both `output=full` and `output=compact`) writes a secret-redacted `result.json` file inside its `0700`-permission ledger directory alongside `summary.md`.
- `result.json` uses a fixed, versioned JSON contract containing:
  - Schema version, target identifier, resolved `base` and `head` commit hashes (or `working-tree`), `engine_mode`, and `verdict`,
  - `reviewer_conversation_id` and `last_round_timestamp` (when `engine_mode=cross-model`) so downstream orchestration can resume the same warm-cache reviewer session directly,
  - `actionable_findings`: array of verified findings above the confidence threshold (each with `id`, `severity`, `axis`, `confidence`, `anchor`, `evidence`, `proposed_fix`),
  - `unconfirmed_critical`: array of low-confidence `BLOCKER` or `security` items,
  - `owner_questions`: array of numbered `OQ-n` items with plain-language description and recommended default,
  - `uncovered_files`: array of truncated or uncovered source file paths,
  - `checks_status` and `ledger_path`.
- All known secret patterns are masked in `result.json` before the run finishes, matching the same redaction guarantee as `summary.md`.

### FR-03: Orchestration Skill (`faber-pr-review-and-fix`) — Invocation & Fast-Path Exit
- Starts only when the user explicitly asks for `faber-pr-review-and-fix` or `/faber-pr-review-and-fix` (never unprompted).
- Prints a one-line confirmation of resolved target and options (`engine_mode`, `debate_rounds`, `max_fix_cycles`, `confidence`, `cli`/`model`/`budget`) before starting.
- Invokes `faber-pr-review` in read-only review mode with `output=compact` and reads the resulting `result.json` handoff file.
- Branches deterministically on `verdict`:
  - **`APPROVE`:** Exits immediately with a concise confirmation that no actionable issues were found, making zero edits and zero additional model calls.
  - **`NEEDS_DECISION`:** Exits without editing code and presents only the numbered `OQ-n` owner questions, unconfirmed `BLOCKER`/`security` items, or uncovered files for human decision.
  - **`REQUEST_CHANGES`:** Proceeds to `FR-04` and `FR-05` using only the verified `BLOCKER` and `MAJOR` findings from `result.json`.

### FR-04: Warm-Cache Cross-Model Alignment Before Fixing (`debate_rounds`)
- Applies only when `engine_mode=cross-model`, `verdict` is `REQUEST_CHANGES`, and `debate_rounds > 0` (default `5` in `cross-model` mode, `0` in `standalone` mode; user-configurable, governed by the shared uncached token `budget`, default `500000`).
- Reuses the shared `faber-discuss` runner (`discuss_round.py`), ruling logger (`discuss_log.py`), and ruling/stalemate protocol directly — **resuming the exact `reviewer_conversation_id` from `result.json`** while within the 7-minute warm prompt-cache window (switching to a compact cold packet only if the cache has expired and prior input exceeded 30K tokens).
- If the active agent agrees with every verified `BLOCKER`/`MAJOR` finding from `result.json`, it skips debate immediately (`0` rounds) and proceeds directly to fixing (`FR-05`).
- If the active agent disputes any finding after checking files on disk, it sends only the disputed finding IDs, rulings, and disk evidence for up to `debate_rounds` rounds within the remaining `budget`.
- Each disputed finding is settled as `ACCEPT` (will be fixed), `REJECT` (agreed false positive, dropped and logged), `PARTIAL` (adjusted minimal fix), or `OWNER` / `STALEMATE` (any finding still open after the author's second `REJECT` automatically becomes `STALEMATE`, moves to `OQ-n`, and is never auto-fixed).

### FR-05: Budget- & Progress-Bounded Iterative Surgical Fix Loop (`max_fix_cycles`)
- Enforces the same pre-fix safety gates as `faber-pr-review`: refuses closed/merged PRs, requires local `HEAD` to match the reviewed PR head, stops for explicit confirmation on a dirty working tree (and before touching any file with pre-existing uncommitted edits), and takes a non-destructive pre-fix snapshot.
- In each fix cycle (default `max_fix_cycles=5`, user-configurable, sharing the run's uncached token `budget`):
  1. Applies minimal surgical edits in the working tree strictly for remaining settled technical `BLOCKER`/`MAJOR` findings.
  2. Re-runs user-confirmed local checks/tests and records before/after counts.
  3. Verifies only the pure fix diff against the remaining finding IDs (resuming the same warm-cache `reviewer_conversation_id` in `cross-model` mode, or running a same-model re-read in `standalone` mode).
  4. Marks each finding `ADDRESSED` or `NOT_ADDRESSED` and checks for new `BLOCKER`/`MAJOR` regressions.
- Stops immediately when **any** stop condition is met:
  1. All settled `BLOCKER`/`MAJOR` findings are `ADDRESSED` with zero new regressions, OR
  2. **Zero-progress guard:** a fix cycle addresses zero new findings (prevents spinning on an intractable defect), OR
  3. `max_fix_cycles` or the shared uncached token `budget` is reached.
- Reports any remaining `NOT_ADDRESSED` items honestly without looping further, leaves all edits uncommitted in the working tree, and outputs a compact final summary (initial verdict, per-cycle progress, checks before/after, remaining open/owner items, token stats, and ledger path).

### FR-06: Multi-Agent Packaging, Installer & Documentation Sync
- Ships under `skills/faber-pr-review-and-fix/` with `SKILL.md` and dual path resolution (`../..` and `~/.faber/spec/` fallback).
- Installs automatically via `faber-spec init` across Antigravity, Claude Code / Desktop, OpenAI Codex, and Cursor, and is listed by `faber-spec status`.
- Updates both plugin manifests (`plugin.json`, `.claude-plugin/plugin.json`), `docs/skills/faber-pr-review.md`, a new `docs/skills/faber-pr-review-and-fix.md`, `README.md`, and automated test suites.
- Adds zero idle token overhead when not invoked.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["User invokes faber-pr-review-and-fix<br/>(target, engine_mode, debate_rounds, max_fix_cycles)"] --> B["Run faber-pr-review (action=review, output=compact)<br/>-> writes ledger/result.json"]
    B --> C{"Read result.json verdict"}
    C -->|APPROVE| Z1["Stop cleanly: zero issues,<br/>zero edits, zero extra calls"]
    C -->|NEEDS_DECISION| Z2["Stop without editing:<br/>present OQ-n / unconfirmed items"]
    C -->|REQUEST_CHANGES| D{"cross-model & debate_rounds > 0<br/>& any disputed BLOCKER/MAJOR?"}
    D -->|No| E["Proceed with settled BLOCKER/MAJOR list"]
    D -->|Yes| F["Run 1..debate_rounds read-only alignment<br/>(ACCEPT / REJECT / PARTIAL / STALEMATE->OQ-n)"]
    F --> E
    E --> G["Pre-fix safety guards &<br/>non-destructive snapshot"]
    G --> H["Fix Cycle k (1..max_fix_cycles):<br/>Surgical patch + confirmed checks + pure fix diff verify"]
    H --> I{"All BLOCKER/MAJOR ADDRESSED<br/>& 0 new regressions?"}
    I -->|Yes| Z3["Stop cleanly: report compact post-fix status<br/>(uncommitted edits in working tree)"]
    I -->|No| J{"k < max_fix_cycles &<br/>budget remaining?"}
    J -->|Yes| H
    J -->|No| Z3
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **`faber-pr-review` returns `APPROVE` with zero findings** | `faber-pr-review-and-fix` stops immediately with a short confirmation; no working-tree edits, no debate, and no extra model calls occur. |
| **`faber-pr-review` returns `REQUEST_CHANGES` with only `MINOR` or `Existing Debt`? (impossible by verdict table) / `NEEDS_DECISION` with only `OQ-n`** | Never edits code; presents only the numbered `OQ-n` owner questions and exits cleanly. |
| **All `BLOCKER`/`MAJOR` findings are accepted without disagreement** | Skips cross-model alignment rounds completely (`0` debate calls) and proceeds straight to fixing. |
| **Disputed finding remains unresolved after `debate_rounds`** | Marks the finding `STALEMATE`, moves it to `OQ-n` for the human owner, and excludes it from automatic patching. |
| **External reviewer CLI fails (quota/auth/timeout) during debate or verification** | Reports the exact failure without silent model switching, preserves any uncommitted edits safely, and offers `standalone` fallback or clean exit. |
| **Local `HEAD` lags the remote PR head or PR is closed/merged** | Review pass still completes read-only, then `faber-pr-review-and-fix` refuses the fix phase with a clear explanation of how to check out/sync the branch. |
| **Secret detected in PR diff** | Secret values are redacted in both `summary.md` and `result.json`; in `cross-model` mode, the pre-send secret warning pauses for user confirmation before any external call. |
| **Fix cycle introduces a new `BLOCKER`/`MAJOR` regression** | Flagged in the verification step; if another cycle remains within `max_fix_cycles` and budget, it is targeted next; otherwise the loop stops and reports the regression honestly. |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Recommended Default | Impact | Status |
| :--- | :--- | :--- | :--- | :--- |
| **OQ-01** | Default `debate_rounds` and `budget` in `faber-pr-review-and-fix`? | `debate_rounds=5` (user-configurable), shared `budget=500000` uncached tokens, reusing the warm `reviewer_conversation_id` via `discuss_round.py`/`discuss_log.py` (2nd `REJECT` -> `STALEMATE`) | Warm-cache efficiency & thorough alignment | `Decided` |
| **OQ-02** | Default `max_fix_cycles` and loop-safety guard in `faber-pr-review-and-fix`? | `max_fix_cycles=5` (user-configurable) plus zero-progress guard (stops immediately if a cycle addresses 0 new findings) and shared `budget` cap | Convergence without spinning | `Decided` |
| **OQ-03** | Should `faber-pr-review` keep its existing `action=fix` (quick `1+1`) alongside the new `faber-pr-review-and-fix` skill? | Yes — keep `faber-pr-review` backwards-compatible for quick `1+1` runs, while `faber-pr-review-and-fix` owns compact handoff + warm-cache debate + iterative fix cycles | Backwards compatibility / UX clarity | `Decided` |
