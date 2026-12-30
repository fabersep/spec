---
name: faber-init-master-prd
description: Writes or refreshes docs/master-prd.md (vision, users, journeys, capabilities, non-goals, success signals) for the current repository. Use when creating or refreshing a project's Master PRD.
---

# Master PRD

`docs/master-prd.md` says **what** the product does and **why**, in product language. How it is built belongs in `docs/architecture.md`.

## 1. Load

- `../../rules/documentation-rules.md` (fallback `~/.faber/spec/rules/documentation-rules.md`)
- The template `master-prd.md`: `docs/templates/` of the project first, then `../../templates/`, then `~/.faber/spec/templates/`

When one of them, or a document you should refresh, cannot be read, stop before writing and name the path.

## 2. Gather

**Existing product:** read the README, FAQ, roadmap, package manifest, architecture guide, feature specs and public entry points. Check claims and limits in the code. Look deeper only where something is unclear.

**New product:** write only when the vision, users, main workflow and limits were talked through and the owner asked for the document; otherwise go back to the conversation. Show a short outline and **wait for the owner's yes before you write any file**.

The reader should learn:

- Who uses it, for which problem, and what they get
- How they reach the first result, do the main task and recover from a common failure
- What exists, what is planned and what is out of scope
- Which limits come from accounts, data or outside services
- What shows success, and what nobody knows yet

## 3. Write

**New document** (`status: draft`): follow the template and fit it to the kind of product. Number non-goals (`NG-XX`) and gaps (`GAP-XX`). Carry limits stated in the README or FAQ into the non-goals, marked `None` with where you checked. In Checked Concerns, list only what the product's scope makes relevant, with the evidence; for a new product, missing code is not evidence.

**Refresh:** keep the headings, their order and everything that is still true. Edit only the parts that changed and do not add sections from the template. A larger change moves `verified` or `stale` to `in_review`; small wording changes keep the status; never go back to `draft`.

Set `last_updated`. Reopen the saved file and check it: no placeholders, template instructions or example rows, no claim without a source, and after a refresh no change outside the affected parts.

## 4. Report

Show a short summary for the owner's approval, with gaps, conflicting sources and what you could not check.
