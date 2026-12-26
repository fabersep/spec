---
id: feature.flow-map.prd
type: prd
feature: flow-map
status: draft
last_updated: 2026-12-26
---

# Flow Map (`docs/flows.md`) and `faber-init-flows` — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, user goals, functional requirements (`FR-01`–`FR-07`), boundaries, and edge cases for adding an optional repository flow and state map (`docs/flows.md`), its template, a dedicated lean synthesis skill (`faber-init-flows`), conditional cross-skill hooks, and companion pins (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`FLW-` prefix). Builds on `01-antigravity-spec-plugin`, `02-cli-installer-and-cross-model-discuss`, and `06-pins`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Flow map template (`templates/flows.md`)** | Next release | `P0 (Must Have)` | Developer and agent documenting end-to-end flows and entity lifecycles | `Planned` |
| **Dedicated synthesis skill (`faber-init-flows`)** | Next release | `P0 (Must Have)` | Developer and agent auditing or authoring `docs/flows.md` | `Planned` |
| **Conditional cross-skill hooks (`master-prd`, `new-feature`, `discuss`, `pr-review`)** | Next release | `P0 (Must Have)` | Agent maintaining flow alignment during feature authoring and review | `Planned` |
| **Companion template pin (`template-flows`) and `context`/`docs` pin updates** | Next release | `P0 (Must Have)` | Any agent editing or reading `docs/flows.md` | `Planned` |

### Checked Concerns

| Concern | Mark | Evidence or Reason |
| :--- | :--- | :--- |
| Repository files written automatically by `init` | `N/A` | Excluded by design (`NG-02`): `docs/flows.md` is created only when a developer runs `faber-init-flows` or writes the file by hand. |

---

## 2. Problem Statement & Value

### 2.1 Problem
- Projects with stateful entities (such as tasks, orders, subscriptions, or sessions) or agent-governed workflows often specify each feature correctly in isolation while missing the whole process from start to end.
- `docs/master-prd.md` §4 holds only short narrative journeys, `docs/architecture.md` §6 traces code execution rather than user or agent decisions, and feature PRDs describe one feature at a time. No document states what each entity status means, which transitions are allowed or forbidden, who enforces each transition, or what runtime text an agent actually sees.
- Without a single flow and state map, test and acceptance-criteria effort clusters unevenly (for example, heavy setup coverage with thin lifecycle and handoff coverage), illegal state jumps go unnoticed, and decisions fall to agents by accident and vary across sessions.

### 2.2 Expected Outcome
- Stateful and agent-governed repositories have one compact, 1–2 page `docs/flows.md` showing end-to-end flows with spec/AC coverage balance, entity state transition tables and forbidden transitions, agent-visible enforcement surfaces, and explicit unowned gaps (`GAP-XX`).
- Simple stateless libraries incur zero extra documentation or maintenance overhead because `docs/flows.md` is strictly opt-in.
- Missing enforcement rules, unowned handoffs, and "ghost rules" (rules written in a PRD that no code enforces and no runtime prompt shows to the agent) surface before features are implemented.
- Existing authoring and review skills keep `docs/flows.md` current automatically whenever the file exists in a repository.

---

## 3. Explicit Non-Goals

- **NG-01 (Not Mandatory for Stateless Projects):** Repositories with no stateful domain entities, no multi-step cross-feature workflows, and no agent/human decision boundaries are not required to create `docs/flows.md`.
- **NG-02 (No Automatic Scaffolding in `init`):** `faber-spec init` does not add a `--scaffold-flows` flag and does not create `docs/flows.md` inside target repositories.
- **NG-03 (No External Diagram Toolchains or Dependencies):** No BPMN XML, D2, Structurizr, LikeC4, or statechart runtime libraries are added. `docs/flows.md` uses plain Markdown tables and optional inline Mermaid only, keeping zero runtime dependencies.
- **NG-04 (No Mechanical Linter CLI in v1):** A standalone CLI validator script for `docs/flows.md` is deferred; v1 validates structure through template discipline, skill self-checks, and package tests.
- **NG-05 (No Duplication Across Constitution Docs):** `docs/flows.md` does not repeat module/code internals from `docs/architecture.md`, product vision/KPIs from `docs/master-prd.md`, or detailed `FR-XX`/`AC-XX` specifications from `docs/features/`.

---

## 4. Functional Requirements

### FR-01: Flow Map Template (`templates/flows.md`)
- The package ships `templates/flows.md` with standard FaberSEP frontmatter (`id: project.flows`, `type: flows`, `status`, `last_updated`) and four concise sections targeting 1–2 pages:
  1. **End-to-End Flows & Coverage:** One compact table listing `Flow ID` (`FL-XX`), flow name, user/system trigger, numbered main steps, visible outcome, and linked feature specs with acceptance-criteria counts.
  2. **Entity State Lifecycles:** One subsection per stateful domain entity containing an optional compact Mermaid `stateDiagram-v2` overview, a canonical state-transition table (`From`, `Trigger / Action`, `To`, `Guard / Precondition`, `Owner`, `If Skipped / Fails`), and an explicit **Forbidden transitions** list.
  3. **Agent-Visible Enforcement Surfaces** *(optional — omitted when a project is not used by agents)*: One table mapping each `prompt`-owned rule to its surface ID (`§3.X`), rule covered, surface kind (pin, server instructions, tool description, hook, or entry file), optional target engine/platform, exact repository path, and verification mark (`Yes` or `Missing (GAP-XX)`).
  4. **Unowned Steps & Flow Gaps:** One table listing every `GAP-XX` where a flow step, transition, or forbidden jump has no verified owner or runtime surface, along with its impact.
- The `Owner` column uses one closed vocabulary: `code` (software enforces or blocks), `prompt` (runtime text shown to the agent, citing a surface ID in §3), `agent` (deliberate bounded agent discretion), `human` (user or owner action/approval), or `GAP-XX` (unowned).
- A repository-local `docs/templates/flows.md` overrides the shipped template, matching the template lookup rule of the other FaberSEP templates.

### FR-02: Conditional Applicability & Single-Owner Boundary
- `docs/flows.md` is opt-in and applies only when a repository has at least one of: stateful domain entities, multi-step workflows spanning multiple features or actors, or explicit agent/human decision boundaries.
- Responsibilities across repository documentation stay strictly partitioned (one owner per fact):
  - `docs/master-prd.md` owns **what and why** (vision, personas, concise journey summaries linking to `docs/flows.md`, capabilities, non-goals, KPIs).
  - `docs/flows.md` owns **who decides what and in what order** (end-to-end flows, entity transition rules, forbidden transitions, enforcement surfaces, flow-to-AC coverage balance).
  - `docs/architecture.md` owns **how the code executes it** (components, modules, code pipelines, storage, rules for new code).
  - `docs/features/<NN>-<slug>/` owns **one feature's** `FR-XX` requirements and `AC-XX` verification scenarios.

### FR-03: Dedicated Synthesis Skill (`faber-init-flows`)
- The package ships a standalone synthesis skill at `skills/faber-init-flows/SKILL.md` kept concise (`<= 80` lines per the skill design methodology) and installed alongside the other `faber-*` skills by `faber-spec init`.
- **Applicability gate (Step 0):** Before gathering deep evidence or writing files, the skill checks whether the project has stateful entities, multi-step cross-feature flows, or agent/human decision boundaries. For a stateless library or utility where none apply, it recommends skipping `docs/flows.md` and stops without creating a file unless the owner insists.
- **Brownfield synthesis:** Inspects `docs/master-prd.md`, `docs/features/*/acceptance_criteria.md` (for flow-to-AC counts), state definitions and transition guards in source code, and agent-facing prompt/hook/pin surfaces; writes `docs/flows.md` grounded strictly in verified evidence and marks unowned transitions or missing runtime surfaces as `GAP-XX`.
- **Greenfield authoring:** Follows the talk-first gate and presents a short outline of flows, stateful entities, and decision boundaries for explicit owner confirmation before writing `docs/flows.md`.
- **Refresh mode:** When `docs/flows.md` already exists, preserves existing `FL-XX` and `GAP-XX` IDs, human-written notes, and unaffected sections; updates only changed flows, transitions, surfaces, or coverage counts; applies the `rules/documentation-rules.md` §4 status rule (moving `verified` or `stale` to `in_review` on substantive changes, never back to `draft`).

### FR-04: Conditional Cross-Skill Hooks
- Existing skills inspect or update `docs/flows.md` **only when `docs/flows.md` already exists** in the repository (zero extra prompts or steps when absent):
  - `faber-init-master-prd`: keeps §4 concise and links to `docs/flows.md` when present rather than duplicating state tables or enforcement matrices.
  - `faber-new-feature`: during the Step 3 gap check, checks `docs/flows.md` when present for affected flows, state transitions, or ownership changes; in Step 4, updates `docs/flows.md` in the same change when the new or updated feature alters a flow, transition, forbidden jump, or enforcement owner.
  - `faber-discuss`: during spec review, checks that proposed requirements and scenarios do not contradict `docs/flows.md` transitions, forbidden transitions, or enforcement owners, and do not leave new lifecycle steps unowned.
  - `faber-pr-review`: checks that code and spec changes do not violate documented transitions, forbidden jumps, or runtime prompt surfaces in `docs/flows.md`, and flags flow-map drift when code changes alter documented behavior without updating `docs/flows.md`.

### FR-05: Companion Pins and Governance Rules
- The package ships `templates/flows.pin.md` declaring `pin-id: template-flows` with `pin-default: on`, matching the pattern of the four existing document template pins: triggers when writing or restructuring `docs/flows.md` and points to `~/.faber/spec/templates/flows.md` (with `docs/templates/flows.md` override).
- `rules/project-context.md` widens the `context` pin rule to include `docs/flows.md` (when present) alongside `docs/master-prd.md` and `docs/architecture.md`, and documents `docs/flows.md` as part of the project constitution when present.
- `rules/documentation-rules.md` adds `docs/flows.md` to the `docs` pin condition, canonical layout (§3), and status lifecycle refresh rule (§4).

### FR-06: Documentation and Package Integration
- The skill is registered in package metadata (`plugin.json` and installer skill list) and documented in `docs/skills/faber-init-flows.md`, `docs/skills/README.md`, `README.md`, and `docs/guide.md`.
- `faber-spec uninstall` never deletes `docs/flows.md` inside user repositories (consistent with all other `docs/` files).

### FR-07: Contracts Updated With This Change
- The implementation change updates `docs/features/06-pins/` (adding `template-flows` to the default-on pin list and updating the measured default-on pins token estimate and its reference-version test) and `docs/master-prd.md` (updating the skill count, capability overview, and default-on pin token estimate) so no specification contradicts another.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Developer runs faber-init-flows"] --> B{"Stateful entities, multi-step flows, or agent/human decisions?"}
    B -->|No| C["Recommend skipping docs/flows.md and stop"]
    B -->|Yes| D{"Existing repository code/docs?"}
    D -->|Greenfield| E["Confirm short flow & entity outline with owner"]
    D -->|Brownfield| F["Inspect specs, AC counts, code guards & prompt surfaces"]
    E --> G["Write or refresh docs/flows.md with closed Owner set & GAP-XX rows"]
    F --> G
    G --> H["Future faber-new-feature / faber-discuss / faber-pr-review runs check & keep docs/flows.md in sync"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Stateless library or single-purpose utility** | Step 0 applicability gate advises skipping `docs/flows.md` and creates no file unless explicitly requested. |
| **Project is not used by AI agents (e.g., standard mobile/web app)** | §3 (`Agent-Visible Enforcement Surfaces`) is cleanly omitted; `Owner` column still distinguishes `code`, `human`, and `GAP-XX`. |
| **A transition is marked `prompt` but no file in the repo actually shows that rule to the agent** | Recorded as `Missing (GAP-XX)` in §3 and logged in §4 (`Unowned Steps & Flow Gaps`) rather than silently marked verified. |
| **`docs/master-prd.md` or `docs/architecture.md` is absent** | Brownfield `faber-init-flows` synthesizes from source code, tests, and prompt/config files, recording missing product context as `GAP-XX`. |
| **`docs/flows.md` already exists with human notes** | Refresh mode preserves `FL-XX` / `GAP-XX` IDs, human notes, and untouched sections; moves `verified`/`stale` to `in_review` on substantive changes. |
| **Repository provides `docs/templates/flows.md`** | Local template overrides `~/.faber/spec/templates/flows.md` in both `faber-init-flows` and the `template-flows` pin. |
| **`docs/flows.md` does not exist in the repository** | `faber-init-master-prd`, `faber-new-feature`, `faber-discuss`, and `faber-pr-review` skip flow-map checks silently with zero extra prompts. |
| **Mermaid diagram and transition table disagree** | The Markdown transition table is the canonical source of truth; the skill self-check reconciles the diagram to match the table before finishing. |

---

## 7. Decisions & Rejected Alternatives

| Decision | Rejected option(s) | Reason | Link |
| :--- | :--- | :--- | :--- |
| Separate optional file (`docs/flows.md`) | Expanding `docs/master-prd.md` §4 with state and ownership tables | Keeps `docs/master-prd.md` focused on vision and lets agents load flow/state matrices only when needed, with zero cost to stateless repos. | private |
| Dedicated lean skill (`faber-init-flows`) | Adding a flow-map step inside `faber-init-master-prd` | Flow mapping audits code guards, AC distribution, and runtime prompt surfaces independently; folding it in would bloat `faber-init-master-prd` and force touching the Master PRD to refresh flows. | private |
| Hybrid format: optional small Mermaid diagram + canonical Markdown tables | Pure Mermaid, YAML state machines, or BPMN 2.0 XML | Markdown tables give the highest parsing accuracy across both frontier and small models for guards and ownership, while compact Mermaid gives humans 5-second visual orientation with zero build tools. | private |
| Conditional opt-in applicability | Mandatory `docs/flows.md` for every repository | Avoids maintenance overhead and stale boilerplate on simple stateless libraries. | private |

---

## 8. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **DEP-01** | `06-pins` default-on pin list and measured token-size test must be updated in the same implementation pull request when `template-flows` and `context`/`docs` pin updates land (`FR-07`). | Packaging / CI | `Tracked` |

---

## 9. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
