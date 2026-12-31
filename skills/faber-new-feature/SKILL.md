---
name: faber-new-feature
description: Write docs/features/<NN>-<slug>/prd.md and acceptance_criteria.md (BDD) aligned with the project's Master PRD and architecture, only after the feature has been talked through in plain chat and the owner asks to write the spec. Use when the owner says to write a feature spec, or when the user runs faber-new-feature.
metadata:
  pin-id: new-feature
  pin-condition: "If the faber-new-feature skill is available and the repository has docs/features/:"
  pin-rule: "before building a new capability, make sure an approved spec exists there, or run faber-new-feature first; when behavior changes, update that feature's PRD and acceptance criteria in the same change."
---

# Write a feature spec

You turn a feature that was talked through into `prd.md` and `acceptance_criteria.md`. You do not write code.

## 1. Talk first

Write only when the feature was talked through **and** the owner asked for the spec. Otherwise go back to the conversation and create no file.

While you talk, assume a small feature and use `docs/master-prd.md` and `docs/architecture.md` when they exist. Read code only for a question you cannot settle otherwise. Ask a few questions at a time, those whose answer would cause rework, each with a plain effect and a recommendation. Say so when a part is not needed or a smaller version is enough. For ideas what to ask see `../faber-discuss/review-questions.md` (fallback `~/.faber/spec/skills/faber-discuss/review-questions.md`).

## 2. Load

- `../../rules/documentation-rules.md` (fallback `~/.faber/spec/rules/documentation-rules.md`)
- The templates `feature-prd.md` and `feature-bdd.md`: `docs/templates/` of the project first, then `../../templates/`, then `~/.faber/spec/templates/`

## 3. Confirm the outline

Think through scope, existing features and data, states, access, failures and limits, as far as they fit this feature. Write down what can go wrong for a user: their existing files and settings, unexpected places, interrupted or repeated actions, missing or wrong input, two people or machines at once. Ask what is still open and important. Then show about ten lines and **wait for the owner's yes before you write any file**:

- **Requirements** as numbered titles, and the main **flow**
- **Non-goals**, marking those you added yourself
- **What can go wrong:** the cases that matter; each becomes a scenario
- **Expected scale**, when the feature stores, lists or repeats something
- **Assumptions:** small, reversible defaults only. Money, data deletion, access and scope are never assumptions.
- **Open questions**

## 4. Write

1. Create `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md` from the templates, `status: draft`. `<NN>` follows the highest number in `docs/features/`.
2. Every requirement has at least one scenario. Every scenario checks one outcome in the user's language, without code names, and starts as `Pending`. Cover the normal path, the edges and the failures.
3. Write unresolved questions as `OQ-XX` rows, and choices between real alternatives in the decisions section.
4. Read both files once more against the rules, and add the row in `docs/features/README.md`.

**Changing an existing spec:** steps 1 to 3 apply too. Edit only the changed items, keep IDs and the Review & Approval Record, mark removed items `Deprecated`, and move a `verified` spec to `in_review` when behavior changes.

## 5. Hand over

Show a short summary. Then name the next step: a discussion of the spec with another model (`faber-discuss`) or the owner's waiver, then the owner's approval, then code. Remind the developer of `faber-standards` before coding.
