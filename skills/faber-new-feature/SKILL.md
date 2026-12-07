---
name: faber-new-feature
description: Write docs/features/<NN>-<slug>/prd.md and acceptance_criteria.md (BDD) aligned with the project's Master PRD and architecture, only after the feature has been talked through in plain chat and the owner asks to write the spec. Use when the owner says to write a feature spec, or when the user runs faber-new-feature.
metadata:
  pin-id: new-feature
  pin-condition: "If the faber-new-feature skill is available and the repository has docs/features/:"
  pin-rule: "before building a new capability, make sure an approved spec exists there, or run faber-new-feature first; when behavior changes, update that feature's PRD and acceptance criteria in the same change."
---

# faber-new-feature — Feature Specification Writer

Turn a talked-through feature design into an owner-ready `prd.md` and `acceptance_criteria.md` (BDD) before writing implementation code. This skill is a writer, not an explorer.

## Step 1: Entry Gate (Talk First, Write on Go)

- **Check whether the feature has been talked through in plain chat AND the owner explicitly asked to write the spec.**
- **If not** (for example, the user shared a rough idea, asked a design question, or has not yet said to write the spec): **stop here and return to normal conversation.** Answer any question directly and discuss trade-offs, callers, boundaries, edge cases, and open choices freely — with no fixed question count and no rush to write files. Do not create or edit any spec files until the feature is talked through, the owner says to write, **and** the owner confirms the Step 3 outline.
- **Never** bypass the conversation by stating assumptions and proceeding on your own.

## Step 2: Load Rules, Templates, and Project Context

Once the feature has been talked through and the owner says to write, read these files relative to this `SKILL.md` (or from `~/.faber/spec/` if installed as a standalone skill in Codex/Cursor) first:
1. `../../rules/documentation-rules.md` (fallback: `~/.faber/spec/rules/documentation-rules.md`)
2. `../../templates/feature-prd.md` (fallback: `~/.faber/spec/templates/feature-prd.md`)
3. `../../templates/feature-bdd.md` (fallback: `~/.faber/spec/templates/feature-bdd.md`)

Read if present in the active repository:
- `docs/master-prd.md` (align terminology, personas, and non-goals)
- `docs/architecture.md` (respect real system boundaries and constraints)
- `docs/features/README.md` (determine the next sequential feature number `<NN>` and avoid slug collisions)

## Step 3: Confirm the Outline Before Writing (Hard Stop)

- **STOP before creating or editing any file.** Even after the owner says "write the spec", do **not** write `prd.md`, `acceptance_criteria.md`, or `docs/features/README.md` in this turn.
- Present a concise outline (around 10 lines) covering:
  - **FR titles:** numbered functional requirements
  - **Non-goals:** what is explicitly out of scope
  - **Flow:** the primary user or execution flow
  - **Assumptions:** any defaults carried from the conversation
  - **Open questions:** anything still undecided
- Ask the owner to confirm the outline and **end your turn**. Wait for the owner's explicit yes before running Step 4. If the owner adjusts the outline, revise it or keep talking until they approve.

## Step 4: Generate `prd.md` and `acceptance_criteria.md`

Only after the owner has confirmed the Step 3 outline in a subsequent reply:

1. Create `docs/features/<NN>-<slug>/prd.md` following `templates/feature-prd.md` (`status: draft`, `last_updated: YYYY-MM-DD`).
2. Create `docs/features/<NN>-<slug>/acceptance_criteria.md` following `templates/feature-bdd.md` (`status: draft`, `last_updated: YYYY-MM-DD`):
   - Cover happy path, boundary/edge cases, and error handling with atomic `GIVEN / WHEN / THEN` scenarios (`AC-01`, ...).
   - Map every `FR-XX` to one or more `AC-XX` rows in the Scenario Coverage Matrix.
   - Use plain product/behavioral language — never internal variable or function names.
3. Fill the PRD's **Decisions & Rejected Alternatives** section: one row for each choice the owner settled between real alternatives during the conversation (the decision, the rejected option, a one-sentence reason). Follow the section's guidance in the template; write `None` when no such choice was made. Do not add a row for every answer.
4. Update `docs/features/README.md` (create it if it does not exist) with the new feature row.

## Definition of Done

- [ ] The feature was talked through in chat, the owner asked to write, and the short outline was confirmed before writing files.
- [ ] `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md` are created with `status: draft`.
- [ ] `docs/features/README.md` is updated with the new feature.
- [ ] Every `FR-XX` maps to at least one atomic `AC-XX` scenario.
- [ ] Zero code identifiers in BDD scenarios and zero unresolved placeholders.
- [ ] Present a short key-point summary of the spec so the owner can approve it before implementation starts.
- [ ] **Discussion next:** tell the owner that the next step is a discussion of the whole spec with a reviewer model (`faber-discuss`), or the owner's waiver, and that approval and code come after it; the pull request that completes the implementation sets the spec to `verified`, so the owner's merge approves it (`rules/documentation-rules.md` §4, §6).
- [ ] **Next step handoff:** Remind the developer/agent to invoke `faber-standards` before starting implementation so the universal and matching stack coding standards load on demand.
