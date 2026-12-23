---
trigger: manual
id: faber.documentation-rules
type: documentation_rules
status: verified
# x-release-please-start-version
version: 0.15.0
# x-release-please-end
description: Core invariants for FaberSEP documents (architecture, master PRD, feature PRDs and acceptance criteria) and how they stay in sync with code.
metadata:
  pin-id: docs
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "When editing FaberSEP documents (docs/architecture.md, docs/master-prd.md, docs/features/):"
  pin-rule: "keep frontmatter and IDs stable, update last_updated, set verified only with the owner's approval; before code, behavior changes need a done discussion or owner waiver, then owner approval, in the PRD record."
---

# FaberSEP Documentation Standards & Governance Rules

> **Purpose:** Core invariants for spec-driven software engineering. Both human developers and AI coding agents follow these rules when creating or updating project documentation.

---

## 1. The Tripartite Separation of Concerns

Every project separates three distinct kinds of truth:

1. **Architecture (`docs/architecture.md`) — *HOW the system is built*:** Module boundaries, runtime dependencies, data flow, entry points, and constraints grounded in code.
2. **Product Requirements (`docs/master-prd.md`, `docs/features/<slug>/prd.md`) — *WHAT & WHY*:** Problem statement, users/personas, capabilities, functional requirements (`FR-XX`), boundaries (non-goals), and edge cases in plain product language.
3. **Acceptance Criteria (`docs/features/<slug>/acceptance_criteria.md`) — *HOW we verify it*:** Atomic, testable `GIVEN / WHEN / THEN` behavioral contracts (`AC-XX`) written in user/domain language — never code identifiers.

**Decision and lesson records** (feature 09) keep what a project chose and learned, so a stateless agent does not re-propose a rejected option or fall into a known trap:

- **Feature decision** — one feature's choices between real alternatives: the feature PRD's **Decisions & Rejected Alternatives** section, one row each.
- **Architecture decision record (ADR)** — a choice that cuts across features, is costly to reverse and had real alternatives: `docs/decisions/<NNNN>-<slug>.md`, listed in `docs/architecture.md`. Agents propose one and write it only when the developer agrees.
- **Lesson** — something learned while building or fixing, not chosen: `docs/lessons/<slug>.md`. Agents propose one only for a non-obvious, reusable cause and write it only when the developer agrees.

**Conflict Rule:** When a PRD disagrees with the codebase, the codebase reflects *current reality* and the PRD reflects *intended behavior*. Record the gap explicitly — never invent code to hide a mismatch.

---

## 2. Core Invariants (Non-Negotiable)

1. **Evidence First (Zero Hallucination):**
   - Never guess APIs, CLI flags, routes, formulas, dependencies, or configurations that you have not verified in the codebase or from the user.
   - Record missing or unverified information explicitly as `GAP-XX`.
   - **Absent concerns** (one notation for every document): a concern the document must cover but the code does not show is marked
     - `None` — relevant to this project but not present in the code, followed by the parts of the repository that were checked;
     - `N/A` — does not apply to this project archetype, followed by a one-line reason;
     - `GAP-XX` — the evidence was not enough to decide.
   - The concerns to check are the template's fixed concern rows plus the concerns directly implied by the documented scope, interfaces or dependencies. Write the mark in the template's fixed place for it (the architecture guide's concern rows, or the Checked Concerns table of a PRD), never in a delivery status column. Confirmed README or FAQ limitations can also be recorded in brownfield Master PRD Non-Goals, with the mark and evidence together. In a greenfield draft the absence of code is never evidence: excluded capabilities are non-goals or decisions.
2. **Project-Type Agnostic:**
   - Adapt every template to the actual project archetype (CLI tool, library, MCP server, API service, web app, mobile app, plugin).
   - Never force irrelevant sections (e.g., mobile monetization or UI screens on a headless CLI). Mark non-applicable sections `N/A` with a one-line reason (item 1) or omit clearly marked optional blocks.
3. **No Code Identifiers in PRDs & BDDs:**
   - PRDs and BDD scenarios describe observable user/developer/system behavior, not internal class names, variable names, or private function signatures.
   - Public interfaces (such as CLI commands, HTTP endpoints, or MCP tool names) may be referenced as user-facing touchpoints.
4. **Atomic, Traceable Scenarios:**
   - Every BDD scenario (`AC-XX`) verifies **one** independently observable outcome; after writing, split any scenario with more, then recheck each resulting scenario's requirement link and evidence.
   - Every functional requirement (`FR-XX`) in a feature PRD maps to at least one scenario in the Scenario Coverage Matrix.
   - Scenario Coverage Matrix rows added or updated by a skill use the closed status set `Pending`, `Verified`, `Failed`, `Deprecated` (untouched legacy rows keep their status): `Pending` is the default; `Verified` requires named evidence recorded in the matrix (`Evidence` column or inline: test name or recorded manual run) that covers the whole scenario: the test's setup and action match the `GIVEN` and `WHEN` and its assertions cover every `THEN` outcome, or the manual-run record shows the `GIVEN` state, the `WHEN` action and every `THEN` outcome passing; partial or unclear evidence leaves the row `Pending` with the note `partial: <test>`; `Failed` is used only after an observed failing run; `Deprecated` marks retired scenarios.
5. **Zero Unresolved Placeholders:**
   - Finished documents must never contain bracketed placeholders (`<...>`, `{{...}}`, `[TODO]`, `[TBD]`), unbracketed template instruction prose, or template example rows (rows marked as examples in the template or matching template example text verbatim).
   - Template example values (such as a release number in an example row) are never kept unless the repository gives evidence for that exact value.
   - Inline code spans that document path, CLI, or grammar notation (such as `` `<repo-slug>` `` or `` `<NN>` ``) are exempt.
6. **Surgical Updates & Stability:**
   - Keep frontmatter (`id`, `type`, `status`, `last_updated`) and section ordering stable.
   - Update only the sections affected by a change; mark deprecated capabilities explicitly instead of silently deleting history.

---

## Shared PRD Authoring Rules

1. **Resolve and preflight.** Honor an explicitly selected template. Otherwise check `docs/templates/<name>.md`, then the bundled `../../templates/<name>.md`, then `~/.faber/spec/templates/<name>.md`. Select the first present template. Before any write, read all selected templates and any explicitly requested refresh target. If a selected input is unreadable or all template candidates are missing, stop and report the relevant paths and how to restore or replace the input. Continue without optional sources when evidence or agreed decisions suffice.
2. **Write within the evidence.** Follow the selected template for a new document and preserve existing section order on refresh. Use §2 item 1 for absent concerns and gaps. Record agreed exclusions in non-goals. Distinguish plans and unverified claims from observed behavior or agreed requirements.
3. **Check the result.** Compare the document to its inputs and template. Verify evidence for claims and metrics or mark the uncertainty. Apply §2 item 5 to remove placeholders, instruction prose and example rows. Apply §2 item 6 and §4 for updates.

---

## 3. Canonical Documentation Layout

```text
docs/
├── master-prd.md                        # Product vision, users, workflows, non-goals, KPIs
├── architecture.md                      # System & code architecture, or index for a split guide
├── architecture/                        # Optional component or topic detail documents (Feature 01 FR-10)
├── decisions/                           # Architecture decision records (<NNNN>-<slug>.md)
├── lessons/                             # Lessons learned (<slug>.md), one per file
├── templates/                           # Optional: the repository's own templates, replacing FaberSEP ones of the same name
└── features/
    ├── README.md                        # Feature index with status & links
    └── <NN>-<feature-slug>/
        ├── prd.md                       # Feature PRD (FR-XX)
        └── acceptance_criteria.md       # Feature BDD scenarios (AC-XX)
```

---

## 4. Document Status Lifecycle

- `draft` — Initial synthesis awaiting human review.
- `in_review` — Under review before implementation or release.
- `verified` — Approved by the project owner and aligned with codebase reality.
- A `verified` feature spec that receives a behavior change (§6) moves to `in_review`; the pull request that completes its implementation sets it back to `verified` in the same pull request, and the owner's merge of that pull request is the owner's approval of `verified` (no separate step).
- `stale` — Code has diverged; refresh required.
- For `docs/architecture.md` and `docs/master-prd.md`, a minor wording or date refresh (§6 test) keeps the existing `status`; a substantive refresh moves a `verified` or `stale` document to `in_review` (never back to `draft`), and owner approval (or merging the refresh pull request) returns `in_review` to `verified`.
- `deprecated` — Replaced or retired (link to replacement).

---

## 5. Reserved

*(Package-internal skill naming rules live in `CONTRIBUTING.md`; `§5` is reserved so existing `§6` references remain stable.)*

---

## 6. Review & Approval Record and Discussion Gate

Every feature PRD ends with a **Review & Approval Record** (see `templates/feature-prd.md`). The master PRD and architecture templates carry it as an optional section; the gate below applies only to feature specs.

- **Rows:** one per event (`discussion`, `waiver`, `approval`), appended at the end, never rewritten. A discussion row covers its scope as the text the reviewer last read. The ledger column holds a publishable reference, or `private` when the ledger stays outside the repository; an unreachable ledger does not by itself invalidate a row.
- **Outcomes:** `done` (no blocker or major finding open, routed to the owner, or in stalemate), `cap`, `budget`, `stalemate` (a blocker or major left with the owner or in stalemate), `stopped` (no progress), `error`. Only `done` qualifies. Accepted low-risk, reversible assumptions within the requested scope may remain recorded without owner confirmation, but only when the resulting spec was reviewed and no blocker or major concern remains unresolved; choosing a default alone never closes a finding. These assumptions are not owner approval.
- **Behavior change:** any edit that changes what the feature does or how it is verified — a new feature spec, or an added, removed or reworded requirement, scenario, non-goal or edge-case response whose meaning changes. Wording, spelling, formatting, ordering, a broken-link fix, and status or date updates are not, as long as the meaning stays the same. When unsure, treat the edit as a behavior change.
- **Gate:** before implementation of a behavior change starts, the record needs an owner **approval** row. An approval row may be written only when every changed item has a later qualifying event: a `done` discussion row from a spec review (the reviewer read the changed PRD and acceptance criteria text), or an owner **waiver** row. The owner's answers to open items alone do not qualify. An item whose meaning changes after its qualifying row needs a new qualifying row and a new approval row, even within the same commit; when an agent cannot establish that an item's text is the text the reviewer read, it treats the item as changed.
- **Reviewer:** the model the user picks. Recommend a different model once (ideally another vendor), then follow the user's choice; with a single tool, a stronger model of that tool or the same model in a fresh conversation is accepted. A review run in a tool `faber-discuss` cannot drive is recorded from the user's report.
- **Scope:** a change to an existing spec is discussed on the changed items and what they touch; a new feature spec is discussed as a whole (`whole spec`).
- **Waiver:** only the owner waives, with a reason; an agent never writes a waiver on its own. A waiver qualifies the change for approval directly.
- **Spec first:** a request to change product behavior without a spec edit starts with the spec edit, then the gate, then code.
- **Legacy:** a spec `verified` before its record existed keeps its status, but does not authorize a new behavior change.
