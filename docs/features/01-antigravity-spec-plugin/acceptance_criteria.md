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
