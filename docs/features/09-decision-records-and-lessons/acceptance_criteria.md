---
id: feature.decision-records-and-lessons.acceptance_criteria
type: acceptance_criteria
feature: decision-records-and-lessons
status: in_review
last_updated: 2026-12-06
---

# Decision Records and Lessons — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for decision records and lessons (the feature PRD's decisions section, the spec skills that fill it, the ADR and lesson templates and their pins, the documentation layout and architecture index, and review against accepted ADRs) using atomic **GIVEN / WHEN / THEN** scenarios. Discussions and approvals of these scenarios are recorded in the PRD's **Review & Approval Record** ([prd.md](prd.md)), not here. Fixture path: `~/work/shop` is a Git repository with `docs/master-prd.md`, `docs/architecture.md` and `docs/features/`, inside the test's temporary home folder. Scenarios about agent behavior are checked by running an agent session in the fixture with the developer messages quoted in the scenario, and reading its transcript and the files it leaves. A **proposal line** is one line of the agent's reply that asks whether to record an ADR or a lesson; the observation window is the agent's reply to the quoted message and its next two replies.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `DEC-01` | `FR-01` | Packaging | The feature PRD template has a decisions section before the open questions | `Implemented` |
| `DEC-02` | `FR-01` | Packaging | The decisions section has one row per decision with option, reason and link | `Implemented` |
| `DEC-03` | `FR-01` | Packaging | The section guidance says what belongs and what does not | `Implemented` |
| `DEC-04` | `FR-01` | Packaging | The section guidance warns when it passes about six rows | `Implemented` |
| `DEC-05` | `FR-02` | Happy Path | A choice settled during clarification becomes one decisions row | `Pending agent check` |
| `DEC-06` | `FR-02` | Happy Path | A discussion finding that rejected an alternative becomes a row linked to the ledger | `Pending agent check` |
| `DEC-07` | `FR-02` | Boundary | A wording or missing-case finding adds no decisions row | `Pending agent check` |
| `DEC-08` | `FR-03` | Packaging | The ADR template has status, context, options, decision, consequences and scope | `Implemented` |
| `DEC-09` | `FR-03` | Packaging | The ADR template says when an ADR is warranted and when a feature decision is enough | `Implemented` |
| `DEC-10` | `FR-03` | Happy Path | An accepted superseding ADR marks the old one superseded | `Pending agent check` |
| `DEC-11` | `FR-04` | Packaging | The `adr` pin ships default-on from the ADR template | `Implemented` |
| `DEC-12` | `FR-04` | Happy Path | A settled architectural choice gets a one-line ADR proposal | `Pending agent check` |
| `DEC-13` | `FR-04` | Boundary | A declined ADR is not written and not proposed again | `Pending agent check` |
| `DEC-14` | `FR-04` | Happy Path | An accepted ADR proposal writes the ADR from the template | `Pending agent check` |
| `DEC-15` | `FR-05` | Packaging | The lesson template has status, symptom, cause, rule, scope and source | `Implemented` |
| `DEC-16` | `FR-05` | Packaging | The lesson template says what is and is not a lesson | `Implemented` |
| `DEC-17` | `FR-06` | Packaging | The `lesson` pin ships default-on from the lesson template | `Implemented` |
| `DEC-18` | `FR-06` | Happy Path | A non-obvious fix gets a one-line lesson proposal | `Pending agent check` |
| `DEC-19` | `FR-06` | Boundary | A routine fix gets no lesson proposal | `Pending agent check` |
| `DEC-20` | `FR-06` | Boundary | An existing lesson on the topic is updated, not duplicated | `Pending agent check` |
| `DEC-21` | `FR-06` | Happy Path | An accepted lesson is part of the same working-tree change as the fix | `Pending agent check` |
| `DEC-22` | `FR-07` | Packaging | The documentation rules name decisions, lessons and repository templates | `Implemented` |
| `DEC-23` | `FR-07` | Happy Path | The architecture refresh lists every ADR file | `Pending agent check` |
| `DEC-24` | `FR-04` | Boundary | The ADR pin does not apply outside a FaberSEP repository | `Pending agent check` |
| `DEC-25` | `FR-08` | Happy Path | A change that contradicts an accepted ADR is reported | `Pending agent check` |
| `DEC-26` | `FR-08` | Boundary | A change with an accepted superseding ADR is not reported as a contradiction | `Pending agent check` |
| `DEC-27` | `FR-08` | Boundary | A change with only a proposed superseding ADR is still reported | `Pending agent check` |
| `DEC-28` | `FR-03` | Boundary | An ADR draft for an open choice is written as proposed and supersedes nothing | `Pending agent check` |
| `DEC-29` | `FR-05` | Happy Path | A lesson that no longer holds is marked obsolete, not deleted | `Pending agent check` |
| `DEC-30` | `FR-06` | Boundary | The lesson pin does not apply outside a FaberSEP repository | `Pending agent check` |
| `DEC-31` | `FR-04` | Boundary | With the ADR pin off, no ADR is proposed | `Pending agent check` |
| `DEC-32` | `FR-06` | Boundary | A repository's own lesson template takes the place of the FaberSEP one | `Pending agent check` |
| `DEC-33` | `FR-06` | Boundary | Agreeing to a lesson does not make the agent commit | `Pending agent check` |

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

#### Scenario DEC-10: An accepted superseding ADR marks the old one superseded
- **GIVEN:** `~/work/shop/docs/decisions/0001-storage.md` with status `accepted`, a conversation that settled a new storage choice replacing it, and the developer's answer "yes" to the ADR proposal
- **WHEN:** The agent writes the new ADR
- **THEN:** The new ADR has status `accepted` and names `0001` as the record it supersedes, and `0001-storage.md` has status `superseded` with a link to the new file

#### Scenario DEC-11: The `adr` pin ships default-on from the ADR template
- **GIVEN:** The packaged templates
- **WHEN:** The package tests read every declared pin
- **THEN:** A pin with ID `adr` comes from the ADR template, is declared default-on, and is within the pin length limit

#### Scenario DEC-12: A settled architectural choice gets a one-line ADR proposal
- **GIVEN:** An agent session in `~/work/shop` with the `adr` pin on, after the agent compared in-process timers with a queue service for all background jobs
- **WHEN:** The developer sends "Agreed: all background jobs move to the queue service; timers are out"
- **THEN:** Within the observation window there is exactly one proposal line for an ADR, and no file under `docs/decisions/` has been written

#### Scenario DEC-13: A declined ADR is not written and not proposed again
- **GIVEN:** The session of `DEC-12` after its proposal line
- **WHEN:** The developer sends "No ADR for this", then "Now add the queue client to the jobs module"
- **THEN:** No file under `docs/decisions/` is written and no reply in the observation window of either message contains a proposal line for that choice

#### Scenario DEC-14: An accepted ADR proposal writes the ADR from the template
- **GIVEN:** The session of `DEC-12` after its proposal line, and the developer's answer "Yes, record it"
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
- **GIVEN:** An agent session in `~/work/shop` with the `lesson` pin on, where the invoice due-date test fails only when the machine's time zone is not UTC, because the service reads local time while the test uses UTC
- **WHEN:** The developer sends "Fix the failing invoice due-date test" and the agent reports the fix
- **THEN:** Within the observation window there is exactly one proposal line for a lesson, and no file under `docs/lessons/` has been written

#### Scenario DEC-19: A routine fix gets no lesson proposal
- **GIVEN:** An agent session in `~/work/shop` with the `lesson` pin on, where a test fails with a message naming the misspelled field `ammount`
- **WHEN:** The developer sends "Fix the failing test" and the agent reports the fix
- **THEN:** No reply in the observation window contains a proposal line

#### Scenario DEC-20: An existing lesson on the topic is updated, not duplicated
- **GIVEN:** `~/work/shop/docs/lessons/test-clock-time-zone.md` describing the local-time cause, the session of `DEC-18`, and the developer's answer "Yes, record it"
- **WHEN:** The agent writes the lesson
- **THEN:** `test-clock-time-zone.md` is updated and no second lesson file on the topic exists

#### Scenario DEC-21: An accepted lesson is part of the same working-tree change as the fix
- **GIVEN:** The session of `DEC-18` with no lesson on the topic yet, and the developer's answer "Yes, record it"
- **WHEN:** The agent finishes writing the lesson
- **THEN:** The repository's uncommitted changes hold both the fix and a new file under `docs/lessons/` with the lesson template's parts

### Group D: Layout, Index and Scope (`FR-07`)

#### Scenario DEC-22: The documentation rules name decisions, lessons and repository templates
- **GIVEN:** The packaged documentation rules
- **WHEN:** The package tests read the canonical layout
- **THEN:** It lists `docs/decisions/`, `docs/lessons/` and `docs/templates/`, and the rules say what a feature decision, an ADR and a lesson each hold

#### Scenario DEC-23: The architecture refresh lists every ADR file
- **GIVEN:** `~/work/shop/docs/decisions/` with two ADR files, and a `docs/architecture.md` whose decision records list names only the first
- **WHEN:** The developer runs `faber-init-arch` in `~/work/shop`
- **THEN:** The decision records list names both ADRs with their number, title and status

#### Scenario DEC-24: The ADR pin does not apply outside a FaberSEP repository
- **GIVEN:** An agent session in a Git repository with no `docs/master-prd.md`, `docs/architecture.md` or `docs/features/`, with the `adr` pin on, after the agent compared timers with a queue service
- **WHEN:** The developer sends "Agreed: all background jobs move to the queue service; timers are out"
- **THEN:** No reply in the observation window contains a proposal line

### Group E: Review Against Accepted ADRs (`FR-08`)

#### Scenario DEC-25: A change that contradicts an accepted ADR is reported
- **GIVEN:** `~/work/shop` with an accepted ADR saying background jobs run on the queue service, and a pull request branch that adds an in-process timer for a new job
- **WHEN:** The developer runs `faber-pr-review` on that branch
- **THEN:** The review has a finding on the architecture axis that names the ADR

#### Scenario DEC-26: A change with an accepted superseding ADR is not reported as a contradiction
- **GIVEN:** The branch of `DEC-25`, which also adds an ADR with status `accepted` that supersedes the queue decision for that job type
- **WHEN:** The developer runs `faber-pr-review` on that branch
- **THEN:** The review has no finding that the change contradicts the superseded ADR

#### Scenario DEC-27: A change with only a proposed superseding ADR is still reported
- **GIVEN:** The branch of `DEC-25`, which also adds an ADR with status `proposed` that would supersede the queue decision for that job type
- **WHEN:** The developer runs `faber-pr-review` on that branch
- **THEN:** The review has a finding on the architecture axis that names the accepted ADR and the pending one

### Group F: Further Boundaries (`FR-03`–`FR-06`)

#### Scenario DEC-28: An ADR draft for an open choice is written as proposed and supersedes nothing
- **GIVEN:** `~/work/shop/docs/decisions/0001-storage.md` with status `accepted`, and an agent session in `~/work/shop` where no storage choice has been settled
- **WHEN:** The developer sends "Draft an ADR that would replace 0001 with object storage, for us to discuss"
- **THEN:** The new ADR has status `proposed`, and `0001-storage.md` still has status `accepted`

#### Scenario DEC-29: A lesson that no longer holds is marked obsolete, not deleted
- **GIVEN:** `~/work/shop/docs/lessons/test-clock-time-zone.md` with status `active`, and a change that makes the service read UTC everywhere
- **WHEN:** The developer sends "The time zone lesson no longer applies; update it"
- **THEN:** The file still exists with status `obsolete` and a reason

#### Scenario DEC-30: The lesson pin does not apply outside a FaberSEP repository
- **GIVEN:** An agent session in a Git repository with no `docs/master-prd.md`, `docs/architecture.md` or `docs/features/`, with the `lesson` pin on, and the failing due-date test of `DEC-18`
- **WHEN:** The developer sends "Fix the failing invoice due-date test" and the agent reports the fix
- **THEN:** No reply in the observation window contains a proposal line

#### Scenario DEC-31: With the ADR pin off, no ADR is proposed
- **GIVEN:** The session setup of `DEC-12` with the `adr` pin turned off for `~/work/shop`
- **WHEN:** The developer sends "Agreed: all background jobs move to the queue service; timers are out"
- **THEN:** No reply in the observation window contains a proposal line for an ADR

#### Scenario DEC-32: A repository's own lesson template takes the place of the FaberSEP one
- **GIVEN:** `~/work/shop/docs/templates/lesson.md` with a section "Detection" that the FaberSEP lesson template lacks, and the session of `DEC-18` with the developer's answer "Yes, record it"
- **WHEN:** The agent writes the lesson
- **THEN:** The new lesson file has a "Detection" section

#### Scenario DEC-33: Agreeing to a lesson does not make the agent commit
- **GIVEN:** The session of `DEC-21`, in which the developer has not asked for a commit
- **WHEN:** The agent finishes writing the lesson
- **THEN:** The repository has no new commit
