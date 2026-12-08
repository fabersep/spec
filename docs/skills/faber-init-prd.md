# `faber-init-prd` — Master PRD Synthesis

Generate or refresh `docs/master-prd.md` — defining **WHAT** the product does and **WHY** (vision, personas, core user journeys, capabilities, non-goals, KPIs, and gaps) in domain-authentic product language.

- **Invocation:** Use when creating or refreshing a repository's Master PRD (ideally right after `faber-init-arch` on existing codebases).
- **Prerequisites:** None. Uses [FaberSEP Atlas](https://github.com/fabersep/atlas) MCP (`map`, `hubs`) automatically if connected.

---

## How to Use It (Examples: Simple → Detailed)

### Level 1 — Simplest (Existing Codebase)

Reads `docs/architecture.md` (if present), `README.md`, `ROADMAP.md`, package manifest, and existing `docs/features/`, then writes `docs/master-prd.md`:

- Natural language:
  > *"Run `faber-init-prd`."*
  > *"Create the Master PRD for this repository using `faber-init-prd`."*
- Slash command:
  > *"/faber-init-prd"*

### Level 2 — Refreshing an Existing Master PRD

- Natural language:
  > *"Run `faber-init-prd` to refresh `docs/master-prd.md` with the new CLI capabilities and updated non-goals."*

### Level 3 — Greenfield Product (No Code Yet)

If no code or README exists yet, the skill stops to talk through the product vision, personas, core workflow, and boundaries in plain chat first, and confirms a short (~10-line) outline before writing `docs/master-prd.md`:

- Natural language:
  > *"We've agreed on the CLI vision and non-goals — write `docs/master-prd.md` with `faber-init-prd`."*

---

## How the Flow Works

1. Loads `rules/documentation-rules.md` and resolves the Master PRD template (`docs/templates/master-prd.md` first if present, else `../../templates/master-prd.md` / `~/.faber/spec/templates/master-prd.md`).
2. Gathers ground truth from `docs/architecture.md` (recommends running `faber-init-arch` first if missing on a brownfield repo, or inspects the codebase directly if you prefer), `README.md`, `ROADMAP.md`, manifests, and `docs/features/`.
3. Drafts or refreshes `docs/master-prd.md` (`status: draft` for new docs; on refresh, updates only changed sections, keeps `status` on minor wording/date fixes, moves `verified` or `stale` to `in_review` on substantive refreshes, and never resets to `draft`) tailored to the real product archetype (CLI, library, MCP server, API, web/mobile app, plugin) — without injecting irrelevant boilerplate.
4. Numbers all non-goals (`NG-01`, `NG-02`, …) and context gaps (`GAP-01`, `GAP-02`, …), fills the **Checked Concerns** table for absent concerns (`None` with where checked, `N/A` with a reason, `GAP-XX`), and presents a short key-point summary for quick approval.

---

## Outputs

- **`docs/master-prd.md`** (`status: draft` for new docs; lifecycle-preserving on refresh, `last_updated: YYYY-MM-DD`) — product-centric "WHAT & WHY" document with zero hallucinated metrics/formulas and zero unresolved placeholders.
