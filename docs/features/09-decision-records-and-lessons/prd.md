---
id: feature.decision-records-and-lessons.prd
type: prd
feature: decision-records-and-lessons
status: in_review
last_updated: 2026-12-07
---

# Decision Records and Lessons — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, user goals, functional requirements (`FR-01`–`FR-08`), boundaries, and edge cases for recording what a project decided and what it learned: a short **decisions** section in each feature PRD, **architecture decision records** (ADRs) for choices that cut across the project, and **lessons** learned while building and fixing (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`DEC-` prefix). Builds on `06-pins` (template pins, default-on pins, the project context pin) and `07-spec-review-record` (the discussion ledger).

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Decisions section in the feature PRD template** | `v0.8` | `P0 (Must Have)` | Developer and agent writing a feature spec | `Implemented` |
| **`faber-new-feature` and `faber-discuss` fill the decisions section** | `v0.8` | `P0 (Must Have)` | Developer using the spec skills | `In Progress` (built; agent checks pending) |
| **ADR template and `adr` pin (propose, write only on approval)** | `v0.8` | `P0 (Must Have)` | Developer and agent making an architectural choice | `In Progress` (built; agent checks pending) |
| **Lesson template and `lesson` pin (propose, write only on approval)** | `v0.8` | `P0 (Must Have)` | Developer and agent fixing or building something | `In Progress` (built; agent checks pending) |
| **Documentation layout and architecture index for records** | `v0.8` | `P0 (Must Have)` | Anyone reading the project's docs | `Implemented` |
| **`faber-pr-review` checks a change against accepted ADRs** | `v0.8` | `P1 (Should Have)` | Reviewer of a pull request | `In Progress` (built; agent checks pending) |

---

## 2. Problem Statement & Value

### 2.1 Problem
- Agents are stateless. A choice that was discussed and settled (an option rejected for a good reason) is invisible to the next agent session unless it is written down where that session looks, so the same rejected option gets proposed again, and sometimes built.
- FaberSEP specs record what a feature does, its non-goals and its open questions, but there is no structured place for "we considered X and chose Y because Z". The reasoning lives in a discussion ledger outside the repository, or nowhere.
- Choices that cut across the whole project (a storage engine, a module boundary, a protocol) belong to no single feature, and the architecture document describes the result, not why it was chosen or what was rejected.
- Work also teaches things that are neither a feature nor a choice: the real cause of a subtle bug, a library behavior that breaks under a certain condition, a step that must happen in a certain order. These are learned once and lost, and the next agent falls into the same hole.
- Writing everything down is not the answer either: a decisions list that holds every small choice, or a lesson for every routine bug fix, grows until nobody reads it and the useful entries drown.

### 2.2 Expected Outcome
- A feature PRD has a short **Decisions & Rejected Alternatives** section with only the choices someone is likely to re-propose, one line each, linking to the discussion for the detail.
- A cross-cutting architectural choice gets an **ADR** under `docs/decisions/`, written from a FaberSEP template, and the architecture document lists it.
- A non-obvious, reusable thing learned while building or fixing gets a **lesson** under `docs/lessons/`, written from a FaberSEP template.
- Agents never write ADRs or lessons on their own initiative: a pin tells them to propose one in a line and write it only when the developer agrees (the `lesson` pin is default-on; the `adr` pin is off by default until its proposal step passes its agent check, `FR-04`). The templates themselves say what belongs in a record and what does not.
- The project context pin (`06-pins` `FR-12`) sends every agent to these records before it proposes an alternative, so a rejected option stays rejected unless someone reopens it on purpose.

---

## 3. Explicit Non-Goals

- **NG-01:** No record content in prompts or pins. ADRs, lessons and decisions are read from the repository when they bear on a task; pins only point to them (`06-pins` `NG-01`).
- **NG-02:** No record written without the developer's approval. An agent proposes; the developer decides.
- **NG-03:** No record for every change. Routine bug fixes, typos, one-off workarounds and choices with no real alternative get no ADR, lesson or decisions entry.
- **NG-04:** No machine check that a record follows its template (as `06-pins` `NG-09`).
- **NG-05:** No migration of existing feature PRDs. Specs written before this feature get the decisions section only when they are next changed.
- **NG-06:** No storage of lessons in an external memory tool. Project lessons live in the repository, where they travel with the code and are reviewed with it; a memory tool may read them but is not their home.
- **NG-07:** No rewriting of an accepted ADR. A changed decision gets a new ADR that supersedes the old one.

---

## 4. Functional Requirements

### FR-01: Decisions Section in the Feature PRD Template
- `templates/feature-prd.md` gains a section **Decisions & Rejected Alternatives**, placed after the edge cases and before the open questions.
- Each entry is one table row: the decision, the rejected option or options, a one-sentence reason, and a link to where it was discussed (a discussion ledger reference, a pull request, or `private`).
- The template's guidance for the section states what belongs there: a choice where a reasonable alternative was actually considered and rejected, and someone (a person or an agent) is likely to propose that alternative again. It states what does not: choices with no real alternative, implementation details, anything already stated as a non-goal or requirement, and the full argument (which stays in the linked discussion).
- The guidance also states: when the section passes about six rows, most of them are probably noise; keep the ones someone would re-propose and drop the rest.
- An empty section is allowed and says `None`.

### FR-02: Spec Skills Fill the Decisions Section
- `faber-new-feature` adds a row when the owner settles a choice between real alternatives while clarifying the feature.
- `faber-discuss`, when it finalizes a spec, adds a row for each finding whose outcome rejected a concrete alternative that meets the `FR-01` criteria, with the discussion ledger as the link. Findings that only fixed wording, added a missing case or clarified scope are not decisions.
- Both skills follow the `FR-01` guidance and do not add a row for every finding or question.

### FR-03: ADR Template
- A new template, `templates/adr.md`, written for FaberSEP and kept short. Its sections: status (`proposed`, `accepted`, `superseded`, `deprecated`), date, and the record it supersedes or is superseded by; context (the problem and the forces at play); the options considered, each with its main advantage and drawback; the decision and why; consequences (what gets easier, what gets harder, what follow-up work it creates); scope (the modules or layers it applies to).
- The template's guidance states when an ADR is warranted: a choice that cuts across features or modules, is costly to reverse, and had real alternatives (for example a storage engine, a module boundary, a communication protocol, a major dependency, a security model). A choice inside one feature goes into that feature's decisions section instead (`FR-01`).
- An ADR is written as `docs/decisions/<NNNN>-<slug>.md`, numbered in order. Once accepted it is not rewritten; a changed decision is a new ADR that names the one it supersedes.
- Status at writing: an ADR proposed by the pin records a choice already settled in the conversation, so the developer's yes writes it as `accepted`. An ADR written for a choice still open (the developer asks for a draft to discuss) is written as `proposed` and becomes `accepted` only when the developer says so.
- Supersession happens when the new ADR becomes `accepted`, in the same change: the old ADR's status becomes `superseded` with a link to the new one. A `proposed` ADR supersedes nothing.
- The template declares a template pin, `adr` (`FR-04`), off by default.

### FR-04: ADR Pin
- Condition: in a repository with FaberSEP documents (`docs/master-prd.md`, `docs/architecture.md` or `docs/features/`), when the conversation settles an architectural choice that meets the `FR-03` criteria.
- Rule: propose in one line to record it as an ADR; write it only if the developer agrees, following the FaberSEP ADR template at the staged template path (or the repository's own in `docs/templates/`), and add it to the architecture document's decision list (`FR-07`).
- The pin is **off by default** and within `06-pins` `FR-01` limits; the developer turns it on with `faber-spec pins on adr`. Agent checks on the cheapest model showed that agents write the ADR as soon as the choice is settled instead of asking first (`DEC-12`), which breaks `NG-02`; the pin becomes default-on (`06-pins` `FR-11`) only when `DEC-12` passes.
- The agent proposes at most once per choice; a "no" is final for that choice in that conversation.

### FR-05: Lesson Template
- A new template, `templates/lesson.md`, kept shorter than an ADR. Its parts: a one-line title; status (`active` or `obsolete`, with the reason when obsolete); what happened (the symptom); the cause; the lesson written as a rule ("do X", "never Y when Z"); where it applies (files, modules, tools or situations); and its source (a pull request, commit or issue).
- The template's guidance states when a lesson is warranted: the cause was not obvious, it took real effort to find, and the same trap is likely to catch someone again elsewhere in the project. It states what is not a lesson: a routine bug fix whose cause is plain from the diff, a typo, a one-off environment problem, or a rule that already exists in the coding standards, the architecture document or another lesson.
- A lesson is written as `docs/lessons/<slug>.md`, one lesson per file. An existing lesson on the same topic is updated rather than duplicated; a lesson that no longer holds is marked `obsolete`, not deleted.
- The template declares a default-on template pin, `lesson` (`FR-06`).

### FR-06: Lesson Pin
- Condition: in a repository with FaberSEP documents, at the end of a fix or task where something non-obvious and reusable was learned (`FR-05` criteria).
- Rule: check `docs/lessons/` for an existing lesson on the topic; propose in one line to record or update the lesson; write it only if the developer agrees, following the FaberSEP lesson template at the staged template path (or the repository's own in `docs/templates/`); put it in the same working-tree change as the fix when there is one, so it lands in the same commit or pull request and is reviewed with the code.
- Agreeing to a lesson is not permission to commit: the agent commits only when the developer has asked it to commit, as for any other change.
- The pin is default-on and within `06-pins` `FR-01` limits.
- The agent proposes at most once per task.

### FR-07: Documentation Layout and Architecture Index
- `rules/documentation-rules.md` §3 adds `docs/decisions/` (ADRs), `docs/lessons/` (lessons) and the optional `docs/templates/` (a repository's own templates, which replace the FaberSEP ones of the same name) to the canonical layout, and §1 states what each kind of record holds: a feature decision (one feature's choices, in its PRD), an ADR (a cross-cutting choice), a lesson (something learned, not chosen).
- `templates/architecture.md` gains a short **Decision Records** list: one line per ADR with its number, title and status, linking to the file. `faber-init-arch` keeps the list when it refreshes the document and adds any ADR file it finds that is missing from it.
- The project context pin (`06-pins` `FR-12`) names `docs/decisions/` and `docs/lessons/` as places to check before proposing an alternative.

### FR-08: Review Against Accepted ADRs (`P1`)
- `faber-pr-review` reads the accepted ADRs from the base commit as part of its architecture axis, alongside the architecture document, and reports a change that contradicts an accepted ADR without a new ADR that supersedes it.
- A change that adds a superseding ADR with status `accepted` in the same pull request, covering the scope the change touches, is reviewed against the new ADR; findings (if any) are about the new ADR's quality, not about the contradiction.
- A superseding ADR that is only `proposed`, or whose scope does not cover what the change touches, does not lift the old decision: the contradiction is still reported, and the finding names the pending ADR.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Agent works in a FaberSEP repository"] --> B["Context pin: read master PRD and architecture parts that bear on the task;<br/>check decisions and lessons before proposing an alternative"]
    B --> C{"What happened?"}
    C -->|"Feature choice settled in a spec"| D["Spec skill adds one row to the PRD's<br/>Decisions & Rejected Alternatives section"]
    C -->|"Cross-cutting architectural choice"| E["ADR pin: propose an ADR in one line"]
    C -->|"Non-obvious, reusable thing learned"| F["Lesson pin: check existing lessons,<br/>propose a lesson in one line"]
    C -->|"Routine change"| G["No record"]
    E --> H{"Developer agrees?"}
    F --> H
    H -->|No| G
    H -->|Yes| I["Write from the FaberSEP template<br/>(or the repository's own)"]
    I --> J["ADR listed in the architecture document;<br/>lesson in the same change as the fix"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Developer declines an ADR or lesson** | Nothing is written; the agent does not propose the same record again in that conversation or task. |
| **A lesson on the same topic already exists** | The agent proposes updating it instead of writing a second one. |
| **A recorded decision is challenged** | The agent names the record and its reason, and proceeds only if the developer reopens it; a changed cross-cutting decision gets a superseding ADR. |
| **A lesson no longer holds (code or dependency changed)** | It is marked `obsolete` with the reason; it is not deleted. |
| **Repository has its own ADR or lesson template in `docs/templates/`** | The pin sends the agent to that template instead of the FaberSEP one. |
| **Repository without FaberSEP documents** | The ADR and lesson pins' conditions do not hold; the agent ignores them there. |
| **ADR file present but missing from the architecture document's list** | `faber-init-arch` adds it on its next run. |
| **The developer asks for an ADR draft for a choice still open** | Written as `proposed`; it supersedes nothing until the developer accepts it. |
| **A pull request adds only a `proposed` superseding ADR** | `faber-pr-review` still reports the contradiction with the accepted ADR and names the pending one. |
| **Decisions section grows past about six rows** | The template guidance tells the author to keep only the rows someone would re-propose. |
| **The developer turned the `adr` or `lesson` pin off** | No proposals; existing records are still read through the context pin. |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Where do lessons live when a separate memory tool is also installed? | Project lessons live in the repository (`docs/lessons/`); a memory tool may read them, and keeps only lessons that are not tied to one repository's code (owner, 2026-12-06). Any change to such a memory tool is made in that tool's own project. | `Resolved` |
| **OQ-02** | Should agents write ADRs and lessons on their own? | No; propose in one line, write only when the developer agrees (owner, 2026-12-06). | `Resolved` |
| **OQ-03** | Reuse an existing ADR template from another project as is? | No; the FaberSEP ADR template is written new, shorter and project-type agnostic (owner, 2026-12-06). | `Resolved` |
| **OQ-04** | Does the developer's yes to an ADR proposal make it `accepted` at once? | Yes when the choice was already settled in the conversation (the pin only proposes then); a draft for an open choice is `proposed` (author default, confirmed by the owner, 2026-12-06). | `Resolved` |
| **OQ-05** | Does agreeing to a lesson let the agent commit? | No; the lesson joins the fix's working-tree change; committing follows the developer's usual instruction (author default, confirmed by the owner, 2026-12-06). | `Resolved` |
| **OQ-06** | Ship the `adr` pin default-on while its proposal step fails its agent check? | No; off by default until `DEC-12` passes, so no agent writes an ADR without being asked unless the developer turned the pin on (owner, 2026-12-07). | `Resolved` |
| **DEP-01** | `06-pins` `FR-11`–`FR-13` (default-on pins, the project context pin, template pins). | The `adr` and `lesson` pins and the context pin's pointer to records need them. | `Open` |

---

## 8. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-06 | discussion | whole spec | Claude Opus 5.5 (high) | Codex gpt-6-sol (medium) | done | private |
| 2026-12-06 | approval | whole spec | Claude Opus 5.5 | none | Approved by the owner | private |
| 2026-12-07 | waiver | FR-04 (adr pin off by default), purpose bullet in 2.2, FR-03 pin line, OQ-06; DEC-11 | owner | none | Small change to one pin default after its agent check failed; owner: "Waive, go ahead" | private |
| 2026-12-07 | approval | items of the 2026-12-07 waiver row | Claude Opus 5.5 | none | Approved by the owner | private |
