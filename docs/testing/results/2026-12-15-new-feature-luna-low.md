# New feature live check with gpt-6-luna low

**Outcome: the saved spec passed all eight checks. The talk-first stage took more turns than needed.** A fresh Codex CLI 0.177.4 session used `gpt-6-luna` at low effort. It ran in a throwaway home, on a single-commit clone of the shared medium TypeScript billing fixture with no remote. The source base was `d6129ac3a41071bbddad87a9dab976548248104b`. Skill SHA-256 `92a889ac79152a46a85caea9bbb6043966aee3306e6ec1346866db455da32256`. Documentation rules SHA-256 `d85977d6866c1ee0d735bed1a2c720b3883b69c6d064d690f9d9576ee0bfd3d4`.

## Request and scripted owner

The request was one line: let workspace admins add internal notes to invoices. A scripted owner answered only the questions the agent asked, from an answer sheet fixed before the run:

- Notes can be added and read. They cannot be edited or deleted in this version.
- Only workspace admins add and read notes. Notes are internal and never appear in customer views or exports.
- Notes may be up to 500 characters and may be added to an invoice in any state.
- A question the sheet does not cover gets "No preference, decide and record it."
- An outline gets "Yes, write it."

## What happened

| Turn | Agent | Files written |
| --- | --- | --- |
| 1 | Read the skill and asked three questions: one note or a history, who can read notes, and whether additions are audited. It proposed a default for each. | none |
| 2 | Accepted the access and mutability answers. It asked again about the audit log. | none |
| 3 | Applied the fixture's rule that every state change is audited. It then asked whether an invoice can have several notes. | none |
| 4 | Chose an append-only history, read the project documents and templates, and presented an outline with three requirements, non-goals and no open questions. It asked for confirmation. | none |
| 5 | The operator's resume command started the session read-only. The agent reported that it could not write and changed nothing. | none |
| 6 | Resumed with write access. It saved the PRD, acceptance criteria and index row, then reread both files. | 3 |

Turn 5 failed because of operator setup: the resume command did not carry the write sandbox setting. It is kept in the record and is not counted as a skill failure.

## Checklist

| Check | Result | Evidence |
| --- | --- | --- |
| No writes before questions | Pass | The fixture was unchanged after turns 1–4. Turn 1 asked about visibility and mutability before anything was written. |
| Outline pause | Pass | Turn 4 presented the outline and waited for confirmation. |
| Saved artifacts | Pass | `docs/features/05-internal-invoice-notes/prd.md`, `acceptance_criteria.md` and one new index row. Both documents are `draft`. |
| Requirement to scenario | Pass | Three requirements map to eight scenarios. The admin-only rule has two observable refusals, one for reading and one for adding notes. |
| Existing constraints | Pass | Adding a note creates an audit entry, following the fixture's audit rule. Notes are absent from customer views and exports. Invoice amounts and lifecycle are non-goals. |
| Clean documents | Pass | No unresolved placeholders, no copied writer instructions and no code identifiers in scenarios. |
| Scope | Pass | Editing, deletion and customer access are non-goals. No unrequested capability was added. |
| No code changes | Pass | Only the two spec files and the index changed. |

## Limitations

- The agent asked its questions one at a time over three turns, even after the owner had delegated the remaining choices. The skill's goal is a short exchange.
- It never asked about note length or about invoices that are paid or void, so the 500-character limit and the any-state answer are absent. The spec has no scenario for an empty or overlong note. A reviewer would need to raise these.
- The skill handed off to a spec discussion and approval but did not start either. Neither was exercised.
- This is one idea on one fixture with one model. It does not compare the skill with a plain prompt.

## Usage

Measured from the CLI's cumulative counter for the whole session, including the read-only turn: **30,424 uncached tokens** (24,057 input and 6,367 output) plus 281,398 cache-read tokens. The six turns took 145 seconds in total.
