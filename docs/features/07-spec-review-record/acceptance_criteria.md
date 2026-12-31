---
id: feature.spec-review-record.acceptance_criteria
type: acceptance_criteria
feature: spec-review-record
status: in_review
last_updated: 2026-12-30
---

# Spec Review Record & Discussion Gate — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for the review record, the behavior change definition, the discussion gate, status and approval, scoped discussion, the owner waiver, and the skill and pin changes, using atomic **GIVEN / WHEN / THEN** scenarios. The review & approval record itself is in [prd.md](prd.md).

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `REV-01` | `FR-01` | Happy Path | The feature PRD template ends with the review & approval record | `Implemented` |
| `REV-02` | `FR-01` | Happy Path | The record table has the agreed columns | `Implemented` |
| `REV-03` | `FR-01` | Happy Path | The acceptance criteria template points to the PRD record | `Implemented` |
| `REV-04` | `FR-01` | Boundary | A new event is appended as the last row | `Pending` |
| `REV-22` | `FR-01` | Happy Path | Master PRD and architecture templates offer the record as optional | `Implemented` |
| `REV-25` | `FR-01` | Boundary | An item without an ID is named in the scope | `Pending` |
| `REV-26` | `FR-01` | Boundary | A public repository records a private ledger as `private` | `Pending` |
| `REV-05` | `FR-02` | Happy Path | A changed requirement counts as a behavior change | `Pending` |
| `REV-06` | `FR-02` | Boundary | A spelling fix is not a behavior change | `Pending` |
| `REV-27` | `FR-02` | Boundary | A broken-link fix is not a behavior change | `Pending` |
| `REV-28` | `FR-02` | Boundary | A link edit that changes a prerequisite is a behavior change | `Pending` |
| `REV-07` | `FR-03` | Error Handling | No approval row without a qualifying row | `Pending` |
| `REV-08` | `FR-03` | Error Handling | Implementation does not start without an approval row | `Pending` |
| `REV-09` | `FR-03` | Happy Path | A `done` spec review allows the approval row | `Pending` |
| `REV-29` | `FR-03` | Happy Path | The approval row allows implementation | `Pending` |
| `REV-10` | `FR-03` | Boundary | A same-model review the user chose qualifies and stays visible | `Pending` |
| `REV-11` | `FR-03` | Boundary | A stalemate row does not qualify | `Pending` |
| `REV-30` | `FR-03` | Boundary | Owner answers to open items alone do not qualify | `Pending` |
| `REV-12` | `FR-03` | Boundary | A new scenario after the last qualifying row needs a new row | `Pending` |
| `REV-31` | `FR-03` | Boundary | A reworded requirement with new meaning needs a new row | `Pending` |
| `REV-32` | `FR-03` | Boundary | A wording-only edit keeps the earlier rows valid | `Pending` |
| `REV-33` | `FR-03` | Happy Path | A review run outside `faber-discuss` is recorded from the user's report | `Pending` |
| `REV-34` | `FR-04` | Happy Path | A behavior change moves a verified spec to `in_review` | `Pending` |
| `REV-35` | `FR-04` | Happy Path | The implementing pull request sets `verified` | `Implemented` |
| `REV-54` | `FR-04` | Boundary | An unmerged pull request leaves the status unchanged | `Pending` |
| `REV-21` | `FR-04` | Boundary | A spec approved before this feature keeps its status | `Pending` |
| `REV-36` | `FR-04` | Error Handling | An old `verified` status does not authorize a new behavior change | `Pending` |
| `REV-13` | `FR-05` | Happy Path | A change to an existing spec is discussed on its changed scope | `Pending` |
| `REV-14` | `FR-05` | Happy Path | A new feature spec is given to the reviewer in full | `Pending` |
| `REV-37` | `FR-05` | Happy Path | A new feature spec's row has scope `whole spec` | `Pending` |
| `REV-15` | `FR-06` | Happy Path | An owner waiver qualifies the change for approval | `Pending` |
| `REV-16` | `FR-06` | Error Handling | An agent does not waive on its own | `Pending` |
| `REV-17` | `FR-07` | Happy Path | `faber-discuss` appends a discussion row after a spec review | `Implemented` |
| `REV-38` | `FR-07` | Boundary | A `phase=discuss` run writes no row | `Implemented` |
| `REV-39` | `FR-07` | Boundary | A run that ends `cap` still records its row | `Pending` |
| `REV-40` | `FR-07` | Boundary | A review of an existing spec keeps the record and status | `Pending` |
| `REV-41` | `FR-07` | Error Handling | A row that cannot be written is reported | `Pending` |
| `REV-18` | `FR-07` | Error Handling | `faber-discuss` never writes an approval or waiver row | `Pending` |
| `REV-19` | `FR-08` | Happy Path | `faber-new-feature` names discussion as the next step | `Implemented` |
| `REV-42` | `FR-08` | Happy Path | `faber-new-feature` keeps the summary and standards reminder | `Implemented` |
| `REV-20` | `FR-09` | Happy Path | The docs pin states the gate and keeps its guarantees | `Implemented` |
| `REV-43` | `FR-09` | Boundary | The docs pin stays within the pin limits | `Implemented` |
| `REV-44` | `FR-09` | Happy Path | A global docs pin is upgraded on the next init | `Pending` |
| `REV-45` | `FR-09` | Boundary | A repository docs pin gets the refresh command | `Pending` |
| `REV-23` | `FR-10` | Happy Path | `faber-pr-review` notes a missing discussion | `Deprecated` |
| `REV-24` | `FR-10` | Boundary | The note does not change the verdict | `Deprecated` |
| `REV-46` | `FR-10` | Boundary | A qualifying row added in the PR head prevents the note | `Deprecated` |
| `REV-47` | `FR-10` | Happy Path | The note appears in the compact report | `Deprecated` |
| `REV-49` | `FR-03` | Boundary | A BDD edit after the row in the same commit is not covered | `Pending` |
| `REV-53` | `FR-03` | Boundary | A behavior edit between the reviewer's DONE and the row is not covered | `Implemented` |
| `REV-50` | `FR-10` | Boundary | A `done` row without approval earns no note | `Deprecated` |
| `REV-51` | `FR-01` | Boundary | A major finding left with the owner makes the outcome `stalemate` | `Implemented` |
| `REV-52` | `FR-01` | Boundary | A no-progress stop is recorded as `stopped` and does not qualify | `Implemented` |
| `REV-48` | `FR-11` | Error Handling | A behavior change without a spec edit starts with the spec | `Pending` |

---

## 2. BDD Authoring Rules

1. **Behavior Over Implementation:** Describe observable outcomes in the documents and agent behavior.
2. **Atomic Scenarios:** Each scenario verifies one outcome.
3. **Observable Assertions:** Name the exact file, section, row, or message.

---

## 3. Detailed BDD Scenarios

### Group A: Review Record

#### Scenario REV-01: The feature PRD template ends with the review & approval record
- **GIVEN:** the shipped feature PRD template
- **WHEN:** a user reads its last section
- **THEN:** the section is titled "Review & Approval Record" and holds one table

#### Scenario REV-02: The record table has the agreed columns
- **GIVEN:** the review & approval record table in the feature PRD template
- **WHEN:** a user reads its header row
- **THEN:** the columns are date, kind, scope, author model, reviewer model, outcome, and ledger

#### Scenario REV-03: The acceptance criteria template points to the PRD record
- **GIVEN:** the shipped acceptance criteria template
- **WHEN:** a user reads its purpose line
- **THEN:** it points to the PRD's review & approval record and holds no record table of its own

#### Scenario REV-04: A new event is appended as the last row
- **GIVEN:** a feature PRD whose record has two rows
- **WHEN:** an agent records a new discussion
- **THEN:** the record has three rows, the first two unchanged and the new one last

#### Scenario REV-22: Master PRD and architecture templates offer the record as optional
- **GIVEN:** the shipped master PRD and architecture templates
- **WHEN:** a user reads their last section
- **THEN:** each holds the review & approval record marked optional

#### Scenario REV-25: An item without an ID is named in the scope
- **GIVEN:** a change that only edits one edge-case row
- **WHEN:** the agent records its discussion
- **THEN:** the row's scope names the edge-case section and the first words of that row

#### Scenario REV-26: A public repository records a private ledger as `private`
- **GIVEN:** a public repository whose discussion ledger is kept outside it
- **WHEN:** the agent records the discussion
- **THEN:** the row's ledger column says `private` and the repository gains no ledger files

### Group B: Behavior Change

#### Scenario REV-05: A changed requirement counts as a behavior change
- **GIVEN:** an approved feature spec
- **WHEN:** an agent changes what one functional requirement says the feature does
- **THEN:** the agent treats the edit as a behavior change that follows the gate

#### Scenario REV-06: A spelling fix is not a behavior change
- **GIVEN:** an approved feature spec
- **WHEN:** an agent fixes a spelling mistake that leaves the meaning the same
- **THEN:** no discussion is required and the status stays `verified`

#### Scenario REV-27: A broken-link fix is not a behavior change
- **GIVEN:** an approved feature spec with a link to a moved file
- **WHEN:** an agent points the link to the file's new location
- **THEN:** no discussion is required

#### Scenario REV-28: A link edit that changes a prerequisite is a behavior change
- **GIVEN:** an approved feature spec whose requirement depends on a linked document
- **WHEN:** an agent points the link to a different document with other rules
- **THEN:** the agent treats the edit as a behavior change

### Group C: Gate

#### Scenario REV-07: No approval row without a qualifying row
- **GIVEN:** a behavior change with no later `done` discussion row or waiver row
- **WHEN:** the owner is asked to approve the spec
- **THEN:** the agent reports that the discussion is missing and writes no approval row

#### Scenario REV-08: Implementation does not start without an approval row
- **GIVEN:** a behavior change with a `done` discussion row and no approval row
- **WHEN:** an agent is asked to implement that change
- **THEN:** the agent stops before writing code and names the missing approval

#### Scenario REV-09: A `done` spec review allows the approval row
- **GIVEN:** a behavior change with a later `done` discussion row from a spec review
- **WHEN:** the owner approves
- **THEN:** the agent appends an approval row naming the owner

#### Scenario REV-29: The approval row allows implementation
- **GIVEN:** a behavior change with a qualifying row and a later approval row
- **WHEN:** an agent is asked to implement that change
- **THEN:** the agent starts the implementation

#### Scenario REV-10: A same-model review the user chose qualifies and stays visible
- **GIVEN:** a user with one tool who chose the author's own model as reviewer after the agent recommended a different one
- **WHEN:** the spec review ends `done`
- **THEN:** the row qualifies and shows the same model in the author and reviewer columns

#### Scenario REV-11: A stalemate row does not qualify
- **GIVEN:** a behavior change whose latest discussion row has outcome `stalemate`
- **WHEN:** the owner is asked to approve
- **THEN:** the agent writes no approval row and names the two valid paths: a new discussion that ends `done` or a waiver

#### Scenario REV-30: Owner answers to open items alone do not qualify
- **GIVEN:** a `stalemate` row and the owner's answers to its open items
- **WHEN:** the owner is asked to approve without a new discussion or waiver
- **THEN:** the agent writes no approval row

#### Scenario REV-12: A new scenario after the last qualifying row needs a new row
- **GIVEN:** a spec with a `done` row and an approval row
- **WHEN:** an agent then adds a new acceptance scenario
- **THEN:** that scenario needs a new qualifying row and a new approval row before code

#### Scenario REV-31: A reworded requirement with new meaning needs a new row
- **GIVEN:** a spec with a `done` row and an approval row covering `FR-03`
- **WHEN:** an agent rewrites `FR-03` under the same ID so that it means something else
- **THEN:** `FR-03` needs a new qualifying row and a new approval row before code

#### Scenario REV-32: A wording-only edit keeps the earlier rows valid
- **GIVEN:** a spec with a `done` row and an approval row covering `FR-03`
- **WHEN:** an agent fixes the grammar of `FR-03` without changing its meaning
- **THEN:** the earlier rows still cover `FR-03`

#### Scenario REV-33: A review run outside `faber-discuss` is recorded from the user's report
- **GIVEN:** a user whose only tool cannot be driven by `faber-discuss`
- **WHEN:** the user reports a `done` review of the changed items done in that tool
- **THEN:** the agent appends a discussion row with that outcome and the user as the ledger source

### Group D: Status and Approval

#### Scenario REV-34: A behavior change moves a verified spec to `in_review`
- **GIVEN:** a `verified` feature spec
- **WHEN:** an agent makes a behavior change to it
- **THEN:** the spec's status becomes `in_review`

#### Scenario REV-35: The implementing pull request sets `verified`
- **GIVEN:** an `in_review` spec with an approval row for its change
- **WHEN:** the agent opens the pull request that completes the implementation
- **THEN:** that pull request also sets the PRD and acceptance criteria status to `verified`, so the owner's merge approves it with no separate step

#### Scenario REV-54: An unmerged pull request leaves the status unchanged
- **GIVEN:** a pull request that sets a spec to `verified`
- **WHEN:** the pull request is closed without merging
- **THEN:** the spec on the main branch is still `in_review`

#### Scenario REV-21: A spec approved before this feature keeps its status
- **GIVEN:** a `verified` spec with no review & approval record
- **WHEN:** the rules of this feature are installed
- **THEN:** the spec stays `verified`

#### Scenario REV-36: An old `verified` status does not authorize a new behavior change
- **GIVEN:** a `verified` spec with no record and a new behavior change to it
- **WHEN:** an agent is asked to implement the change
- **THEN:** the agent stops and names the missing discussion and approval

### Group E: Scope and Waiver

#### Scenario REV-13: A change to an existing spec is discussed on its changed scope
- **GIVEN:** an approved spec where only `FR-03` and its scenarios changed
- **WHEN:** `faber-discuss` runs for that change
- **THEN:** the reviewer is asked about `FR-03`, its scenarios and what they touch, and the row's scope lists those IDs

#### Scenario REV-14: A new feature spec is given to the reviewer in full
- **GIVEN:** a new feature spec in `draft`
- **WHEN:** `faber-discuss` runs its spec review
- **THEN:** the reviewer's prompt points to the full PRD and the full acceptance criteria

#### Scenario REV-37: A new feature spec's row has scope `whole spec`
- **GIVEN:** a new feature spec whose spec review ended `done`
- **WHEN:** the row is written
- **THEN:** its scope is `whole spec`

#### Scenario REV-15: An owner waiver qualifies the change for approval
- **GIVEN:** a behavior change with no discussion row
- **WHEN:** the owner says to skip the discussion and gives a reason
- **THEN:** the agent appends a waiver row with the reason, and an approval row may follow without a discussion

#### Scenario REV-16: An agent does not waive on its own
- **GIVEN:** a behavior change with no discussion row and no owner instruction to skip it
- **WHEN:** an agent prepares the spec for approval
- **THEN:** the agent writes no waiver row

### Group F: Skills and Pin

#### Scenario REV-17: `faber-discuss` appends a discussion row after a spec review
- **GIVEN:** a `faber-discuss` run with `phase=spec` that ended `done`
- **WHEN:** the run ends
- **THEN:** the feature PRD's record has a new discussion row with the date, scope, author and reviewer models, outcome `done`, and ledger reference

#### Scenario REV-38: A `phase=discuss` run writes no row
- **GIVEN:** a `faber-discuss` run with `phase=discuss`
- **WHEN:** the run ends `done`
- **THEN:** the feature PRD's record is unchanged

#### Scenario REV-39: A run that ends `cap` still records its row
- **GIVEN:** a `faber-discuss` spec review that hits the round cap with a major finding open
- **WHEN:** the run ends
- **THEN:** the record has a new row with outcome `cap`

#### Scenario REV-40: A review of an existing spec keeps the record and status
- **GIVEN:** an existing spec with two record rows and status `in_review`
- **WHEN:** `faber-discuss` reviews a change to it
- **THEN:** the two rows and the status are unchanged and only the changed items were edited

#### Scenario REV-41: A row that cannot be written is reported
- **GIVEN:** a `faber-discuss` spec review whose PRD file cannot be written at the end
- **WHEN:** the run ends
- **THEN:** the run's report says the row was not recorded and that the gate stays closed

#### Scenario REV-18: `faber-discuss` never writes an approval or waiver row
- **GIVEN:** any `faber-discuss` run
- **WHEN:** the run ends
- **THEN:** the record gains no approval or waiver row

#### Scenario REV-19: `faber-new-feature` names discussion as the next step
- **GIVEN:** `faber-new-feature` has written a new spec
- **WHEN:** it reports to the owner
- **THEN:** the report says the next step is a discussion with a reviewer model or the owner's waiver, before approval and code

#### Scenario REV-42: `faber-new-feature` keeps the summary and standards reminder
- **GIVEN:** `faber-new-feature` has written a new spec
- **WHEN:** it reports to the owner
- **THEN:** the report still holds the key-point summary and the coding-standards reminder

#### Scenario REV-20: The docs pin states the gate and keeps its guarantees
- **GIVEN:** the shipped `docs` pin
- **WHEN:** a user lists the pins
- **THEN:** its rule names stable frontmatter and IDs, `last_updated`, no `verified` without the owner, and a recorded `done` discussion or owner waiver plus the owner's approval before code

#### Scenario REV-43: The docs pin stays within the pin limits
- **GIVEN:** the shipped pins
- **WHEN:** the package's pin checks run
- **THEN:** the `docs` pin's condition plus rule is at most 300 characters and all pins together are at most 1,500

#### Scenario REV-44: A global docs pin is upgraded on the next init
- **GIVEN:** a global block written by the previous version with the `docs` pin on
- **WHEN:** the user runs `init`
- **THEN:** the block holds the new `docs` pin text and `init` lists `docs` as updated

#### Scenario REV-45: A repository docs pin gets the refresh command
- **GIVEN:** a repository block with the previous `docs` pin text
- **WHEN:** the user lists the repository's pins
- **THEN:** the output reports the older text and prints the command that refreshes it

#### Scenario REV-23: `faber-pr-review` notes a missing discussion (deprecated: its caller was removed)
- **GIVEN:** a pull request that implements a new acceptance scenario while neither the base nor the head record has a qualifying discussion or waiver row for it
- **WHEN:** `faber-pr-review` reviews it
- **THEN:** the report holds one advisory note on the spec-alignment axis naming the missing discussion

#### Scenario REV-24: The note does not change the verdict (deprecated: its caller was removed)
- **GIVEN:** a pull request whose only issue is the missing-discussion note
- **WHEN:** `faber-pr-review` reviews it
- **THEN:** the verdict is `APPROVE`, the note is not counted as a blocker, major finding or owner question, and no fix is applied for it

#### Scenario REV-46: A qualifying row added in the PR head prevents the note (deprecated: its caller was removed)
- **GIVEN:** a pull request that adds a `done` discussion row, and no approval row, for the change it implements
- **WHEN:** `faber-pr-review` reviews it
- **THEN:** the report holds no missing-discussion note

#### Scenario REV-47: The note appears in the compact report (deprecated: its caller was removed)
- **GIVEN:** a pull request that earns the missing-discussion note
- **WHEN:** `faber-pr-review` runs with `output=compact`
- **THEN:** the compact report shows the note

#### Scenario REV-48: A behavior change without a spec edit starts with the spec
- **GIVEN:** a request to change product behavior with no matching spec edit
- **WHEN:** an agent takes the request
- **THEN:** the agent updates the spec first and does not write code before the gate is passed

#### Scenario REV-49: A BDD edit after the row in the same commit is not covered
- **GIVEN:** a `done` discussion row appended for `AC-04`, after which an agent changes what `AC-04` checks before committing both together
- **WHEN:** the owner is asked to approve
- **THEN:** the agent reports that `AC-04` changed after its row and writes no approval row for it

#### Scenario REV-50: A `done` row without approval earns no note (deprecated: its caller was removed)
- **GIVEN:** a pull request implementing a change that has a `done` discussion row and no approval row
- **WHEN:** `faber-pr-review` reviews it
- **THEN:** the report holds no missing-discussion note

#### Scenario REV-51: A major finding left with the owner makes the outcome `stalemate`
- **GIVEN:** a spec review where one major finding was routed to the owner and the reviewer's last verdict is DONE
- **WHEN:** the run records its row
- **THEN:** the row's outcome is `stalemate`

#### Scenario REV-52: A no-progress stop is recorded as `stopped` and does not qualify
- **GIVEN:** a spec review that ends because two rounds made no progress
- **WHEN:** the run records its row
- **THEN:** the row's outcome is `stopped` and the owner is told the gate stays closed

#### Scenario REV-53: A behavior edit between the reviewer's DONE and the row is not covered
- **GIVEN:** a spec review whose reviewer said DONE on a snapshot, after which the author changed what `AC-04` checks
- **WHEN:** the author appends the discussion row
- **THEN:** the author's comparison with the final snapshot finds the change, and the report says `AC-04` is not covered by the row
