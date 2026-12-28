---
id: feature.flow-map.prd
type: prd
feature: flow-map
status: in_review
last_updated: 2026-12-26
---

# Flow Map (`docs/flows.md`) and `faber-init-flows` — Product Requirements Document (PRD)

> **Purpose:** Defines an optional flow map for a repository (`docs/flows.md`), its template, the `faber-init-flows` skill that writes it, and the changes to existing skills and pins that keep it current (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`FLW-` prefix). Builds on `01-antigravity-spec-plugin`, `02-cli-installer-and-cross-model-discuss` and `06-pins`.

---

## 1. Capability Scope Matrix

Delivery has two stages. The trial of stage 1 is closed (`FR-08`), and stage 2 is approved.

| Capability | Stage | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Flow map template** (`FR-01`, `FR-02`) | 1 (trial) | `P0 (Must Have)` | Developer and agent describing how a product behaves | `In Progress` |
| **`faber-init-flows` skill** (`FR-03`) | 1 (trial) | `P0 (Must Have)` | Developer and agent writing or refreshing the map | `In Progress` |
| **Checks in existing skills** (`FR-04`) | 2 (release) | `P0 (Must Have)` | Agent writing or reviewing a feature | `Planned` |
| **Pins and documentation rules** (`FR-05`) | 2 (release) | `P0 (Must Have)` | Any agent reading or editing the map | `Planned` |
| **Packaging and documentation** (`FR-06`, `FR-07`) | 2 (release) | `P0 (Must Have)` | Developer installing the package | `Planned` |

### Checked Concerns

| Concern | Mark | Evidence or Reason |
| :--- | :--- | :--- |
| Repository files written automatically by `init` | `N/A` | Excluded by design (`NG-02`): the map is created only when a developer runs `faber-init-flows` or writes the file by hand. |

---

## 2. Problem Statement & Value

### 2.1 Problem
- Features are often correct one by one while the whole process, from start to end, was never looked at.
- No current document says what a status means, when something enters or leaves it, who moves it, or what happens when a step is forgotten. The Master PRD holds short journeys, the architecture guide follows the code, and a feature PRD covers one feature.
- Decisions that nobody assigned fall to the agent by accident and differ between sessions.
- Steps without an owner, rules that nothing enforces and promises the code does not keep are found late, in daily use.

### 2.2 Expected Outcome
- **Main goal:** writing the map finds real problems: steps nobody owns, rules that nothing enforces, and behavior that differs from what the product promises.
- Missing rules are found before a feature is built.
- One short document shows how the product behaves: the main flows, the meaning of each state, one owner for each step, and the steps nobody owns.
- A product without states, longer flows or shared decisions gets no extra document.

---

## 3. Explicit Non-Goals

- **NG-01 (Not for every project):** A repository with nothing that has a status, no flow across features or actors, and no decisions shared between an agent and a person needs no map.
- **NG-02 (No scaffolding by `init`):** `faber-spec init` neither creates `docs/flows.md` nor gets a flag for it.
- **NG-03 (No diagram toolchain):** The map is plain Markdown with optional Mermaid. No other notation, library or build step.
- **NG-04 (No separate checker command):** Structure is checked by the skill and by package tests.
- **NG-05 (Not a bug list or a code guide):** Bugs that do not change a mapped step, outdated documents, file paths and line numbers stay out of the map.
- **NG-06 (Not a way to shorten other documents):** The map does not replace the Master PRD, the architecture guide or the feature specs, and the skill does not edit them.

---

## 4. Functional Requirements

### FR-01: Flow Map Template
- The template has standard FaberSEP frontmatter (`id: project.flows`, `type: flows`) and five sections in this order:
  1. **Who Decides:** the closed set of owners: `code`, `prompt`, `agent`, `person`, `external` and `GAP-XX`.
  2. **States:** for each thing whose state a user or an agent notices or acts on, a table with the meaning of each state, when it is entered, when it is left and who moves it. A small Mermaid diagram is optional. A second table lists moves that must not happen, with who stops each one and what happens on an attempt.
  3. **Flows:** one subsection per flow (`F-XX`) with its start, its visible result, links to its feature specs, a table of steps with one owner each, and what happens when a step is forgotten or fails.
  4. **What the Agent Sees:** each text that reaches the agent, when it does, and the rules it carries.
  5. **Gaps:** each step, move or rule that nobody owns, and its effect today.
- Sections 2 and 4 are left out when they do not apply, and the remaining sections are numbered without a hole.
- The owner is the one who must act for a step or move to happen.
- In a flow, work passes between at least two owners. A command that only prints its result is not a flow. Finding and repairing a problem is one flow when users have a way to do both.
- A new step starts only when the owner changes, or when a person or agent sees or decides something. It is one short sentence that a newcomer understands. States and steps inside the code stay in the architecture guide.
- The thing the product is about always has its states and its flow in the map.
- A map has at most nine flows and 2,000 words. A longer map loses internal steps, states and small flows, not the clarity of its sentences.
- Only `code` counts as refusing a move. A move that a text merely asks the agent to avoid is shown as one that nothing stops.
- The state table is the source of truth when it and the diagram disagree.
- A repository's own `docs/templates/flows.md` replaces the shipped template.

### FR-02: What Belongs in the Map
- Each document answers its own question:
  - `docs/master-prd.md`: **what** the product is for and **why**.
  - `docs/flows.md`: **how the product behaves** and **who decides**.
  - `docs/architecture.md`: **how the code runs it**.
  - `docs/features/<NN>-<slug>/`: the requirements and scenarios of **one feature**.
- The map states intended behavior. An intended step that does not exist is a gap, with today's effect. When no document states the intent, the step goes into the report for confirmation, and it is a gap only if the flow cannot reach its result without it. A step that exists but works wrongly is also a gap, with what really happens today, and the bug goes into the report.
- A rule carried by any text that reaches the agent has the owner `prompt` and is not a gap, unless code refuses it in only some ways or does it wrongly.
- The map holds no acceptance scenario counts, file paths or line numbers, except links to documents and the names of the texts an agent sees.

### FR-03: `faber-init-flows` Skill
- The skill stays within 80 lines.
- **Is a map useful:** the skill recommends no map and writes nothing when none of the conditions in `NG-01` is met, unless the user insists.
- **Current code:** it compares the checkout with the remote default branch and stops before writing when commits are missing, unless the user chose that revision. Without a remote it continues and reports "local only".
- **Existing code:** it follows each flow from the user's action to the visible result. It assigns `code` only to a check or action it has read, and `prompt` only to a text that reaches the agent at runtime. A move counts as refused by `code` only when every way to try it is refused.
- **No code yet:** it writes only after the flows were talked through and the user confirmed a short outline. The owners are then the planned ones and need no proof from code.
- **Refresh:** it changes only what is affected, keeps IDs and text people wrote, and moves `verified` or `stale` to `in_review` when the meaning changes.
- **Walk-through:** after writing, it goes through each flow once without a problem and once interrupted, and corrects unclear steps.
- **Report:** outside the map, it first gives anything that can lose data or money or expose users. Then it gives the revision used, gaps, bugs and other findings that do not belong in the map, steps to confirm, evidence for each `code` and `prompt` owner and for each statement on a forgotten or failed step, and acceptance scenarios per flow.

### FR-04: Checks in Existing Skills
- These apply only when the flow map exists: `docs/flows.md`, or `flows.md` next to a Master PRD in another folder. Otherwise the skills behave as before and do not mention it.
  - `faber-init-master-prd`: links its journeys to the map.
  - `faber-init-arch`: names the flow from the map when it describes the components that run it.
  - `faber-new-feature`: checks which flows, states and owners a feature changes, and updates the map in the same change.
  - `faber-discuss`: raises a finding when a spec contradicts the map or adds a step without an owner.
  - `faber-pr-review`: raises a finding when a change contradicts the map or changes a flow without updating it.

### FR-05: Pins and Documentation Rules
- A default-on `template-flows` pin points to the template when an agent writes or restructures `docs/flows.md`, like the pins of the other document templates.
- The `context` pin and `rules/project-context.md` name `docs/flows.md` as part of the project's constitution when it exists.
- `rules/documentation-rules.md` adds the map to the `docs` pin condition, the layout, the separation of concerns and the status lifecycle.

### FR-06: Packaging and Documentation
- The skill and the template move from `experimental/` into the package. The skill is installed with the others and listed in the skill guide, the README and the user guide.
- `faber-spec uninstall` leaves `docs/flows.md` in user repositories untouched.

### FR-07: Contracts Updated With This Change
- The same change updates `06-pins` (default-on list, measured token estimate, and the `context` pin reworded so that it names the map within the 500-character limit) and `docs/master-prd.md` (skill count, capability overview and token estimate).

### FR-08: Trial and First Released Map
- Until stage 2 is built, the skill and the template live under `experimental/`, which is not in the npm package and is not installed.
- The owner closed the trial on 2026-12-26 after four maps of two kinds of project, one used by agents and one not, and one reader check:
  - Every map showed real gaps or defects in the mapped product.
  - Some statements in the maps were wrong, the last map included. The skill was corrected after each run. The last corrections were not tried in a run.
  - A low-cost model answered 9 of 10 questions correctly with and without a map. Its one wrong answer with the map came from a rule that is now corrected.
- A reviewer checks the owners and gaps of the first map that the released skill writes against the current code. Wrong ones lead to a correction of the skill.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["User runs faber-init-flows"] --> B{"Is a map useful?"}
    B -->|No| C["Recommend no map and stop"]
    B -->|Yes| D{"Is there code?"}
    D -->|No| E["Confirm a short outline"]
    D -->|Yes| F{"Is the checkout current?"}
    F -->|No| G["Stop and tell the user"]
    F -->|Yes| H["Follow flows and states through the code"]
    E --> I["Write the map and walk through it"]
    H --> I
    I --> J["Report gaps, bugs and evidence"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Nothing that needs a map** | Recommend no map and create no file, unless the user insists. |
| **Checkout is behind the default branch** | Stop before writing and say so, unless the user chose the revision. |
| **Product is not used by agents** | Leave out "What the Agent Sees" and the `prompt` and `agent` owners. |
| **A rule is in a PRD but no text shows it to the agent** | Its owner is `GAP-XX`, with a row in Gaps. |
| **An intended step does not exist in the code** | Write it as a gap and describe today's effect. |
| **A step exists but works wrongly** | Write the intended step as a gap, describe what really happens today, and list the bug in the report. |
| **Only some tools show a rule to the agent** | The owner is `prompt`, and the flow says where the rule is missing. |
| **No document states the intent** | Write what the code does and list the step in the report for confirmation. |
| **Master PRD or architecture guide is missing** | Continue from code, README and tests, and name the missing document in the report. |
| **A map already exists** | Change only the affected parts and keep IDs and text people wrote. |
| **The product spans several repositories** | Check and name the revision of each one that was read. |
| **The Master PRD is not in `docs/`** | Write the map next to it. |
| **No template can be read** | Stop before writing and report the paths checked. |

---

## 7. Decisions & Rejected Alternatives

| Decision | Rejected option(s) | Reason | Link |
| :--- | :--- | :--- | :--- |
| Separate optional file (`docs/flows.md`) | A longer journeys section in the Master PRD | The Master PRD stays about purpose, and projects that need no map pay nothing. | private |
| Dedicated skill | A step inside `faber-init-master-prd` | Refreshing the flows must not mean touching the Master PRD. | private |
| A row for each change of owner | All steps of a flow in one cell, or a row for each action of the code | A step without an owner is hidden in a shared cell, and lost among many rows of code actions. | private |
| Evidence and scenario counts in the report | A column in the map | They go out of date with the next change, and they fill the map with code details. | private |
| Finding real problems is the main goal | Shortening the other documents | Every trial map found real problems. None made the documents shorter overall. | private |
| Trial under `experimental/` first | Releasing template, skill, checks and pins together | The format is unproven, and changing it later would mean changing every skill that reads it. | private |

---

## 8. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **DEP-01** | `06-pins` default-on list and token-size test change in the same pull request as the pins (`FR-07`). | Packaging / CI | `Tracked` |
| **DEP-02** | Stage 2 waits for the trial result (`FR-08`). | Release | `Resolved` (trial closed 2026-12-26) |

---

## 9. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-26 | waiver | whole spec; `FLW-01`..`FLW-40` | Claude Opus 5.6 | none | Owner waived the cross-model discussion after four trial maps and a reader check, and set finding real problems as the main goal | private |
| 2026-12-26 | approval | whole spec; `FLW-01`..`FLW-40` | Claude Opus 5.6 | none | Approved by the owner | private |
| 2026-12-26 | waiver | `FR-02` (rules in agent texts, links to documents), `FR-03` (no remote, no code yet), `FR-04` (map in another folder), `FR-07` (`context` pin); `FLW-07`, `FLW-31` | Claude Opus 5.6 | none | Owner asked to fix all findings of the pull request review without another discussion round | private |
| 2026-12-26 | approval | items of the preceding waiver row | Claude Opus 5.6 | none | Approved by the owner | private |
