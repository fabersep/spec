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
- **Never** bypass the conversation by stating assumptions and proceeding on your own. *(Exemption: `faber-discuss` Phase 2 is exempt from the Step 3 gap check and outline pause when Phase 1 ends with zero `OWNER` items — Phase 1 covers gaps; see `faber-discuss` Step 4–5.)*
- **While talking it through (before and after the gate):**
  - **Start light and match the feature's scale:** Assume a small, simple feature by default and stay aligned with `docs/master-prd.md` and `docs/architecture.md` when present (if those docs are absent, work from the conversation alone). Do not scan the repository; read a specific touched file only when an open question cannot be settled without it. Do not introduce extra layers (APIs, databases, caches, rate limits) the user did not ask for. Ask about scale only when the request names a capability that clearly could be either small or large (for example, sync, roles, or payments); otherwise assume small.
  - **Ask incrementally and match the user's level:** Ask a few high-impact questions (choices that would cause rework in code or review) at a time rather than a long questionnaire, settling big decisions before details. Use plain product language and pair technical choices with a one-sentence effect and a recommended default; when the user speaks in technical terms, match their level directly. Carry minor, reversible details as recommended defaults instead of grilling the user, and offer to move to the outline once key decisions are settled.
  - **Test the value and the size:** use the value questions and the expected scale of `../faber-pr-review/review-questions.md` (fallback: `~/.faber/spec/skills/faber-pr-review/review-questions.md`). Say plainly when a part is not needed or a smaller version is enough. Settle the expected scale (today and in about a year) in one short question or as a stated assumption. Leave the problem families to the discussion, except one that would change what is built.

## Step 2: Load Rules, Templates, and Project Context

Once the feature has been talked through and the owner says to write, read these files relative to this `SKILL.md` (or from `~/.faber/spec/` if installed as a standalone skill in Codex/Cursor) first:
1. `../../rules/documentation-rules.md` (fallback: `~/.faber/spec/rules/documentation-rules.md`)
2. Feature PRD template: check repo-local `docs/templates/feature-prd.md` first; if absent, use `../../templates/feature-prd.md` (fallback: `~/.faber/spec/templates/feature-prd.md`)
3. Feature BDD template: check repo-local `docs/templates/feature-bdd.md` first; if absent, use `../../templates/feature-bdd.md` (fallback: `~/.faber/spec/templates/feature-bdd.md`)

Apply the **Shared PRD Authoring Rules** in `rules/documentation-rules.md`. Preflight both selected templates before writing either document or the feature index.

Read if present in the active repository:
- `docs/master-prd.md` (align terminology, personas, and non-goals)
- `docs/architecture.md` (respect real system boundaries and constraints)
- `docs/features/README.md` and existing `docs/features/` folders (determine the next sequential feature number `<NN>` from the higher of `docs/features/README.md` entries and existing `docs/features/` folders, avoiding slug collisions)

Use these docs (when present) as your primary context. Do not scan the repository; read a specific touched file only when an open question cannot be settled without it. If `docs/master-prd.md` or `docs/architecture.md` is absent, rely on the conversation without blocking.

## Step 3: Confirm the Outline Before Writing (Hard Stop)

- **STOP before creating or editing any file.** Even after the owner says "write the spec", do **not** write `prd.md`, `acceptance_criteria.md`, or `docs/features/README.md` in this turn.
- **Scaled gap check first:** Even when the skill is invoked at the end of an earlier discussion, check internally (do not list the checklist to the user) the dimensions that fit this feature's scale — scope/boundaries, interaction with existing features or data, state lifecycle, access/security, failure/concurrency/idempotency, and observability/limits. Skip dimensions that do not apply to the feature's size or archetype. If a high-impact gap remains, ask only those few focused questions first and wait for answers. After the owner answers, present the outline in your next turn (no second write request is needed; ask again only if an answer opens a new high-impact gap). If the owner declines to answer, list the gap under **Open questions**. Place minor, reversible defaults under **Assumptions** in the outline below; never carry money/billing, data deletion or retention, access/permission changes, or anything that adds or drops a capability beyond what was discussed as **Assumptions** — ask about them or list them under **Open questions**.
- Present a concise outline (around 10 lines) covering:
  - **FR titles:** numbered functional requirements
  - **Non-goals:** what is explicitly out of scope; name each non-goal and rule that you added and the owner did not state (section 4 of `../faber-pr-review/decision-summary.md` (fallback: `~/.faber/spec/skills/faber-pr-review/decision-summary.md`))
  - **Flow:** the primary user or execution flow
  - **Expected scale:** today and in about a year, when the feature stores, lists, calls or repeats something
  - **Assumptions:** any defaults carried from the conversation
  - **Open questions:** anything still undecided
- Ask the owner to confirm the outline and **end your turn**. Wait for the owner's explicit yes before running Step 4. If the owner adjusts the outline, revise it or keep talking until they approve.

## Step 4: Generate `prd.md` and `acceptance_criteria.md`

Only after the owner has confirmed the Step 3 outline in a subsequent reply:

1. Create `docs/features/<NN>-<slug>/prd.md` following the feature PRD template resolved in Step 2 (`status: draft`, `last_updated: YYYY-MM-DD`).
2. Create `docs/features/<NN>-<slug>/acceptance_criteria.md` following the feature BDD template resolved in Step 2 (`status: draft`, `last_updated: YYYY-MM-DD`):
   - Cover happy path, boundary/edge cases, and error handling with atomic `GIVEN / WHEN / THEN` scenarios (`AC-01`, ...).
   - Map every `FR-XX` to one or more `AC-XX` rows in the Scenario Coverage Matrix using the closed status set (`Pending`, `Verified`, `Failed`, `Deprecated`): default new scenarios to `Pending`; `Verified` requires named test/run evidence (set in the implementation pull request); `Failed` is used only after an observed failing run.
   - Use plain product/behavioral language — never internal variable or function names.
   - **Self-check after writing:** every scenario verifies one independently observable outcome (one `WHEN`, one `THEN` outcome); split any scenario with more, then recheck each resulting scenario's `FR-XX` link and status.
3. Carry confirmed **Assumptions** into the relevant PRD requirements or constraints. Record any **Open question** still unresolved at writing time as an `OQ-XX` row (`Open`) in **Open Questions & Dependencies** (do not duplicate it elsewhere). Fill the PRD's **Checked Concerns** table with concerns the owner explicitly placed out of reach (`N/A` with reason) or a gap-check dimension that could not be settled (`GAP-XX`, pointing to its `OQ-XX` row when one exists), or write `None` for the whole table; do not record dimensions skipped by the Step 3 gap check as `N/A` rows unless the owner explicitly discussed them, the absence of code is never evidence here, and excluded capabilities belong in non-goals. Fill the **Decisions & Rejected Alternatives** section: one row for each choice the owner settled between real alternatives during the conversation (the decision, the rejected option, a one-sentence reason). Follow the section's guidance in the template; write `None` when no such choice was made. Do not add a row for every answer.
4. Update `docs/features/README.md` (create it if it does not exist) with the new feature row.

### Change an Existing Spec

When updating an existing feature spec instead of creating a new one (the same Step 1 talk-first gate and Step 3 outline confirmation hard stop apply):
1. Edit **only** the changed items in `prd.md` and `acceptance_criteria.md` and set `last_updated` to today (`YYYY-MM-DD`).
2. Preserve all existing `FR-XX` / `AC-XX` IDs and the existing **Review & Approval Record**; mark removed requirements or scenarios as `Deprecated` rather than silently deleting them (`rules/documentation-rules.md` §2.6).
3. On a behavior change (§6), move a `verified` spec to `in_review` (keep `draft` or `in_review` as-is; never reset to `draft`).
4. Use the closed status set (`Pending`, `Verified`, `Failed`, `Deprecated`) for any rows you add or change; leave untouched legacy rows as-is.
5. Hand off to `faber-discuss` (`phase=spec`) with the owner's comments in their own words, scoped to the changed items and what they touch (`rules/documentation-rules.md` §6).

## Definition of Done

- [ ] The feature was talked through in chat, the owner asked to write, and the short outline was confirmed before writing files.
- [ ] For a new feature, `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md` are created with `status: draft`; for a change to an existing spec, only changed items were edited, IDs and the Review & Approval Record were preserved, and a `verified` spec moved to `in_review` on a behavior change.
- [ ] `docs/features/README.md` is updated with the new feature.
- [ ] Every `FR-XX` maps to at least one atomic `AC-XX` scenario.
- [ ] BDD scenarios describe observable behavior. Both documents pass the shared final document check.
- [ ] Present a short key-point summary of the spec so the owner can approve it before implementation starts.
- [ ] **Discussion next:** tell the owner that the next step is a discussion of the whole spec with a reviewer model (`faber-discuss`, `phase=spec` — or of the changed items and what they touch for an existing spec), or the owner's waiver, and that approval and code come after it (the owner's comments from the talk go along in their own words, so the discussion can record them); the pull request that completes the implementation sets the spec to `verified`, so the owner's merge approves it (`rules/documentation-rules.md` §4, §6).
- [ ] **Next step handoff:** Remind the developer/agent to invoke `faber-standards` before starting implementation so the universal and matching stack coding standards load on demand.
