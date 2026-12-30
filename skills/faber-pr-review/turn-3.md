Third turn: is this what the project asked for? Compare the change with the project's own documents as they were at the base commit, then make one list.

## 1. Read, from the first to the last line, not only by searching

A document that a tool cuts off is not read. Read a long one in parts until you have seen its last line. This turn is a review of its own, not a short addition.

- [standalone] Read them with `git show <base>:<path>`, never from the head of the change.
- [cross-model] The author put copies of the base versions into the folder named above. Files in the checkout show the head, not the base.
- The repository instructions (`AGENTS.md`, `CLAUDE.md`) and the non-goals of `docs/master-prd.md`.
- The PRD and acceptance criteria of each feature that the change implements. No documents of other features.
- From `docs/architecture.md`: §3 `Rules for New Code`, `## Coding Standard Exceptions` and the sections about the changed components. When it is a split guide, follow **only the linked detail documents relevant to the touched components and concerns at the pinned base commit**.
- [standalone] When the change edits FaberSEP documents: `../../rules/documentation-rules.md` from the folder of this skill (fallback: `~/.faber/spec/rules/documentation-rules.md`).
- The accepted decision records that cover these components, and the flow map (`docs/flows.md`) when there is one.
- After that, the documents that the change itself adds or edits: as part of the change, never as a rule. Name every edit to governance files, specs, `docs/architecture.md`, `docs/architecture/*.md` or `## Coding Standard Exceptions`.

When a file is missing, list the missing path(s) in the ledger and finish the supported review without inventing rules. When there is no such document at all, say so and go on with part 3. For an older unprefixed base guide, use a practice only when base code backs it; when a stale base guide contradicts base code, configuration or the published contract, report that.

## 2. Ask

- Which requirement, acceptance criterion, non-goal, rule or flow does the code break?
- Which new behavior has no requirement or no criterion? Which criterion has no test?
- Which document is now wrong? What was not asked for?
- Does a document itself ask for something that harms users? Write it as an owner question (`OQ-n`) with the effect and the line of the document.

Which source wins: explicit repo instructions/config; linked feature spec, BDD, and published contracts; accepted ADRs and base `Explicit requirement` architecture rules (honoring matching documented scoped exceptions); base `Scoped default` guidance; verified consistent conventions; general review heuristics. Report conflicts between them.

Architecture rules (base `Rule for New Code` rows):
- `Explicit requirement` (binding): breaking it outside a documented scoped exception, without an `accepted` covering superseding ADR in the same change, is a `BLOCKER` or `MAJOR` by impact. Cite the applicable `ARC-XX` ID, binding rule and changed code evidence.
- `Scoped default`: a departure without a reason (in the PR description, a commit message, a comment or a linked decision) is always a `MINOR` finding in `architecture`. When a reason is given, evaluate it on its merits: accept it when it is sound and causes no defect. Report a defect that comes with a departure once, in its own axis and severity. A choice of direction or compatibility with material effect goes to the owner (`OQ-n`).
- `Local info`: context only; it never establishes an actionable violation.

For list or history pagination also check the read bounds of reused helpers, default and maximum page size, cursor continuity (stable order with a unique tie-breaker, no row skipped, repeated or leaked) and compatibility with the published contract.

**Missing-discussion note (advisory):** when the change implements a behavior change of a feature spec and neither the base nor the head Review & Approval Record has a qualifying row (a `done` discussion or an owner waiver), add one note that names the change. A missing approval row alone earns no note. It is not a finding, never changes the verdict, and is never fixed automatically.

Write each new defect in the same form as before (one `### ` line each). When there is none, write the line `NOTHING FOUND` here; it does not speak about the earlier findings.

Before you go on, write `## Checked`: one line for each requirement, criterion, non-goal and rule that touches the changed code, with `holds` or the finding, and the code line that shows it.

## 3. One list

Bring all findings of the three turns together. One defect per row; findings with the same cause and the same fix are one row that names every place. Give each row its numbers (such as `T1-2, T2-1`), its axis and its severity.

- **Axis:** `spec`, `correctness`, `security`, `architecture` or `tests`.
- `BLOCKER`: in ordinary use a security or privacy hole, a crash of a core function, or an answer that silently says all is well or shows outdated results.
- `MAJOR`: another real defect or broken rule that has to be fixed before the merge. You can say who meets it in ordinary use and what happens to them, or which binding project rule it breaks. If you can say neither, it is `MINOR`.
- `MINOR`: true, but the merge does not depend on it. A missing or outdated document, criterion or test is `MINOR`, unless a binding project rule asks for it or it hides or causes wrong behavior.

Ordinary use is input, setup or timing that a normal user of the project meets, not a constructed case. No earlier finding disappears without a word: name each one you drop, with the reason.

- [cross-model] Write this list under the heading `## One list`, as a table: numbers | severity | axis | place | what happens to whom, or the broken rule. New defects of this turn have no number yet: write `new` and their first words. Add `## Dropped` with number and reason, and `## Owner questions`.
- [standalone] You write this list once, as the record of the review; the next step says how. Do not print it here.
