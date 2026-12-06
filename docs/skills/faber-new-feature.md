# `faber-new-feature` — Greenfield Feature Specification

Turn a feature idea into an owner-ready, one-page `prd.md` and atomic `acceptance_criteria.md` (BDD) aligned with your repository's `docs/master-prd.md` and `docs/architecture.md` — before writing any implementation code.

- **Invocation:** Call before building any new capability.
- **Prerequisites:** None (works in any repository, with or without existing `docs/`).

---

## How to Use It (Examples: Simple → Detailed)

### Level 1 — Simplest (One-Line Idea)

The skill reads your existing `docs/master-prd.md`, `docs/architecture.md`, and `docs/features/README.md`, then asks 3–5 concise numbered questions (with recommended defaults) before writing the spec:

- Natural language:
  > *"Run `faber-new-feature` for: users can export their data as CSV."*
  > *"Run `faber-new-feature` to specify dark mode support."*
- Slash command:
  > *"/faber-new-feature users can export their data as CSV"*

### Level 2 — Providing Scope & Constraints Upfront

When you already know the boundaries, state them upfront so the skill asks fewer questions (or proceeds directly with stated assumptions):

- Natural language:
  > *"Run `faber-new-feature` for: API key rotation. Callers are authenticated admins via CLI and REST API. Keys expire after 90 days, old keys remain valid for a 24-hour grace window. Non-goal: automated email reminders in v1."*

### Level 3 — Naming the Feature Slug or Number

- Natural language:
  > *"Run `faber-new-feature` for feature `05-webhook-retries`: exponential backoff up to 5 attempts, dead-letter queue on final failure, no UI dashboard in v1."*

---

## What It Checks & Clarifies

Before writing files, the skill evaluates your request across **5 dimensions**:
1. **Caller / Persona:** Who triggers this feature and what permissions/context do they have?
2. **Happy Path vs. Edge Cases:** What happens on empty input, invalid arguments, conflicts, or failures?
3. **State / Persistence:** Is anything stored on disk, cached, or stateless?
4. **External Interfaces / Compatibility:** Does it change a CLI flag, API, MCP schema, or file format?
5. **Boundaries / Non-Goals:** What is explicitly out of scope for v1?

If key dimensions are missing, it asks **3–5 numbered questions** (each with a recommended default) and waits for your answers.

---

## How the Flow Works

1. Loads `rules/documentation-rules.md`, `templates/feature-prd.md`, and `templates/feature-bdd.md`.
2. Reads existing `docs/master-prd.md`, `docs/architecture.md`, and `docs/features/README.md` (to pick the next sequential `<NN>` number and avoid slug collisions).
3. Clarifies missing dimensions (or states brief assumptions when already complete).
4. Generates `prd.md` and `acceptance_criteria.md` (`status: draft`) and updates `docs/features/README.md`.
5. Presents a short key-point summary, says the next step is a `faber-discuss` review of the whole spec (or your waiver) before approval and code, and reminds you to run `faber-standards` at the start of implementation.

---

## Outputs

```text
docs/features/
├── README.md                          # Updated index table
└── <NN>-<slug>/
    ├── prd.md                         # Functional requirements (FR-XX), edge cases, non-goals (status: draft)
    └── acceptance_criteria.md         # Atomic GIVEN / WHEN / THEN scenarios (AC-XX) mapped to FR-XX
```

### Quality Guarantees

- Every `FR-XX` maps to at least one atomic `AC-XX` scenario in the Scenario Coverage Matrix.
- Plain product/behavioral language only — zero internal variable, function, or class names in BDD scenarios.
- Zero unresolved template placeholders (`<...>`, `{{...}}`, `[TODO]`).
