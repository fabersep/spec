---
id: feature.antigravity-spec-plugin.acceptance_criteria
type: acceptance_criteria
feature: antigravity-spec-plugin
status: draft
last_updated: 2026-12-07
---

# Antigravity Spec Plugin — Acceptance Criteria (BDD)

> **Purpose:** Atomic **GIVEN / WHEN / THEN** verification contract for `01-antigravity-spec-plugin`.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `AC-01` | `FR-01` | Plugin Discovery | Antigravity discovers `faber-spec` with all four `faber-*` skills | `Verified` |
| `AC-02` | `FR-02` | Clean Repo | Running a skill writes only generated `docs/` with no template clutter | `Verified` |
| `AC-03` | `FR-02` | Lean Context | Plugin adds no always-on rules file when idle | `Verified` |
| `AC-04` | `FR-03` | Brownfield Init | `faber-init-arch` and `faber-init-prd` produce grounded docs without Atlas MCP | `Verified` |
| `AC-05` | `FR-04` | Feature Extraction | `faber-extract-features` generates feature index, PRDs, and traceable BDDs | `Verified` |
| `AC-06` | `FR-04` | New Feature Flow | `faber-new-feature` stops and returns to plain chat when the feature has not been talked through or the owner has not said write | `Pending` |
| `AC-07` | `FR-04` | New Feature Flow | `faber-new-feature` shows a short outline and waits for explicit yes before writing spec files | `Pending` |
| `AC-08` | `FR-03` | Greenfield Init | Greenfield `faber-init-prd` and `faber-init-arch` stop and return to plain chat when the design has not been talked through | `Pending` |
| `AC-09` | `FR-03` | Greenfield Init | Greenfield `faber-init-prd` and `faber-init-arch` confirm a short outline before writing files | `Pending` |
| `AC-10` | `FR-03` | Existing Doc Refresh | Minor wording/date refresh of an existing `verified` `docs/architecture.md` or `docs/master-prd.md` keeps `status: verified` | `Pending` |
| `AC-11` | `FR-02` | Template Lookup | Writing skills check repo-local `docs/templates/<name>.md` before plugin relative paths and `~/.faber/spec/templates/` | `Pending` |
| `AC-12` | `FR-02` | Placeholder Rule | Documentation rules forbid unbracketed template instruction prose and example rows while exempting grammar code spans | `Pending` |
| `AC-13` | `FR-04` | Matrix Status Rules | New scenarios written by `faber-new-feature` or `faber-extract-features` default to `Pending` | `Pending` |
| `AC-14` | `FR-04` | Existing Spec Edit | `faber-new-feature` changing an existing spec edits only changed items, preserves IDs and the Review & Approval Record, and marks removed items deprecated | `Pending` |
| `AC-15` | `FR-04` | Feature Extraction | `faber-extract-features` stops to confirm the numbered slice list when >6 new slices are discovered (continuing from max of README and folders) | `Pending` |
| `AC-16` | `FR-03` | Existing Doc Refresh | Substantive refresh of an existing `verified` `docs/architecture.md` or `docs/master-prd.md` moves `status` to `in_review` (never `draft`) | `Pending` |
| `AC-17` | `FR-03` | Existing Doc Refresh | Refreshing a `stale` `docs/architecture.md` or `docs/master-prd.md` moves `status` to `in_review` | `Pending` |
| `AC-18` | `FR-04` | Matrix Status Rules | Marking a scenario `Verified` records named test or manual-run evidence | `Pending` |
| `AC-19` | `FR-04` | Matrix Status Rules | Scenario status `Failed` is set only when an observed run failed | `Pending` |
| `AC-20` | `FR-04` | Existing Spec Edit | `faber-new-feature` changing a `verified` spec moves `status` to `in_review` and hands off to `faber-discuss` scoped to changed items | `Pending` |
| `AC-21` | `FR-02` | Placeholder Rule | A generated document contains no template example rows or unbracketed template instruction prose | `Pending` |
| `AC-22` | `FR-04` | Feature Extraction | `faber-extract-features` stops to confirm slices when discovered boundaries are ambiguous | `Pending` |
| `AC-23` | `FR-04` | Feature Extraction | `faber-extract-features` proceeds directly without stopping when ≤6 clear new slices are found or full extraction was explicitly requested | `Pending` |

---

## 2. BDD Authoring Rules

1. Describe observable developer and agent outcomes — never internal code identifiers.
2. Keep each scenario atomic (one verifiable outcome).
3. State exact observable outputs and file locations.

---

## 3. Detailed BDD Scenarios

### Group A: Plugin Discovery & Cleanliness

#### Scenario AC-01: Antigravity loads the plugin and all four skills
- **GIVEN:** The `fabersep/spec` repository is installed in Antigravity's global plugins directory
- **WHEN:** Antigravity inventories installed plugins
- **THEN:** The plugin **FaberSEP Spec** appears as enabled AND exposes the four skills `faber-init-arch`, `faber-init-prd`, `faber-extract-features`, and `faber-new-feature`.

#### Scenario AC-02: Target repository remains free of template clutter
- **GIVEN:** A developer runs any `faber-*` skill inside a target project repository
- **WHEN:** The skill finishes generating documentation
- **THEN:** Only the target project's generated files under `docs/` are created or updated AND no template files, rule files, or plugin manifests are copied into the target repository.

#### Scenario AC-03: Zero always-on rule injection
- **GIVEN:** The `faber-spec` plugin is installed and enabled
- **WHEN:** A developer starts an unrelated coding conversation without invoking a `faber-*` skill
- **THEN:** No global plugin rules file is automatically injected into the conversation context.

### Group B: Brownfield & Greenfield Workflows

#### Scenario AC-04: Brownfield architecture and Master PRD generation without Atlas MCP
- **GIVEN:** An existing repository with source code and no `docs/` folder, and no Atlas MCP server connected
- **WHEN:** The developer runs `faber-init-arch` and `faber-init-prd`
- **THEN:** The agent falls back cleanly to inspecting repository files AND generates `docs/architecture.md` and `docs/master-prd.md` with valid frontmatter, zero unresolved placeholders, and any unknowns recorded as `GAP-XX`.

#### Scenario AC-05: Brownfield feature extraction with traceability
- **GIVEN:** An existing repository with multiple distinct capabilities
- **WHEN:** The developer runs `faber-extract-features`
- **THEN:** `docs/features/README.md` is created listing each extracted feature AND every feature folder contains both `prd.md` and `acceptance_criteria.md` where every `FR-XX` maps to at least one `AC-XX` scenario written without internal code identifiers.

#### Scenario AC-06: Greenfield feature entry gate returns to conversation
- **GIVEN:** A developer invokes `faber-new-feature` with an untalked-through idea (even if they ask to write) or a design question, or before explicitly asking to write the spec
- **WHEN:** The agent runs the entry gate
- **THEN:** The agent stops without creating or editing spec files AND returns to normal conversation to answer questions and discuss the design freely with no fixed question count.

#### Scenario AC-07: Outline confirmation before writing feature spec files
- **GIVEN:** A feature has been talked through in chat and the developer asks `faber-new-feature` to write the spec
- **WHEN:** The agent prepares to write `prd.md` and `acceptance_criteria.md`
- **THEN:** The agent presents a concise outline (around 10 lines covering FR titles, non-goals, flow, assumptions, and open questions) AND writes files only after the developer says yes.

#### Scenario AC-08: Greenfield Master PRD and architecture talk-first gate
- **GIVEN:** An empty repository with no source code or README yet, and the design has not yet been talked through in chat
- **WHEN:** A developer invokes `faber-init-prd` or `faber-init-arch`
- **THEN:** The agent stops without creating or editing files AND returns to plain chat to discuss the product or architecture freely without a fixed questionnaire.

#### Scenario AC-09: Greenfield Master PRD and architecture outline confirmation
- **GIVEN:** An empty repository whose product or architecture design has been talked through in chat and the developer asks `faber-init-prd` or `faber-init-arch` to write the document
- **WHEN:** The agent prepares to write `docs/master-prd.md` or `docs/architecture.md`
- **THEN:** The agent stops before writing any file, presents a concise outline (around 10 lines), AND writes the document only after the developer says yes.

#### Scenario AC-10: Minor refresh of a `verified` architecture or Master PRD keeps `verified`
- **GIVEN:** A repository with an already-`verified` `docs/architecture.md` or `docs/master-prd.md`
- **WHEN:** The developer runs `faber-init-arch` or `faber-init-prd` for a minor wording or date fix that does not change meaning (§6 test)
- **THEN:** Only the touched lines are updated, `last_updated` is set to today, AND `status` remains `verified`.

#### Scenario AC-16: Substantive refresh of a `verified` architecture or Master PRD moves to `in_review`
- **GIVEN:** A repository with an already-`verified` `docs/architecture.md` or `docs/master-prd.md`
- **WHEN:** The developer runs `faber-init-arch` or `faber-init-prd` for a substantive refresh that changes meaning (§6 test)
- **THEN:** Only the changed sections are updated, `last_updated` is set to today, AND `status` moves to `in_review` (never `draft`).

#### Scenario AC-17: Refreshing a `stale` architecture or Master PRD moves to `in_review`
- **GIVEN:** A repository with a `stale` `docs/architecture.md` or `docs/master-prd.md`
- **WHEN:** The developer runs `faber-init-arch` or `faber-init-prd` to refresh it
- **THEN:** Changed sections are updated, `last_updated` is set to today, AND `status` moves to `in_review` (never `draft`).

#### Scenario AC-11: Repo-local template override takes precedence in writing skills
- **GIVEN:** A repository containing a custom template at `docs/templates/feature-prd.md` (or `architecture.md`, `master-prd.md`, `feature-bdd.md`)
- **WHEN:** Any of the five writing skills (`faber-init-arch`, `faber-init-prd`, `faber-extract-features`, `faber-new-feature`, `faber-discuss`) loads that template
- **THEN:** The skill checks `docs/templates/<name>.md` first before falling back to relative plugin paths and `~/.faber/spec/templates/<name>.md`, AND both fallback paths remain documented.

#### Scenario AC-12: Placeholder invariant covers template prose and example rows while exempting grammar notation
- **GIVEN:** The shipped `rules/documentation-rules.md` invariant for zero unresolved placeholders
- **WHEN:** The rule is inspected
- **THEN:** It explicitly forbids bracketed tokens (`<...>`, `{{...}}`, `[TODO]`, `[TBD]`), unbracketed template instruction prose, and template example rows, AND explicitly exempts inline code spans documenting path, CLI, or grammar notation.

#### Scenario AC-21: Generated documents contain no template example rows or instruction prose
- **GIVEN:** A document generated by a FaberSEP writing skill from a template containing example rows and instruction prose
- **WHEN:** The finished document is inspected
- **THEN:** It contains zero rows matching template example text verbatim and zero unbracketed template instruction prose.

#### Scenario AC-13: New scenarios default to `Pending` in the Scenario Coverage Matrix
- **GIVEN:** A feature `acceptance_criteria.md` newly written by `faber-new-feature` or `faber-extract-features` without named test evidence
- **WHEN:** Scenario rows are added to the Scenario Coverage Matrix
- **THEN:** Every scenario without named test/run evidence has status `Pending` from the closed set (`Pending`, `Verified`, `Failed`, `Deprecated`).

#### Scenario AC-18: Marking a scenario `Verified` records named evidence
- **GIVEN:** A feature `acceptance_criteria.md` whose scenario is verified by a test or recorded manual run (including during `faber-extract-features`)
- **WHEN:** The scenario status is set to `Verified`
- **THEN:** The covering test name or manual-run reference is recorded alongside the scenario (in the matrix `Evidence` column or inline in the status/scenario).

#### Scenario AC-19: Scenario status `Failed` requires an observed failure
- **GIVEN:** A feature `acceptance_criteria.md`
- **WHEN:** A scenario's status is set to `Failed`
- **THEN:** It reflects an observed failing test or manual verification run rather than an untested or unimplemented scenario.

#### Scenario AC-14: Changing an existing feature spec preserves IDs, record, and history
- **GIVEN:** A repository with an existing feature spec (`prd.md` and `acceptance_criteria.md`) whose change has been talked through and outline-confirmed
- **WHEN:** The developer invokes `faber-new-feature` to change that spec
- **THEN:** Only the changed items are edited, existing requirement/scenario IDs and the Review & Approval Record are preserved, AND any removed requirement or scenario is marked deprecated rather than silently deleted.

#### Scenario AC-20: Changing a `verified` feature spec moves to `in_review` and hands off scoped `faber-discuss`
- **GIVEN:** A repository with an existing `verified` feature spec receiving a behavior change via `faber-new-feature`
- **WHEN:** The edit completes
- **THEN:** `status` moves from `verified` to `in_review` AND the handoff instructs running `faber-discuss` (`phase=spec`) scoped to the changed items and what they touch.

#### Scenario AC-15: Feature extraction stops when >6 new slices are discovered
- **GIVEN:** A repository with existing `docs/features/README.md` entries (`01`..`02`) and folder `03-billing` (max `03`), and 7 newly discovered capabilities
- **WHEN:** The developer runs `faber-extract-features` without explicitly requesting unattended full extraction
- **THEN:** The agent stops before writing feature folders and presents the proposed numbered slice list continuing at `04` (higher of README and folders) for owner confirmation without renumbering existing folders.

#### Scenario AC-22: Feature extraction stops when slice boundaries are ambiguous
- **GIVEN:** A repository with 4 newly discovered capabilities whose boundaries overlap or are ambiguous
- **WHEN:** The developer runs `faber-extract-features` without explicitly requesting unattended full extraction
- **THEN:** The agent stops before writing feature folders and presents the proposed slice split for owner confirmation.

#### Scenario AC-23: Feature extraction proceeds directly for ≤6 clear new slices or explicit full extraction
- **GIVEN:** A repository with 4 clearly bounded new capabilities (or a user request explicitly asking for full unattended extraction)
- **WHEN:** The developer runs `faber-extract-features`
- **THEN:** The agent generates the feature folders directly without stopping for slice confirmation, continuing `<NN>` from the higher of `docs/features/README.md` and existing folders.
