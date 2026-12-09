---
name: faber-init-prd
description: Synthesize docs/master-prd.md (product vision, personas, core user journeys, capabilities, non-goals, KPIs, and gaps) for the current repository using the FaberSEP Master PRD template. Use when creating or refreshing a project's Master PRD, or when the user runs faber-init-prd.
---

# faber-init-prd — Master PRD Synthesis

Generate or refresh `docs/master-prd.md` in the active repository, defining **WHAT** the product does and **WHY** in clear, domain-authentic product language.

## Step 1: Load Rules and Template

Read these two files relative to this `SKILL.md` (or from `~/.faber/spec/` if installed as a standalone skill in Codex/Cursor) before writing anything:
1. `../../rules/documentation-rules.md` (fallback: `~/.faber/spec/rules/documentation-rules.md`)
2. Template lookup order: check repo-local `docs/templates/master-prd.md` first; if absent, use `../../templates/master-prd.md` (fallback: `~/.faber/spec/templates/master-prd.md`)

## Step 2: Gather Ground Truth

1. **Read `docs/architecture.md` first** if it exists (recommend running `faber-init-arch` first for brownfield codebases if it is missing, or inspect the codebase directly if the user wants to proceed immediately).
2. **Inspect project context:** Read `README.md`, the FAQ and `ROADMAP.md` (if present), package manifest, and existing `docs/features/` (if any). Check explicit product limitations against related source and configuration.
3. **Use Atlas MCP if available** (`map`, `hubs`) to verify major user-facing capabilities and entry points when documenting an existing codebase.
4. **Greenfield mode (no code or README yet):** Do not use a fixed questionnaire or draft immediately. If the product vision, personas, core workflow, and boundaries have not yet been talked through in plain chat and the owner has not explicitly asked to write `docs/master-prd.md`, stop and return to normal conversation to discuss them freely first. Once talked through and the owner says to write, **stop before creating or editing any file**, present a concise outline (around 10 lines: problem, primary personas, core capabilities/journeys, non-goals, assumptions, open questions), and end your turn to wait for the owner's explicit yes before writing `docs/master-prd.md`.

## Step 3: Write `docs/master-prd.md`

- Write directly to `<workspace>/docs/master-prd.md`. Never copy template or rule files into the user's repository.
- Follow the Master PRD template resolved in Step 1 strictly:
  - Keep it **product-centric ("WHAT & WHY")**, not a repetition of low-level code details from `docs/architecture.md`.
  - Tailor personas, journeys, constraints, and KPIs to the actual product archetype (CLI, library, MCP server, API, web/mobile app, plugin). Do not inject irrelevant mobile/monetization boilerplate into non-applicable projects.
  - Number all non-goals (`NG-01`, `NG-02`, ...) and context gaps (`GAP-01`, `GAP-02`, ...).
  - **Checked Concerns:** for a document written from code, fill the Checked Concerns table using the one notation of `rules/documentation-rules.md` §2 item 1 — `None` with where you checked, `N/A` with a one-line reason, `GAP-XX` when the evidence is not enough. Check the concerns implied by the product's scope, interfaces and dependencies (for example refunds when there is a payment provider, account deletion when there are user accounts). Never put `None` in the Capability Overview's status column. In greenfield mode the absence of code is not evidence: excluded capabilities go to non-goals.
  - **Non-Goals:** in a brownfield document, carry explicit README or FAQ limitations into numbered Non-Goals marked `None` when confirmed. State the absent capability, source and relevant places checked together so the entry can be cited. Record future plans and open questions separately from confirmed absences.
  - Set frontmatter `last_updated` to today's date (`YYYY-MM-DD`).
  - **New `docs/master-prd.md`:** set `status: draft`.
  - **Refreshing an existing `docs/master-prd.md`:** update only the sections that changed and report what was updated. Apply the `rules/documentation-rules.md` §6 behavior-change test: keep the current `status` on minor wording or date fixes; move `verified` or `stale` to `in_review` on substantive refreshes whose meaning changes; keep `draft` or `in_review` as-is; never reset an existing document back to `draft`.

## Definition of Done

- [ ] `docs/master-prd.md` exists and follows the Master PRD template resolved in Step 1.
- [ ] Personas, journeys, capabilities, and constraints accurately reflect the real product domain.
- [ ] Non-goals (`NG-XX`) and gaps (`GAP-XX`) are explicit and numbered.
- [ ] Checked Concerns lists every absent concern in scope with its mark and evidence or reason (brownfield).
- [ ] Zero hallucinated metrics/formulas, zero unresolved placeholders (`<...>`, `{{...}}`, `[TODO]`, `[TBD]`), zero unbracketed template instruction prose, and zero template example rows (inline code spans for path/CLI/grammar notation are exempt).
- [ ] Present a concise key-point summary of the draft Master PRD so the owner can approve or adjust it quickly.
