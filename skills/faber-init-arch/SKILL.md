---
name: faber-init-arch
description: Reverse-engineer (brownfield) or draft (greenfield) an evidence-grounded docs/architecture.md for the current repository using the FaberSEP architecture template and documentation rules. Use when initializing documentation for a project, refreshing stale architecture docs from code, or when the user runs faber-init-arch.
---

# faber-init-arch — Project Architecture Synthesis

Generate or refresh `docs/architecture.md` in the active repository, grounded strictly in verified codebase evidence (brownfield) or the user's stated design (greenfield).

## Step 1: Load Rules and Template

Read these two files relative to this `SKILL.md` (or from `~/.faber/spec/` if installed as a standalone skill in Codex/Cursor) before inspecting or writing anything:
1. `../../rules/documentation-rules.md` (fallback: `~/.faber/spec/rules/documentation-rules.md`)
2. Template lookup order: check repo-local `docs/templates/architecture.md` first; if absent, use `../../templates/architecture.md` (fallback: `~/.faber/spec/templates/architecture.md`)

Follow every invariant in `documentation-rules.md` strictly.

## Step 2: Inspect the Repository (Evidence First)

Determine whether the repository already has source code (brownfield) or is empty/new (greenfield).

### Brownfield (Existing Codebase)
1. **Use Atlas MCP if available:** If Atlas MCP tools (`map`, `hubs`, `brief`, `flow`) are connected in this session, call `map` (`zoom: 0` then `zoom: 1` on key directories) and `hubs` first to get a complete structural map with minimal tokens.
2. **Direct inspection (fallback or verification):** Read the repository root listing, package/dependency manifest (`package.json`, `pyproject.toml`, `pubspec.yaml`, `Cargo.toml`, etc.), entry points, CLI/API/MCP definitions, config files, and test setup.
3. **List the runtime components first:** before writing anything, list every component that is deployed or operated on its own (for example server, web client, mobile app, background worker, machine-learning service). Look at workspace/monorepo manifests, top-level app folders, container and compose files, and CI jobs. Shared libraries are module boundaries, not components; helper scripts are not components.
4. **Cover each component** (one at a time, writing down evidence as you go):
   - entry point, how it starts, and startup modes and coordination (flags, locks, child processes and worker types);
   - stack (framework, ORM or driver, state management or dependency injection where applicable);
   - storage it reads or writes;
   - install, build, start and test commands, each with the underlying runner or build tool, repository-relative working directory (`.` for root), and defining file (`package.json`, `Makefile`, `pyproject.toml`, compose or CI files). Use one component and operation per row, referencing a shared command as `see <Component>/<Operation>`. A missing command is `None` (say where you checked) or `N/A` (one-line reason);
   - at least one traced end-to-end flow.
   Then trace the most important flows that cross components. Verify every file path, exported symbol, CLI flag, command or tool name directly in source.
5. **Absent concerns:** check every row of the template's cross-cutting concerns and infrastructure checklist, as well as concerns implied by the components' interfaces and dependencies. Use the one notation of `rules/documentation-rules.md` §2 item 1: `None` with the places checked, `N/A` with a one-line reason, or `GAP-XX` when the evidence is not enough. Make each absence and its support explicit in the same row so it can be cited directly.
6. **Never guess:** Do not invent infrastructure, layers, or patterns that are not in the codebase.

### Greenfield (New / Empty Project)
If no source code exists yet, do not use a fixed questionnaire or draft immediately. If the runtime/language, archetype (CLI, library, API, web/mobile app, plugin), storage/external dependencies, and key boundaries have not yet been talked through in plain chat and the owner has not explicitly asked to write `docs/architecture.md`, stop and return to normal conversation to discuss the design freely first. Once talked through and the owner says to write, **stop before creating or editing any file**, present a concise outline (around 10 lines: stack/archetype, modules/boundaries, data flow, external dependencies, assumptions, open `GAP-XX` items), and end your turn to wait for the owner's explicit yes before writing `docs/architecture.md` (`status: draft`).

## Step 3: Write `docs/architecture.md`

- Write directly to `<workspace>/docs/architecture.md` (create `docs/` if needed). Never copy template or rule files into the user's repository.
- Match the structure of the architecture template resolved in Step 1, adapting subsections to the actual project archetype (omit or mark `N/A` any inapplicable interface subsections).
- Set frontmatter `last_updated` to today's date (`YYYY-MM-DD`).
- **New `docs/architecture.md`:** set `status: draft`.
- **Refreshing an existing `docs/architecture.md`:** update only the sections that changed and report what was updated. Apply the `rules/documentation-rules.md` §6 behavior-change test: keep the current `status` on minor wording or date fixes; move `verified` or `stale` to `in_review` on substantive refreshes whose meaning changes; keep `draft` or `in_review` as-is; never reset an existing document back to `draft`.
- Fill **Runtime Components** (including **Stack**) and **Build, Run & Test** (including **Tool**) from Step 2 for every listed component. For more than four components, the guide may be a concise index with one linked Markdown file per component under `docs/architecture/`. Keep the overview, shared tables and cross-component flows in `docs/architecture.md`; summarize and link to component-specific startup, storage and flow details.
- **Decision Records:** when `docs/decisions/` has ADR files, keep the **Decision Records** list: one line per ADR in number order with its number, title and status, linking to the file. Add any ADR file missing from the list; never rewrite an ADR itself.

## Definition of Done

- [ ] `docs/architecture.md` exists and follows the architecture template resolved in Step 1.
- [ ] Every file path, module name, command, and interface mentioned was verified in source (or explicitly marked as greenfield draft).
- [ ] **Self-check against the component list:** every runtime component has a Runtime Components row, its entry point, stack, startup modes and coordination, storage, install/build/start/test commands (or `None`/`N/A`) and at least one flow.
- [ ] Every Build, Run & Test command names its tool, working directory and defining file or references the row that does.
- [ ] Cross-cutting concerns table is honestly populated (`Implemented`, `Partial`, `None` with places checked, `N/A` with reason, or `GAP-XX`).
- [ ] Zero unresolved placeholders (`<...>`, `{{...}}`, `[TODO]`, `[TBD]`), zero unbracketed template instruction prose, and zero template example rows (inline code spans for path/CLI/grammar notation are exempt).
- [ ] Summarize key architectural findings and any `GAP-XX` items for the user to review.
