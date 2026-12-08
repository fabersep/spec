---
id: feature.antigravity-spec-plugin.prd
type: prd
feature: antigravity-spec-plugin
status: draft
last_updated: 2026-12-08
---

# Antigravity Spec Plugin — Product Requirements Document (PRD)

> **Purpose:** Defines the `faber-spec` Antigravity plugin bundle (first shipped in `v0.1.0`): project-agnostic documentation templates, governance rules, and the four core `faber-*` workflow skills. The installer, other tools and `faber-discuss` are feature 02. Verification scenarios live in `acceptance_criteria.md`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Antigravity Plugin Manifest (`faber-spec`)** | `v0.1.0` | `P0 (Must Have)` | Developer using Antigravity | `Implemented` |
| **Project-Agnostic Core Templates & Rules** | `v0.1.0` | `P0 (Must Have)` | Coding Agent / Developer | `Implemented` |
| **Brownfield Docs Skills (`faber-init-arch`, `faber-init-prd`, `faber-extract-features`)** | `v0.1.0` | `P0 (Must Have)` | Maintainer of existing repo | `Implemented` |
| **Greenfield Feature Skill (`faber-new-feature`)** | `v0.1.0` | `P0 (Must Have)` | Developer adding a feature | `Implemented` |
| **Absent-concern notation and fixed template places (`FR-05`)** | `v0.9` | `P0 (Must Have)` | Coding Agent / Reader of generated docs | `Planned` |
| **Multi-component architecture coverage (`FR-06`)** | `v0.9` | `P0 (Must Have)` | Maintainer of a multi-component repo | `Planned` |

---

## 2. Problem Statement & Value

### 2.1 Problem
Developers using Antigravity need a repeatable way to produce Master PRDs, architecture guides, and BDD feature specs without copying template directories into every repository or manually prompting the agent with long instructions.

### 2.2 Expected Outcome
Installing `faber-spec` once makes four `faber-*` skills available across every repository, producing consistent, evidence-grounded `docs/` with zero template clutter in target repos and zero full rulebook/template content injected into unrelated turns (only the short default-on pins block of `06-pins` `FR-11`, or zero pins with `--pins none`).

---

## 3. Explicit Non-Goals

- **NG-01:** Claude Code plugin manifest and MCP server packaging (tracked as subsequent features).
- **NG-02:** Automated spec linter CLI (deferred to `v0.2`).

---

## 4. Functional Requirements

### FR-01: Valid Antigravity Plugin Bundle
- The repository root must act directly as a valid Antigravity plugin with `plugin.json` using only supported top-level fields (`name: "faber-spec"`, `displayName`, `description`, `version`, `author`, `homepage`, `repository`, `suggestedPrompts`).
- All bundled skills must be prefixed with `faber-` to prevent name collisions.

### FR-02: Zero Idle Token Overhead & Zero Target-Repo Pollution
- Core documentation rules and templates must be loaded on demand when a `faber-*` skill runs, not injected as full rulebooks or templates into unrelated turns (the short conditional default-on pins block is governed by `06-pins` `FR-11`; `--pins none` keeps zero pins).
- Running any `faber-*` skill must write only generated documentation under the target repository's `docs/` directory and never copy template or plugin files into the target repository.
- When loading a document template, the writing skills (`faber-init-arch`, `faber-init-prd`, `faber-extract-features`, `faber-new-feature`, and `faber-discuss`) must check repo-local `docs/templates/<name>.md` first before falling back to relative plugin paths (`../../templates/<name>.md`) and `~/.faber/spec/templates/<name>.md` (preserving existing plugin and fallback paths).
- The zero-unresolved-placeholders invariant in `rules/documentation-rules.md` forbids bracketed placeholder tokens (`<...>`, `{{...}}`, `[TODO]`, `[TBD]`), unbracketed template instruction prose, and template example rows (rows marked as examples in the template or matching template example text verbatim) in finished documents. Inline code spans that document path, CLI, or grammar notation (such as `<repo-slug>`, `<NN>`, `<name>`) are explicitly exempt.
- Templates show every example value as a bracketed placeholder (for example a feature PRD's target release is `<release>`), never as a literal value a writer could keep. A finished document must not contain a template example value copied verbatim, and the benchmark document checker flags such values.

### FR-03: Brownfield Architecture & Master PRD Synthesis
- `faber-init-arch` must inspect the codebase (using Atlas MCP automatically when available, or direct file inspection otherwise) and write `docs/architecture.md` grounded in verified code reality.
- `faber-init-prd` must synthesize `docs/master-prd.md` aligned with codebase reality and architecture, recording unknowns as `GAP-XX` rather than guessing.
- Both `faber-init-arch` and `faber-init-prd` must separate creating a new document (`status: draft`) from refreshing an existing document: on refresh, update only the sections that changed and set `last_updated` to today; using the `rules/documentation-rules.md` §6 behavior-change test as the minor/substantive threshold, preserve the current `status` on minor wording or date fixes, move an already-`verified` or `stale` document to `in_review` on substantive refreshes whose meaning changes, keep `draft` or `in_review` as-is, and never reset an existing document back to `draft`. `rules/documentation-rules.md` §4 must state that owner approval (or merging the refresh pull request) returns an `in_review` `docs/architecture.md` or `docs/master-prd.md` to `verified`.

### FR-04: Feature Extraction & New Feature Specification
- `faber-extract-features` must identify cohesive features in an existing codebase and generate `docs/features/README.md` plus `prd.md` and `acceptance_criteria.md` per feature, continuing sequential `<NN>` numbering from the higher of existing `docs/features/README.md` entries and existing feature folders without renumbering. When more than 6 **new** slices are discovered or slice boundaries are ambiguous, it must stop and present the proposed numbered feature list for owner confirmation before writing feature folders (unless the user explicitly requested full unattended extraction); with 6 or fewer clear new slices, or when full extraction was requested, it proceeds directly.
- `faber-new-feature` acts as a writer, not an explorer: it writes only after the feature has been talked through in plain chat and the owner explicitly asks to write the spec (otherwise it stops and returns to the conversation), confirms a concise outline (around 10 lines: FR titles, non-goals, flow, assumptions, open questions) before creating or editing files, and then generates `prd.md` and atomic `GIVEN / WHEN / THEN` `acceptance_criteria.md` with `FR-XX` to `AC-XX` traceability and zero internal code identifiers. *(Exemption: `faber-discuss` Phase 2 is exempt from the outline hard stop when Phase 1 ends with zero `OWNER` items; see `02-cli-installer-and-cross-model-discuss` `FR-04`.)*
- `faber-new-feature` must also support a "Change an existing spec" branch: the same talk-first and outline confirmation gates apply; edit only the changed items, preserve existing requirement/scenario IDs and the Review & Approval Record, mark removed items deprecated rather than silently deleting them (`rules/documentation-rules.md` §2.6), move a `verified` spec to `in_review` on behavior changes (keeping `draft` or `in_review` as-is), and hand off to `faber-discuss` (`phase=spec`) scoped to the changed items and what they touch (`rules/documentation-rules.md` §6).
- Scenario Coverage Matrix statuses in `acceptance_criteria.md` must follow a closed status set (`Pending`, `Verified`, `Failed`, and `Deprecated` for retired scenarios) with explicit evidence rules across `faber-new-feature` and `faber-extract-features`: `Pending` is the default; `Verified` requires named evidence recorded in the matrix (`Evidence` column or inline in the status/scenario: a test name or recorded manual run — `faber-extract-features` may mark a scenario `Verified` only when it names the covering test, and for new features the implementation pull request sets it); `Failed` is used only when an observed run failed. Only rows a skill adds or changes use the closed set; untouched legacy rows keep their status. `Verified` additionally requires that the named test asserts every `THEN` outcome of the scenario; a test that covers only part of it leaves the scenario `Pending` with the note `partial: <test>`.
- After writing `acceptance_criteria.md`, `faber-extract-features` and `faber-new-feature` run a self-check: every scenario has one `WHEN` and one `THEN` outcome, and a scenario with more is split before the skill finishes.
- For a capability that already ships, `faber-extract-features` writes the Target Release as `Shipped`, or the version from the package manifest, or `—` when neither is known; it never invents a release.
- The feature BDD template contains no writer-guidance section: the authoring rules live only in `rules/documentation-rules.md` §2 (items 3–4), and the template's sections are numbered without it. Existing feature documents keep their current section numbering; only newly written documents follow the new numbering.

### FR-05: One notation for absent concerns
- `rules/documentation-rules.md` defines one notation for a concern the documentation must cover but the code does not show: `None` means the concern is relevant to this project but not present in the code, followed by where it was checked; `N/A` means it does not apply to this project archetype, followed by a one-line reason; `GAP-XX` means it could not be verified. Earlier conflicting wording (`UNKNOWN`, `N/A` only) is replaced by this rule.
- `faber-init-arch`, `faber-init-prd` and `faber-extract-features` restate this rule in their own steps and apply it to every concern they were asked to cover, instead of leaving an absent concern unmentioned or only in prose.
- Each document template has a fixed place for the mark: the architecture template's cross-cutting concerns table (status column), a status column in the Master PRD Capability Overview, and the feature PRD Capability Scope Matrix (status `None` allowed).

### FR-06: Multi-component architecture coverage
- `faber-init-arch` first lists every separately runnable component of the repository (for example server, web client, mobile app, background worker, machine-learning service), then covers each one: its entry point, how it starts, its storage, its build and test command, and at least one traced flow.
- The architecture template has a "Build, Run & Test" section with the verified commands to install, build, start and test each component; every command in it must exist in the repository.
- For a large repository, `faber-init-arch` may write one file per component under `docs/architecture/` with a short index in `docs/architecture.md`, as the canonical layout in `rules/documentation-rules.md` §3 already allows.
- The skill works in explicit stages (list components, cover each, write, then self-check against a short checklist) so that an average model can follow it.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Developer installs faber-spec plugin"] --> B["Opens any repository in Antigravity"]
    B --> C{"Existing codebase or new feature?"}
    C -->|Existing codebase| D["Run faber-init-arch -> faber-init-prd -> faber-extract-features"]
    C -->|New feature| E["Talk through feature in chat -> confirm outline -> write spec"]
    D --> F["Verified docs/ created in target repo"]
    E --> F
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Atlas MCP not installed** | Skills fall back cleanly to direct repository inspection without error. |
| **Target repo already has `docs/architecture.md`, `docs/master-prd.md`, or `docs/features/`** | `faber-init-arch` and `faber-init-prd` update only changed sections, preserve `status` on minor wording/date fixes, move `verified` to `in_review` on substantive refreshes (never `draft`); `faber-extract-features` skips duplicating existing feature folders and continues `<NN>` numbering. |
| **Empty / greenfield repository** | `faber-init-arch` and `faber-init-prd` stop to talk through the design in plain chat first and confirm a short outline before drafting instead of using a fixed questionnaire or hallucinating a codebase. |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Whether to add a square SVG logo for Antigravity UI cards | Visual polish | `Open` |

---

## 8. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-07 | waiver | FR-04 (`faber-new-feature` talk-first entry gate and outline confirmation), greenfield edge case (`faber-init-arch`, `faber-init-prd`); AC-06, AC-07, AC-08, AC-09 | owner | none | Talk-first writer gate and outline confirmation; discussion waived by the owner | private |
| 2026-12-07 | approval | FR-04 (`faber-new-feature` talk-first entry gate and outline confirmation), greenfield edge case (`faber-init-arch`, `faber-init-prd`); AC-06, AC-07, AC-08, AC-09 | Gemini 4 Neon (medium) | none | Approved by the owner | private |
| 2026-12-07 | discussion | §2.2, FR-02 (repo-local `docs/templates/` precedence, wider placeholder invariant with grammar code-span exemption), FR-03 (existing-doc refresh status lifecycle), FR-04 (`faber-extract-features` >6 new slices stop & `<NN>` continuation, `faber-new-feature` existing-spec change branch, closed BDD matrix status rules with evidence, cross-reference to `faber-discuss` Phase 2 exemption), §6 existing-docs row; AC-10..AC-23 | Gemini 4 Neon (medium) | Claude Opus | done | private |
| 2026-12-07 | approval | items of the 2026-12-07 discussion row | Gemini 4 Neon (medium) | none | Approved by the owner | private |
