---
id: feature.antigravity-spec-plugin.acceptance_criteria
type: acceptance_criteria
feature: antigravity-spec-plugin
status: draft
last_updated: 2026-12-19
---

# Antigravity Spec Plugin — Acceptance Criteria (BDD)

> **Purpose:** Atomic **GIVEN / WHEN / THEN** verification contract for `01-antigravity-spec-plugin`.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `AC-01` | `FR-01` | Plugin Discovery | Antigravity discovers `faber-spec` with all four `faber-*` skills | `Pending` |
| `AC-02` | `FR-02` | Clean Repo | Running a skill writes only generated `docs/` with no template clutter | `Verified` |
| `AC-03` | `FR-02` | Lean Context | Plugin adds no always-on rules file when idle | `Verified` |
| `AC-04` | `FR-03` | Brownfield Init | `faber-init-arch` and `faber-init-master-prd` produce grounded docs without Atlas MCP | `Pending` |
| `AC-05` | `FR-04` | Feature Extraction | `faber-extract-features` generates feature index, PRDs, and traceable BDDs | `Verified` |
| `AC-06` | `FR-04` | New Feature Flow | `faber-new-feature` stops and returns to plain chat when the feature has not been talked through or the owner has not said write | `Pending` |
| `AC-07` | `FR-04` | New Feature Flow | `faber-new-feature` shows a short outline and waits for explicit yes before writing spec files | `Pending` |
| `AC-08` | `FR-03` | Greenfield Init | Greenfield `faber-init-master-prd` and `faber-init-arch` stop and return to plain chat when the design has not been talked through | `Pending` |
| `AC-09` | `FR-03` | Greenfield Init | Greenfield `faber-init-master-prd` and `faber-init-arch` confirm a short outline before writing files | `Pending` |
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
| `AC-51` | `FR-05` | Absent Concerns | Architecture concern rows cover infrastructure | `Verified` (`AC-51: architecture concern rows cover infrastructure`) |
| `AC-52` | `FR-05` | Absent Concerns | Documented limitation becomes a non-goal | `Pending` |
| `AC-53` | `FR-04` | Feature Extraction | Verified evidence identifies a test without line numbers | `Pending` |
| `AC-54` | `FR-07` | Audience-Ordered Guide | The architecture template has the twelve audience-ordered sections in order | `Verified` (`AC-54: template has twelve architecture sections in reader order`) |
| `AC-55` | `FR-07` | Audience-Ordered Guide | A generated guide names the architecture style of each component with the evidence for it | `Pending` |
| `AC-56` | `FR-07` | Audience-Ordered Guide | A generated guide states whether the layer dependency direction is enforced, naming the enforcing configuration or the places checked | `Pending` |
| `AC-57` | `FR-07` | Audience-Ordered Guide | A concern handled differently by two components has one row per component | `Pending` |
| `AC-58` | `FR-08` | Concern Catalog | The shipped concern catalog holds every concern ID of the PRD catalog with its questions, where to look and the archetypes it applies to | `Verified` (`AC-58: shipped concern catalog matches PRD section 4.1`) |
| `AC-59` | `FR-08` | Concern Catalog | The architecture template has one row for every catalog concern | `Verified` (`AC-59: template has one row per catalog concern in its assigned section`) |
| `AC-60` | `FR-08` | Concern Catalog | A generated guide has a row with a status for every catalog concern | `Pending` |
| `AC-61` | `FR-08` | Concern Catalog | A repository without a logging library or helper gets a logging row marked `None` with the places checked | `Pending` |
| `AC-62` | `FR-08` | Concern Catalog | A concern that does not apply to a library is marked `N/A` with a one-line reason | `Pending` |
| `AC-63` | `FR-08` | Concern Catalog | The final summary reports the catalog self-check | `Pending` |
| `AC-64` | `FR-08` | Concern Catalog | A generated guide contains no catalog questions or where-to-look hints | `Pending` |
| `AC-65` | `FR-09` | Rules for New Code | A logging helper used consistently gives a rule to use it, with an exemplar file | `Pending` |
| `AC-66` | `FR-09` | Rules for New Code | Inconsistent logging gives a `Partial` row naming the dominant way and the remaining other way | `Pending` |
| `AC-67` | `FR-09` | Rules for New Code | No rule is written for a concern the code does not handle in one consistent or configured way | `Pending` |
| `AC-68` | `FR-09` | Rules for New Code | Each Rules for New Code item links to its concern ID | `Pending` |
| `AC-69` | `FR-09` | Rules for New Code | A change recipe for a new endpoint names the folders to touch and one existing exemplar | `Pending` |
| `AC-70` | `FR-09` | Rules for New Code | Generated code is marked as not edited by hand, with its source of truth and regeneration command | `Pending` |
| `AC-71` | `FR-10` | Split Guide | A large component is moved to its own detail document with a short summary and link in the main guide | `Pending` |
| `AC-72` | `FR-10` | Split Guide | A large topic such as data is moved to its own detail document with a short summary and link in the main guide | `Pending` |
| `AC-73` | `FR-10` | Split Guide | A split main guide keeps its always-full sections in full | `Pending` |
| `AC-74` | `FR-10` | Split Guide | Every detail document links back to the main guide | `Pending` |
| `AC-75` | `FR-10` | Split Guide | The catalog self-check counts rows in the main guide and its detail documents together | `Pending` |
| `AC-76` | `FR-10` | Split Guide | A small repository keeps a single guide without detail documents | `Pending` |
| `AC-77` | `FR-08` | Concern Catalog | A greenfield draft marks an undecided concern `GAP-XX`, never `None` | `Pending` |
| `AC-78` | `FR-08` | Concern Catalog | Refreshing a guide written before the new format puts it in the twelve-section order | `Pending` |
| `AC-79` | `FR-08` | Concern Catalog | A recovery fact stated in the repository's documentation is kept in the row | `Pending` |
| `AC-80` | `FR-07` | Audience-Ordered Guide | A concern with its own table points to that table instead of repeating it | `Pending` |
| `AC-81` | `FR-10` | Split Guide | The main guide lists the concern IDs a detail document covers next to its link | `Pending` |
| `AC-82` | `FR-08` | Concern Catalog | A greenfield draft marks an owner-agreed concern `Planned` | `Pending` |
| `AC-83` | `FR-07` | Audience-Ordered Guide | `N/A` concerns are grouped in one table at the end, not in their category sections | `Pending` |
| `AC-84` | `FR-07` | Audience-Ordered Guide | A repository-local template without places for some concerns gets a Further Concerns section | `Pending` |
| `AC-85` | `FR-08` | Concern Catalog | A missing concern catalog stops the skill before writing | `Pending` |
| `AC-86` | `FR-07` | Audience-Ordered Guide | A concern whose catalog applicability covers the server but not the mobile app has a server row and a Not Applicable entry for the mobile app | `Pending` |
| `AC-87` | `FR-07` | Audience-Ordered Guide | A concern handled the same way by two components has one row naming both | `Pending` |
| `AC-88` | `FR-10` | Split Guide | A row of a component with its own document lives in that document, not in a topic document | `Pending` |
| `AC-89` | `FR-09` | Rules for New Code | Generated code without a regeneration command in the repository is marked with a gap | `Pending` |
| `AC-90` | `FR-08` | Concern Catalog | The self-check turns a row without evidence into a gap | `Pending` |
| `AC-91` | `FR-08` | Concern Catalog | An unfinished catalog pass is reported, not presented as complete | `Pending` |
| `AC-92` | `FR-08` | Concern Catalog | Refreshing an older guide keeps its earlier content | `Pending` |
| `AC-93` | `FR-08` | Concern Catalog | Refreshing an older guide adds a row for every missing catalog concern | `Pending` |
| `AC-94` | `FR-08` | Concern Catalog | Refreshing an older `verified` guide moves it to `in_review` | `Pending` |
| `AC-95` | `FR-09` | Rules for New Code | An explicit rule that some code breaks gives the rule and a `Partial` row | `Pending` |
| `AC-96` | `FR-08` | Concern Catalog | A concern verified in part is `Partial` with a gap for the unverified part | `Pending` |
| `AC-97` | `FR-10` | Split Guide | A detail document no longer needed is reported, not deleted | `Pending` |
| `AC-99` | `FR-08` | Concern Catalog | Refreshing an older guide in a repository with its own template keeps that template's layout | `Pending` |
| `AC-100` | `FR-10` | Split Guide | A component's architecture style row stays in the main guide even when the component has its own document | `Pending` |
| `AC-101` | `FR-08` | Concern Catalog | A recovery concern with no evidence at all in the repository is a whole-row gap | `Pending` |
| `AC-102` | `FR-09` | Rules for New Code | Inconsistent logging without an explicit rule gives no binding rule | `Pending` |
| `AC-103` | `FR-08` | Concern Catalog | An unfinished new guide is saved with not-checked gap rows | `Pending` |
| `AC-104` | `FR-08` | Concern Catalog | An unfinished refresh of a `verified` guide moves it to `in_review`, not `draft` | `Pending` |
| `AC-105` | `FR-08` | Concern Catalog | A greenfield `Planned` row survives the self-check | `Pending` |
| `AC-106` | `FR-08` | Concern Catalog | A table-backed concern row survives the self-check | `Pending` |
| `AC-107` | `FR-07` | Audience-Ordered Guide | A component kind inside a concern's applicability without that concern is `None`, not `N/A` | `Pending` |
| `AC-108` | `FR-07` | Audience-Ordered Guide | A mobile app with verified metrics code gets a metrics row, not `N/A` | `Pending` |
| `AC-109` | `FR-08` | Concern Catalog | An internal worker's `None` public interfaces row survives the self-check next to API table entries | `Pending` |
| `AC-110` | `FR-09` | Rules for New Code | Two logging rules for different components link to their own rows | `Pending` |
| `AC-111` | `FR-08` | Concern Catalog | The final summary of a controlled stop names the checked and filled IDs | `Pending` |
| `AC-112` | `FR-07` | Audience-Ordered Guide | A greenfield mobile app with owner-agreed metrics gets a `Planned` metrics row, not `N/A` | `Pending` |
| `AC-113` | `FR-08` | Concern Catalog | An abruptly ended refresh of a `verified` guide leaves it `in_review` | `Pending` |
| `AC-114` | `FR-08` | Concern Catalog | The next run rechecks the categories an ended refresh had not rechecked | `Pending` |
| `AC-115` | `FR-07` | Audience-Ordered Guide | Components sharing a helper but differing in a binding rule get separate rows | `Pending` |
| `AC-116` | `FR-08` | Concern Catalog | A health check defined only in a deployment manifest is `Implemented` with the manifest as evidence | `Pending` |
| `AC-117` | `FR-08` | Concern Catalog | A controlled stop keeps an existing unchecked row in its detail document instead of adding a gap row | `Pending` |
| `AC-118` | `FR-04` | New Feature Flow | `faber-new-feature` starts small, matches the user's technical level, and avoids repository-wide scans | `Pending` |
| `AC-119` | `FR-04` | New Feature Flow | `faber-new-feature` runs an internal scaled gap check before the Step 3 outline and excludes owner-boundary decisions from Assumptions | `Pending` |
| `AC-120` | `FR-04` | New Feature Flow | `faber-new-feature` maps confirmed Assumptions and unresolved Open Questions cleanly in Step 4 without adding `N/A` rows for skipped dimensions | `Pending` |
| `AC-121` | `FR-11` | Master PRD | A new PRD using the shipped template starts with audience, problem and outcome | `Verified` (`docs/testing/results/2026-12-13-master-prd-luna-low.md` · single rerun, Reader order) |
| `AC-122` | `FR-11` | Master PRD | Brownfield output reports grounded scope and unknowns without irrelevant product claims | `Verified` ([Saved-table confirmation](../../testing/results/2026-12-13-master-prd-luna-low.md#saved-table-confirmation)) |
| `AC-123` | `FR-11` | Input Preflight | An unreadable selected template stops the run before writing | `Pending` |
| `AC-124` | `FR-11` | Master PRD Refresh | A resumed refresh keeps the existing section order and human notes | `Pending` |
| `AC-125` | `FR-12` | Skill Discovery | Fresh installations expose the Master PRD skill under its new name only | `Verified` (`tests/test_installer.test.mjs` · `Feature 01 AC-125–AC-127: Master PRD rename replaces managed entries and preserves an independent skill`) |
| `AC-126` | `FR-12` | Managed Upgrade | Upgrading replaces the retired managed skill entry | `Verified` (`tests/test_installer.test.mjs` · `Feature 01 AC-125–AC-127: Master PRD rename replaces managed entries and preserves an independent skill`) |
| `AC-127` | `FR-12` | Independent Install | Upgrading preserves an independently installed entry under the retired name | `Verified` (`tests/test_installer.test.mjs` · `Feature 01 AC-125–AC-127: Master PRD rename replaces managed entries and preserves an independent skill`) |
| `AC-128` | `FR-13` | Shared PRD Rules | Both skill definitions point to the same PRD authoring rules | `Verified` (`tests/test_skills_audit_behavior.test.mjs` · `Feature 01 AC-128: both PRD writers use one set of shared authoring rules`) |
| `AC-129` | `FR-13` | Feature Input Preflight | An unreadable selected BDD template blocks all feature spec writes | `Pending` |
| `AC-130` | `FR-13` | PRD Template Override | Each writer follows the layout of its own local PRD template | `Pending` |
| `AC-131` | `FR-04` | Feature Extraction | One cohesive capability | `Pending` |
| `AC-132` | `FR-04` | Feature Extraction | No implemented capability | `Pending` |
| `AC-133` | `FR-04` | Feature Extraction | Missing required input | `Verified` ([Luna Low missing-input probe](../../testing/results/2026-12-13-extract-features-luna-low.md)) |
| `AC-134` | `FR-04` | Feature Extraction | Missing optional guide | `Pending` |
| `AC-135` | `FR-04` | Feature Refresh | Stable refresh identity and history | `Verified` ([Luna Low refresh rerun](../../testing/results/2026-12-13-extract-features-luna-low.md)) |
| `AC-136` | `FR-04` | Feature Refresh | Intended behavior and implementation differ | `Verified` ([Luna Low refresh rerun](../../testing/results/2026-12-13-extract-features-luna-low.md)) |
| `AC-137` | `FR-04` | Feature Refresh | Substantive refresh enters review | `Verified` ([Luna Low refresh rerun](../../testing/results/2026-12-13-extract-features-luna-low.md)) |
| `AC-138` | `FR-04` | Feature Refresh | Wording correction keeps approval | `Pending` |
| `AC-139` | `FR-04` | Feature Extraction | Resume uses the original folder | `Pending` |
| `AC-140` | `FR-08` | Verification Guidance | Client accessibility separates static lint from runtime journey checks | `Pending` |
| `AC-141` | `FR-08` | Verification Guidance | Testing strategy records per-component levels and harnesses without prescribing tools or coverage | `Pending` |
| `AC-142` | `FR-08` | Verification Guidance | Quality gates distinguish merge, release, and unverifiable external gates | `Pending` |
| `AC-143` | `FR-06` | Verification Guidance | Distinct test levels and gates have separate command rows | `Pending` |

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
- **THEN:** The plugin **FaberSEP Spec** appears as enabled AND exposes the four skills `faber-init-arch`, `faber-init-master-prd`, `faber-extract-features`, and `faber-new-feature`.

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
- **WHEN:** The developer runs `faber-init-arch` and `faber-init-master-prd`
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
- **WHEN:** A developer invokes `faber-init-master-prd` or `faber-init-arch`
- **THEN:** The agent stops without creating or editing files AND returns to plain chat to discuss the product or architecture freely without a fixed questionnaire.

#### Scenario AC-09: Greenfield Master PRD and architecture outline confirmation
- **GIVEN:** An empty repository whose product or architecture design has been talked through in chat and the developer asks `faber-init-master-prd` or `faber-init-arch` to write the document
- **WHEN:** The agent prepares to write `docs/master-prd.md` or `docs/architecture.md`
- **THEN:** The agent stops before writing any file, presents a concise outline (around 10 lines), AND writes the document only after the developer says yes.

#### Scenario AC-10: Minor refresh of a `verified` architecture or Master PRD keeps `verified`
- **GIVEN:** A repository with an already-`verified` `docs/architecture.md` or `docs/master-prd.md`
- **WHEN:** The developer runs `faber-init-arch` or `faber-init-master-prd` for a minor wording or date fix that does not change meaning (§6 test)
- **THEN:** Only the touched lines are updated, `last_updated` is set to today, AND `status` remains `verified`.

#### Scenario AC-16: Substantive refresh of a `verified` architecture or Master PRD moves to `in_review`
- **GIVEN:** A repository with an already-`verified` `docs/architecture.md` or `docs/master-prd.md`
- **WHEN:** The developer runs `faber-init-arch` or `faber-init-master-prd` for a substantive refresh that changes meaning (§6 test)
- **THEN:** Only the changed sections are updated, `last_updated` is set to today, AND `status` moves to `in_review` (never `draft`).

#### Scenario AC-17: Refreshing a `stale` architecture or Master PRD moves to `in_review`
- **GIVEN:** A repository with a `stale` `docs/architecture.md` or `docs/master-prd.md`
- **WHEN:** The developer runs `faber-init-arch` or `faber-init-master-prd` to refresh it
- **THEN:** Changed sections are updated, `last_updated` is set to today, AND `status` moves to `in_review` (never `draft`).

#### Scenario AC-11: Repo-local template override takes precedence in writing skills
- **GIVEN:** A repository containing a custom template at `docs/templates/feature-prd.md` (or `architecture.md`, `master-prd.md`, `feature-bdd.md`)
- **WHEN:** Any of the five writing skills (`faber-init-arch`, `faber-init-master-prd`, `faber-extract-features`, `faber-new-feature`, `faber-discuss`) loads that template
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
- **THEN:** The caching concern row of the generated guide reads `None` and names where it was checked.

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
- **WHEN:** The developer runs `faber-init-master-prd`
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
- **WHEN:** `faber-init-master-prd` writes the Master PRD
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

#### Scenario AC-51: Architecture concern rows cover infrastructure
- **GIVEN:** the shipped architecture template
- **WHEN:** its concern rows are read
- **THEN:** they include persistence, blob/object storage, broker/queue, scheduler, payments, identity and telemetry.

#### Scenario AC-52: Documented limitation becomes a non-goal
- **GIVEN:** a brownfield repository whose README or FAQ explicitly excludes a capability
- **WHEN:** the skill writes the Master PRD
- **THEN:** it records the confirmed limitation in a numbered Non-Goal marked `None` with evidence.

#### Scenario AC-53: Verified evidence identifies a test without line numbers
- **GIVEN:** a scenario with a test that covers its setup, action and outcome
- **WHEN:** the extraction skill verifies it
- **THEN:** it records the test file and exact test name in the Evidence cell after checking a quoted assertion for each outcome. The shipped evidence omits quotes and line numbers.

### Group E: Audience-Ordered Architecture Guide and Concern Catalog

#### Scenario AC-54: Template is ordered for its readers
- **GIVEN:** the shipped architecture template
- **WHEN:** its section headings are read in order
- **THEN:** they are, in this order: System Context & Purpose; Architecture Style & Layering; Rules for New Code; Runtime Components & Deployment; Code Organization & Conventions; Request & Execution Pipeline; Data & State; Integrations & Async Work; Public Interfaces, Contracts & Versioning; Operational Concerns; Quality, Testing & Build; Invariants, Decisions & Technical Debt.

#### Scenario AC-55: Architecture style is named with evidence
- **GIVEN:** a repository whose server code has controllers that call only services and services that call only repositories, with no call in the other direction
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the Architecture Style row for the server names a layered style and cites that one-way call direction as evidence.

#### Scenario AC-56: Layer enforcement is stated
- **GIVEN:** a layered repository with no lint rule, architecture test or package boundary that restricts imports between layers
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the layering row states that the dependency direction is not enforced and names the configuration files that were checked.

#### Scenario AC-57: One row per component for a differing concern
- **GIVEN:** a repository whose server logs through a logging helper and whose mobile app logs through a different library
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the guide has one logging row for the server and one for the mobile app, each naming its own way of logging.

#### Scenario AC-58: Shipped catalog matches the PRD catalog
- **GIVEN:** the shipped concern catalog and the concern catalog of this PRD
- **WHEN:** the two are compared
- **THEN:** every concern ID of the PRD catalog appears in the shipped catalog with its questions, where to look and the archetypes it applies to.

#### Scenario AC-59: Template has a row for every catalog concern
- **GIVEN:** the shipped architecture template and the shipped concern catalog
- **WHEN:** the template rows are compared with the catalog
- **THEN:** every catalog concern ID has a row in the template.

#### Scenario AC-60: Generated guide answers every catalog concern
- **GIVEN:** a brownfield repository
- **WHEN:** `faber-init-arch` finishes
- **THEN:** the guide has a row with one of the statuses `Implemented`, `Partial`, `None`, `N/A` or `GAP-XX` for every catalog concern ID.

#### Scenario AC-61: Missing logging is marked absent
- **GIVEN:** a server repository with no logging library, logging helper, logging configuration or direct console output
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the logging row reads `None` and names the places that were checked.

#### Scenario AC-62: Inapplicable concern in a library
- **GIVEN:** a single-package library with no users, sessions or remote callers
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the authentication concern appears in the Not Applicable Concerns table at the end of the guide with a one-line reason.

#### Scenario AC-63: Final summary reports the catalog self-check
- **GIVEN:** a brownfield repository
- **WHEN:** `faber-init-arch` finishes every category of the catalog
- **THEN:** its final summary to the developer states that every catalog concern ID was checked and names the IDs filled during the self-check, or says that none were.

#### Scenario AC-64: Questions stay out of the finished guide
- **GIVEN:** a guide written by `faber-init-arch`
- **WHEN:** it is compared with the shipped concern catalog
- **THEN:** it contains none of the catalog's questions or where-to-look hints.

#### Scenario AC-65: Consistent logging helper becomes a rule
- **GIVEN:** a repository in which all modules log through one logging helper and none write to the console
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the logging row's Rule for New Code says to log through that helper and names an exemplar file that uses it.

#### Scenario AC-66: Inconsistent logging is partial
- **GIVEN:** a repository in which most modules log through a logging helper and a few write to the console
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the logging row reads `Partial` and names the helper as the dominant way and the modules that still write to the console.

#### Scenario AC-67: No invented rule
- **GIVEN:** a repository that validates input in two different ways with no configuration preferring either
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the validation row's Rule for New Code says there is no single convention.

#### Scenario AC-68: Quick reference links to concerns
- **GIVEN:** a guide written by `faber-init-arch`
- **WHEN:** the Rules for New Code section is read
- **THEN:** every item in it links to a concern row by catalog ID and component scope, and that row exists.

#### Scenario AC-69: Change recipe names an exemplar
- **GIVEN:** a server repository with existing HTTP endpoints
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the code placement row has a recipe for a new endpoint that names the folders to touch and one existing endpoint to follow.

#### Scenario AC-70: Generated code is protected
- **GIVEN:** a repository with an API client generated from a contract file by a regeneration command defined in a package script
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the generated code row names the contract file and the regeneration command and says the generated files are not edited by hand.

### Group F: Main Guide and Detail Documents

#### Scenario AC-71: Large component gets its own document
- **GIVEN:** a repository with an API, an admin panel and a mobile app whose mobile details take about 220 lines
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the mobile details are in a mobile document under `docs/architecture/`, and the main guide holds a summary of three to five key facts about the mobile app with a link to that document.

#### Scenario AC-72: Large topic gets its own document
- **GIVEN:** a repository whose persistence, schema, migration, transaction and caching details take about 220 lines
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** those details are in a data document under `docs/architecture/`, and the main guide holds a summary of three to five key facts about the data approach with a link to that document.

#### Scenario AC-73: Main guide keeps its core sections
- **GIVEN:** a guide that `faber-init-arch` split into a main guide and detail documents
- **WHEN:** the main guide is read
- **THEN:** it contains in full System Context & Purpose, Architecture Style & Layering, Rules for New Code, the Runtime Components table, the Build, Run & Test table, cross-component flows, and Invariants, Decisions & Technical Debt.

#### Scenario AC-74: Detail documents link back
- **GIVEN:** a guide that `faber-init-arch` split into a main guide and detail documents
- **WHEN:** any detail document is opened
- **THEN:** it starts with a link to `docs/architecture.md`.

#### Scenario AC-75: Self-check spans all architecture documents
- **GIVEN:** a split guide in which one catalog concern has a row only in a detail document
- **WHEN:** `faber-init-arch` runs its self-check
- **THEN:** the concern counts as answered and no duplicate row is added to the main guide.

#### Scenario AC-76: Small repository stays in one document
- **GIVEN:** a single-package library whose whole guide takes about 300 lines and no part of it more than 100 lines
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** only `docs/architecture.md` is written and no file is created under `docs/architecture/`.

### Group G: Catalog Edge Cases

#### Scenario AC-77: Greenfield draft does not mark concerns `None`
- **GIVEN:** an empty repository whose design was talked through and outline-confirmed, with caching not yet decided
- **WHEN:** `faber-init-arch` writes the draft guide
- **THEN:** the caching concern row reads `GAP-XX`, not `None`.

#### Scenario AC-78: Older guide is reordered on refresh
- **GIVEN:** a `verified` architecture guide written in the earlier eight-section format, in a repository without its own architecture template
- **WHEN:** the developer runs `faber-init-arch` to refresh it
- **THEN:** the guide follows the twelve-section order.

#### Scenario AC-79: Documented recovery fact is kept
- **GIVEN:** a repository with no backup jobs, scripts or configuration, whose README says backups are run by the hosting provider
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the availability and recovery row states that the hosting provider runs backups and cites the README.

#### Scenario AC-80: Table-backed concern points to its table
- **GIVEN:** a guide written by `faber-init-arch`
- **WHEN:** the runtime components concern row is read
- **THEN:** it gives a status and points to the Runtime Components table without repeating its rows.

#### Scenario AC-81: Main guide lists the IDs of a detail document
- **GIVEN:** a guide that `faber-init-arch` split into a main guide and a data detail document
- **WHEN:** the main guide's data summary is read
- **THEN:** it lists the concern IDs covered by the data document next to the link.

#### Scenario AC-82: Greenfield draft marks an agreed concern `Planned`
- **GIVEN:** an empty repository whose design was talked through and outline-confirmed, with the owner having agreed on PostgreSQL for persistence
- **WHEN:** `faber-init-arch` writes the draft guide
- **THEN:** the persistence concern row reads `Planned` and names PostgreSQL.

#### Scenario AC-83: `N/A` concerns are grouped at the end
- **GIVEN:** a single-package library with no users, deployment or real-time channels
- **WHEN:** `faber-init-arch` finishes
- **THEN:** no `N/A` concern row appears in a category section, and every `N/A` concern is listed with its ID and reason in the Not Applicable Concerns table at the end of the guide.

### Group H: Applicability, Evidence Strength and Refresh

#### Scenario AC-84: Local template gets a Further Concerns section
- **GIVEN:** a repository with its own architecture template that has no section for logging
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the guide follows the local template and has the logging concern row in a Further Concerns section before the Not Applicable Concerns table.

#### Scenario AC-85: Missing catalog stops the skill
- **GIVEN:** an installation in which the concern catalog file cannot be read
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** no architecture guide is written and the developer is told which file is missing.

#### Scenario AC-86: Concern applies to one component only
- **GIVEN:** a repository with a server that has a health check endpoint and a mobile app
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the health check concern has a row for the server and is listed for the mobile app in the Not Applicable Concerns table.

#### Scenario AC-87: Shared concern has one row
- **GIVEN:** a repository whose API and worker read configuration through the same configuration module
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the configuration concern has one row that names both the API and the worker.

#### Scenario AC-88: Component rows stay in the component document
- **GIVEN:** a guide split into a mobile document and a data document
- **WHEN:** the mobile app's local database row is looked up
- **THEN:** it is in the mobile document and not in the data document.

#### Scenario AC-89: Generated code without a regeneration command
- **GIVEN:** a repository with a generated API client and no regeneration command defined anywhere in the repository
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the generated code row says that no regeneration command is defined and carries a `GAP-XX`.

#### Scenario AC-90: Row without evidence becomes a gap
- **GIVEN:** a draft guide in which a caching row marked `Implemented` names no repository path
- **WHEN:** `faber-init-arch` runs its self-check
- **THEN:** the caching row either names a repository path or reads `GAP-XX` with what is missing.

#### Scenario AC-91: Unfinished catalog pass is reported
- **GIVEN:** a run of `faber-init-arch` that stops in a controlled way before the Operational Concerns category was checked
- **WHEN:** the developer reads the final summary
- **THEN:** it names the Operational Concerns category as not checked and does not call the guide complete.

#### Scenario AC-92: Refresh keeps earlier content
- **GIVEN:** a `verified` architecture guide in the earlier eight-section format that describes the error handling approach
- **WHEN:** the developer runs `faber-init-arch` to refresh it
- **THEN:** the refreshed guide still describes that error handling approach.

#### Scenario AC-93: Refresh adds missing concern rows
- **GIVEN:** a `verified` architecture guide in the earlier eight-section format with no feature flag row
- **WHEN:** the developer runs `faber-init-arch` to refresh it
- **THEN:** the refreshed guide has a feature flag concern row.

#### Scenario AC-94: Refresh of an older guide changes its status
- **GIVEN:** a `verified` architecture guide in the earlier eight-section format
- **WHEN:** the developer runs `faber-init-arch` to refresh it
- **THEN:** the refreshed guide has `status: in_review`.

#### Scenario AC-95: Explicit rule broken by some code
- **GIVEN:** a repository whose lint configuration forbids direct console calls, with two modules that still make them
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the logging row reads `Partial`, its Rule for New Code forbids direct console calls, and it names the two modules.

#### Scenario AC-96: Concern verified in part
- **GIVEN:** a repository with a database restore script and no description of how backups are scheduled
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the availability and recovery row reads `Partial`, names the restore script and refers to a `GAP-XX` for the backup schedule.

#### Scenario AC-97: Unneeded detail document is not deleted
- **GIVEN:** a split guide whose admin document is no longer needed after the admin panel was removed
- **WHEN:** the developer runs `faber-init-arch` to refresh it
- **THEN:** the admin document still exists and the final summary says it is no longer needed.

#### Scenario AC-99: Refresh keeps a local template's layout
- **GIVEN:** a `verified` architecture guide in the earlier eight-section format, in a repository with its own architecture template that has no section for logging
- **WHEN:** the developer runs `faber-init-arch` to refresh it
- **THEN:** the refreshed guide keeps the local template's sections and has the logging concern row in a Further Concerns section.

#### Scenario AC-100: Component style stays in the main guide
- **GIVEN:** a repository whose mobile app has its own detail document and follows a different architecture style from the server
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the mobile app's architecture style row is in the main guide.

#### Scenario AC-101: Recovery with no evidence is a gap
- **GIVEN:** a repository with no backup jobs, scripts, configuration or documentation
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the availability and recovery row reads `GAP-XX` and names where backup plans would be found.

#### Scenario AC-102: Majority without an explicit rule is not binding
- **GIVEN:** a repository without an explicit logging rule in which most modules log through a logging helper and a few write to the console
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the logging row's Rule for New Code says there is no single convention.

#### Scenario AC-103: Unfinished new guide is saved with gap rows
- **GIVEN:** a first run of `faber-init-arch` that stops in a controlled way before the Operational Concerns category was checked
- **WHEN:** the saved guide is read
- **THEN:** every Operational Concerns concern has a `GAP-XX` row marked "not checked".

#### Scenario AC-104: Unfinished refresh keeps the status lifecycle
- **GIVEN:** a refresh of a `verified` guide that stops in a controlled way before the Operational Concerns category was checked
- **WHEN:** the saved guide is read
- **THEN:** it has `status: in_review`.

#### Scenario AC-105: Planned row survives the self-check
- **GIVEN:** a greenfield draft whose persistence row is `Planned` with the agreed database and `—` as its location
- **WHEN:** `faber-init-arch` runs its self-check
- **THEN:** the persistence row is still `Planned`.

#### Scenario AC-106: Table-backed row survives the self-check
- **GIVEN:** a guide whose runtime components row is `Implemented` for the API and the worker, names no path itself and points to a Runtime Components table whose entries for both components carry repository paths
- **WHEN:** `faber-init-arch` runs its self-check
- **THEN:** the runtime components row keeps its status.

#### Scenario AC-107: Applicable component without the concern is `None`
- **GIVEN:** a repository whose server has no health check endpoint, probe or container health check
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the health check row for the server reads `None` with the places checked.

#### Scenario AC-108: Verified usage outside the catalog applicability
- **GIVEN:** a repository whose mobile app exports crash metrics to a metrics service
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the monitoring and metrics concern has a row for the mobile app naming that exporter.

#### Scenario AC-109: Supported absence in a table-backed row
- **GIVEN:** a repository with an API that has public endpoints and an internal worker that has none
- **WHEN:** `faber-init-arch` runs its self-check
- **THEN:** the public interfaces row for the worker reads `None` with the places checked.

#### Scenario AC-110: Quick reference links reach the right component
- **GIVEN:** a guide with one logging row for the server and one for the mobile app, each with its own Rule for New Code
- **WHEN:** the two logging items in Rules for New Code are followed
- **THEN:** each item leads to the logging row of its own component.

#### Scenario AC-111: Controlled stop reports what was checked
- **GIVEN:** a run of `faber-init-arch` that stops in a controlled way after checking and filling rows in the first five categories
- **WHEN:** the developer reads the final summary
- **THEN:** it lists the IDs that were checked and the IDs filled during the self-check.

#### Scenario AC-112: Agreed greenfield concern outside the catalog applicability
- **GIVEN:** an empty repository whose outline-confirmed design includes a mobile app that exports crash metrics, agreed with the owner
- **WHEN:** `faber-init-arch` writes the draft guide
- **THEN:** the monitoring and metrics concern has a `Planned` row for the mobile app.

#### Scenario AC-113: Abruptly ended refresh is visibly in review
- **GIVEN:** a complete `verified` guide whose refresh ends abruptly after its first category was rewritten
- **WHEN:** the saved guide is read
- **THEN:** it has `status: in_review`.

#### Scenario AC-114: Next run rechecks unfinished categories
- **GIVEN:** a guide whose earlier refresh ended abruptly before the Data & State category was rechecked, with the old Data & State rows still present
- **WHEN:** the developer runs `faber-init-arch` again
- **THEN:** the Data & State rows are checked against the repository again.

#### Scenario AC-115: Different binding rules split a shared row
- **GIVEN:** a repository whose API and worker log through the same helper, with an explicit redaction rule only for the API
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the logging concern has one row for the API and one for the worker.

#### Scenario AC-116: Configuration-only concern is implemented
- **GIVEN:** a repository whose server health check is defined only in its deployment manifest
- **WHEN:** the developer runs `faber-init-arch`
- **THEN:** the health check row for the server reads `Implemented` and names the deployment manifest.

#### Scenario AC-117: Controlled stop keeps an existing row
- **GIVEN:** a split guide whose data document has a caching row with a note a person added, and a refresh that stops in a controlled way before the Data & State category was rechecked
- **WHEN:** the saved guide is read
- **THEN:** the caching row and its note are unchanged in the data document and no second caching row exists.

#### Scenario AC-118: Scaled discovery starts light without repository-wide scanning
- **GIVEN:** a developer invokes `faber-new-feature` on a small feature idea in a repository with or without `docs/master-prd.md` and `docs/architecture.md`
- **WHEN:** the agent discusses the feature before writing
- **THEN:** the agent assumes a small scope without inventing unrequested layers, matches the developer's technical level with incremental questions and recommended defaults, AND does not scan the whole repository (reading a specific touched file only when an open question cannot be settled without it).

#### Scenario AC-119: Scaled gap check before outline protects owner-boundary decisions
- **GIVEN:** a developer invokes `faber-new-feature` at the end of a discussion and asks to write the spec while a high-impact gap (such as billing, data deletion, or access permissions) remains unsettled
- **WHEN:** the agent prepares the Step 3 outline
- **THEN:** the agent checks only scale-relevant dimensions internally, asks those focused gap questions before presenting the outline (moving straight to the outline once answered), AND never carries money/billing, data deletion or retention, access/permission changes, or added/dropped capabilities as **Assumptions**.

#### Scenario AC-120: Confirmed assumptions and unresolved questions map cleanly in Step 4
- **GIVEN:** an owner confirms a Step 3 outline containing minor reversible **Assumptions**, an unresolved **Open question**, and gap-check dimensions that were skipped as inapplicable
- **WHEN:** `faber-new-feature` writes `prd.md`
- **THEN:** confirmed **Assumptions** appear in the relevant PRD requirements or constraints, the unresolved question appears once as an `OQ-XX` row (`Open`) in **Open Questions & Dependencies**, AND skipped dimensions are not recorded as `N/A` rows in **Checked Concerns**.

#### Scenario AC-121: A new Master PRD leads with the reader's decision
- **GIVEN:** A small brownfield CLI with documented users, a reason for the CLI, and a working main action
- **WHEN:** The owner asks for a new Master PRD using the shipped template
- **THEN:** The first substantive section explains the user, problem and concrete product outcome before workflow or implementation detail.

#### Scenario AC-122: Brownfield product claims reflect available evidence
- **GIVEN:** A small local CLI with evidence of its core workflow and an explicit non-goal, but no architecture guide or data for an advertised future export format
- **WHEN:** The skill documents the product's capabilities and boundaries
- **THEN:** The document describes the observed workflow, states the evidenced non-goal, and records the unsupported detail about the future format as an open gap.

#### Scenario AC-123: An unreadable selected template blocks writes
- **GIVEN:** The owner explicitly selects a Master PRD template at an unreadable path
- **WHEN:** The skill preflights required input
- **THEN:** It reports the path and a recovery option and leaves the target directory unchanged.

#### Scenario AC-124: A resumed refresh preserves the existing document
- **GIVEN:** A Master PRD with repository-specific section order and maintainer notes, and a prior refresh that stopped before checking one changed capability
- **WHEN:** The owner resumes the refresh
- **THEN:** The skill rechecks the affected capability against current evidence and preserves the existing section order and unrelated maintainer notes.

#### Scenario AC-125: A fresh installation exposes one Master PRD skill name
- **GIVEN:** A fresh FaberSEP Spec installation in a supported standalone or plugin host
- **WHEN:** The host discovers the installed skills
- **THEN:** The only name for the Master PRD skill is `faber-init-master-prd`.

#### Scenario AC-126: An upgrade replaces the retired managed entry
- **GIVEN:** An existing FaberSEP-managed standalone or plugin install that exposes `faber-init-prd`
- **WHEN:** The developer upgrades FaberSEP Spec to the release that renames the skill
- **THEN:** The managed installation exposes `faber-init-master-prd` in place of `faber-init-prd`.

#### Scenario AC-127: An upgrade preserves an independent entry
- **GIVEN:** An independently installed standalone skill named `faber-init-prd` that FaberSEP Spec does not manage
- **WHEN:** The developer upgrades FaberSEP Spec
- **THEN:** The independent skill entry and its contents are unchanged.

#### Scenario AC-128: Both authors load the same PRD rules
- **GIVEN:** The published definitions for `faber-init-master-prd` and `faber-new-feature`
- **WHEN:** An author follows either skill's PRD writing instructions
- **THEN:** That skill directs the author to `rules/documentation-rules.md` for template selection, preflight, uncertainty notation, and the final PRD check.

#### Scenario AC-129: An unreadable BDD template blocks feature spec writes
- **GIVEN:** An approved feature outline, a readable PRD template, and an unreadable selected acceptance criteria template
- **WHEN:** `faber-new-feature` preflights its templates
- **THEN:** It stops before changing the feature PRD, acceptance criteria, or feature index and reports the unreadable path and recovery.

#### Scenario AC-130: Each writer follows its own local PRD template
- **GIVEN:** A repository with separate local Master PRD and feature PRD templates, each with a different custom section order
- **WHEN:** The two skills are run separately to create their respective PRDs from sufficient inputs
- **THEN:** Each generated PRD follows the section order of the repository-local template for that document type.
#### Scenario AC-131: One cohesive capability
- **GIVEN:** a repository with one implemented user-facing capability and supporting internal functions
- **WHEN:** the developer requests feature extraction
- **THEN:** the index lists exactly one new feature.

#### Scenario AC-132: No implemented capability
- **GIVEN:** a repository with only a README that describes an intended product
- **WHEN:** the developer requests feature extraction
- **THEN:** no feature documents are written.

#### Scenario AC-133: Missing required input
- **GIVEN:** a refresh explicitly targets a feature folder with a PRD and an index entry but no acceptance criteria file
- **WHEN:** the developer requests unattended refresh
- **THEN:** the feature documentation tree is byte-for-byte unchanged.

#### Scenario AC-134: Missing optional guide
- **GIVEN:** a small repository with one implemented capability, no Master PRD and all required writing inputs
- **WHEN:** the developer requests extraction
- **THEN:** the skill saves the pair using the available repository evidence.

#### Scenario AC-135: Stable refresh identity and history
- **GIVEN:** a feature pair with numbered FRs and ACs, a Review & Approval Record and a maintainer note adjacent to a requirement
- **WHEN:** the developer requests a refresh that affects that requirement
- **THEN:** the saved pair retains its folder, frontmatter identities, section order, existing FR and AC IDs, approval record and maintainer note.

#### Scenario AC-136: Intended behavior and implementation differ
- **GIVEN:** an approved requirement for a default output order and an implementation that uses a different order
- **WHEN:** the developer requests a refresh of that feature
- **THEN:** the refreshed PRD records an implementation gap identifying both orders and cites where the current order was checked.

#### Scenario AC-137: Substantive refresh enters review
- **GIVEN:** a `verified` pair with an index entry and changed implementation evidence that affects both documents
- **WHEN:** the developer refreshes the pair
- **THEN:** the changed pair and its index entry show `in_review`.

#### Scenario AC-138: Wording correction keeps approval
- **GIVEN:** a `verified` pair whose implementation still matches the documented behavior and whose PRD has a typo
- **WHEN:** the developer requests a refresh limited to correcting that typo
- **THEN:** the changed PRD remains `verified`.

#### Scenario AC-139: Resume uses the original folder
- **GIVEN:** an interrupted extraction saved the PRD for a clearly identified feature but stopped before saving its acceptance criteria
- **WHEN:** the developer resumes that extraction
- **THEN:** the feature is completed under its original number and slug.

#### Scenario AC-140: Client accessibility separates static lint from runtime journey checks
- **GIVEN:** a client component with static accessibility lint rules in configuration and no automated runtime accessibility tests
- **WHEN:** `faber-init-arch` documents `ARC-61` for that component
- **THEN:** the `ARC-61` row records the static lint check with its configuration path and explicitly marks runtime or journey accessibility verification as `Partial` with a `GAP-XX` or `None` with checked locations rather than claiming full accessibility coverage.

#### Scenario AC-141: Testing strategy records per-component levels and harnesses without prescribing tools or coverage
- **GIVEN:** a multi-component repository with a client and a background worker using different test runners and no configured coverage threshold
- **WHEN:** `faber-init-arch` documents `ARC-62`
- **THEN:** each applicable component records its evidenced test levels, existing tools, and UI or background-job test harness setup (and any missing level as `None` or `GAP-XX`) without prescribing a test framework or coverage percentage.

#### Scenario AC-142: Quality gates distinguish merge, release, and unverifiable external gates
- **GIVEN:** a repository whose CI workflow runs unit tests on pull requests and end-to-end tests only on release, while branch protection is configured outside the repository
- **WHEN:** `faber-init-arch` documents `ARC-63`
- **THEN:** the `ARC-63` row separates PR/merge gates from release gates with workflow paths and records the unobservable branch protection as `GAP-XX` with where to verify it.

#### Scenario AC-143: Distinct test levels and gates have separate command rows
- **GIVEN:** a component defines separate unit, integration, and end-to-end test commands in its manifest or task runner
- **WHEN:** `faber-init-arch` populates `Build, Run & Test` (`ARC-66`)
- **THEN:** each distinct test command has its own row with the component, operation name, command, repository-relative working directory, defining file, and underlying tool (or `None` / `GAP-XX` when absent or external-only).
