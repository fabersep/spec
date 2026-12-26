---
id: feature.flow-map.acceptance_criteria
type: acceptance_criteria
feature: flow-map
status: draft
last_updated: 2026-12-26
---

# Flow Map (`docs/flows.md`) and `faber-init-flows` — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for `templates/flows.md`, `faber-init-flows`, conditional cross-skill hooks, and companion pins using atomic **GIVEN / WHEN / THEN** scenarios. Serves as the shared verification truth for developers, reviewers, and coding agents. Discussions and approvals of these scenarios are recorded in the PRD's **Review & Approval Record** ([prd.md](prd.md)), not here.

---

## 1. Scenario Coverage & Traceability Matrix

> Status values (closed set for new or edited rows): `Pending` (default), `Verified` (only with named test or recorded manual-run evidence in the `Evidence` column that covers the `GIVEN`, `WHEN` and every `THEN` outcome; otherwise `Pending` with `partial: <test>`), `Failed` (only after an observed failing run), `Deprecated` (retired scenario).

| Scenario ID | Requirement | Group | Summary | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `FLW-01` | `FR-01` | Packaging | `templates/flows.md` ships with standard frontmatter, all four sections in order, and closed `Owner` vocabulary | `Pending` | `—` |
| `FLW-02` | `FR-01` | Boundary | Repository-local `docs/templates/flows.md` takes precedence over the shipped template | `Pending` | `—` |
| `FLW-03` | `FR-02` | Happy Path | `docs/flows.md` defines flows, states, and enforcement owners without duplicating architecture internals or feature PRDs | `Pending` | `—` |
| `FLW-04` | `FR-03` | Packaging | `faber-init-flows` is installed alongside the other skills by `faber-spec init` with zero files written into the active repository | `Pending` | `—` |
| `FLW-21` | `FR-03` | Packaging | `skills/faber-init-flows/SKILL.md` stays within the 80-line synthesis skill budget | `Pending` | `—` |
| `FLW-05` | `FR-03` | Boundary | `faber-init-flows` advises skipping `docs/flows.md` and writes no file on a stateless library | `Pending` | `—` |
| `FLW-06` | `FR-03` | Happy Path | Brownfield `faber-init-flows` synthesizes `docs/flows.md` with verified AC coverage counts, transition guards, and runtime surfaces | `Pending` | `—` |
| `FLW-07` | `FR-03` | Error Handling | Brownfield `faber-init-flows` marks a `prompt`-owned rule with no runtime file surface as `Missing (GAP-XX)` in §3 and §4 | `Pending` | `—` |
| `FLW-08` | `FR-03` | Boundary | Greenfield `faber-init-flows` stops after presenting a short outline and writes `docs/flows.md` only after explicit owner confirmation | `Pending` | `—` |
| `FLW-09` | `FR-03` | Boundary | Refreshing an existing `docs/flows.md` preserves `FL-XX`/`GAP-XX` IDs and human notes while moving `verified` to `in_review` on substantive changes | `Pending` | `—` |
| `FLW-10` | `FR-03` | Boundary | Non-agent projects omit §3 (`Agent-Visible Enforcement Surfaces`) cleanly without leaving broken placeholders | `Pending` | `—` |
| `FLW-11` | `FR-04` | Happy Path | When `docs/flows.md` exists, `faber-init-master-prd` keeps §4 concise and links to `docs/flows.md` | `Pending` | `—` |
| `FLW-12` | `FR-04` | Happy Path | When `docs/flows.md` exists, `faber-new-feature` checks affected flows in Step 3 and updates `docs/flows.md` when a feature changes a flow or transition | `Pending` | `—` |
| `FLW-13` | `FR-04` | Happy Path | When `docs/flows.md` exists, `faber-discuss` flags spec proposals that contradict documented transitions or leave new lifecycle steps unowned | `Pending` | `—` |
| `FLW-14` | `FR-04` | Happy Path | When `docs/flows.md` exists, `faber-pr-review` flags code changes that violate a forbidden transition or alter flow behavior without updating `docs/flows.md` | `Pending` | `—` |
| `FLW-15` | `FR-04` | Boundary | When `docs/flows.md` is absent, existing skills skip flow-map steps silently with zero extra prompts | `Pending` | `—` |
| `FLW-16` | `FR-05` | Packaging | `templates/flows.pin.md` declares default-on `template-flows` pin pointing to `~/.faber/spec/templates/flows.md` with repo-local override | `Pending` | `—` |
| `FLW-17` | `FR-05` | Packaging | `rules/project-context.md` (`context` pin) includes `docs/flows.md` when present | `Pending` | `—` |
| `FLW-22` | `FR-05` | Packaging | `rules/documentation-rules.md` (`docs` pin, §3 layout, and §4 lifecycle) includes `docs/flows.md` | `Pending` | `—` |
| `FLW-18` | `FR-06` | Packaging | Skill guide, skills index, README, user guide, and package metadata list `faber-init-flows` consistently | `Pending` | `—` |
| `FLW-19` | `FR-06` | Boundary | `faber-spec uninstall` leaves `docs/flows.md` untouched inside user repositories | `Pending` | `—` |
| `FLW-20` | `FR-07` | Packaging | Default-on pins token-size test and `docs/master-prd.md` reflect the updated default-on pin block and skill count | `Pending` | `—` |

---

## 2. Detailed BDD Scenarios

### Group A: Template & Packaging

#### Scenario FLW-01: Shipped `templates/flows.md` structure and closed vocabulary
- **GIVEN:** An installed `@fabersep/spec` package
- **WHEN:** `templates/flows.md` is inspected
- **THEN:** It contains FaberSEP frontmatter (`id: project.flows`, `type: flows`, `status`, `last_updated`), the four sections in order (End-to-End Flows & Coverage, Entity State Lifecycles with optional Mermaid and Forbidden transitions, optional Agent-Visible Enforcement Surfaces, Unowned Steps & Flow Gaps), and explicitly defines the closed `Owner` set (`code`, `prompt`, `agent`, `human`, `GAP-XX`).

#### Scenario FLW-02: Repository-local template override
- **GIVEN:** A repository containing its own `docs/templates/flows.md`
- **WHEN:** An agent runs `faber-init-flows` or follows the `template-flows` pin to write `docs/flows.md`
- **THEN:** The repository's `docs/templates/flows.md` is followed instead of `~/.faber/spec/templates/flows.md`.

#### Scenario FLW-04: `faber-init-flows` installation via `faber-spec init`
- **GIVEN:** A clean throwaway home folder (`FABER_USER_HOME`) inside a Git repository
- **WHEN:** `faber-spec init --yes` runs
- **THEN:** `faber-init-flows` is installed alongside the other `faber-*` skills and zero files are created in the active repository.

#### Scenario FLW-21: `faber-init-flows` line budget
- **GIVEN:** The shipped `skills/faber-init-flows/SKILL.md`
- **WHEN:** Its line count is measured
- **THEN:** The file is at most 80 lines long.

#### Scenario FLW-16: Companion `template-flows` pin declaration
- **GIVEN:** An installed `@fabersep/spec` package with default pins enabled
- **WHEN:** The default-on pin block is rendered
- **THEN:** It includes `template-flows` triggering when writing or restructuring `docs/flows.md`, pointing to `~/.faber/spec/templates/flows.md` with `docs/templates/flows.md` as the repository override.

#### Scenario FLW-17: `context` pin includes `docs/flows.md`
- **GIVEN:** The shipped `rules/project-context.md`
- **WHEN:** Its `context` pin metadata and constitution guidance are inspected
- **THEN:** `docs/flows.md` (when present) is named alongside `docs/master-prd.md` and `docs/architecture.md`.

#### Scenario FLW-22: `docs` governance rules include `docs/flows.md`
- **GIVEN:** The shipped `rules/documentation-rules.md`
- **WHEN:** Its `docs` pin condition, canonical layout (§3), and status lifecycle refresh rules (§4) are inspected
- **THEN:** All three include `docs/flows.md`.

#### Scenario FLW-18: Documentation and metadata alignment
- **GIVEN:** The completed implementation of `11-flow-map`
- **WHEN:** `docs/skills/faber-init-flows.md`, `docs/skills/README.md`, `README.md`, `docs/guide.md`, and `plugin.json` are inspected
- **THEN:** Every file lists `faber-init-flows` consistently with the shipped skill name and purpose.

#### Scenario FLW-20: Pin token-budget and Master PRD contract sync
- **GIVEN:** The updated default-on pins block including `template-flows` and the widened `context`/`docs` pin text
- **WHEN:** The package test suite runs
- **THEN:** The default-on pin token measurement test passes and matches the token estimate and skill count documented in `docs/master-prd.md` and `06-pins`.

---

### Group B: `faber-init-flows` Synthesis, Greenfield & Refresh

#### Scenario FLW-03: Clean single-owner separation
- **GIVEN:** A stateful repository with `docs/master-prd.md`, `docs/architecture.md`, and feature specs under `docs/features/`
- **WHEN:** `faber-init-flows` creates `docs/flows.md`
- **THEN:** `docs/flows.md` records end-to-end flows, entity state transitions, forbidden transitions, and enforcement owners without copying module internals from `docs/architecture.md` or full `FR-XX`/`AC-XX` text from `docs/features/`.

#### Scenario FLW-05: Stateless library applicability gate
- **GIVEN:** A small stateless utility library with no entity lifecycles, no multi-step cross-feature workflows, and no agent/human decision boundaries
- **WHEN:** A developer invokes `faber-init-flows`
- **THEN:** The skill advises skipping `docs/flows.md` and creates no file on disk.

#### Scenario FLW-06: Brownfield synthesis grounded in evidence
- **GIVEN:** An existing stateful repository with source code guards, feature acceptance criteria files, and agent-facing prompt/hook files
- **WHEN:** `faber-init-flows` runs in brownfield mode
- **THEN:** `docs/flows.md` lists verified flow-to-AC counts in §1, cites real code guards or verified §3 surface IDs in §2, and maps each `prompt`-owned rule to an existing repository path in §3.

#### Scenario FLW-07: Detection of unverified "ghost rules"
- **GIVEN:** A repository whose PRD states a workflow rule for agents, where neither source code enforces the rule nor any runtime prompt/pin/hook file shows it to agents
- **WHEN:** `faber-init-flows` synthesizes `docs/flows.md`
- **THEN:** The rule is marked `Missing (GAP-XX)` in §3 and recorded as an unowned gap row in §4 rather than marked verified.

#### Scenario FLW-08: Greenfield outline confirmation gate
- **GIVEN:** A greenfield repository with no source code yet
- **WHEN:** A developer asks `faber-init-flows` to create `docs/flows.md`
- **THEN:** The skill stops before creating any file, presents a concise outline of flows, stateful entities, and decision boundaries, and writes `docs/flows.md` only after explicit owner confirmation.

#### Scenario FLW-09: Safe refresh preserving IDs and human content
- **GIVEN:** A repository with an existing `verified` `docs/flows.md` containing custom notes and `FL-01`..`FL-03`, after a new state transition is added in code
- **WHEN:** `faber-init-flows` refreshes `docs/flows.md`
- **THEN:** Existing `FL-XX` / `GAP-XX` IDs and custom notes stay intact, only the affected transition and coverage rows are updated, `last_updated` is updated, and `status` moves from `verified` to `in_review`.

#### Scenario FLW-10: Non-agent project omits §3 cleanly
- **GIVEN:** A stateful application that is not operated by coding agents
- **WHEN:** `faber-init-flows` generates `docs/flows.md`
- **THEN:** §3 (`Agent-Visible Enforcement Surfaces`) is omitted cleanly with no leftover template placeholders, while §1, §2, and §4 remain complete.

---

### Group C: Conditional Cross-Skill Hooks & Uninstall Safety

#### Scenario FLW-11: Master PRD links to `docs/flows.md` without duplication
- **GIVEN:** A repository that contains `docs/flows.md`
- **WHEN:** `faber-init-master-prd` creates or refreshes `docs/master-prd.md`
- **THEN:** Section 4 keeps concise journey summaries and links to `docs/flows.md` instead of repeating state transition tables.

#### Scenario FLW-12: `faber-new-feature` checks and updates `docs/flows.md`
- **GIVEN:** A repository containing `docs/flows.md`
- **WHEN:** `faber-new-feature` specifies a feature that introduces a new entity state transition
- **THEN:** The Step 3 gap check identifies the flow impact and Step 4 updates `docs/flows.md` in the same change.

#### Scenario FLW-13: `faber-discuss` checks spec alignment against `docs/flows.md`
- **GIVEN:** A repository containing `docs/flows.md` and a draft feature spec that contradicts a documented forbidden transition or leaves a new transition unowned
- **WHEN:** `faber-discuss` (`phase=spec`) reviews the feature spec
- **THEN:** The review raises a finding citing the conflicting transition or unowned step in `docs/flows.md`.

#### Scenario FLW-14: `faber-pr-review` flags transition violations and flow drift
- **GIVEN:** A repository containing `docs/flows.md` and a pull request whose code allows a documented forbidden transition without updating `docs/flows.md`
- **WHEN:** `faber-pr-review` reviews the pull request
- **THEN:** The review reports an evidence-verified finding referencing the violated rule in `docs/flows.md`.

#### Scenario FLW-15: Zero overhead when `docs/flows.md` is absent
- **GIVEN:** A repository without `docs/flows.md`
- **WHEN:** `faber-init-master-prd`, `faber-new-feature`, `faber-discuss`, or `faber-pr-review` runs
- **THEN:** The skill completes its normal flow without prompting to create `docs/flows.md` or raising missing-flow-map errors.

#### Scenario FLW-19: `uninstall` preserves repository flow maps
- **GIVEN:** A user repository containing `docs/flows.md` and an installed `@fabersep/spec` environment in a throwaway home folder
- **WHEN:** `faber-spec uninstall --yes` runs
- **THEN:** `docs/flows.md` in the user repository remains untouched.
