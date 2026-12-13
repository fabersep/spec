---
name: faber-init-master-prd
description: Synthesize docs/master-prd.md (product vision, personas, core user journeys, capabilities, non-goals, KPIs, and gaps) for the current repository using the FaberSEP Master PRD template. Use when creating or refreshing a project's Master PRD, or when the user runs faber-init-master-prd.
---

# faber-init-master-prd — Master PRD Synthesis

Generate or refresh `docs/master-prd.md` in the active repository, defining **WHAT** the product does and **WHY** in clear, domain-authentic product language.

## Step 1: Load Rules and Template

Load the **Shared PRD Authoring Rules** before writing. Use these paths relative to this `SKILL.md`, except for the repository-local override:
1. `../../rules/documentation-rules.md` (fallback: `~/.faber/spec/rules/documentation-rules.md`)
2. Template lookup order: check repo-local `docs/templates/master-prd.md` first; if absent, use `../../templates/master-prd.md` (fallback: `~/.faber/spec/templates/master-prd.md`)

Preflight the selected template and any explicitly requested refresh target under the shared rules.

## Step 2: Gather Ground Truth

- **Brownfield:** Read `README.md`, the FAQ and `ROADMAP.md` if present. Start with the public entry points, package manifest, architecture guide and feature specs. Check relevant source or configuration for claims and limitations. Use Atlas MCP (`map`, `hubs`) when available, or inspect files directly. Expand the search only when a reader question has a concrete signal, such as an account lifecycle, payment dependency or conflicting behavior across components.
- **Greenfield (no code or README yet):** If the product vision, users, core workflow or boundaries have not been talked through in plain chat, or the owner has yet to ask to write `docs/master-prd.md`, stop and return to normal conversation. When the owner asks to write the agreed design, **stop before creating or editing any file**. Present a concise outline of the problem, users, journeys, boundaries, assumptions and open questions. Wait for the owner's explicit yes before writing `docs/master-prd.md`.

Use these questions in reader order. For a new document using the shipped template, answer the first question in the opening section. Keep local or existing section order where applicable.

| Concern | Reader question |
| --- | --- |
| Problem and audience | Who uses the product, for which problem, and what concrete outcome do they get? |
| Journeys and recovery | How do users reach first value, complete the core task, and recover from a common failure? |
| Capabilities and boundaries | What is available, planned, or out of scope, and what establishes each? |
| Access, data and dependencies | Which limits affect users or maintainers when accounts, protected data, or external providers are involved? |
| Success and unknowns | Which observable outcomes demonstrate value, and which questions still need evidence or a decision? |

## Step 3: Write `docs/master-prd.md`

- Write directly to `<workspace>/docs/master-prd.md`. Never copy template or rule files into the user's repository.
- Save the draft with a file edit and reopen `docs/master-prd.md` from the active repository. Verify the saved text before reporting success. If the file is missing or the edit failed, report the write blocker.
- **Refreshing an existing `docs/master-prd.md`:** use the saved document as the layout. Preserve its heading list and order, and update only affected sections. Do not add sections to match the selected template. This includes subheadings and template tables the saved document does not contain. The new-draft checklist below does not require adding anything to a refresh. Before writing, name the affected sections and the existing product claims that changed. A source that only corroborates an existing claim belongs in the summary and does not make that section eligible for edits. Keep all other sections verbatim and report new gaps that have no existing place in the document. Apply the `rules/documentation-rules.md` §6 behavior-change test. Keep the current `status` on minor wording or date fixes. For the status, move `verified` or `stale` to `in_review` on substantive refreshes. Keep `draft` or `in_review` as-is and never reset an existing document back to `draft`. Before reporting success, compare the saved headings with the original headings at every Markdown heading level and check that unrelated sections are unchanged. Report what was updated.
- **For a new draft**, follow the Master PRD template resolved in Step 1 strictly:
  - Keep it **product-centric ("WHAT & WHY")**, not a repetition of low-level code details from `docs/architecture.md`.
  - Tailor personas, journeys, constraints, and KPIs to the actual product archetype (CLI, library, MCP server, API, web/mobile app, plugin). Do not inject irrelevant mobile/monetization boilerplate into non-applicable projects.
  - Number all non-goals (`NG-01`, `NG-02`, ...) and context gaps (`GAP-01`, `GAP-02`, ...).
  - **Checked Concerns:** for a document written from code, fill the table using `rules/documentation-rules.md` §2 item 1. Check the concerns implied by the product's scope, interfaces and dependencies, plus any concern named in a fixed row of the selected template. For each inferred row, name the exact source and the product signal that makes the concern relevant. The reader questions guide inspection and do not supply table rows. Omit inferred concerns without a product signal, even as `N/A`. Use `N/A` for a named fixed concern that does not apply and give the reason. Use `None` for a relevant capability confirmed absent, with where you checked, or `GAP-XX` when the evidence is not enough. Never put `None` in the Capability Overview's status column. In greenfield mode the absence of code is not evidence: excluded capabilities go to non-goals.
  - **Non-Goals:** in a brownfield document, carry explicit README or FAQ limitations into numbered Non-Goals marked `None` when confirmed. State the absent capability, source and relevant places checked together so the entry can be cited. Put the literal `None` on each such `NG-XX` entry, even when Checked Concerns already contains the mark. Record future plans and open questions separately from confirmed absences.
  - **New `docs/master-prd.md`:** set `status: draft`.
- Set frontmatter `last_updated` to today's date (`YYYY-MM-DD`) when saving a new or changed document.

## Case Handling

| Case | Behavior |
| --- | --- |
| Mode | New documents start as `draft`. Refresh uses the lifecycle in Step 3. |
| Scale | Start with the public entry points. Inspect individual components when a relevant workflow or constraint differs. |
| Required input unavailable | Apply Step 1 preflight. Stop before writes and report the path and recovery. |
| Optional context missing | Proceed with available evidence or confirmed decisions. Note missing sources and unresolved claims. |
| Local template | Use the selected override for new documents. Preserve its file and section order. |
| Conflicting evidence | Cite the sources that disagree and the locations checked. Record unresolved differences as gaps. |
| Handoff | Use applicable architecture and feature documents as evidence and carry forward agreed product decisions. |
| Interrupt and resume | Report affected sections still pending recheck. On resume, recheck them against current evidence and preserve unrelated maintainer content. |
| Atlas unavailable | Inspect source and configuration directly. |
| Unattended | Proceed in brownfield with evidence-backed claims and explicit gaps. Greenfield outline confirmation still applies. |

## Definition of Done

- [ ] `docs/master-prd.md` exists. A new draft follows the selected template. A refresh keeps its original headings and unrelated content.
- [ ] Personas, journeys, capabilities, and constraints accurately reflect the real product domain.
- [ ] A new draft numbers its non-goals (`NG-XX`) and gaps (`GAP-XX`).
- [ ] A new brownfield draft lists absent concerns in scope with their marks and evidence or reasons.
- [ ] In a new draft or an existing Checked Concerns table that changed, each saved row names the product evidence that puts it in scope or comes from a named fixed template row. Remove any inferred row that has neither.
- [ ] In a new draft, check the resolved template’s fixed concerns. The shipped template has no named fixed concern rows. When using it, scan the saved Checked Concerns table's Mark column for `N/A` and remove every such row before reporting completion. With a local template, keep an `N/A` row only when its concern matches a named fixed row in that template.
- [ ] In a new brownfield draft, each confirmed README or FAQ limitation has a numbered Non-Goal with its `None` mark, source, and places checked (brownfield).
- [ ] Compare the saved draft against the selected template for a new draft or the original sections for a refresh. Apply the Shared PRD Authoring Rules final check. Remove any copied writer instruction, including blockquotes, notes, or text above tables. Keep the document's section and table structure.
- [ ] Present a concise key-point summary of the draft Master PRD so the owner can approve or adjust it quickly.
