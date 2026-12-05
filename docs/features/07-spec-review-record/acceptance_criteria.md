---
id: feature.spec-review-record.acceptance_criteria
type: acceptance_criteria
feature: spec-review-record
status: draft
last_updated: 2026-12-05
---

# Spec Review Record & Discussion Gate — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for the review record, the behavior change definition, the discussion gate, scoped discussion, the owner waiver, and the skill and pin changes, using atomic **GIVEN / WHEN / THEN** scenarios. The review & approval record itself is in [prd.md](prd.md).

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `REV-01` | `FR-01` | Happy Path | The feature PRD template ends with the review & approval record | `Pending` |
| `REV-02` | `FR-01` | Happy Path | The record table has the agreed columns | `Pending` |
| `REV-03` | `FR-01` | Happy Path | The acceptance criteria template points to the PRD record | `Pending` |
| `REV-04` | `FR-01` | Boundary | A new event is appended as the last row | `Pending` |
| `REV-05` | `FR-02` | Happy Path | A changed requirement counts as a behavior change | `Pending` |
| `REV-06` | `FR-02` | Boundary | A wording-only edit is not a behavior change | `Pending` |
| `REV-07` | `FR-03` | Error Handling | An undiscussed behavior change is not approved | `Pending` |
| `REV-08` | `FR-03` | Error Handling | Implementation does not start on an undiscussed behavior change | `Pending` |
| `REV-09` | `FR-03` | Happy Path | A `done` discussion by another model opens the gate | `Pending` |
| `REV-10` | `FR-03` | Boundary | A same-model discussion the user chose opens the gate and stays visible | `Pending` |
| `REV-11` | `FR-03` | Boundary | A stalemate keeps the gate closed until the owner rules | `Pending` |
| `REV-12` | `FR-03` | Boundary | A behavior edit after the last discussion needs a new discussion | `Pending` |
| `REV-13` | `FR-04` | Happy Path | A change to an existing spec is discussed on its changed scope only | `Pending` |
| `REV-14` | `FR-04` | Happy Path | A new feature spec is discussed as a whole | `Pending` |
| `REV-15` | `FR-05` | Happy Path | An owner waiver opens the gate | `Pending` |
| `REV-16` | `FR-05` | Error Handling | An agent does not waive on its own | `Pending` |
| `REV-17` | `FR-06` | Happy Path | `faber-discuss` appends a discussion row at the end of a run | `Pending` |
| `REV-18` | `FR-06` | Error Handling | `faber-discuss` never writes an approval or waiver row | `Pending` |
| `REV-19` | `FR-07` | Happy Path | `faber-new-feature` names discussion as the next step | `Pending` |
| `REV-20` | `FR-08` | Happy Path | The docs pin names the gate within the length limit | `Pending` |
| `REV-21` | `FR-03` | Boundary | A spec approved before this feature keeps its status | `Pending` |
| `REV-22` | `FR-01` | Happy Path | Master PRD and architecture templates offer the record as optional | `Pending` |
| `REV-23` | `FR-09` | Happy Path | `faber-pr-review` notes a missing discussion | `Pending` |
| `REV-24` | `FR-09` | Boundary | The missing-discussion note does not change the verdict | `Pending` |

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

### Group B: Behavior Change and Gate

#### Scenario REV-05: A changed requirement counts as a behavior change
- **GIVEN:** an approved feature spec
- **WHEN:** an agent changes the text of one functional requirement's behavior
- **THEN:** the agent treats the edit as a behavior change that needs a discussion before approval

#### Scenario REV-06: A wording-only edit is not a behavior change
- **GIVEN:** an approved feature spec
- **WHEN:** an agent fixes spelling and a broken link only
- **THEN:** no discussion is required and the status may stay `verified`

#### Scenario REV-07: An undiscussed behavior change is not approved
- **GIVEN:** a spec with a behavior change and no qualifying discussion row or waiver for it
- **WHEN:** the owner is asked to approve the spec
- **THEN:** the agent first reports that the discussion is missing and does not set the status to `verified`

#### Scenario REV-08: Implementation does not start on an undiscussed behavior change
- **GIVEN:** a spec with a behavior change and no qualifying discussion row or waiver for it
- **WHEN:** an agent is asked to implement that change
- **THEN:** the agent stops before writing code and names the missing discussion

#### Scenario REV-09: A `done` discussion by another model opens the gate
- **GIVEN:** a behavior change with a discussion row whose outcome is `done` and whose reviewer model differs from the author model
- **WHEN:** the owner approves the spec
- **THEN:** the agent appends an approval row and sets the status to `verified`

#### Scenario REV-10: A same-model discussion the user chose opens the gate and stays visible
- **GIVEN:** a user with only one tool installed who chose the author's own model as reviewer after the agent recommended a different one
- **WHEN:** the discussion ends `done`
- **THEN:** the gate is open and the row shows the same model in the author and reviewer columns

#### Scenario REV-11: A stalemate keeps the gate closed until the owner rules
- **GIVEN:** a behavior change whose latest discussion row has outcome `stalemate`
- **WHEN:** an agent checks the gate
- **THEN:** the gate stays closed until the owner rules on the open items and a new row records the outcome

#### Scenario REV-12: A behavior edit after the last discussion needs a new discussion
- **GIVEN:** a spec with a `done` discussion row
- **WHEN:** an agent then adds a new acceptance scenario
- **THEN:** the new scenario needs its own discussion row before approval

#### Scenario REV-21: A spec approved before this feature keeps its status
- **GIVEN:** a `verified` spec with no review & approval record
- **WHEN:** the rules of this feature are installed
- **THEN:** the spec stays `verified` and needs a discussion only at its next behavior change

### Group C: Scope and Waiver

#### Scenario REV-13: A change to an existing spec is discussed on its changed scope only
- **GIVEN:** an approved spec where only `FR-03` and its scenarios changed
- **WHEN:** `faber-discuss` runs for that change
- **THEN:** the reviewer is asked about `FR-03`, its scenarios and what they touch, and the row's scope lists those IDs

#### Scenario REV-14: A new feature spec is discussed as a whole
- **GIVEN:** a new feature spec in `draft`
- **WHEN:** `faber-discuss` runs for it
- **THEN:** the row's scope is `whole spec`

#### Scenario REV-15: An owner waiver opens the gate
- **GIVEN:** a behavior change with no discussion row
- **WHEN:** the owner says to skip the discussion and gives a reason
- **THEN:** the agent appends a waiver row naming the owner and the reason, and the gate is open

#### Scenario REV-16: An agent does not waive on its own
- **GIVEN:** a behavior change with no discussion row and no owner instruction to skip it
- **WHEN:** an agent prepares the spec for approval
- **THEN:** the agent writes no waiver row

### Group D: Skills and Pin

#### Scenario REV-17: `faber-discuss` appends a discussion row at the end of a run
- **GIVEN:** a `faber-discuss` run that reviewed a feature spec and ended `done`
- **WHEN:** the run ends
- **THEN:** the feature PRD's record has a new discussion row with the date, scope, author and reviewer models, outcome `done`, and the ledger path

#### Scenario REV-18: `faber-discuss` never writes an approval or waiver row
- **GIVEN:** any `faber-discuss` run
- **WHEN:** the run ends
- **THEN:** the record gains no approval or waiver row and the spec status is unchanged

#### Scenario REV-19: `faber-new-feature` names discussion as the next step
- **GIVEN:** `faber-new-feature` has written a new spec
- **WHEN:** it reports to the owner
- **THEN:** the report says the next step is a discussion with a second model, before approval and code

#### Scenario REV-20: The docs pin names the gate within the length limit
- **GIVEN:** the shipped `docs` pin
- **WHEN:** a user lists the pins
- **THEN:** its rule says a behavior change needs a recorded discussion or the owner's waiver and the owner's approval before code, and it passes the pin length check

#### Scenario REV-22: Master PRD and architecture templates offer the record as optional
- **GIVEN:** the shipped master PRD and architecture templates
- **WHEN:** a user reads their last section
- **THEN:** each holds the review & approval record marked optional

#### Scenario REV-23: `faber-pr-review` notes a missing discussion
- **GIVEN:** a pull request that adds a new acceptance scenario's behavior while the feature record has no discussion or waiver row for it
- **WHEN:** `faber-pr-review` reviews it
- **THEN:** the report holds one advisory note on the spec-alignment axis naming the missing discussion

#### Scenario REV-24: The missing-discussion note does not change the verdict
- **GIVEN:** a pull request whose only issue is a missing discussion row
- **WHEN:** `faber-pr-review` reviews it
- **THEN:** the verdict is the same as without the note and the note is not counted as a blocker or major finding
