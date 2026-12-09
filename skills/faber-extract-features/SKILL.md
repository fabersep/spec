---
name: faber-extract-features
description: Scan an existing (brownfield) repository to identify its discrete capabilities and generate docs/features/<NN>-<slug>/prd.md and acceptance_criteria.md for each feature, plus docs/features/README.md. Use when bringing an existing codebase into FaberSEP's spec-driven standard, or when the user runs faber-extract-features.
---

# faber-extract-features — Brownfield Feature Extraction

Discover discrete, user-facing or core domain features in an existing codebase and generate a clean `prd.md` and `acceptance_criteria.md` (BDD) for each, plus a feature index at `docs/features/README.md`.

## Step 1: Load Rules and Templates

Read these files relative to this `SKILL.md` (or from `~/.faber/spec/` if installed as a standalone skill in Codex/Cursor) first:
1. `../../rules/documentation-rules.md` (fallback: `~/.faber/spec/rules/documentation-rules.md`)
2. Feature PRD template: check repo-local `docs/templates/feature-prd.md` first; if absent, use `../../templates/feature-prd.md` (fallback: `~/.faber/spec/templates/feature-prd.md`)
3. Feature BDD template: check repo-local `docs/templates/feature-bdd.md` first; if absent, use `../../templates/feature-bdd.md` (fallback: `~/.faber/spec/templates/feature-bdd.md`)

## Step 2: Discover Features from Codebase Reality

1. **Read existing project docs** if present: `docs/master-prd.md`, `docs/architecture.md`, `README.md`, and any existing `docs/features/` folders (never duplicate already-documented features).
2. **Map the codebase:**
   - If **Atlas MCP** is available, use `map` (`zoom: 0` / `zoom: 1`) and `hubs` to identify cohesive feature slices (CLI commands, MCP tools, API domains, UI flows, core engines).
   - Otherwise inspect the source tree, entry points, and existing test suites.
3. **Group into 3–10 cohesive feature slices:**
   - Each feature must represent a meaningful capability (e.g., `01-ast-scanning`, `02-dependency-graph-queries`, `03-mcp-server`, `04-code-health`), not trivial helper utilities.
   - Ignore pure internal plumbing unless it is a standalone user-facing capability.
4. **Numbering and confirmation stop:** Continue sequential `<NN>` numbering from the higher of existing `docs/features/README.md` entries and existing `docs/features/` folders without renumbering existing folders. If more than **6 new** slices are discovered or slice boundaries are ambiguous (and the user did not explicitly ask for full unattended extraction), **stop before writing feature folders** and present the proposed numbered feature list for owner confirmation. With 6 or fewer clearly bounded new slices, or when full unattended extraction was explicitly requested, proceed directly.

## Step 3: Generate Feature Specs

For each feature `<NN>-<slug>` (e.g., `01-core-scan`):
1. Create `docs/features/<NN>-<slug>/prd.md` following the feature PRD template resolved in Step 1 (`status: draft`, `last_updated: YYYY-MM-DD`):
   - Ground every `FR-XX` strictly in verified implemented behavior (mark planned/missing items explicitly as `Planned`, never as `Implemented`).
   - Do not put internal code identifiers in functional requirements.
   - **Target Release** of each capability, in this order: the version the repository ties to it (a tag, changelog entry or manifest history); else `Shipped` when the repository shows it is shipped; else `—`. The current package version alone is not evidence; never keep the template's example value.
   - **Checked Concerns:** list the concerns this feature should cover that the code does not show, using the one notation of `rules/documentation-rules.md` §2 item 1: `None` with where you checked, `N/A` with a one-line reason, `GAP-XX` when the evidence is not enough. Check the concerns implied by the feature's scope, interfaces and dependencies; do not leave an absent concern unmentioned or only in prose.
2. Create `docs/features/<NN>-<slug>/acceptance_criteria.md` following the feature BDD template resolved in Step 1 (`status: draft`, `last_updated: YYYY-MM-DD`):
   - Write atomic `GIVEN / WHEN / THEN` scenarios (`AC-01`, `AC-02`, ...) covering happy path, edge cases, and error handling evidence-grounded against the codebase and tests.
   - Map every `AC-XX` back to its `FR-XX` in the Scenario Coverage Matrix using the closed status set (`Pending`, `Verified`, `Failed`, `Deprecated`): default to `Pending`; set `Verified` **only** when you can name the covering test (recorded in the matrix `Evidence` column or inline) **and** reading it shows that its setup and action match the `GIVEN` and `WHEN` and its assertions cover every `THEN` outcome; if it covers only part, keep `Pending` with `partial: <test>`; set `Failed` only after an observed failing run.
   - Before assigning `Verified`, quote an actual assertion from that test for each `THEN` outcome in your working notes. If you cannot quote one for an outcome, leave the row `Pending`. In the shipped `acceptance_criteria.md`, put only the repository-relative test file and exact test name as separate code spans in Evidence, without line numbers or the working quotes. If an existing matrix has no Evidence column, record the two code spans inline with the status.
   - Zero internal variable/function/class names in scenarios.
3. **Self-check each `acceptance_criteria.md` after writing it:** every scenario verifies one independently observable outcome (one `WHEN`, one `THEN` outcome); split any scenario with more, then recheck each resulting scenario's `FR-XX` link and status evidence. Confirm the document has every heading of the template resolved in Step 1, in its numbering.
4. Create or update `docs/features/README.md` with a summary table linking every feature folder, its status, and a one-line description.

## Definition of Done

- [ ] `docs/features/README.md` lists all extracted features with links and statuses.
- [ ] Every feature folder contains both `prd.md` and `acceptance_criteria.md` following the templates resolved in Step 1.
- [ ] Every `FR-XX` is covered by at least one `AC-XX` scenario; every scenario has one outcome; every `Verified` row's evidence covers the whole scenario.
- [ ] Every PRD has a Target Release from evidence (`Shipped` or `—` otherwise) and a Checked Concerns table.
- [ ] Zero invented features, zero code identifiers in BDD scenarios, zero unresolved placeholders, and zero unbracketed template instruction prose or example rows.
- [ ] Report a concise summary of extracted features and any detected gaps to the user.
