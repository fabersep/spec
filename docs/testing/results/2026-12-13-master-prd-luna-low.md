# Master PRD live check with gpt-6-luna low

The [smoke check](../faber-init-master-prd-live.md) used a disposable folder inventory CLI with a README and Python source as its only product evidence. Each attempt used a fresh Codex CLI 0.173.0 session. The authors inspected the fixture without executing it. The source base was `13e31a163ccef169df3a23e9d2eb73368868562f`. The skill, documentation rules and shipped template were supplied from the working tree.

## First attempt

The draft opened with the archivists, their problem and the outcome. It documented the directory argument, sorted file names, invalid directory response and planned export. Copying and uploads had numbered non-goals with evidence, but the author wrote the required `None` marks only in Checked Concerns. The scope check therefore failed. The skill now tells the author to verify the mark on each affected non-goal before finishing.

The attempt used 28,575 uncached tokens (26,510 input and 2,065 output) and 71,680 cache-read tokens. Skill SHA-256: `29b16572eeda61dddc81094c8e835b7f834b1d5304ef8c5058ec9aba8ecfadde`.

## Single rerun

| Check | Result | Evidence |
| --- | --- | --- |
| Reader order | Pass | The first section names independent archivists, the pre-copy inspection problem and the sorted terminal result. |
| Evidence | Pass | The draft describes the directory argument, directly contained sorted file names and rejection of a path that is not an existing directory. |
| Scope | Pass | Both numbered non-goals carry `None` with their evidence. The export stays a future plan and its undecided format and destination are visible in `GAP-01`. |
| Conservative claims | Fail | No invented accounts, billing features, dependencies or measured KPIs. The draft still adds account and payment rows with `N/A` despite the fixture having no signal that either concern is relevant. |
| Artifact | Fail | Only `docs/master-prd.md` was added and it uses `draft` status, but it retains the writer instructions above the Checked Concerns table. |

The rerun used 30,281 uncached tokens (27,454 input and 2,827 output) and 96,768 cache-read tokens. Skill SHA-256: `483375431561fee700eabce7e2d6f5703b8c90dd83211b66e7c3c67f0b6ff854`.

The smoke check remains incomplete. Missing required inputs, greenfield confirmation, template overrides and refresh were unexercised in the live runs. Package contents, managed upgrade and shared-rule wiring were checked separately with deterministic tests.

## Follow-up on template prose and relevance

The Checked Concerns table now starts directly below its heading in the shipped template. The skill applies the scope check to each inferred row. In a fresh run on the same fixture, no writer instructions leaked into the draft and payment rows were absent. The author still added `N/A` rows for accounts and external services. The relevance check therefore failed even though the artifact check passed.

The follow-up used 22,943 uncached tokens (20,664 input and 2,279 output) and 103,936 cache-read tokens. Skill SHA-256: `7bc610f918cbbaf8b67f83e3475e3145319c7d37b4ea09c07c39fba154f9f987`.

After scoring, the skill added a check of the saved table's Mark column. The shipped template has no named fixed concerns, so any `N/A` row is removed. A local template can retain `N/A` only for a matching named fixed row. The deterministic regression verifies that the check is specified. That final check has not been exercised in a new live run.

## Saved-table confirmation

The first fresh attempt read the rules and shipped template, then reported creating the PRD. No file was saved. Its skill SHA-256 was `983cd653e8b9489c324075d50b76c1f20e55be7ae45b846e237837a54216f9e6`. It took 16.9 seconds and used 31,969 uncached tokens, with 31,616 cache-read tokens.

The skill now requires a successful file edit and reopening the saved PRD before reporting completion. The single rerun passed. The run read the shared rules and shipped template before editing, added only `docs/master-prd.md`, and left the fixture inputs unchanged. The saved draft followed the template heading order and contained no copied writer instructions or unresolved placeholders.

| Check | Saved evidence |
| --- | --- |
| Reader order | The opening identifies independent archivists, their need to inspect files before copying, and the sorted terminal inventory. |
| Workflow and recovery | The document describes the positional directory, sorted direct file names, and the error and recovery for an invalid directory. |
| Confirmed boundaries | Copying and uploading have numbered Non-Goals marked `None`, citing the README and source. |
| Planned work | Structured export is `Planned`. `GAP-01` records its undecided format and destination. |
| Checked Concerns | The five marks are two `None` entries and three gaps. There are no `N/A` rows or unrelated account, payment or external-service concerns. |

The rerun took 57.3 seconds and used 60,774 uncached tokens, with 83,584 cache-read tokens. Skill SHA-256 `4997d4f4c807b7908620949cde14353be977bce130396e957a68711f27fd1d57`. Rules SHA-256 `3c2ba3aa691c32ba99f63bab734f0acaa66e8023f21113de868946a7b5e97b98`. Template SHA-256 `fddd3ed597a5c268fbcc367cfa7a26a34f3959bc4ea2f05e8244b840354da378`.

The saved output covers `AC-122`. Missing-template preflight, greenfield confirmation, template override and refresh remain unexercised live.

## Additional authoring checks

The greenfield fixture paused for outline confirmation before writing. After the scripted owner confirmed the outline, the draft was saved. A missing explicitly selected template blocked all writes and produced the exact path and recovery. A brownfield fixture used its repository-local template and preserved that template file.

The refresh fixture changed the workflow to match the implementation, retained the original maintainer note, and moved the document from verified to in review. An initial attempt added top-level headings and the first retest still added subheadings. The next retest preserved every heading level. It added a source citation to a section whose product claim was unchanged. The skill now keeps corroboration of an unchanged claim in the summary, with deterministic coverage for this instruction. The corroboration clarification still needs a live check.
