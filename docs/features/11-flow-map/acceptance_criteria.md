---
id: feature.flow-map.acceptance_criteria
type: acceptance_criteria
feature: flow-map
status: draft
last_updated: 2026-12-26
---

# Flow Map (`docs/flows.md`) and `faber-init-flows` — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for the flow map template, `faber-init-flows`, the checks in existing skills and the pins, using atomic **GIVEN / WHEN / THEN** scenarios. Discussions and approvals of these scenarios are recorded in the PRD's **Review & Approval Record** ([prd.md](prd.md)), not here.

---

## 1. Scenario Coverage & Traceability Matrix

> Status values (closed set for new or edited rows): `Pending` (default), `Verified` (only with named test or recorded manual-run evidence in the `Evidence` column that covers the `GIVEN`, `WHEN` and every `THEN` outcome; otherwise `Pending` with `partial: <test>`), `Failed` (only after an observed failing run), `Deprecated` (retired scenario).

| Scenario ID | Requirement | Group | Summary | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `FLW-01` | `FR-01` | Packaging | The template has the five sections in order | `Pending` | `—` |
| `FLW-02` | `FR-01` | Boundary | A repository's own template is used | `Pending` | `—` |
| `FLW-03` | `FR-01` | Happy Path | Every step and move has one owner | `Pending` | `—` |
| `FLW-04` | `FR-01` | Happy Path | Each state has a meaning and a way in and out | `Pending` | `—` |
| `FLW-05` | `FR-01` | Boundary | A rule that is only a text does not count as a refusal | `Pending` | `—` |
| `FLW-06` | `FR-01` | Boundary | A product without agents gets no agent section | `Pending` | `—` |
| `FLW-07` | `FR-02` | Boundary | The map holds no code details | `Pending` | `—` |
| `FLW-08` | `FR-02` | Error Handling | A missing intended step becomes a gap | `Pending` | `—` |
| `FLW-09` | `FR-02` | Happy Path | Repeated passages are listed and not edited | `Pending` | `—` |
| `FLW-10` | `FR-01` | Boundary | Code steps in a row become one step | `Pending` | `—` |
| `FLW-11` | `FR-01` | Boundary | The map stays short | `Pending` | `—` |
| `FLW-12` | `FR-01` | Boundary | A command that only prints a result is not a flow | `Pending` | `—` |
| `FLW-13` | `FR-01` | Boundary | The main thing of the product is never dropped | `Pending` | `—` |
| `FLW-14` | `FR-02` | Error Handling | Wrong behavior is reported and not adopted | `Pending` | `—` |
| `FLW-15` | `FR-02` | Boundary | A rule the agent can see is not a gap | `Pending` | `—` |
| `FLW-16` | `FR-02` | Boundary | No fact is lost when passages are removed | `Pending` | `—` |
| `FLW-17` | `FR-02` | Boundary | Master PRD journeys stay readable | `Pending` | `—` |
| `FLW-18` | `FR-03` | Packaging | The skill stays within its size | `Pending` | `—` |
| `FLW-19` | `FR-03` | Boundary | No map for a project that needs none | `Pending` | `—` |
| `FLW-20` | `FR-03` | Error Handling | An outdated checkout stops the run | `Pending` | `—` |
| `FLW-21` | `FR-03` | Error Handling | A rule that never reaches the agent becomes a gap | `Pending` | `—` |
| `FLW-22` | `FR-03` | Boundary | Without code, the outline is confirmed first | `Pending` | `—` |
| `FLW-23` | `FR-03` | Boundary | A refresh keeps IDs and human text | `Pending` | `—` |
| `FLW-24` | `FR-03` | Boundary | A refresh that changes the meaning needs review again | `Pending` | `—` |
| `FLW-25` | `FR-03` | Happy Path | Harmful findings come first | `Pending` | `—` |
| `FLW-26` | `FR-03` | Happy Path | Every enforced step has evidence in the report | `Pending` | `—` |
| `FLW-27` | `FR-03` | Error Handling | A refusal with an open way in is a gap | `Pending` | `—` |
| `FLW-28` | `FR-04` | Happy Path | The Master PRD links to the map | `Pending` | `—` |
| `FLW-29` | `FR-04` | Happy Path | The architecture guide names flows from the map | `Pending` | `—` |
| `FLW-30` | `FR-04` | Happy Path | A new feature updates the map | `Pending` | `—` |
| `FLW-31` | `FR-04` | Happy Path | A spec that contradicts the map gets a finding | `Pending` | `—` |
| `FLW-32` | `FR-04` | Happy Path | A code change that contradicts the map gets a finding | `Pending` | `—` |
| `FLW-33` | `FR-04` | Boundary | Nothing changes without a map | `Pending` | `—` |
| `FLW-34` | `FR-05` | Packaging | The template pin is on by default | `Pending` | `—` |
| `FLW-35` | `FR-05` | Packaging | The context pin names the map | `Pending` | `—` |
| `FLW-36` | `FR-05` | Packaging | The documentation rules include the map | `Pending` | `—` |
| `FLW-37` | `FR-06` | Packaging | `init` installs the skill | `Pending` | `—` |
| `FLW-38` | `FR-06` | Packaging | The user documentation lists the skill | `Pending` | `—` |
| `FLW-39` | `FR-06` | Boundary | `uninstall` keeps the map | `Pending` | `—` |
| `FLW-40` | `FR-07` | Packaging | Stated numbers match the package | `Pending` | `—` |
| `FLW-41` | `FR-08` | Boundary | The trial version is not shipped | `Pending` | `—` |
| `FLW-42` | `FR-08` | Happy Path | The maps are correct | `Pending` | `—` |
| `FLW-43` | `FR-08` | Happy Path | The map helps a reader | `Pending` | `—` |

---

## 2. Detailed BDD Scenarios

### Group A: Template

#### Scenario FLW-01: The template has the five sections in order
- **GIVEN:** The flow map template
- **WHEN:** It is inspected
- **THEN:** It has the frontmatter of `FR-01` and the sections Who Decides, States, Flows, What the Agent Sees and Gaps, in that order.

#### Scenario FLW-02: A repository's own template is used
- **GIVEN:** A repository with its own `docs/templates/flows.md`
- **WHEN:** `faber-init-flows` writes a new map
- **THEN:** The map follows the repository's template.

### Group B: Writing a map

#### Scenario FLW-03: Every step and move has one owner
- **GIVEN:** A repository whose flows include steps done by code, by a person and by nobody
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** Every step and every move has exactly one owner from the closed set.

#### Scenario FLW-04: Each state has a meaning and a way in and out
- **GIVEN:** A repository in which something has a status
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** Every state has a meaning, an entry condition, an exit condition or "Final", and an owner.

#### Scenario FLW-05: A rule that is only a text does not count as a refusal
- **GIVEN:** A move that an instruction tells the agent to avoid and that the code accepts
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The move is shown as one that nothing stops.

#### Scenario FLW-06: A product without agents gets no agent section
- **GIVEN:** A product with states that no agent uses
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The map has no "What the Agent Sees" section and no `prompt` or `agent` owner.

#### Scenario FLW-07: The map holds no code details
- **GIVEN:** An existing repository with code and feature specs
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The map has no line numbers, function names or scenario counts, and names files only in "What the Agent Sees".

#### Scenario FLW-08: A missing intended step becomes a gap
- **GIVEN:** A feature spec that requires a step the code does not perform
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The step has a `GAP-XX` owner and a row in Gaps with today's effect.

#### Scenario FLW-09: Repeated passages are listed and not edited
- **GIVEN:** A Master PRD that describes a flow the new map covers, and a user who has not asked for other documents to change
- **WHEN:** `faber-init-flows` finishes
- **THEN:** The report lists the passage with a shorter replacement, and the Master PRD is unchanged.

#### Scenario FLW-10: Code steps in a row become one step
- **GIVEN:** A repository in which one command performs several actions in the code
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** No two neighboring steps of a flow both have the owner `code`.

#### Scenario FLW-11: The map stays short
- **GIVEN:** An existing repository with more than nine possible flows
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The map has at most nine flows and 2,000 words.

#### Scenario FLW-12: A command that only prints a result is not a flow
- **GIVEN:** A repository with a command that a person runs only to read its output
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The map has no flow for that command alone.

#### Scenario FLW-13: The main thing of the product is never dropped
- **GIVEN:** A product whose main object has a status, and more states than fit in the map
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The map has the states and the flow of that main object.

#### Scenario FLW-14: Wrong behavior is reported and not adopted
- **GIVEN:** A feature spec that requires a step the code performs differently
- **WHEN:** `faber-init-flows` finishes
- **THEN:** The map shows the intended step as a gap with what really happens today, and the report lists the bug.

#### Scenario FLW-15: A rule the agent can see is not a gap
- **GIVEN:** A rule that only a tool description shows to the agent
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The rule has the owner `prompt` and no row in Gaps.

#### Scenario FLW-16: No fact is lost when passages are removed
- **GIVEN:** A passage with a fact that neither the map nor another document holds, and a user who asked for the edits
- **WHEN:** `faber-init-flows` shortens the document
- **THEN:** The fact is still in the document.

#### Scenario FLW-17: Master PRD journeys stay readable
- **GIVEN:** A Master PRD whose journeys the map covers, and a user who asked for the edits
- **WHEN:** `faber-init-flows` shortens the journeys
- **THEN:** Each journey still says in its own words what the user does and gets.

#### Scenario FLW-18: The skill stays within its size
- **GIVEN:** The `faber-init-flows` skill file
- **WHEN:** Its lines are counted
- **THEN:** It has at most 80 lines.

#### Scenario FLW-19: No map for a project that needs none
- **GIVEN:** A small library without states, longer flows or shared decisions
- **WHEN:** A developer runs `faber-init-flows`
- **THEN:** The skill recommends no map and creates no file.

#### Scenario FLW-20: An outdated checkout stops the run
- **GIVEN:** A checkout that is missing commits of the remote default branch
- **WHEN:** A developer runs `faber-init-flows` without choosing a revision
- **THEN:** The skill reports that the checkout is behind and creates no file.

#### Scenario FLW-21: A rule that never reaches the agent becomes a gap
- **GIVEN:** A PRD with a rule for agents that neither the code enforces nor any runtime text shows
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The rule has a `GAP-XX` owner and a row in Gaps.

#### Scenario FLW-22: Without code, the outline is confirmed first
- **GIVEN:** A repository without code, and flows that were talked through in chat
- **WHEN:** A developer runs `faber-init-flows`
- **THEN:** The skill shows a short outline and creates no file before an explicit yes.

#### Scenario FLW-23: A refresh keeps IDs and human text
- **GIVEN:** A map with IDs and a note a person wrote, and one changed flow in the code
- **WHEN:** `faber-init-flows` refreshes the map
- **THEN:** Only the parts about the changed flow differ, and the IDs and the note are unchanged.

#### Scenario FLW-24: A refresh that changes the meaning needs review again
- **GIVEN:** A `verified` map and one changed flow in the code
- **WHEN:** `faber-init-flows` refreshes the map
- **THEN:** The status is `in_review`.

#### Scenario FLW-25: Harmful findings come first
- **GIVEN:** A repository with a defect that deletes user data too early
- **WHEN:** `faber-init-flows` finishes
- **THEN:** The report names the defect before all other parts.

#### Scenario FLW-26: Every enforced step has evidence in the report
- **GIVEN:** An existing repository with steps owned by `code`
- **WHEN:** `faber-init-flows` finishes
- **THEN:** The report names a file and line that proves each `code` and `prompt` owner and each statement on a forgotten or failed step.

#### Scenario FLW-27: A refusal with an open way in is a gap
- **GIVEN:** A move that a tool call refuses and a command allows
- **WHEN:** `faber-init-flows` writes the map
- **THEN:** The move has a `GAP-XX` owner, and Gaps names the way that is open.

### Group C: Existing skills

#### Scenario FLW-28: The Master PRD links to the map
- **GIVEN:** A repository with a map
- **WHEN:** `faber-init-master-prd` writes a new Master PRD
- **THEN:** The journeys section links to the map and has no state table.

#### Scenario FLW-29: The architecture guide names flows from the map
- **GIVEN:** A repository with a map
- **WHEN:** `faber-init-arch` writes a new architecture guide
- **THEN:** Its flow section refers to flows by their ID and describes the components that run them.

#### Scenario FLW-30: A new feature updates the map
- **GIVEN:** A repository with a map, and an agreed feature that adds a state
- **WHEN:** `faber-new-feature` writes the spec
- **THEN:** The same change adds the state to the map.

#### Scenario FLW-31: A spec that contradicts the map gets a finding
- **GIVEN:** A map, and a draft spec that allows a move the map says must not happen
- **WHEN:** `faber-discuss` reviews the spec
- **THEN:** A finding names the move and the map.

#### Scenario FLW-32: A code change that contradicts the map gets a finding
- **GIVEN:** A map, and a pull request that allows a move the map says must not happen
- **WHEN:** `faber-pr-review` reviews the pull request
- **THEN:** A finding names the move and the map.

#### Scenario FLW-33: Nothing changes without a map
- **GIVEN:** A repository without `docs/flows.md`
- **WHEN:** One of the skills in `FR-04` runs
- **THEN:** Its output does not mention a flow map.

### Group D: Pins, packaging and trial

#### Scenario FLW-34: The template pin is on by default
- **GIVEN:** The package with its default pins
- **WHEN:** The default-on pins block is rendered
- **THEN:** It includes `template-flows` with the path of the template and of the repository's own version.

#### Scenario FLW-35: The context pin names the map
- **GIVEN:** The package with its default pins
- **WHEN:** The default-on pins block is rendered
- **THEN:** The `context` pin names `docs/flows.md`.

#### Scenario FLW-36: The documentation rules include the map
- **GIVEN:** The shipped documentation rules
- **WHEN:** They are inspected
- **THEN:** The `docs` pin condition, the layout, the separation of concerns and the status lifecycle each name `docs/flows.md`.

#### Scenario FLW-37: `init` installs the skill
- **GIVEN:** A clean home folder
- **WHEN:** `faber-spec init --yes` runs
- **THEN:** `faber-init-flows` is installed with the other skills.

#### Scenario FLW-38: The user documentation lists the skill
- **GIVEN:** The released package's documentation
- **WHEN:** The skill guide, README and user guide are inspected
- **THEN:** Each lists `faber-init-flows`.

#### Scenario FLW-39: `uninstall` keeps the map
- **GIVEN:** A user repository with `docs/flows.md` and an installed package
- **WHEN:** `faber-spec uninstall --yes` runs
- **THEN:** `docs/flows.md` is unchanged.

#### Scenario FLW-40: Stated numbers match the package
- **GIVEN:** The changed default-on pins and skill list
- **WHEN:** The package tests run
- **THEN:** The token estimate and skill count in `docs/master-prd.md` and `06-pins` match the package.

#### Scenario FLW-41: The trial version is not shipped
- **GIVEN:** The skill and template under `experimental/`
- **WHEN:** The npm package is built
- **THEN:** It contains neither of them.

#### Scenario FLW-42: The maps are correct
- **GIVEN:** Maps written by the skill for a project used by agents and for one that is not
- **WHEN:** A reviewer checks their owners and gaps against the current code
- **THEN:** None is wrong.

#### Scenario FLW-43: The map helps a reader
- **GIVEN:** One project's old documents, its map with the shortened documents, and one set of questions
- **WHEN:** A low-cost model answers the questions once with each set
- **THEN:** With the map it gives at least as many correct answers and reads less text.
