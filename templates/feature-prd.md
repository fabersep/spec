---
id: feature.<feature_slug>.prd
type: prd
feature: <feature_slug>
status: draft # draft | in_review | verified | stale | deprecated
last_updated: YYYY-MM-DD
---

# <Feature Name> — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, user goals, functional requirements (`FR-XX`), boundaries, and edge cases for this feature (**WHAT** and **WHY**). Verification scenarios live in `acceptance_criteria.md`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **<Core Capability>** | `<release>` | `P0 (Must Have)` | [Persona / Caller] | `[Implemented / In Progress / Planned]` |
| **<Secondary Capability>** | `<release>` | `P1 (Should Have)` | [Persona / Caller] | `[Implemented / In Progress / Planned]` |

### Checked Concerns

> Concerns this feature should cover that the code does not show (`rules/documentation-rules.md` §2, item 1): `None` (relevant, not present; say where you checked), `N/A` (does not apply; one-line reason) or `GAP-XX` (not enough evidence). Required when the document is written from code; write `None` for the whole table when nothing is absent.

| Concern | Mark | Evidence or Reason |
| :--- | :--- | :--- |
| [Concern] | `[None / N/A / GAP-XX]` | [Where checked, or why it does not apply] |

---

## 2. Problem Statement & Value

### 2.1 Problem
Explain the specific user or developer friction this feature addresses.

### 2.2 Expected Outcome
State the concrete improvement once this feature is in place.

### 2.3 Expected Scale
State the amounts the design must handle, today and in about a year (records, users, calls, cost per call), or `N/A` when nothing grows. Mark a guess as an assumption.

---

## 3. Explicit Non-Goals

> End a non-goal the owner stated with `(owner)`. An unmarked one was chosen by the author and can be questioned with evidence; until it is changed, it is followed.

- **NG-01:** [What this feature deliberately does NOT include]
- **NG-02:** [Deferred capability or out-of-scope edge case]

---

## 4. Functional Requirements

Write clear, testable requirements in plain product language (avoid internal code identifiers).

### FR-01: <Requirement Title>
- [Observable system behavior and rules]
- [Input/output expectations or constraints]

### FR-02: <Requirement Title>
- [Observable system behavior and rules]

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Trigger / Input"] --> B{"Valid?"}
    B -->|No| C["Clear Error / Guidance"]
    B -->|Yes| D["Core Processing"]
    D --> E["Observable Output / State Change"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Empty / Missing Input** | [Graceful output or explicit error message] |
| **Invalid Configuration / Arguments** | [Validation failure without corrupting state] |
| **Partial Failure / Interrupted Run** | [Safe fallback or clear diagnostic] |

---

## 7. Decisions & Rejected Alternatives

> Only choices where a reasonable alternative was actually considered and rejected, and someone (a person or an agent) is likely to propose it again. One row each; the full argument stays in the linked discussion. **Not here:** choices with no real alternative, implementation details, anything already stated as a non-goal or requirement. Past about six rows most entries are probably noise: keep the ones someone would re-propose and drop the rest. Write `None` when there are none. Choices that cut across features belong in an ADR (`docs/decisions/`).

| Decision | Rejected option(s) | Reason | Link |
| :--- | :--- | :--- | :--- |
| [What was chosen] | [What was rejected] | [One sentence] | [Discussion ledger, pull request, or `private`] |

---

## 8. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | [Unresolved product or technical question] | [Scope / UX / Compatibility] | `Open` |

---

## 9. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
