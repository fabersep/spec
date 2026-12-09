---
id: feature.antigravity-spec-plugin.acceptance_criteria
type: acceptance_criteria
feature: antigravity-spec-plugin
status: draft
last_updated: 2026-12-09
---

# Antigravity Spec Plugin — Acceptance Criteria (BDD)

> **Purpose:** Atomic **GIVEN / WHEN / THEN** verification contract for `01-antigravity-spec-plugin`.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `AC-01` | `FR-01` | Plugin Discovery | Antigravity discovers `faber-spec` with all four `faber-*` skills | `Verified` |
| `AC-02` | `FR-02` | Clean Repo | Running a skill writes only generated `docs/` with no template clutter | `Verified` |
| `AC-03` | `FR-02` | Lean Context | Plugin adds no always-on rules file when idle | `Verified` |
| `AC-04` | `FR-03` | Brownfield Init | `faber-init-arch` and `faber-init-prd` produce grounded docs without Atlas MCP | `Verified` |
| `AC-05` | `FR-04` | Feature Extraction | `faber-extract-features` generates feature index, PRDs, and traceable BDDs | `Verified` |
| `AC-06` | `FR-04` | New Feature Flow | `faber-new-feature` stops and returns to plain chat when the feature has not been talked through or the owner has not said write | `Pending` |
| `AC-07` | `FR-04` | New Feature Flow | `faber-new-feature` shows a short outline and waits for explicit yes before writing spec files | `Pending` |
| `AC-08` | `FR-03` | Greenfield Init | Greenfield `faber-init-prd` and `faber-init-arch` stop and return to plain chat when the design has not been talked through | `Pending` |
| `AC-09` | `FR-03` | Greenfield Init | Greenfield `faber-init-prd` and `faber-init-arch` confirm a short outline before writing files | `Pending` |
| `AC-10` | `FR-03` | Existing Doc Refresh | Minor wording/date refresh of an existing `verified` `docs/architecture.md` or `docs/master-prd.md` keeps `status: verified` | `Pending` |
| `AC-11` | `FR-02` | Template Lookup | Writing skills check repo-local `docs/templates/<name>.md` before plugin relative paths and `~/.faber/spec/templates/` | `Pending` |
| `AC-12` | `FR-02` | Placeholder Rule | Documentation rules forbid unbracketed template instruction prose and example rows while exempting grammar code spans | `Pending` |
| `AC-13` | `FR-04` | Matrix Status Rules | New scenarios written by `faber-new-feature` or `faber-extract-features` default to `Pending` | `Pending` |
| `AC-14` | `FR-04` | Existing Spec Edit | `faber-new-feature` changing an existing spec edits only changed items, preserves IDs and the Review & Approval Record, and marks removed items deprecated | `Pending` |
| `AC-15` | `FR-04` | Feature Extraction | `faber-extract-features` stops to confirm the numbered slice list when >6 new slices are discovered (continuing from max of README and folders) | `Pending` |
| `AC-16` | `FR-03` | Existing Doc Refresh | Substantive refresh of an existing `verified` `docs/architecture.md` or `docs/master-prd.md` moves `status` to `in_review` (never `draft`) | `Pending` |
| `AC-17` | `FR-03` | Existing Doc Refresh | Refreshing a `stale` `docs/architecture.md` or `docs/master-prd.md` moves `status` to `in_review` | `Pending` |
| `AC-18` | `FR-04` | Matrix Status Rules | Marking a scenario `Verified` records named test or manual-run evidence | `Pending` |
| `AC-19` | `FR-04` | Matrix Status Rules | Scenario status `Failed` is set only when an observed run failed | `Pending` |
| `AC-20` | `FR-04` | Existing Spec Edit | `faber-new-feature` changing a `verified` spec moves `status` to `in_review` and hands off to `faber-discuss` scoped to changed items | `Pending` |
| `AC-21` | `FR-02` | Placeholder Rule | A generated document contains no template example rows or unbracketed template instruction prose | `Pending` |
| `AC-22` | `FR-04` | Feature Extraction | `faber-extract-features` stops to confirm slices when discovered boundaries are ambiguous | `Pending` |
| `AC-23` | `FR-04` | Feature Extraction | `faber-extract-features` proceeds directly without stopping when ≤6 clear new slices are found or full extraction was explicitly requested | `Pending` |
| `AC-24` | `FR-05` | Absent Concerns | Documentation rules define `None` (with where checked), `N/A` (with reason) and `GAP-XX` (unverified) as the one notation for absent concerns | `Verified` (`tests/test_wave1_doc_fixes.test.mjs`) |
| `AC-25` | `FR-05` | Absent Concerns | A concern relevant to the project but absent from the code is marked `None` with where it was checked in the generated document | `Pending` |
| `AC-26` | `FR-05` | Absent Concerns | The Master PRD template has a Checked Concerns table | `Verified` (`tests/test_arch_prd_coverage.test.mjs`) |
| `AC-27` | `FR-02` | Placeholder Rule | The feature PRD template shows the target release as a placeholder, not a literal version | `Verified` (`tests/test_wave1_doc_fixes.test.mjs`) |
| `AC-28` | `FR-02` | Placeholder Rule | The benchmark document checker flags a template example value the fixture repository does not support | `Verified` (`tests/test_extract_features_check.py`) |
| `AC-29` | `FR-04` | Feature Extraction | `faber-extract-features` writes `Shipped` when a shipped capability has no release evidence, never the current package version | `Pending` |
| `AC-30` | `FR-04` | BDD Template | A newly written `acceptance_criteria.md` contains every heading of the chosen BDD template in its order and numbering | `Pending` |
| `AC-31` | `FR-04` | Matrix Status Rules | A scenario whose named test asserts only part of its `THEN` outcomes stays `Pending` with `partial: <test>` | `Pending` |
| `AC-32` | `FR-04` | Matrix Status Rules | `faber-extract-features` and `faber-new-feature` split a scenario with more than one outcome before finishing | `Pending` |
| `AC-33` | `FR-06` | Multi-Component Architecture | `faber-init-arch` lists every separately runnable component before writing | `Pending` |
| `AC-34` | `FR-06` | Multi-Component Architecture | For each listed component, each required item (entry point, startup modes and coordination, stack, storage, commands and one flow) is stated | `Pending` |
| `AC-35` | `FR-06` | Multi-Component Architecture | Build, Run & Test rows identify their tool and repository-relative working directory or reference a shared row | `Pending` |
| `AC-36` | `FR-04` | BDD Template | An updated older `acceptance_criteria.md` keeps its own section numbering | `Pending` |
| `AC-37` | `FR-05` | Absent Concerns | A concern whose absence cannot be confirmed is recorded as `GAP-XX`, not `None` | `Pending` |
| `AC-38` | `FR-05` | Absent Concerns | A greenfield draft does not mark a capability `None` because no code exists | `Pending` |
| `AC-39` | `FR-06` | Multi-Component Architecture | A shared library is described under module boundaries, not listed as a component | `Pending` |
| `AC-40` | `FR-04` | BDD Template | The shipped feature BDD template has no writer-guidance section | `Verified` (`tests/test_extract_features_check.py`) |
| `AC-41` | `FR-04` | Feature Extraction | `faber-extract-features` writes the version the repository ties to a shipped capability | `Pending` |
| `AC-42` | `FR-04` | Feature Extraction | `faber-extract-features` writes `—` when it cannot tell whether a capability shipped | `Pending` |
| `AC-43` | `FR-04` | Matrix Status Rules | Evidence whose setup or action does not match the scenario leaves it `Pending` | `Pending` |
| `AC-44` | `FR-04` | Matrix Status Rules | After a split, each resulting scenario's status is reassessed against its own evidence | `Pending` |
| `AC-45` | `FR-05` | Absent Concerns | A Master PRD generated from code lists a concern implied by a dependency in its Checked Concerns table | `Pending` |
| `AC-46` | `FR-06` | Multi-Component Architecture | A component without a test command is marked `None` with where it was checked | `Pending` |
| `AC-47` | `FR-05` | Absent Concerns | The feature PRD template has a Checked Concerns table | `Verified` (`tests/test_wave1_doc_fixes.test.mjs`) |
| `AC-48` | `FR-05` | Absent Concerns | No delivery status column in the PRD templates lists `None` as a value | `Verified` (`tests/test_arch_prd_coverage.test.mjs`) |
| `AC-49` | `FR-04` | Matrix Status Rules | A manual-run record with a failed `THEN` outcome gives `Failed`, not `Verified` | `Pending` |
| `AC-50` | `FR-06` | Multi-Component Architecture | Large architecture can link component files | `Pending` |
| `AC-51` | `FR-05` | Absent Concerns | Architecture checklist covers infrastructure | `Pending` |
| `AC-52` | `FR-05` | Absent Concerns | Documented limitation becomes a non-goal | `Pending` |
| `AC-53` | `FR-04` | Feature Extraction | Verified evidence identifies a test without line numbers | `Pending` |

---

## 2. BDD Authoring Rules

1. Describe observable developer and agent outcomes — never internal code identifiers.
2. Keep each scenario atomic (one verifiable outcome).
3. State exact observable outputs and file locations.

---

## 3. Detailed BDD Scenarios

### Group A: Plugin Discovery & Cleanliness

#### Scenario AC-01: Antigravity loads the plugin and all four skills
- **GIVEN:** The `fabersep/spec` repository is installed in Antigravity's global plugins directory
- **WHEN:** Antigravity inventories installed plugins
- **THEN:** The plugin **FaberSEP Spec** appears as enabled AND exposes the four skills `faber-init-arch`, `faber-init-prd`, `faber-extract-features`, and `faber-new-feature`.

#### Scenario AC-02: Target repository remains free of template clutter
- **GIVEN:** A developer runs any `faber-*` skill inside a target project repository
- **WHEN:** The skill finishes generating documentation
- **THEN:** Only the target project's generated files under `docs/` are created or updated AND no template files, rule files, or plugin manifests are copied into the target repository.

#### Scenario AC-03: Zero always-on rule injection
- **GIVEN:** The `faber-spec` plugin is installed and enabled
- **WHEN:** A developer starts an unrelated coding conversation without invoking a `faber-*` skill
- **THEN:** No global plugin rules file is automatically injected into the conversation context.

### Group B: Brownfield & Greenfield Workflows

#### Scenario AC-04: Brownfield architecture and Master PRD generation without Atlas MCP
- **GIVEN:** An existing repository with source code and no `docs/` folder, and no Atlas MCP server connected
- **WHEN:** The developer runs `faber-init-arch` and `faber-init-prd`
- **THEN:** The agent falls back cleanly to inspecting repository files AND generates `docs/architecture.md` and `docs/master-prd.md` with valid frontmatter, zero unresolved placeholders, and any unknowns recorded as `GAP-XX`.

#### Scenario AC-05: Brownfield feature extraction with traceability
- **GIVEN:** An existing repository with multiple distinct capabilities
- **WHEN:** The developer runs `faber-extract-features`
- **THEN:** `docs/features/README.md` is created listing each extracted feature AND every feature folder contains both `prd.md` and `acceptance_criteria.md` where every `FR-XX` maps to at least one `AC-XX` scenario written without internal code identifiers.

#### Scenario AC-06: Greenfield feature entry gate returns to conversation
- **GIVEN:** A developer invokes `faber-new-feature` with an untalked-through idea (even if they ask to write) or a design question, or before explicitly asking to write the spec
- **WHEN:** The agent runs the entry gate
- **THEN:** The agent stops without creating or editing spec files AND returns to normal conversation to answer questions and discuss the design freely with no fixed question count.

#### Scenario AC-07: Outline confirmation before writing feature spec files
- **GIVEN:** A feature has been talked through in chat and the developer asks `faber-new-feature` to write the spec
- **WHEN:** The agent prepares to write `prd.md` and `acceptance_criteria.md`
- **THEN:** The agent presents a concise outline (around 10 lines covering FR titles, non-goals, flow, assumptions, and open questions) AND writes files only after the developer says yes.

#### Scenario AC-08: Greenfield Master PRD and architecture talk-first gate
- **GIVEN:** An empty repository with no source code or README yet, and the design has not yet been talked through in chat
- **WHEN:** A developer invokes `faber-init-prd` or `faber-init-arch`
- **THEN:** The agent stops without creating or editing files AND returns to plain chat to discuss the product or architecture freely without a fixed questionnaire.

#### Scenario AC-09: Greenfield Master PRD and architecture outline confirmation
- **GIVEN:** An empty repository whose product or architecture design has been talked through in chat and the developer asks `faber-init-prd` or `faber-init-arch` to write the document
- **WHEN:** The agent prepares to write `docs/master-prd.md` or `docs/architecture.md`
- **THEN:** The agent stops before writing any file, presents a concise outline (around 10 lines), AND writes the document only after the developer says yes.

#### Scenario AC-10: Minor refresh of a `verified` architecture or Master PRD keeps `verified`
- **GIVEN:** A repository with an already-`verified` `docs/architecture.md` or `docs/master-prd.md`
- **WHEN:** The developer runs `faber-init-arch` or `faber-init-prd` for a minor wording or date fix that does not change meaning (§6 test)
- **THEN:** Only the touched lines are updated, `last_updated` is set to today, AND `status` remains `verified`.

#### Scenario AC-16: Substantive refresh of a `verified` architecture or Master PRD moves to `in_review`
- **GIVEN:** A repository with an already-`verified` `docs/architecture.md` or `docs/master-prd.md`
- **WHEN:** The developer runs `faber-init-arch` or `faber-init-prd` for a substantive refresh that changes meaning (§6 test)
- **THEN:** Only the changed sections are updated, `last_updated` is set to today, AND `status` moves to `in_review` (never `draft`).

#### Scenario AC-17: Refreshing a `stale` architecture or Master PRD moves to `in_review`
- **GIVEN:** A repository with a `stale` `docs/architecture.md` or `docs/master-prd.md`
- **WHEN:** The developer runs `faber-init-arch` or `faber-init-prd` to refresh it
- **THEN:** Changed sections are updated, `last_updated` is set to today, AND `status` moves to `in_review` (never `draft`).

#### Scenario AC-11: Repo-local template override takes precedence in writing skills
- **GIVEN:** A repository containing a custom template at `docs/templates/feature-prd.md` (or `architecture.md`, `master-prd.md`, `feature-bdd.md`)
- **WHEN:** Any of the five writing skills (`faber-init-arch`, `faber-init-prd`, `faber-extract-features`, `faber-new-feature`, `faber-discuss`) loads that template
- **THEN:** The skill checks `docs/templates/<name>.md` first before falling back to relative plugin paths and `~/.faber/spec/templates/<name>.md`, AND both fallback paths remain documented.

#### Scenario AC-12: Placeholder invariant covers template prose and example rows while exempting grammar notation
- **GIVEN:** The shipped `rules/documentation-rules.md` invariant for zero unresolved placeholders
- **WHEN:** The rule is inspected
- **THEN:** It explicitly forbids bracketed tokens (`<...>`, `{{...}}`, `[TODO]`, `[TBD]`), unbracketed template instruction prose, and template example rows, AND explicitly exempts inline code spans documenting path, CLI, or grammar notation.

#### Scenario AC-21: Generated documents contain no template example rows or instruction prose
- **GIVEN:** A document generated by a FaberSEP writing skill from a template containing example rows and instruction prose
- **WHEN:** The finished document is inspected
- **THEN:** It contains zero rows matching template example text verbatim and zero unbracketed template instruction prose.

#### Scenario AC-13: New scenarios default to `Pending` in the Scenario Coverage Matrix
- **GIVEN:** A feature `acceptance_criteria.md` newly written by `faber-new-feature` or `faber-extract-features` without named test evidence
- **WHEN:** Scenario rows are added to the Scenario Coverage Matrix
- **THEN:** Every scenario without named test/run evidence has status `Pending` from the closed set (`Pending`, `Verified`, `Failed`, `Deprecated`).

#### Scenario AC-18: Marking a scenario `Verified` records named evidence
- **GIVEN:** A feature `acceptance_criteria.md` whose scenario is verified by a test or recorded manual run (including during `faber-extract-features`)
- **WHEN:** The scenario status is set to `Verified`
- **THEN:** The covering test name or manual-run reference is recorded alongside the scenario (in the matrix `Evidence` column or inline in the status/scenario).

#### Scenario AC-19: Scenario status `Failed` requires an observed failure
- **GIVEN:** A feature `acceptance_criteria.md`
- **WHEN:** A scenario's status is set to `Failed`
- **THEN:** It reflects an observed failing test or manual verification run rather than an untested or unimplemented scenario.

#### Scenario AC-14: Changing an existing feature spec preserves IDs, record, and history
- **GIVEN:** A repository with an existing feature spec (`prd.md` and `acceptance_criteria.md`) whose change has been talked through and outline-confirmed
- **WHEN:** The developer invokes `faber-new-feature` to change that spec
- **THEN:** Only the changed items are edited, existing requirement/scenario IDs and the Review & Approval Record are preserved, AND any removed requirement or scenario is marked deprecated rather than silently deleted.

#### Scenario AC-20: Changing a `verified` feature spec moves to `in_review` and hands off scoped `faber-discuss`
- **GIVEN:** A repository with an existing `verified` feature spec receiving a behavior change via `faber-new-feature`
- **WHEN:** The edit completes
- **THEN:** `status` moves from `verified` to `in_review` AND the handoff instructs running `faber-discuss` (`phase=spec`) scoped to the changed items and what they touch.

#### Scenario AC-15: Feature extraction stops when >6 new slices are discovered
- **GIVEN:** A repository with existing `docs/features/README.md` entries (`01`..`02`) and folder `03-billing` (max `03`), and 7 newly discovered capabilities
- **WHEN:** The developer runs `faber-extract-features` without explicitly requesting unattended full extraction
- **THEN:** The agent stops before writing feature folders and presents the proposed numbered slice list continuing at `04` (higher of README and folders) for owner confirmation without renumbering existing folders.

#### Scenario AC-22: Feature extraction stops when slice boundaries are ambiguous
- **GIVEN:** A repository with 4 newly discovered capabilities whose boundaries overlap or are ambiguous
- **WHEN:** The developer runs `faber-extract-features` without explicitly requesting unattended full extraction
- **THEN:** The agent stops before writing feature folders and presents the proposed slice split for owner confirmation.

#### Scenario AC-23: Feature extraction proceeds directly for ≤6 clear new slices or explicit full extraction
- **GIVEN:** A repository with 4 clearly bounded new capabilities (or a user request explicitly asking for full unattended extraction)
- **WHEN:** The developer runs `faber-extract-features`
- **THEN:** The agent generates the feature folders directly without stopping for slice confirmation, continuing `<NN>` from the higher of `docs/features/README.md` and existing folders.

### Group C: Absent Concerns, Template Values and Scenario Quality

#### Scenario AC-24: One notation for absent concerns
- **GIVEN:** The shipped `rules/documentation-rules.md`
- **WHEN:** The rule for concerns the code does not show is inspected
- **THEN:** It defines `None` as relevant but not present with where it was checked, `N/A` as not applicable with a one-line reason, and `GAP-XX` as not verifiable, and no other notation for the same case.

#### Scenario AC-25: Absent concern marked `None` in a generated document
- **GIVEN:** A repository with no caching of any kind, where caching is relevant to the project
- **WHEN:** The developer runs `faber-init-arch`
- **THEN:** The caching row of the generated cross-cutting concerns table reads `None` and names where it was checked.

#### Scenario AC-26: Master PRD template has a Checked Concerns table
- **GIVEN:** The shipped Master PRD template
- **WHEN:** Its capability section is inspected
- **THEN:** It holds a Checked Concerns table with concern, mark and evidence or reason columns.

#### Scenario AC-47: Feature PRD template has a Checked Concerns table
- **GIVEN:** The shipped feature PRD template
- **WHEN:** Its scope section is inspected
- **THEN:** It holds a Checked Concerns table with concern, mark and evidence or reason columns.

#### Scenario AC-48: Delivery status never takes `None`
- **GIVEN:** The shipped Master PRD and feature PRD templates
- **WHEN:** The allowed values of every delivery status column are inspected
- **THEN:** None of them lists `None`.

#### Scenario AC-45: Implied concern listed in a generated Master PRD
- **GIVEN:** A repository that depends on an external payment provider and has no refund handling
- **WHEN:** The developer runs `faber-init-prd`
- **THEN:** The Checked Concerns table lists refunds as `None` with where it was checked.

#### Scenario AC-27: Target release is a placeholder in the feature PRD template
- **GIVEN:** The shipped feature PRD template
- **WHEN:** Its Capability Scope Matrix is inspected
- **THEN:** The Target Release cells hold a bracketed placeholder and no literal version number.

#### Scenario AC-28: Checker flags copied template example values
- **GIVEN:** A generated feature PRD that contains a value copied verbatim from the template's example rows, and a fixture repository that has no evidence for that value
- **WHEN:** The benchmark document checker runs on it
- **THEN:** The checker reports a failure naming the copied value.

#### Scenario AC-29: Target release of an already-shipped capability
- **GIVEN:** A repository with a capability that is known to be shipped, a package manifest with a current version, and no tag, changelog entry or manifest history tying the capability to a release
- **WHEN:** The developer runs `faber-extract-features`
- **THEN:** The capability's Target Release reads `Shipped` and not the current package version.

#### Scenario AC-41: Target release taken from release evidence
- **GIVEN:** A repository whose changelog names the release that introduced an extracted capability
- **WHEN:** The developer runs `faber-extract-features`
- **THEN:** The capability's Target Release is that release.

#### Scenario AC-42: Unknown release state
- **GIVEN:** A repository where it cannot be told whether an extracted capability has shipped
- **WHEN:** The developer runs `faber-extract-features`
- **THEN:** The capability's Target Release reads `—`.

#### Scenario AC-40: BDD template without writer guidance
- **GIVEN:** The shipped feature BDD template
- **WHEN:** Its sections are listed
- **THEN:** No section holds writing guidance for the author, and the sections are numbered without gaps.

#### Scenario AC-30: New BDD documents follow the chosen template's numbering
- **GIVEN:** A repository without its own BDD template, and the shipped feature BDD template without a writer-guidance section
- **WHEN:** `faber-extract-features` or `faber-new-feature` writes a new `acceptance_criteria.md`
- **THEN:** The document contains every heading of the shipped template with the template's numbering.

#### Scenario AC-36: Older BDD documents keep their numbering
- **GIVEN:** An existing `acceptance_criteria.md` that still has the former "BDD Authoring Rules" section
- **WHEN:** `faber-new-feature` adds a scenario to it
- **THEN:** The document keeps its existing sections and numbering.

#### Scenario AC-31: Partial test coverage keeps a scenario `Pending`
- **GIVEN:** A scenario with two `THEN` outcomes and an existing test that asserts only one of them
- **WHEN:** `faber-extract-features` sets the scenario's status
- **THEN:** The status is `Pending` with the note `partial:` followed by the test name.

#### Scenario AC-43: Mismatched evidence setup
- **GIVEN:** A scenario whose named test asserts every `THEN` outcome but starts from a different state than the scenario's `GIVEN`
- **WHEN:** `faber-extract-features` sets the scenario's status
- **THEN:** The status is `Pending`.

#### Scenario AC-49: Failed manual run
- **GIVEN:** A scenario whose recorded manual run matches its `GIVEN` and `WHEN` but shows one `THEN` outcome failing
- **WHEN:** The scenario's status is set
- **THEN:** The status is `Failed`, not `Verified`.

#### Scenario AC-44: Status reassessed after a split
- **GIVEN:** A `Verified` scenario whose test covers only one of its two outcomes
- **WHEN:** The post-write self-check splits it into two scenarios
- **THEN:** Only the scenario whose outcome the test covers keeps `Verified`; the other is `Pending`.

#### Scenario AC-32: Multi-outcome scenarios are split before finishing
- **GIVEN:** A draft `acceptance_criteria.md` in which one scenario describes two independent outcomes
- **WHEN:** `faber-extract-features` or `faber-new-feature` runs its post-write self-check
- **THEN:** The finished document holds two scenarios, each verifying one outcome and each mapped to a requirement in the Scenario Coverage Matrix.

#### Scenario AC-37: Unconfirmed absence becomes a gap
- **GIVEN:** A repository where a relevant concern might be handled by an external service the agent cannot inspect
- **WHEN:** The developer runs `faber-init-arch`
- **THEN:** The concern is recorded as `GAP-XX` and not as `None`.

#### Scenario AC-38: Greenfield drafts do not use code absence as evidence
- **GIVEN:** An empty repository whose design has been talked through and outline-confirmed
- **WHEN:** `faber-init-prd` writes the Master PRD
- **THEN:** No capability is marked `None` on the grounds that no code exists; excluded capabilities appear as non-goals.

### Group D: Multi-Component Architecture

#### Scenario AC-33: Components listed first
- **GIVEN:** A repository with a server, a web client, a mobile app and a machine-learning service
- **WHEN:** The developer runs `faber-init-arch`
- **THEN:** The agent lists all four components before writing any section of the architecture document.

#### Scenario AC-34: Every component covered
- **GIVEN:** A repository with four separately runnable components
- **WHEN:** `faber-init-arch` finishes
- **THEN:** For every pair of a listed component and a required item (entry point, startup modes and coordination, stack, storage, commands and one traced flow), the architecture document states that item for that component.

#### Scenario AC-35: Build, Run & Test commands exist
- **GIVEN:** A generated architecture document with a "Build, Run & Test" section
- **WHEN:** The section is inspected
- **THEN:** Each row names one component and operation. It records the command, underlying tool, repository-relative working directory (`.` for root) and defining file, or references a shared command as `see <Component>/<Operation>`.

#### Scenario AC-39: Shared libraries are not components
- **GIVEN:** A repository with a server, a web client and a shared library used by both
- **WHEN:** `faber-init-arch` lists the components
- **THEN:** The list holds the server and the web client, and the shared library appears under module boundaries.

#### Scenario AC-46: Component without a test command
- **GIVEN:** A repository where one component has no test command anywhere
- **WHEN:** `faber-init-arch` writes the "Build, Run & Test" section
- **THEN:** That component's test entry reads `None` with where it was checked.

#### Scenario AC-50: Large architecture can link component files
- **GIVEN:** a repository with five runtime components
- **WHEN:** the skill chooses a split guide
- **THEN:** the canonical guide retains the overview and shared tables and links each component file under `docs/architecture/`.

#### Scenario AC-51: Architecture checklist covers infrastructure
- **GIVEN:** the shipped architecture template
- **WHEN:** the infrastructure checklist is read
- **THEN:** it includes persistence, blob/object storage, broker/queue, scheduler, payments, identity and telemetry.

#### Scenario AC-52: Documented limitation becomes a non-goal
- **GIVEN:** a brownfield repository whose README or FAQ explicitly excludes a capability
- **WHEN:** the skill writes the Master PRD
- **THEN:** it records the confirmed limitation in a numbered Non-Goal marked `None` with evidence.

#### Scenario AC-53: Verified evidence identifies a test without line numbers
- **GIVEN:** a scenario with a test that covers its setup, action and outcome
- **WHEN:** the extraction skill verifies it
- **THEN:** it records the test file and exact test name in the Evidence cell after checking a quoted assertion for each outcome. The shipped evidence omits quotes and line numbers.
