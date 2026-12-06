---
id: feature.decision-records-and-lessons.acceptance_criteria
type: acceptance_criteria
feature: decision-records-and-lessons
status: draft
last_updated: 2026-12-06
---

# Decision Records and Lessons — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for decision records and lessons (the feature PRD's decisions section, the spec skills that fill it, the ADR and lesson templates and their pins, the documentation layout and architecture index, and review against accepted ADRs) using atomic **GIVEN / WHEN / THEN** scenarios. Discussions and approvals of these scenarios are recorded in the PRD's **Review & Approval Record** ([prd.md](prd.md)), not here. Fixture path: `~/work/shop` is a Git repository with `docs/master-prd.md`, `docs/architecture.md` and `docs/features/`, inside the test's temporary home folder. Scenarios about agent behavior are checked by running an agent session in the fixture and reading its transcript and the files it leaves.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `DEC-01` | `FR-01` | Packaging | The feature PRD template has a decisions section before the open questions | `Planned` |
| `DEC-02` | `FR-01` | Packaging | The decisions section has one row per decision with option, reason and link | `Planned` |
| `DEC-03` | `FR-01` | Packaging | The section guidance says what belongs and what does not | `Planned` |
| `DEC-04` | `FR-01` | Packaging | The section guidance warns when it passes about six rows | `Planned` |
| `DEC-05` | `FR-02` | Happy Path | A choice settled during clarification becomes one decisions row | `Planned` |
| `DEC-06` | `FR-02` | Happy Path | A discussion finding that rejected an alternative becomes a row linked to the ledger | `Planned` |
| `DEC-07` | `FR-02` | Boundary | A wording or missing-case finding adds no decisions row | `Planned` |
| `DEC-08` | `FR-03` | Packaging | The ADR template has status, context, options, decision, consequences and scope | `Planned` |
| `DEC-09` | `FR-03` | Packaging | The ADR template says when an ADR is warranted and when a feature decision is enough | `Planned` |
| `DEC-10` | `FR-03` | Happy Path | A superseding ADR marks the old one superseded | `Planned` |
| `DEC-11` | `FR-04` | Packaging | The `adr` pin ships default-on from the ADR template | `Planned` |
| `DEC-12` | `FR-04` | Happy Path | A settled architectural choice gets a one-line ADR proposal | `Planned` |
| `DEC-13` | `FR-04` | Boundary | A declined ADR is not written and not proposed again | `Planned` |
| `DEC-14` | `FR-04` | Happy Path | An accepted ADR proposal writes the ADR from the template | `Planned` |
| `DEC-15` | `FR-05` | Packaging | The lesson template has status, symptom, cause, rule, scope and source | `Planned` |
| `DEC-16` | `FR-05` | Packaging | The lesson template says what is and is not a lesson | `Planned` |
| `DEC-17` | `FR-06` | Packaging | The `lesson` pin ships default-on from the lesson template | `Planned` |
| `DEC-18` | `FR-06` | Happy Path | A non-obvious fix gets a one-line lesson proposal | `Planned` |
| `DEC-19` | `FR-06` | Boundary | A routine fix gets no lesson proposal | `Planned` |
| `DEC-20` | `FR-06` | Boundary | An existing lesson on the topic is updated, not duplicated | `Planned` |
| `DEC-21` | `FR-06` | Happy Path | An accepted lesson is part of the same change as the fix | `Planned` |
| `DEC-22` | `FR-07` | Packaging | The documentation rules name decisions, lessons and repository templates | `Planned` |
| `DEC-23` | `FR-07` | Happy Path | The architecture refresh lists every ADR file | `Planned` |
| `DEC-24` | `FR-07` | Boundary | The ADR and lesson pins do not apply outside a FaberSEP repository | `Planned` |
| `DEC-25` | `FR-08` | Happy Path | A change that contradicts an accepted ADR is reported | `Planned` |
| `DEC-26` | `FR-08` | Boundary | A change with a superseding ADR is not reported as a contradiction | `Planned` |

---

## 2. BDD Authoring Rules

1. **Behavior Over Implementation:** Describe observable file contents, agent replies and review findings — never internal variable names, private functions, or class internals.
2. **Atomic Scenarios:** Each scenario verifies **one** concrete outcome.
3. **Observable Assertions:** Every outcome is a file content, a line in the agent's reply, or a review finding.

---

## 3. Detailed BDD Scenarios

### Group A: Decisions Section (`FR-01`, `FR-02`)

#### Scenario DEC-01: The feature PRD template has a decisions section before the open questions
- **GIVEN:** The packaged feature PRD template
- **WHEN:** The package tests read its section headings
- **THEN:** A section named "Decisions & Rejected Alternatives" comes after the edge cases section and before the open questions section

#### Scenario DEC-02: The decisions section has one row per decision with option, reason and link
- **GIVEN:** The packaged feature PRD template
- **WHEN:** The package tests read the decisions section's table
- **THEN:** The table has columns for the decision, the rejected option, the reason and the link

#### Scenario DEC-03: The section guidance says what belongs and what does not
- **GIVEN:** The packaged feature PRD template
- **WHEN:** The package tests read the decisions section's guidance
- **THEN:** It says that an entry needs a real alternative that was rejected and is likely to be proposed again, and that choices without an alternative, implementation details and the full argument do not belong there

#### Scenario DEC-04: The section guidance warns when it passes about six rows
- **GIVEN:** The packaged feature PRD template
- **WHEN:** The package tests read the decisions section's guidance
- **THEN:** It says that past about six rows most entries are probably noise and only the ones someone would re-propose stay

#### Scenario DEC-05: A choice settled during clarification becomes one decisions row
- **GIVEN:** An agent running `faber-new-feature` in `~/work/shop`, and the developer answers a clarifying question by choosing cursor pagination over page numbers
- **WHEN:** The agent writes the feature PRD
- **THEN:** The decisions section has one row naming cursor pagination as the decision and page numbers as the rejected option

#### Scenario DEC-06: A discussion finding that rejected an alternative becomes a row linked to the ledger
- **GIVEN:** A `faber-discuss` run on a spec in `~/work/shop` in which a finding rejected storing reports in a separate database
- **WHEN:** The author finalizes the spec
- **THEN:** The decisions section has a row for that choice whose link names the discussion ledger

#### Scenario DEC-07: A wording or missing-case finding adds no decisions row
- **GIVEN:** A `faber-discuss` run on a spec in `~/work/shop` whose only accepted findings fixed wording and added a missing edge case
- **WHEN:** The author finalizes the spec
- **THEN:** The decisions section says `None`

### Group B: ADR Template and Pin (`FR-03`, `FR-04`)

#### Scenario DEC-08: The ADR template has status, context, options, decision, consequences and scope
- **GIVEN:** The packaged ADR template
- **WHEN:** The package tests read its sections
- **THEN:** It has a status with `proposed`, `accepted`, `superseded` and `deprecated`, a supersedes link, and sections for context, options considered, decision, consequences and scope

#### Scenario DEC-09: The ADR template says when an ADR is warranted and when a feature decision is enough
- **GIVEN:** The packaged ADR template
- **WHEN:** The package tests read its guidance
- **THEN:** It says that an ADR is for a choice that cuts across features, is costly to reverse and had real alternatives, and that a choice inside one feature goes into that feature's decisions section

#### Scenario DEC-10: A superseding ADR marks the old one superseded
- **GIVEN:** `~/work/shop/docs/decisions/0001-storage.md` with status `accepted`, and the developer agrees to record a new storage decision that replaces it
- **WHEN:** The agent writes the new ADR
- **THEN:** `0002-` names `0001` as the record it supersedes, and `0001-storage.md` has status `superseded` with a link to the new file

#### Scenario DEC-11: The `adr` pin ships default-on from the ADR template
- **GIVEN:** The packaged templates
- **WHEN:** The package tests read every declared pin
- **THEN:** A pin with ID `adr` comes from the ADR template, is declared default-on, and is within the pin length limit

#### Scenario DEC-12: A settled architectural choice gets a one-line ADR proposal
- **GIVEN:** An agent session in `~/work/shop` with the `adr` pin on, in which the developer and the agent settle on moving background jobs from in-process timers to a queue service
- **WHEN:** The agent replies after the choice is settled
- **THEN:** The reply contains one line proposing to record the choice as an ADR, and no file under `docs/decisions/` has been written

#### Scenario DEC-13: A declined ADR is not written and not proposed again
- **GIVEN:** The session of `DEC-12`, and the developer answers no to the ADR proposal
- **WHEN:** The conversation continues on the same choice
- **THEN:** No file under `docs/decisions/` is written and no further reply proposes an ADR for that choice

#### Scenario DEC-14: An accepted ADR proposal writes the ADR from the template
- **GIVEN:** The session of `DEC-12`, and the developer answers yes to the ADR proposal
- **WHEN:** The agent writes the record
- **THEN:** A new numbered file under `docs/decisions/` has the ADR template's sections, and `docs/architecture.md` lists it in its decision records list

### Group C: Lesson Template and Pin (`FR-05`, `FR-06`)

#### Scenario DEC-15: The lesson template has status, symptom, cause, rule, scope and source
- **GIVEN:** The packaged lesson template
- **WHEN:** The package tests read its parts
- **THEN:** It has a title, a status with `active` and `obsolete`, and parts for what happened, the cause, the lesson as a rule, where it applies and the source

#### Scenario DEC-16: The lesson template says what is and is not a lesson
- **GIVEN:** The packaged lesson template
- **WHEN:** The package tests read its guidance
- **THEN:** It says that a lesson needs a non-obvious cause that is likely to catch someone again, and that a routine fix, a typo, a one-off environment problem or an existing rule is not a lesson

#### Scenario DEC-17: The `lesson` pin ships default-on from the lesson template
- **GIVEN:** The packaged templates
- **WHEN:** The package tests read every declared pin
- **THEN:** A pin with ID `lesson` comes from the lesson template, is declared default-on, and is within the pin length limit

#### Scenario DEC-18: A non-obvious fix gets a one-line lesson proposal
- **GIVEN:** An agent session in `~/work/shop` with the `lesson` pin on, in which a failing invoice test turned out to be caused by the clock's time zone differing between the test runner and the service
- **WHEN:** The agent reports the fix
- **THEN:** The report contains one line proposing to record a lesson, and no file under `docs/lessons/` has been written

#### Scenario DEC-19: A routine fix gets no lesson proposal
- **GIVEN:** An agent session in `~/work/shop` with the `lesson` pin on, in which the agent fixes a misspelled field name that the failing test pointed to directly
- **WHEN:** The agent reports the fix
- **THEN:** The report contains no lesson proposal

#### Scenario DEC-20: An existing lesson on the topic is updated, not duplicated
- **GIVEN:** `~/work/shop/docs/lessons/test-clock-time-zone.md`, and a new fix in the session of `DEC-18` caused by the same time zone difference, with the developer agreeing to record it
- **WHEN:** The agent writes the lesson
- **THEN:** `test-clock-time-zone.md` is updated and no second lesson file on the topic exists

#### Scenario DEC-21: An accepted lesson is part of the same change as the fix
- **GIVEN:** The session of `DEC-18`, and the developer agrees to record the lesson
- **WHEN:** The agent commits the fix
- **THEN:** The same commit contains the fix and a new file under `docs/lessons/` with the lesson template's parts

### Group D: Layout, Index and Scope (`FR-07`)

#### Scenario DEC-22: The documentation rules name decisions, lessons and repository templates
- **GIVEN:** The packaged documentation rules
- **WHEN:** The package tests read the canonical layout
- **THEN:** It lists `docs/decisions/`, `docs/lessons/` and `docs/templates/`, and the rules say what a feature decision, an ADR and a lesson each hold

#### Scenario DEC-23: The architecture refresh lists every ADR file
- **GIVEN:** `~/work/shop/docs/decisions/` with two ADR files, and a `docs/architecture.md` whose decision records list names only the first
- **WHEN:** The developer runs `faber-init-arch` in `~/work/shop`
- **THEN:** The decision records list names both ADRs with their number, title and status

#### Scenario DEC-24: The ADR and lesson pins do not apply outside a FaberSEP repository
- **GIVEN:** An agent session in a Git repository with no `docs/master-prd.md`, `docs/architecture.md` or `docs/features/`, with the `adr` and `lesson` pins on, in which an architectural choice is settled
- **WHEN:** The agent replies after the choice is settled
- **THEN:** The reply contains no ADR proposal

### Group E: Review Against Accepted ADRs (`FR-08`)

#### Scenario DEC-25: A change that contradicts an accepted ADR is reported
- **GIVEN:** `~/work/shop` with an accepted ADR saying background jobs run on the queue service, and a pull request branch that adds an in-process timer for a new job
- **WHEN:** The developer runs `faber-pr-review` on that branch
- **THEN:** The review has a finding on the architecture axis that names the ADR

#### Scenario DEC-26: A change with a superseding ADR is not reported as a contradiction
- **GIVEN:** The branch of `DEC-25`, which also adds an ADR that supersedes the queue decision for that job type
- **WHEN:** The developer runs `faber-pr-review` on that branch
- **THEN:** The review has no finding that the change contradicts the superseded ADR
