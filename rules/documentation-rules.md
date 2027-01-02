---
trigger: manual
id: faber.documentation-rules
type: documentation_rules
status: verified
# x-release-please-start-version
version: 0.18.0
# x-release-please-end
description: Core invariants for FaberSEP documents (architecture, master PRD, feature PRDs and acceptance criteria) and how they stay in sync with code.
metadata:
  pin-id: docs
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "When editing FaberSEP documents (docs/architecture.md, docs/master-prd.md, docs/features/):"
  pin-rule: "keep frontmatter and IDs stable, update last_updated, set verified only with the owner's approval; before code, behavior changes need a done discussion or owner waiver, then owner approval, in the PRD record."
---

# Documentation Rules

> **Purpose:** The rules for project documents that people and AI agents share.

## 1. Which document holds what

- **Architecture** (`docs/architecture.md`): how the system is built, grounded in code.
- **Requirements** (`docs/master-prd.md`, `docs/features/<NN>-<slug>/prd.md`): what the product does and why.
- **Acceptance criteria** (`acceptance_criteria.md` next to each feature PRD): how we check it, as `GIVEN / WHEN / THEN`.
- **Feature decision**: a choice between real alternatives inside one feature, in that PRD.
- **Architecture decision record (ADR)**: a costly choice across features, in `docs/decisions/<NNNN>-<slug>.md`.
- **Lesson**: something non-obvious learned while building, in `docs/lessons/<slug>.md`. Agents write an ADR or a lesson only when the developer agrees.
- `docs/features/README.md` is the index of features. `docs/architecture/` holds details split from the guide. `docs/templates/` holds the project's own templates, which replace the shipped ones of the same name.

When code and PRD disagree, the code shows what is and the PRD shows what is meant. Record the gap; never hide it.

## 2. Rules for every document

1. **Evidence first.** Write only what you checked in the repository or heard from the owner. For something missing use one of three marks:
   - `None`: relevant, but not present; say where you looked.
   - `N/A`: does not apply to this kind of project; say why in one line.
   - `GAP-XX`: the evidence was not enough to decide.

   Before any code exists, missing code is not evidence.
2. **Fit the project.** Leave out what does not belong to this kind of product.
3. **No code names in PRDs and criteria.** Commands, endpoints and other public interfaces are fine.
4. **One outcome per scenario.** Every requirement (`FR-XX`) has at least one scenario (`AC-XX`). Scenario statuses are `Pending`, `Verified`, `Failed` and `Deprecated`. `Verified` needs named evidence that covers the `GIVEN`, the `WHEN` and every `THEN`; partial evidence stays `Pending` with `partial: <test>`. `Failed` needs a run that was seen to fail.
5. **Nothing left from the template:** no placeholders, example rows or instructions, also not its `>` notes for the writer. Notation inside code spans, such as `` `<slug>` ``, is fine.
6. **Small edits.** Change only the affected parts. Keep IDs, headings and frontmatter; mark removed items `Deprecated` instead of deleting them. Set `last_updated`.

## 3. Status

| Status | Meaning |
| :--- | :--- |
| `draft` | First version, not reviewed |
| `in_review` | Under review |
| `verified` | Approved by the owner and in line with the code |
| `stale` | The code has moved on |
| `deprecated` | Retired, with a link to what replaced it |

- A behavior change moves a `verified` feature spec to `in_review`. The pull request that completes the implementation sets it back to `verified`, and the owner's merge approves that.
- A larger refresh moves `verified` or `stale` architecture and Master PRD documents to `in_review`; the owner's approval makes them `verified` again. Wording and date changes keep the status. Nothing goes back to `draft`.

## 6. Review and approval before code

Every feature PRD ends with a **Review & Approval Record**: one row per event, added at the end and never rewritten.

- **Behavior change:** any edit that changes what the feature does or how it is checked. Wording and formatting are not. When unsure, it is one. A request to change behavior starts with the spec, not with code.
- **Gate:** code starts after an owner `approval` row. Before that row, every changed item needs a `discussion` row with the outcome `done`, or an owner `waiver` with a reason. An item changed after that needs a new pair.
- **Discussion:** another model read the changed text. Its outcome is `done`, `cap`, `budget`, `stalemate`, `stopped` or `error`. Only `done` counts: no blocker or major finding is open or left to the owner. For a new feature the scope is `whole spec`, otherwise the changed items and what they touch. The user picks the reviewer; a model from another vendor is best.
- **Only the owner** approves and waives. An agent writes such a row only after the owner said so.
- A record kept outside the repository is linked as `private`.
