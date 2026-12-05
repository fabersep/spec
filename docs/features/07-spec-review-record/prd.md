---
id: feature.spec-review-record.prd
type: prd
feature: spec-review-record
status: draft
last_updated: 2026-12-05
---

# Spec Review Record & Discussion Gate — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, user goals, functional requirements (`FR-01`–`FR-09`), boundaries, and edge cases for the **review record**: a section in every feature PRD that records which models discussed the spec, what came out, and who approved it, plus the **discussion gate**: a spec change that alters behavior cannot be approved or implemented until it has been discussed with a reviewer model (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`REV-` prefix). Builds on `02-cli-installer-and-cross-model-discuss` (`faber-discuss`) and `06-pins` (pin text upgrades).

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Review record section in the feature PRD template** | `v0.6.0` | `P0 (Must Have)` | Spec author, owner | `Planned` |
| **Discussion gate in the documentation rules** | `v0.6.0` | `P0 (Must Have)` | Any agent changing a spec or starting code | `Planned` |
| **`faber-discuss` writes the record row** | `v0.6.0` | `P0 (Must Have)` | `faber-discuss` author agent | `Planned` |
| **`faber-new-feature` hands off to discussion** | `v0.6.0` | `P1 (Should Have)` | `faber-new-feature` | `Planned` |
| **Docs pin text names the gate** | `v0.6.0` | `P1 (Should Have)` | Users with the `docs` pin on | `Planned` |
| **Optional record in master PRD and architecture templates** | `v0.6.0` | `P2 (Nice to Have)` | Spec author | `Planned` |
| **`faber-pr-review` notes a missing discussion (advisory)** | `v0.6.0` | `P2 (Nice to Have)` | `faber-pr-review` | `Planned` |

---

## 2. Problem Statement & Value

### 2.1 Problem
The templates record only a document status (`draft` → `verified`). Nothing in a spec shows whether a second model challenged it, which models took part, how the discussion ended, or which revision the owner approved. An agent can therefore move a spec straight from draft to approval and on to code, skipping the cross-model discussion that catches most design and spec gaps before they become code.

### 2.2 Expected Outcome
Every feature PRD carries a short, uniform record of its discussions and its approval. Agents and humans can see at a glance whether a behavior change was discussed, and the rules stop an unapproved or undiscussed behavior change from reaching implementation. Small edits stay cheap: they do not trigger a discussion, and a change triggers a discussion of the changed part only, not of the whole spec.

---

## 3. Explicit Non-Goals

- **NG-01:** No enforcement by a program or CI check in this version; the gate is a documentation rule that agents and skills follow.
- **NG-02:** The record is not required in `master-prd.md` or `architecture.md`; those templates offer it as an optional section (`FR-01`), and the gate (`FR-03`) applies only to feature specs.
- **NG-03:** No retroactive discussion of existing specs; specs approved before this feature keep their status with an empty record.
- **NG-04:** The record does not copy the discussion; it points to the discussion ledger for details.

---

## 4. Functional Requirements

### FR-01: Review Record Section
- The feature PRD template ends with a section **Review & Approval Record** holding one table. Each row is one event: a discussion, a waiver, or an approval.
- Columns: date, kind (`discussion` / `waiver` / `approval`), scope (the whole spec or the changed requirement and scenario IDs), author model, reviewer model, outcome, and a pointer to the discussion ledger.
- Outcomes for a discussion: `done` (no blocker or major finding left open), `cap` or `budget` (stopped by a limit), `stalemate` (open items moved to the owner). A waiver and an approval carry who decided and a one-line reason or the approved revision.
- Rows are appended, never rewritten; the newest row is last.
- The acceptance criteria template does not repeat the record; it points to the PRD's record.
- The master PRD and architecture templates carry the same section marked optional; a project may use it or delete it.

### FR-02: Behavior Change Definition
- A **behavior change** is a new feature spec, or an added, removed, or changed functional requirement (`FR-XX`), acceptance scenario (`AC-XX`), non-goal, or edge-case response.
- Not a behavior change: wording, spelling, formatting, links, ordering, status and date updates, and scenario status updates that follow implementation.

### FR-03: Discussion Gate
- A behavior change cannot be approved (status `verified`) and its implementation must not start until the record has, for that change, a discussion row with outcome `done`, or a waiver row from the owner.
- The reviewer is the model the user picks. A model different from the author's is recommended, ideally from another vendor; when the user has only one tool installed, a stronger model of the same tool, or the same model in a fresh conversation, is accepted. The agent recommends a different model once and then follows the user's choice; the row records both models, so a same-model discussion stays visible.
- A discussion that ended `cap`, `budget`, or `stalemate` does not open the gate until the owner rules on the open items and a new row records the outcome.
- A behavior change made after the last qualifying discussion needs its own discussion row before approval.

### FR-04: Scoped Discussion
- A discussion of a change to an existing spec covers the changed requirements and scenarios and anything they touch, not the whole spec. Its row lists that scope.
- A new feature spec is discussed as a whole (scope `whole spec`).

### FR-05: Owner Waiver
- Only the owner can waive the discussion for a change; the agent records a waiver row with the owner's reason. An agent never writes a waiver on its own judgment.

### FR-06: `faber-discuss` Writes the Record
- At the end of a run that reviewed a spec, `faber-discuss` appends a discussion row to that feature's record (date, scope, author and reviewer models, outcome, ledger path).
- `faber-discuss` still never approves a spec and never writes an approval or waiver row.

### FR-07: `faber-new-feature` Hands Off to Discussion
- After writing a new spec, `faber-new-feature` tells the owner that the next step is a discussion with a second model, and that approval and code come after it.

### FR-08: Docs Pin Names the Gate
- The `docs` pin text says that a behavior change needs a recorded discussion (or the owner's waiver) and the owner's approval before code. The pin stays within the pin length limit (`06-pins` `FR-01`) and reaches installed users through pin text upgrades (`06-pins` `FR-08`).

### FR-09: `faber-pr-review` Notes a Missing Discussion (Advisory)
- When a reviewed change implements a behavior change of a feature spec whose record has no qualifying discussion or waiver row for it, `faber-pr-review` reports one advisory note on the spec-alignment axis.
- The note never blocks: it does not count as a blocker or major finding and does not change the verdict.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Spec written or changed"] --> B{"Behavior change?"}
    B -->|No| F["Owner approval (if needed)"]
    B -->|Yes| C["faber-discuss on the changed scope"]
    C --> D{"Outcome done?"}
    D -->|No| E["Owner rules on open items or waives"]
    E --> C
    D -->|Yes| F
    F --> G["Approval row, status verified"]
    G --> H["Implementation starts"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Only one tool installed; reviewer is the same model** | Accepted when the user chose it; the row shows the same model in both columns. |
| **Spec approved before this feature (empty record)** | Keeps its status; its next behavior change needs a discussion row. |
| **Only wording or format changed** | No discussion needed; no row required. |
| **Spec edited again after a `done` discussion** | Behavior parts of the new edit need a new discussion row before approval. |
| **Discussion stopped by a limit or stalemate** | Gate stays closed until the owner rules and a new row records it. |
| **Repository has no record section yet** | The first agent that records an event adds the section from the template. |

---

## 7. Docs and Contracts to Update at Implementation

- `templates/feature-prd.md` (new last section), `templates/feature-bdd.md` (pointer to the record), `templates/master-prd.md` and `templates/architecture.md` (optional section).
- `skills/faber-pr-review/SKILL.md` (advisory note).
- `rules/documentation-rules.md` (behavior change definition, gate, waiver) and the `docs` pin text.
- `skills/faber-discuss/SKILL.md` (End of Run writes the row), `skills/faber-new-feature/SKILL.md` (handoff).
- `docs/guide.md` and `README.md` where the workflow is described.

---

## 8. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | `faber-pr-review` flags a missing discussion? Owner 2026-12-05: yes, without enforcement (`FR-09`). | Scope | `Closed` |
| **OQ-02** | Record in `master-prd.md` and `architecture.md`? Owner 2026-12-05: optional (`FR-01`, `NG-02`). | Scope | `Closed` |

---

## 9. Review & Approval Record

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
