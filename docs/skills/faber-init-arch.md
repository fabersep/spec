# `faber-init-arch` — Project Architecture Synthesis

Reverse-engineer (brownfield) or draft (greenfield) an evidence-grounded `docs/architecture.md` (`status: draft`) built strictly from real repository files — never guessed infrastructure.

- **Invocation:** Use when onboarding an existing codebase into FaberSEP Spec, starting a new repo, or refreshing a stale `docs/architecture.md`.
- **Prerequisites:** None. If [FaberSEP Atlas](https://github.com/fabersep/atlas) MCP is connected, `faber-init-arch` automatically uses `map`, `hubs`, `brief`, and `flow` to inspect the codebase with far fewer file reads.

---

## How to Use It (Examples: Simple → Detailed)

### Level 1 — Simplest (Existing Codebase)

Inspects the repository and writes (or refreshes) `docs/architecture.md`:

- Natural language:
  > *"Run `faber-init-arch`."*
  > *"Document the architecture of this repo with `faber-init-arch`."*
- Slash command:
  > *"/faber-init-arch"*

### Level 2 — Refreshing After Major Changes

When `docs/architecture.md` already exists, the skill updates **only** the sections that changed and reports what was updated:

- Natural language:
  > *"Run `faber-init-arch` to refresh `docs/architecture.md` after the new worker queue and CLI flags."*

### Level 3 — Greenfield (Empty / New Repository)

If no source code exists yet, the skill stops to talk through the runtime, archetype, storage/dependencies, and boundaries in plain chat first, and confirms a short (~10-line) outline before writing `docs/architecture.md`:

- Natural language:
  > *"We've agreed on the TypeScript CLI architecture — write `docs/architecture.md` with `faber-init-arch`."*

---

## How the Flow Works

1. Loads `rules/documentation-rules.md` and resolves the architecture template (`docs/templates/architecture.md` first if present, else `../../templates/architecture.md` / `~/.faber/spec/templates/architecture.md`). It also loads the concern catalog `rules/architecture-concerns.md`, which holds the questions the guide answers, also when the project has its own template.
2. **Brownfield mode:**
   - Calls Atlas MCP (`map` zoom 0/1, `hubs`) when connected, then verifies manifests (`package.json`, `pyproject.toml`, `pubspec.yaml`, `Cargo.toml`, etc.), entry points, CLI/API/MCP definitions, config files, and test setup directly on disk.
   - Lists every runtime component first (server, web client, mobile app, worker, service; shared libraries are module boundaries), then covers each one: entry point, how it starts, storage, install/build/start/test commands with working directory and defining file, and at least one traced flow.
   - Marks absent concerns with one notation: `None` (with the places checked), `N/A` (with a reason) or `GAP-XX` (not enough evidence).
3. **Greenfield mode:** Stops to talk through the design in plain chat first, confirms a concise outline, then drafts `docs/architecture.md` (`status: draft`) and logs open decisions under `GAP-XX`.
4. Writes `<workspace>/docs/architecture.md` (never copies templates or rule files into your repo) and summarizes key findings plus any `GAP-XX` items.

---

## Outputs

- **`docs/architecture.md`** (`status: draft` for new docs; on refresh, preserves `status` for minor wording/date fixes and moves `verified` or `stale` to `in_review` for substantive refreshes — never resets to `draft`; `last_updated: YYYY-MM-DD`) — runtime components, modules, flows per component, a verified **Build, Run & Test** table, one answer per architecture concern and component, shared when it is the same (`Implemented`, `Partial`, `None`, `N/A` or `GAP-XX`, and `Planned` before code exists), and numbered `GAP-XX` items.
