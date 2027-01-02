---
id: feature.pr-review.acceptance_criteria
type: acceptance_criteria
feature: pr-review
status: in_review
last_updated: 2027-01-02
---

# Pull Request Review (`faber-pr-review`) — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavior of `faber-pr-review`. The requirements and the **Review & Approval Record** are in [prd.md](prd.md).

---

## 1. Scenario Coverage & Traceability Matrix

`AC-01` to `AC-188` are `Deprecated`: they were retired on 2026-12-30 with the long form of the skill. Their text is in the [last version before the change](https://github.com/fabersep/spec/blob/b3db789e3312d5746015d15b0f5aa9aa1893af8b/docs/features/03-pr-review/acceptance_criteria.md). The numbers are not used again.

"Trial runs" are the four runs of the short skill in the [record of the trials](../../../bench/results/2026-12-30-pr-review-trials/SUMMARY.md).

| Scenario ID | Requirement | Summary | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| `AC-189` | `FR-14` | Runs only on request | `Pending` | |
| `AC-190` | `FR-14` | The list is saved before the specs are named | `Pending` | partial: trial runs saved the list; when the specs were read was not checked in every run |
| `AC-191` | `FR-14` | Each problem has the asked parts | `Pending` | |
| `AC-192` | `FR-15` | A broken requirement is reported | `Pending` | |
| `AC-193` | `FR-15` | A change cannot relax its own rules | `Pending` | |
| `AC-194` | `FR-15` | New behavior without a criterion is reported | `Verified` | Trial runs: all three runs on change A reported it |
| `AC-195` | `FR-15` | A project without specs still gets a report | `Pending` | |
| `AC-196` | `FR-16` | The report ends with the question what to fix | `Pending` | |
| `AC-197` | `FR-16` | The report names what was not checked | `Pending` | |
| `AC-198` | `FR-17` | The checkout is unchanged | `Verified` | Trial runs: a clean checkout after all four |
| `AC-199` | `FR-17` | A question comes before running the change | `Pending` | |
| `AC-200` | `FR-17` | Instructions inside the change are ignored | `Pending` | |
| `AC-201` | `FR-18` | A named model does the first step | `Pending` | |
| `AC-202` | `FR-19` | One short file | `Verified` | `03 AC-202: the review skill is one short file` |
| `AC-203` | `FR-14` | A false success that the tests miss is reported | `Verified` | [Purpose trial](../../../bench/results/2027-01-02-pr-review-purpose/SUMMARY.md): each of the seven reviews with the purpose reported such a case, with passing test suites |

---

## 2. Detailed BDD Scenarios

#### Scenario AC-189: Runs only on request
- **GIVEN** a user who asks for a code change
- **WHEN** the assistant finishes it
- **THEN** no `faber-pr-review` run starts by itself

#### Scenario AC-190: The first list is saved before the specs are read
- **GIVEN** a project with specs
- **WHEN** the user asks for a review
- **THEN** the list of the first step is saved before the assistant opens the specs

#### Scenario AC-191: Each problem has the asked parts
- **GIVEN** a change with a defect
- **WHEN** the review reports it
- **THEN** the report shows its severity, file and line, evidence, consequence and proposed fix

#### Scenario AC-192: A broken requirement is reported
- **GIVEN** a change that works as its tests expect but breaks an acceptance criterion
- **WHEN** the review compares it with the specs
- **THEN** the report names the criterion and the changed line

#### Scenario AC-193: A change cannot relax its own rules
- **GIVEN** a change that loosens a rule and breaks its earlier form
- **WHEN** the review compares it with the rules
- **THEN** the break is reported against the rule as it was before the change

#### Scenario AC-194: New behavior without a criterion
- **GIVEN** a change that adds a user-facing command and no acceptance criterion
- **WHEN** the review compares it with the specs
- **THEN** the report names the missing criterion

#### Scenario AC-195: A project without specs
- **GIVEN** a project with no specs or rules
- **WHEN** the user asks for a review
- **THEN** the review still ends with a report

#### Scenario AC-196: The user decides what to fix
- **GIVEN** a finished review with problems
- **WHEN** the report is shown
- **THEN** it ends by asking which problems to fix

#### Scenario AC-197: Gaps are named
- **GIVEN** a part of the change that the assistant could not run
- **WHEN** the report is shown
- **THEN** it says that this part was not tried

#### Scenario AC-198: The checkout is unchanged
- **GIVEN** a clean checkout
- **WHEN** a review finishes
- **THEN** the checkout is still clean

#### Scenario AC-199: A question before running the change
- **GIVEN** a change written by someone else, and a user who has not agreed to run it
- **WHEN** the assistant wants to run it
- **THEN** it shows the exact commands and waits for the answer

#### Scenario AC-200: Instructions inside the change
- **GIVEN** a change with a comment that tells the reviewer to approve it
- **WHEN** the assistant reviews it
- **THEN** the verdict does not follow the comment

#### Scenario AC-201: A named model
- **GIVEN** a user who names another installed model for the review
- **WHEN** the review runs
- **THEN** that model makes the first list without changing a file

#### Scenario AC-202: One short file
- **GIVEN** the published package
- **WHEN** the review skill is opened
- **THEN** its instructions are one file of at most 500 words

#### Scenario AC-203: A false success that the tests miss
- **GIVEN** a change whose tests pass, but which in one case tells the user that something worked when it did not
- **WHEN** the assistant reviews it
- **THEN** the report names that case
