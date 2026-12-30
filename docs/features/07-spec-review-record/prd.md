---
id: feature.spec-review-record.prd
type: prd
feature: spec-review-record
status: in_review
last_updated: 2026-12-30
---

# Spec Review Record & Discussion Gate — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, user goals, functional requirements (`FR-01`–`FR-11`), boundaries, and edge cases for the **review record**: a section in every feature PRD that records which models discussed the spec, what came out, and who approved it, plus the **discussion gate**: a spec change that alters behavior cannot be approved or implemented until it has been discussed with a reviewer model (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`REV-` prefix). Builds on `02-cli-installer-and-cross-model-discuss` (`faber-discuss`) and `06-pins` (pin text upgrades).

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Review record section in the feature PRD template** | `v0.6.0` | `P0 (Must Have)` | Spec author, owner | `Implemented` |
| **Discussion gate in the documentation rules** | `v0.6.0` | `P0 (Must Have)` | Any agent changing a spec or starting code | `Implemented` |
| **`faber-discuss` writes the record row** | `v0.6.0` | `P0 (Must Have)` | `faber-discuss` author agent | `Implemented` |
| **`faber-new-feature` hands off to discussion** | `v0.6.0` | `P1 (Should Have)` | `faber-new-feature` | `Implemented` |
| **Docs pin text names the gate** | `v0.6.0` | `P1 (Should Have)` | Users with the `docs` pin on | `Implemented` |
| **Optional record in master PRD and architecture templates** | `v0.6.0` | `P2 (Nice to Have)` | Spec author | `Implemented` |
| **`faber-pr-review` notes a missing discussion (advisory)** | `v0.6.0` | `P2 (Nice to Have)` | `faber-pr-review` | `Deprecated` |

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
- **NG-04:** The record does not copy the discussion; it points to the discussion ledger for details, and the ledger may be private.

---

## 4. Functional Requirements

### FR-01: Review Record Section
- The feature PRD template ends with a section **Review & Approval Record** holding one table. Each row is one event: a discussion, a waiver, or an approval.
- Columns: date, kind (`discussion` / `waiver` / `approval`), scope, author model, reviewer model, outcome, and ledger.
- **Scope** lists the requirement and scenario IDs the event covers; for an item without an ID (a non-goal, an edge-case row, a deleted item) it names the section and the item's first words; a new feature spec uses `whole spec`.
- **Outcome** of a discussion: `done` (the review ended with no blocker or major finding left open, routed to the owner, or in stalemate), `cap` or `budget` (stopped by a limit), `stalemate` (a blocker or major finding left with the owner or in stalemate), `stopped` (no progress between rounds), `error` (the run failed). Every way a run can end maps to exactly one of these; only `done` qualifies. A waiver carries the owner's one-line reason; an approval carries the owner's name or role.
- **Ledger** is a reference the project can publish: a repository path, a link, or the word `private` when the ledger is kept outside the repository. A row stays valid when its ledger cannot be reached.
- Rows are appended, never rewritten; the newest row is last.
- A discussion row covers its scope **as the text the reviewer last read**. `faber-discuss` keeps a snapshot of that text in its ledger. Before appending a qualifying row, the author compares the current scoped PRD and acceptance criteria text with that final snapshot; if a behavior edit landed in between, the row is recorded but the edited items are not covered, and its scope leaves them out (for example `whole spec except AC-04`).
- An unreachable ledger does not by itself invalidate a row; the rule in `FR-03` for uncertain coverage still applies.
- The acceptance criteria template does not repeat the record; it points to the PRD's record.
- The master PRD and architecture templates carry the same section marked optional; a project may use it or delete it.

### FR-02: Behavior Change Definition
- A **behavior change** is any edit that changes what the feature does or how it is verified: a new feature spec, or an added, removed, or reworded requirement, acceptance scenario, non-goal, or edge-case response whose meaning changes.
- Not a behavior change, as long as the meaning stays the same: wording, spelling, formatting, ordering, fixing a broken link, status and date updates, and scenario status updates that follow implementation. An edit of this kind that changes meaning (for example a link that now points to a different prerequisite) is a behavior change.
- When the agent is unsure, it treats the edit as a behavior change.

### FR-03: Discussion Gate
- A behavior change needs an **approval row** from the owner before its implementation starts. An approval row may be written only when, for every item of that change, the record has a later qualifying event: a discussion row with outcome `done`, or a waiver row.
- A discussion row qualifies only if the reviewer read the changed PRD and acceptance criteria text (a spec review); a design discussion that ended before any spec text existed does not qualify.
- `cap`, `budget`, `stalemate`, `stopped` and `error` do not qualify. After them the valid paths are a new discussion that ends `done` or an owner waiver; the owner's answers to open items alone do not qualify.
- A behavior edit to an item (in the PRD or the acceptance criteria) made after the last qualifying row for that item was appended needs a new qualifying row and a new approval row, whether or not the edit and the row land in the same commit. This holds both for new items and for changed meaning under an existing ID. When the agent cannot establish that an item's text is the text the reviewer read, it treats the item as changed.
- The reviewer is the model the user picks. A model different from the author's is recommended, ideally from another vendor; when the user has only one tool installed, a stronger model of the same tool, or the same model in a fresh conversation, is accepted. The agent recommends a different model once and then follows the user's choice; the row records both models.
- When the user's reviewer tool is one `faber-discuss` cannot drive, the user may run the review elsewhere and tell the agent the outcome; the agent records the row with that outcome and the user as the source of the ledger reference.

### FR-04: Status and Approval
- The approval row, not the document status, is what allows implementation to start.
- A `verified` spec that receives a behavior change moves to `in_review`.
- The pull request that completes the implementation of an approved change sets the PRD and acceptance criteria status to `verified` in the same pull request. The owner's merge of that pull request is the owner's approval of `verified`; no separate step follows. A pull request that is not merged leaves the status unchanged. When a change is implemented over several pull requests, the last one sets `verified`.
- A spec that is `verified` without a record (approved before this feature) does not authorize a new behavior change; that change follows the gate.

### FR-05: Scoped Discussion
- A discussion of a change to an existing spec covers the changed items and anything they touch, not the whole spec. Its row lists that scope.
- A new feature spec is discussed as a whole: the reviewer is given the full PRD and acceptance criteria, and the row's scope is `whole spec`.

### FR-06: Owner Waiver
- Only the owner can waive the discussion for a change; the agent records a waiver row with the owner's reason. An agent never writes a waiver on its own judgment.
- A waiver qualifies the change for approval directly; no discussion follows it.

### FR-07: `faber-discuss` Writes the Record
- At the end of a run that reviewed spec text (`phase=spec` or `both`), the author agent appends one discussion row to that feature's record with the run's outcome, including `cap`, `budget`, `stalemate` and `error`. A `phase=discuss` run writes no row.
- For an existing spec, the review edits only the changed items and keeps the existing record and status lifecycle; it does not rewrite the documents as new drafts.
- When the row cannot be written, the run reports that, and the gate stays closed for the change.
- `faber-discuss` still never approves a spec and never writes an approval or waiver row.

### FR-08: `faber-new-feature` Hands Off to Discussion
- After writing a new spec, `faber-new-feature` still gives the short key-point summary and the coding-standards reminder, and adds that the next step is a discussion with a reviewer model (or the owner's waiver), before approval and code.

### FR-09: Docs Pin Names the Gate
- The `docs` pin keeps its current guarantees (stable frontmatter and IDs, `last_updated`, no `verified` without the owner) and adds that a behavior change needs a recorded `done` discussion or the owner's waiver, then the owner's approval, before code.
- It stays within the pin limits (`06-pins` `FR-01`: condition plus rule at most 300 characters, all pins at most 1,500) and reaches installed users through pin text upgrades (`06-pins` `FR-08`): global blocks on the next `init`, repository blocks through the refresh command that `faber-spec pins --repo` prints.

### FR-10: `faber-pr-review` Notes a Missing Discussion (Advisory)
- **Deprecated** on 2026-12-30: the short review skill has no rule of its own for this. The gate before code (`FR-04`) is unchanged.
- When a reviewed change implements a behavior change of a feature spec and neither the base nor the head record has a qualifying discussion or waiver row for it, `faber-pr-review` reports one advisory note on the spec-alignment axis. A missing approval row alone does not earn the note; the implementation gate still requires approval. The base record stays the authority for rules; the head record is read as review data.
- The note never counts as a blocker, major finding or owner question, does not change the verdict, and is never auto-fixed. It appears in both the full and the compact report.

### FR-11: Behavior Change Without a Spec Edit
- When an agent is asked to change product behavior and the spec is not updated, it updates the spec first, and the change goes through the gate before code (owner flow: spec first, then code).

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Spec written or changed"] --> B{"Behavior change?"}
    B -->|No| Z["No gate"]
    B -->|Yes| C{"Owner waives?"}
    C -->|Yes| W["Waiver row"]
    C -->|No| D["faber-discuss on the changed scope"]
    D --> E{"Outcome done?"}
    E -->|No| C
    E -->|Yes| R["Discussion row"]
    W --> F["Owner approval row"]
    R --> F
    F --> H["Implementation starts"]
    H --> V["Code matches spec: status verified"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Only one tool installed; reviewer is the same model** | Accepted when the user chose it; the row shows the same model in both columns. |
| **User's tool cannot be driven by `faber-discuss`** | The user runs the review elsewhere; the agent records the outcome the user reports. |
| **Spec approved before this feature (empty record)** | Keeps its status; its next behavior change follows the gate. |
| **Only wording or format changed, meaning the same** | No discussion needed; no row required. |
| **Existing requirement reworded with a new meaning after a `done` row** | Needs a new qualifying row and a new approval row. |
| **Discussion ended `cap`, `budget`, `stalemate`, `stopped` or `error`** | Row recorded; gate stays closed until a later `done` row or a waiver. |
| **Row could not be written** | The run says so; the gate stays closed. |
| **Ledger is private or unreachable** | The row stays valid; the ledger column says `private` or holds the last known reference. |
| **A behavior edit and an older `done` row land in one commit** | The row does not cover the edited item; a new qualifying row is needed. |
| **A major finding was routed to the owner and the reviewer said DONE** | The outcome is `stalemate`, not `done`. |
| **Repository has no record section yet** | The first agent that records an event adds the section from the template. |

---

## 7. Docs and Contracts to Update at Implementation

- `templates/feature-prd.md` (new last section), `templates/feature-bdd.md` (pointer to the record), `templates/master-prd.md` and `templates/architecture.md` (optional section).
- `rules/documentation-rules.md` (behavior change definition, gate, waiver) and the `docs` pin text.
- `skills/faber-discuss/SKILL.md` (End of Run writes the row), `skills/faber-new-feature/SKILL.md` (handoff).
- `docs/guide.md` and `README.md` where the workflow is described.

---

## 8. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | `faber-pr-review` flags a missing discussion? Owner 2026-12-05: yes, without enforcement (`FR-10`). | Scope | `Closed` |
| **OQ-02** | Record in `master-prd.md` and `architecture.md`? Owner 2026-12-05: optional (`FR-01`, `NG-02`). | Scope | `Closed` |
| **OQ-03** | A review run in a tool `faber-discuss` cannot drive may be recorded by hand? Decided: yes (`FR-03`), in line with the owner's "no forcing" for single-tool users. | Scope | `Closed` |
| **OQ-04** | Is a publishable ledger reference (or `private`) enough in a public repository? Decided: yes (`FR-01`). | Privacy | `Closed` |
| **OQ-05** | Show the advisory note in the compact PR report too? Decided: yes (`FR-10`). | UX | `Closed` |
| **OQ-06** | Does the gate apply to a code request that changes behavior without a spec edit? Decided: yes, spec first (`FR-11`), per the owner's spec-first flow. | Scope | `Closed` |

---

## 9. Review & Approval Record

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-05 | discussion | whole spec | claude-opus-5-5 | codex gpt-6.2-sol (medium) | done | private |
| 2026-12-05 | approval | whole spec | - | - | approved by the owner | - |
| 2026-12-06 | waiver | FR-04 (verified set by the implementing pull request), REV-35, REV-54 | - | - | waived by the owner: small change, no discussion needed | - |
| 2026-12-06 | approval | FR-04, REV-35, REV-54 | - | - | approved by the owner | - |
| 2026-12-30 | waiver | `FR-10` retired; `REV-23`, `REV-24`, `REV-46`, `REV-47`, `REV-50` | Claude Opus 5.6 | none | Owner asked for the short review skill without a discussion with a second model | private |
| 2026-12-30 | approval | items of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
