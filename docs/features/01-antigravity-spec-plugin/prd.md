---
id: feature.antigravity-spec-plugin.prd
type: prd
feature: antigravity-spec-plugin
status: draft
last_updated: 2026-12-19
---

# Antigravity Spec Plugin — Product Requirements Document (PRD)

> **Purpose:** Defines the `faber-spec` Antigravity plugin bundle (first shipped in `v0.1.0`): project-agnostic documentation templates, governance rules, and the four core `faber-*` workflow skills. The installer, other tools and `faber-discuss` are feature 02. Verification scenarios live in `acceptance_criteria.md`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Antigravity Plugin Manifest (`faber-spec`)** | `v0.1.0` | `P0 (Must Have)` | Developer using Antigravity | `Implemented` |
| **Project-Agnostic Core Templates & Rules** | `v0.1.0` | `P0 (Must Have)` | Coding Agent / Developer | `Implemented` |
| **Brownfield Docs Skills (`faber-init-arch`, `faber-init-prd`, `faber-extract-features`)** | `v0.1.0` | `P0 (Must Have)` | Maintainer of existing repo | `Implemented` |
| **Greenfield Feature Skill (`faber-new-feature`)** | `v0.1.0` | `P0 (Must Have)` | Developer adding a feature | `Implemented` |
| **Absent-concern notation and fixed template places (`FR-05`)** | `v0.9` | `P0 (Must Have)` | Coding Agent / Reader of generated docs | `Implemented` |
| **Multi-component architecture coverage (`FR-06`)** | `v0.9` | `P0 (Must Have)` | Maintainer of a multi-component repo | `Implemented` |
| **Audience-ordered architecture guide (`FR-07`)** | `—` | `P0 (Must Have)` | Coding Agent / Architect or CTO / Developer | `Planned` |
| **Architecture concern catalog with fixed questions (`FR-08`)** | `—` | `P0 (Must Have)` | Coding Agent / Maintainer of existing repo | `Planned` |
| **Evidence-based rules for new code (`FR-09`)** | `—` | `P0 (Must Have)` | Coding Agent / Developer | `Planned` |
| **Main guide with linked detail documents (`FR-10`)** | `—` | `P0 (Must Have)` | Coding Agent / Maintainer of a large repo | `Planned` |
| **Reader-oriented Master PRD concerns (`FR-11`)** | `—` | `P0 (Must Have)` | Product owner / developer / reviewer | `Planned` |
| **Explicit Master PRD skill name (`FR-12`)** | `—` | `P0 (Must Have)` | Developer installing or invoking the skill | `Planned` |
| **Shared PRD authoring rules (`FR-13`)** | `—` | `P0 (Must Have)` | Agent drafting a Master PRD or feature PRD | `Planned` |

---

## 2. Problem Statement & Value

### 2.1 Problem
Developers using Antigravity need a repeatable way to produce Master PRDs, architecture guides, and BDD feature specs without copying template directories into every repository or manually prompting the agent with long instructions.

### 2.2 Expected Outcome
Installing `faber-spec` once makes four `faber-*` skills available across every repository, producing consistent, evidence-grounded `docs/` with zero template clutter in target repos and zero full rulebook/template content injected into unrelated turns (only the short default-on pins block of `06-pins` `FR-11`, or zero pins with `--pins none`).

---

## 3. Explicit Non-Goals

- **NG-01:** Claude Code plugin manifest and MCP server packaging (tracked as subsequent features).
- **NG-02:** Automated spec linter CLI (deferred to `v0.2`).
- **NG-03:** The architecture guide describes the system as it is. It does not grade the architecture, recommend a redesign or act as a security audit; a weakness the agent notices goes to the Technical Debt list in section 12 as a debt item, not into a concern's status.
- **NG-04:** Benchmark keys and scoring built on the concern catalog (`FR-08`) belong to feature 08 and change there, not in this feature.

---

## 4. Functional Requirements

### FR-01: Valid Antigravity Plugin Bundle
- The repository root must act directly as a valid Antigravity plugin with `plugin.json` using only supported top-level fields (`name: "faber-spec"`, `displayName`, `description`, `version`, `author`, `homepage`, `repository`, `suggestedPrompts`).
- All bundled skills must be prefixed with `faber-` to prevent name collisions.

### FR-02: Zero Idle Token Overhead & Zero Target-Repo Pollution
- Core documentation rules and templates must be loaded on demand when a `faber-*` skill runs, not injected as full rulebooks or templates into unrelated turns (the short conditional default-on pins block is governed by `06-pins` `FR-11`; `--pins none` keeps zero pins).
- Running any `faber-*` skill must write only generated documentation under the target repository's `docs/` directory and never copy template or plugin files into the target repository.
- When loading a document template, the writing skills (`faber-init-arch`, `faber-init-master-prd`, `faber-extract-features`, `faber-new-feature`, and `faber-discuss`) must check repo-local `docs/templates/<name>.md` first before falling back to relative plugin paths (`../../templates/<name>.md`) and `~/.faber/spec/templates/<name>.md` (preserving existing plugin and fallback paths).
- The zero-unresolved-placeholders invariant in `rules/documentation-rules.md` forbids bracketed placeholder tokens (`<...>`, `{{...}}`, `[TODO]`, `[TBD]`), unbracketed template instruction prose, and template example rows (rows marked as examples in the template or matching template example text verbatim) in finished documents. Inline code spans that document path, CLI, or grammar notation (such as `<repo-slug>`, `<NN>`, `<name>`) are explicitly exempt.
- Templates show every example value as a bracketed placeholder (for example a feature PRD's target release is `<release>`), never as a literal value a writer could keep. A finished document must not contain a template example value copied verbatim unless the repository gives evidence for it; the benchmark document checker takes the example values from the template version the skill was given and flags one only when the fixture repository has no evidence for it.

### FR-03: Brownfield Architecture & Master PRD Synthesis
- `faber-init-arch` must inspect the codebase (using Atlas MCP automatically when available, or direct file inspection otherwise) and write `docs/architecture.md` grounded in verified code reality.
- `faber-init-master-prd` must synthesize `docs/master-prd.md` aligned with codebase reality and architecture, recording unknowns as `GAP-XX` rather than guessing.
- Both `faber-init-arch` and `faber-init-master-prd` must separate creating a new document (`status: draft`) from refreshing an existing document: on refresh, update only the sections that changed and set `last_updated` to today; using the `rules/documentation-rules.md` §6 behavior-change test as the minor/substantive threshold, preserve the current `status` on minor wording or date fixes, move an already-`verified` or `stale` document to `in_review` on substantive refreshes whose meaning changes, keep `draft` or `in_review` as-is, and never reset an existing document back to `draft`. `rules/documentation-rules.md` §4 must state that owner approval (or merging the refresh pull request) returns an `in_review` `docs/architecture.md` or `docs/master-prd.md` to `verified`.

### FR-04: Feature Extraction & New Feature Specification
- `faber-extract-features` must identify cohesive features in an existing codebase and generate `docs/features/README.md` plus `prd.md` and `acceptance_criteria.md` per feature, continuing sequential `<NN>` numbering from the higher of existing `docs/features/README.md` entries and existing feature folders without renumbering. When more than 6 **new** slices are discovered or slice boundaries are ambiguous, it must stop and present the proposed numbered feature list for owner confirmation before writing feature folders (unless the user explicitly requested full unattended extraction); with 6 or fewer clear new slices, or when full extraction was requested, it proceeds directly.
- Default extraction adds only previously undocumented brownfield capabilities. Start from public entry points and tests in the requested scope, then follow relevant component boundaries in larger repositories. A small repository may yield a single feature. With no implemented capability, report the lack of evidence and write no feature specs.
- Before writing, confirm that the requested repository or scope and its relevant implementation evidence are readable. For new specs, require the documentation rules and both selected templates. For refresh, require the rules and both existing documents for every explicitly selected feature. If a required input is missing or unreadable, report its path and how to restore or select it and write nothing. Use available Master PRD Non-Goals, Principles and Checked Concerns and the architecture guide for context. Report missing optional context and continue with direct inspection when Atlas is unavailable.
- An explicit refresh updates existing feature pairs in place. Preserve folder numbers, frontmatter identity, section order, existing FR/AC IDs, the Review & Approval Record and human notes. Keep intended behavior visible when code differs and record the implementation gap with evidence. Scope conflicts between code paths to the affected paths. Updating documentation must never implicitly choose a new product behavior or retire a requirement. Update `last_updated` on each changed document. Preserve status for minor edits and move `verified` or `stale` documents to `in_review` on substantive refresh. Keep other existing statuses and reflect the pair's review state in the index.
- Check the saved pair for traceability and evidence before listing new work as complete in the index. On a controlled stop, identify completed pairs and what still needs checking (`pending-recheck`). On resume, re-read the current files and complete or recheck the original pair in its existing folder before creating another. An unattended request bypasses only the extraction scope confirmation. It cannot supply missing evidence or settle consequential unapproved behavior.
- `faber-new-feature` acts as a writer, not an explorer: it writes only after the feature has been talked through in plain chat and the owner explicitly asks to write the spec (otherwise it stops and returns to the conversation), confirms a concise outline (around 10 lines: FR titles, non-goals, flow, assumptions, open questions) before creating or editing files, and then generates `prd.md` and atomic `GIVEN / WHEN / THEN` `acceptance_criteria.md` with `FR-XX` to `AC-XX` traceability and zero internal code identifiers. *(Exemption: `faber-discuss` Phase 2 is exempt from the Step 3 gap check and outline hard stop when Phase 1 ends with zero `OWNER` items; see `02-cli-installer-and-cross-model-discuss` `FR-04`.)*
- While talking a feature through and before confirming the Step 3 outline, `faber-new-feature` scales discovery to the feature's actual size: it assumes a small, simple feature by default aligned with `docs/master-prd.md` and `docs/architecture.md` when present (working from conversation alone when absent, without scanning the repository and reading a specific touched file only when an open question cannot be settled without it), asks a few high-impact questions incrementally matching the user's technical level with recommended defaults, and runs an internal scale-appropriate gap check before the Step 3 outline (even when invoked late in a conversation). After gap-check answers, it moves directly to the Step 3 outline without a second write request. Minor, reversible defaults go under **Assumptions** in the outline and into PRD requirements/constraints when confirmed, whereas money/billing, data deletion or retention, access/permission changes, and adding or dropping capabilities beyond what was discussed are never carried as **Assumptions**; unresolved questions become `OQ-XX` rows in **Open Questions & Dependencies**, and skipped gap-check dimensions are not recorded as `N/A` rows unless explicitly discussed.
- `faber-new-feature` must also support a "Change an existing spec" branch: the same talk-first and outline confirmation gates apply; edit only the changed items, preserve existing requirement/scenario IDs and the Review & Approval Record, mark removed items deprecated rather than silently deleting them (`rules/documentation-rules.md` §2.6), move a `verified` spec to `in_review` on behavior changes (keeping `draft` or `in_review` as-is), and hand off to `faber-discuss` (`phase=spec`) scoped to the changed items and what they touch (`rules/documentation-rules.md` §6).
- Scenario Coverage Matrix statuses in `acceptance_criteria.md` must follow a closed status set (`Pending`, `Verified`, `Failed`, and `Deprecated` for retired scenarios) with explicit evidence rules across `faber-new-feature` and `faber-extract-features`: `Pending` is the default; `Verified` requires named evidence recorded in the matrix (`Evidence` column or inline in the status/scenario: a test name or recorded manual run — `faber-extract-features` may mark a scenario `Verified` only when it names the covering test, and for new features the implementation pull request sets it); `Failed` is used only when an observed run failed. Only rows a skill adds or changes use the closed set; untouched legacy rows keep their status. `Verified` additionally requires full coverage, checked by reading the evidence without running it: the named test's setup and action match the scenario's `GIVEN` and `WHEN`, and its assertions cover every `THEN` outcome; a recorded manual run must show the `GIVEN` state it started from, the `WHEN` action taken and that every `THEN` outcome passed (a recorded failed outcome gives `Failed`, not `Verified`). Partial or unclear evidence leaves the scenario `Pending` with the note `partial: <test>`.
- After writing `acceptance_criteria.md`, `faber-extract-features` and `faber-new-feature` run a self-check: every scenario verifies one independently observable outcome, and a scenario with more is split before the skill finishes; after a split, each new scenario's requirement link and evidence are checked again.
- For every extracted capability, `faber-extract-features` writes as Target Release, in this order: the version the repository ties to that capability (a tag, changelog entry or manifest history), else `Shipped` when the repository shows it is shipped, else `—`; the current package version alone is not evidence, and it never invents a release.
- The feature BDD template contains no writer-guidance section: the authoring rules live only in `rules/documentation-rules.md` §2 (items 3–4), and the template's sections are numbered without it. A newly written document follows the template the skill chose (a repository-local template first); an updated document keeps its own existing structure and numbering.
- For extracted scenarios, cite the repository-relative test file and exact test name as separate code spans in the matrix Evidence cell, with no line numbers. Before setting `Verified`, quote a covering assertion for every `THEN` outcome as a working check; keep those quotes out of the shipped document. Default to `Pending` when any outcome cannot be matched.

### FR-05: One notation for absent concerns
- `rules/documentation-rules.md` defines one notation for a concern the documentation must cover but the code does not show: `None` means the concern is relevant to this project but not present in the code, followed by the parts of the repository that were checked; `N/A` means it does not apply to this project archetype, followed by a one-line reason; `GAP-XX` means the evidence was not enough to decide. Earlier conflicting wording (`UNKNOWN`, `N/A` only) is replaced by this rule.
- The concerns to check are the template's fixed concern rows plus the concerns directly implied by the documented scope, interfaces or dependencies; the skill does not invent a list beyond those.
- In a greenfield draft there is no code, so the absence of code is never evidence: absent capabilities there are design choices and go to non-goals or decisions.
- `faber-init-arch`, `faber-init-master-prd` and `faber-extract-features` restate this rule in their own steps and apply it to every concern in scope, instead of leaving an absent concern unmentioned or only in prose.
- Each document template has a fixed place for the mark, separate from delivery status: the architecture guide's concern rows (`FR-07`, `FR-08`; earlier the cross-cutting concerns table and infrastructure checklist), and a short "Checked Concerns" table (concern, mark, evidence or reason) under the scope section of the Master PRD and the feature PRD templates. The table is required when the document is generated from code; `faber-new-feature` may write it as `None`. Delivery status columns never take `None`.
- In brownfield Master PRDs, record explicit README or FAQ limitations as numbered Non-Goals marked `None`, with the source and where any related implementation was checked. Keep future plans and unclear limitations distinct from confirmed absences.
- The architecture template includes a fixed infrastructure checklist covering persistence, blob/object storage, brokers/queues, scheduling, payments, identity and telemetry. Each applicable absence is stated explicitly with checked locations or the reason. From `FR-08` on, these entries are concerns of the architecture concern catalog (`ARC-24`, `ARC-30`, `ARC-36`, `ARC-38`, `ARC-42`, `ARC-54`, `ARC-50`/`ARC-51`), and the catalog is the fixed concern list for the architecture guide.

### FR-06: Multi-component architecture coverage
- `faber-init-arch` first lists every component that is deployed or operated on its own (for example a server, web client, mobile app, background worker or machine-learning service); shared libraries appear under module boundaries, and helper scripts are not components.
- It then covers each component: its entry point, how it starts, its stack (framework, ORM or driver, and state management or dependency injection where relevant), storage, commands and at least one traced flow. Verify startup modes and coordination such as flags, locks, child processes and worker types against source.
- The architecture template has a "Build, Run & Test" section with the verified commands to install, build, start and test each component. Each command records its underlying tool, repository-relative working directory (`.` for the root), and defining file. Each row names one component and operation. When a component defines distinct test levels or gate commands (for example unit, integration, end-to-end, accessibility, lint, or typecheck), record one row per distinct command rather than collapsing them into a single `Test` row. An operation that shares another row’s command uses `see <Component>/<Operation>` in its Command cell; a component without such a command is marked `None` (with where it was checked), `GAP-XX` (when CI-only or external and not runnable locally), or `N/A` (`FR-05`).
- The skill works in explicit stages (list components, cover each, write, then self-check against a short checklist) so that an average model can follow it.
- The canonical guide remains `docs/architecture.md`. With more than four runtime components, it may be a concise index with one linked file per component under `docs/architecture/`. Keep runtime and command tables and cross-component flows in the index; component files can hold startup, storage and flow details. From `FR-10` on, the split rules of `FR-10` apply and also cover large components and large categories.

### FR-07: Audience-ordered architecture guide
- The architecture guide serves three readers, and the template orders its sections for them:
  1. **Coding agents and models** read it before changing code. They need to know where things are, how things are done here and which helpers and conventions to reuse, so that new code follows the existing system (for example, it uses the project's logging helper instead of writing to the console).
  2. **Architects and CTOs** read it to understand the whole system first: purpose and context, architecture style, layers and dependency direction, runtime components and deployment, and the main quality trade-offs.
  3. **Developers** read it to place their work: module boundaries, request and data flows, commands, tests and the conventions for new code.
- The template's sections, in this order (names may be adapted, order and content may not):
  1. **System Context & Purpose** — what the system does, for whom, which external actors and systems it talks to (C4 level 1).
  2. **Architecture Style & Layering** — the style or styles in use, the layers, the allowed dependency direction, how the direction is enforced, and known deviations.
  3. **Rules for New Code** — a short quick reference for agents and developers (`FR-09`).
  4. **Runtime Components & Deployment** — the Runtime Components table of `FR-06`, process model, deployment, environments, CDN and static delivery, CI/CD (C4 level 2).
  5. **Code Organization & Conventions** — Module Boundaries, code placement and change recipes, naming, coding rules, dependency injection, shared helpers, generated code, UI system, dependency policy (C4 level 3).
  6. **Request & Execution Pipeline** — request lifecycle, validation, error handling, API style and real-time channels.
  7. **Data & State** — persistence, data access, schema and migrations, transactions, locking, caching, file storage, client state, search, data lifecycle.
  8. **Integrations & Async Work** — external services, resilience, queues, events, scheduling, webhooks, idempotency, notifications, payments.
  9. **Public Interfaces, Contracts & Versioning** — the existing Public Interfaces content, contract sources and versioning.
  10. **Operational Concerns** — configuration, secrets, feature flags, logging, monitoring, tracing, error reporting, health checks, security, cryptography, tenancy, i18n, time, audit.
  11. **Quality, Testing & Build** — testing strategy, quality gates, performance and availability, and the Build, Run & Test table of `FR-06`.
  12. **Invariants, Decisions & Technical Debt** — the existing invariants and anti-patterns, Coding Standard Exceptions, Decision Records and `GAP-XX` items.
  - After section 12, the optional **Review & Approval Record** of the current template stays, with the same rules (`rules/documentation-rules.md` §6).
- Core data and execution flows (`FR-06`) are a subsection of section 6 (**Core Data & Execution Flows**), or live in the detail documents of a split guide (`FR-10`).
- Each of sections 1–2 and 4–11 holds the concern rows of its category from the concern catalog (`FR-08`, §4.1). A concern row has the columns **ID**, **Concern**, **Status** (`Implemented`, `Partial`, `None`, `N/A` or `GAP-XX`, `FR-05`; in a greenfield draft also `Planned`, `FR-08`), **Approach** (pattern, library or mechanism), **Where** (repository-relative paths, helper or class names) and **Rule for New Code** (`FR-09`). Free text under a row is allowed where a table cell is too small (for example a layering diagram or a request pipeline sequence).
- Concerns marked `N/A` do not appear in their category sections. They are grouped in one **Not Applicable Concerns** table at the end of the document, after section 12 and before the optional Review & Approval Record, with the columns **ID**, **Concern**, **Components** (the components it does not apply to, or `All`) and **Reason** (one line each). Every `N/A` concern keeps its catalog ID there, so no concern is skipped; a category whose concerns are all `N/A` keeps its section heading with one line pointing to that table. A detail document of `FR-10` puts its own `N/A` rows in the same kind of table at its end.
- Four concerns already have their own table: Runtime Components (`ARC-06`), Module Boundaries (`ARC-12`), Public Interfaces (`ARC-43`) and Build, Run & Test (`ARC-66`). Their concern row gives only the status and the Rule for New Code and points to that table; the table is not repeated in the row.
- Applicability per component: evidence comes first. A component gets a normal row for a concern when repository evidence (code, configuration, infrastructure definitions or documentation, `FR-08`) shows it, or in a greenfield draft when the owner agreed on it (`Planned`), even when its kind is outside the concern's **Applies to** in the catalog (for example a mobile app that exports metrics). A component whose kind is outside **Applies to** and that has no such evidence or agreement is `N/A` for that concern (for example health checks for a mobile app). A component whose kind is inside **Applies to** is never `N/A` for that concern: it gets `Implemented`, `Partial`, `None` or `GAP-XX`, or in a greenfield draft `Planned` or `GAP-XX`.
- Component scope of a concern row: when every component the concern applies to has the same status, approach and Rule for New Code, the guide has one row whose Concern cell names those components (or says `All components`). When any of these differ (for example two components share a logging helper but only one has an explicit redaction rule), the guide has one row per component, with the component named in the Concern cell. When the concern applies to some components and not to others, the applicable components get rows and the Not Applicable Concerns table lists the concern with the components it does not apply to.
- Mapping of the current template: System Overview & Runtime Topology goes to sections 1 and 4; Module Boundaries to section 5; Core Data & Execution Flows to section 6; Public Interfaces & Contracts (CLI, MCP tools, resources and prompts, programmatic API, HTTP and event contracts, storage formats) to section 9 (`ARC-43`); Build, Run & Test to section 11; the Cross-Cutting Concerns rows to `ARC-21` (errors), `ARC-46` (configuration), `ARC-29` (caching and incrementality), `ARC-54`–`ARC-56` and `ARC-68` (security and privacy), `ARC-49`–`ARC-52` (logging and diagnostics) and `ARC-62` (testing); the Infrastructure Checklist rows to the concerns named in `FR-05`; Architectural Invariants, Coding Standard Exceptions, Decision Records and Technical Debt to section 12.
- A repository-local template (`FR-02`) still decides the layout. When it has no place for some catalog concerns, the skill writes their rows in a **Further Concerns** section before the Not Applicable Concerns table, so every catalog concern is still answered; it does not change the local template file.

### FR-08: Architecture concern catalog with fixed questions
- The plugin ships one concern catalog file (`rules/architecture-concerns.md`) that `faber-init-arch` loads on demand together with the template (`FR-02`). For every concern it gives a stable ID (`ARC-NN`), the category (template section), the questions the guide must answer, where to look in a repository, and the archetypes it applies to. §4.1 below is the normative content; the shipped file matches it.
- The template carries one row per catalog concern, so the finished guide answers every catalog concern; none may be skipped or left only in prose. A concern that does not apply to the project archetype is `N/A` with a one-line reason and moves to the Not Applicable Concerns table (`FR-07`); a concern that applies but that the repository shows no implementation of, after its code, configuration, infrastructure definitions and documentation were checked, is `None` with the places checked (a concern implemented only through configuration, such as a health check defined in a deployment manifest, is `Implemented` with that file as evidence); a concern whose evidence is not enough is `GAP-XX` (`FR-05`).
- If the concern catalog cannot be read, the skill stops before writing, tells the developer which file is missing, and does not report a finished guide.
- Questions are answered from repository evidence only (source, configuration, infrastructure-as-code, scripts and documentation in the repository). Facts that usually live outside the repository, such as the hosting account, branch protection settings, backup schedules or disaster recovery plans, are `GAP-XX` naming where they would be found, never `None` and never guessed.
- When part of a concern is verified in the repository and part is not (for example a restore script exists but the recovery plan is kept elsewhere), the row states the verified part with its evidence, its status is `Partial`, and the unverified part is named with a `GAP-XX` reference in the Approach cell. A weakness the skill can see in the code is not a concern status: it goes to Technical Debt in section 12 (`NG-03`).
- In a greenfield draft (`FR-05`), a concern row's status is `Planned` with the approach agreed with the owner (its Where cell holds the planned location or `—`), `N/A` with a reason, or `GAP-XX` when it is not decided yet; it never states `None`. `Planned` is used only in greenfield drafts and is replaced by an evidence-based status once code exists. A Rule for New Code is written only when the owner agreed on it, and says so.
- When `faber-init-arch` refreshes a guide written before `FR-07` and the chosen template is the shipped one, it moves the existing content into the new section order and adds the missing concern rows. When a repository-local template is chosen (`FR-02`), the refreshed guide keeps that template's layout and adds the missing concern rows in the Further Concerns section (`FR-07`). Either way this is a substantive refresh (`FR-03`): a `verified` or `stale` guide moves to `in_review`.
- `faber-init-arch` works through the catalog category by category after it has listed the runtime components (`FR-06`): for each concern it answers the questions from evidence, using the catalog's "where to look" hints, and records the row before moving on.
- Before finishing, the skill runs a self-check: it lists every catalog ID that has no row (or no row for a component the concern applies to) and fills those rows before it stops. It also checks each row by its type: an `Implemented` or `Partial` row names at least one repository path; a `None` row names the places checked; a `GAP-XX` row names what is missing; a `Planned` row names the owner's agreed decision; a table-backed row (`ARC-06`, `ARC-12`, `ARC-43`, `ARC-66`) marked `Implemented` or `Partial` meets the path check through its table: it points to a table whose entries for each component the row names carry the repository paths, while such a row marked `None` for a component (for example public interfaces of an internal worker) names the places checked; every `N/A` entry has a reason; every concern has exactly one disposition for each component; and that every link to a detail document or table resolves. A row that fails is fixed or turned into `GAP-XX` with the reason.
- The skill writes the guide category by category, so a run that ends abruptly leaves the categories already written, and the next run's self-check finds the missing rows. A refresh that will change meaning sets the status required by `FR-03` (`verified` or `stale` to `in_review`) with its first saved change, and keeps an open item in section 12 listing the categories not yet rechecked, removing each category as it is rechecked and the item when all are done. The next run rechecks every category that item lists, even when old rows exist for it. When the skill sees that it cannot finish the catalog (for example its budget is nearly used), it stops in a controlled way and still saves the guide. An unchecked concern without an earlier row gets a `GAP-XX` row marked "not checked"; an unchecked concern that already has a row (in the main guide or a detail document) keeps that row and any content a person added, and the open item in section 12 lists it as awaiting recheck, so each concern keeps exactly one disposition. A new guide stays `status: draft`; a refreshed guide follows `FR-03` (a `verified` or `stale` guide moves to `in_review`, never back to `draft`). The final summary of a controlled stop names the checked IDs, the IDs filled during the self-check and the unchecked categories and IDs, and never reports such a guide as complete.
- The implementation updates `rules/documentation-rules.md` in the same change: §2 item 1 names the architecture guide's concern rows as the fixed place for the mark, and §3 describes `docs/architecture/` as the folder for the detail documents of `FR-10`.
- Catalog IDs are stable: a retired concern keeps its ID and is marked deprecated (`rules/documentation-rules.md` §2.6); a new concern takes the next free ID.
- The questions are guidance for the writer, not text for the finished guide: the guide holds the answers, never the questions or the "where to look" hints (`FR-02` placeholder invariant).
- Verification concerns (`ARC-61`, `ARC-62`, `ARC-63`, `ARC-66`) capture per-component evidence without prescribing any test framework or coverage percentage: `ARC-61` separates static accessibility lint from runtime or interactive journey accessibility verification (automated or recorded manual) for client components and marks absent runtime checks `None` (checked locations) or `Partial` with `GAP-XX`; `ARC-62` records each applicable component's evidenced test levels, existing tools, and UI or background-job test harness setup (such as isolated persistence, test doubles, or clock control) and surfaces missing levels as `None` or `GAP-XX`; `ARC-63` separates PR/merge gates, release/deploy gates, and advisory or manual checks evidenced in the repository, records external or unobservable gates (such as branch protection, external CI, staging-only suites, or external QA sign-off) as `GAP-XX`, and records coverage thresholds only when evidenced in repository configuration. (The normative catalog rows in §4.1 and `rules/architecture-concerns.md` are updated together at implementation so `AC-58` stays synchronized.)

### FR-09: Evidence-based rules for new code
- The **Rule for New Code** cell of a concern row states, in one sentence, what new code in this repository must do for that concern, naming the helper, base class, module or command to use and, where the code shows a common wrong alternative, what not to use (for example: "Log through `LogHelper` (`src/common/log.ts`); do not call `console.log`").
- A rule is written only when the repository gives evidence for it, in this order of precedence:
  1. **Explicit rule** — lint or formatter configuration, architecture test, contribution or agent instruction file, or code comment. It gives the rule even when some code breaks it; the row is then `Partial` and names where the code deviates.
  2. **Observed convention** — without an explicit rule, a convention gives a rule only when a search across the component finds no counter-example. The row names one exemplar file and how consistency was checked (for example which search found no direct console calls); one exemplar alone is never enough.
  The skill never invents a rule the code does not follow.
- When the code is inconsistent (for example most modules use a logging helper but some write to the console), the row is `Partial` and the Approach cell names the dominant way and where the other way remains. Without an explicit rule, the Rule for New Code cell says there is no single convention and names the dominant way only as information, not as a rule.
- Section 3 **Rules for New Code** lists the most important of these rules (around ten to twenty) as one-line items, each linking to its concern row by catalog ID and component scope (for example `ARC-49 (server)`), with each concern row carrying a matching anchor, so that an agent can read them before its first edit.
- Code placement and change recipes (`ARC-13`) name, for the common kinds of change in the repository (for example a new endpoint, page, background job, database entity or test), the folders and files to touch and one existing exemplar to follow.
- Generated code (`ARC-18`) names its source of truth and the regeneration command defined in the repository, and states that generated files are not edited by hand. When no regeneration command is defined in the repository, the row says so with a `GAP-XX`.

### FR-10: Main guide with linked detail documents
- `docs/architecture.md` is always the main guide and the entry point: every reader and agent starts there, and it alone must be enough to find any other architecture document. Loading it in routine work stays cheap, so large detail moves out of it.
- The skill moves a part of the guide into its own detail document under `docs/architecture/` when that part is large. Two kinds of split are allowed, and both may be used in one repository:
  1. **Component documents** — one per large runtime component or sub-project (for example `docs/architecture/api.md`, `docs/architecture/admin.md`, `docs/architecture/mobile.md`). The FR-06 rule of more than four components is no longer required: a repository with an admin panel, an API and a mobile app may split by component when their details would make the main guide long.
  2. **Topic documents** — one per large category of the concern catalog (for example `docs/architecture/data.md` when persistence, schema, migrations, transactions and caching take much space).
- A part is large when its content would take more than about 150 lines, or when the main guide would otherwise grow beyond about 500 lines; these are defaults the skill applies, not hard limits, and the skill states in its final summary which parts it split and why.
- For each split part, the main guide keeps a short summary of three to five key facts (for a component: kind, entry point, stack, storage, how it starts; for a topic: the main approach and the most important rule for new code) and a link to the detail document. For a split part, the full concern rows live only in the detail document; the main guide's summary lists the catalog IDs that document covers, next to the link.
- The main guide always keeps, in full: System Context & Purpose, Architecture Style & Layering, Rules for New Code, the Runtime Components table, the Build, Run & Test table, cross-component flows, and Invariants, Decisions & Technical Debt. This rule wins over the row placement rule below: Architecture Style & Layering rows of every component, including a component with its own document, stay in the main guide.
- Each concern row lives in exactly one document. A row that belongs to one component goes to that component's document when there is one; a topic document holds only rows shared by several components or by components without their own document. The main guide's summary for each detail document lists the IDs it holds, so every row can be found from the main guide.
- On refresh, the skill updates detail documents like the main guide (`FR-03`: only changed sections, same status rules) and keeps content a person added. When a row moves to another document, every link to it is updated. The skill never deletes a detail document: when one is no longer needed, it says so in its final summary and leaves the decision to the developer.
- Every detail document starts with a link back to the main guide, uses the same concern row columns and catalog IDs (`FR-07`, `FR-08`), and covers only its component or topic; nothing is written twice in full in two documents.
- The self-check of `FR-08` runs over the main guide and its detail documents together: every catalog concern has a row in one of them, for every component it applies to.

### FR-11: Reader-Oriented Master PRD Concerns

- Use a small on-demand catalog of fixed product questions. Start with the problem, primary users and core outcome, then describe journeys, capabilities and boundaries, then success evidence and open gaps. On a new draft using the shipped template this order guides reading. Preserve the section order of a repository-local template or an existing document during refresh. Keep the authoring options and catalog outside the target repository.
- Scale evidence gathering to the product. Inspect the entry points, README and available architecture or feature docs first. Deepen only for a relevant reader question with a concrete signal, such as accounts, payments, data lifecycle, or incompatible behaviors across components. Report conflicting evidence and checked locations. Keep observed capabilities, explicit plans, confirmed non-goals and unknowns distinguishable with the existing Master PRD statuses and Checked Concerns notation.
- Preflight required inputs before any write. If the explicitly selected template or refresh target cannot be read, or all template lookup locations fail, name the missing path and recovery. An absent optional guide or Atlas MCP does not stop an otherwise grounded brownfield run. Use direct inspection and identify context gaps. When resuming interrupted work, recheck affected sections against current evidence and preserve existing user-authored content.
- Preserve greenfield's prior conversation and outline approval, repo-local template precedence, and refresh status lifecycle. Explicit instructions can narrow scope and supply decisions. Missing evidence stays visible when an unattended brownfield run proceeds.
- Accept relevant upstream evidence from the architecture guide and feature specs, and accept agreed product decisions from prior conversation. Use direct inspection when Atlas is absent. An unattended brownfield request can proceed with the available evidence and explicit gaps. Greenfield writing still requires owner confirmation of the outline.

| Reader concern | Fixed question |
| :--- | :--- |
| Problem and audience | Who uses the product, for which problem, and what concrete outcome do they get? |
| Journeys and recovery | How do users reach first value, complete the core task and recover from a common failure? |
| Capabilities and boundaries | Which capabilities are present, planned or out of scope, and what establishes each? |
| Access, data and external dependencies | Which limits affect the user or maintainer when an account, protected data or external provider is involved? |
| Success and unknowns | Which observable outcomes demonstrate value, and which remaining questions lack evidence or a decision? |

### FR-12: Explicit Master PRD Skill Name

- Publish `faber-init-master-prd` as the sole skill for creating or refreshing `docs/master-prd.md`. Remove `faber-init-prd` from skill discovery and current invocation examples. Ship no compatibility alias for the retired name.
- On upgrade, replace the retired skill in FaberSEP-managed standalone and plugin installs. Remove only entries identified as managed by FaberSEP Spec. Preserve independently installed entries and project documents.

### FR-13: Shared PRD Authoring Rules

- `faber-init-master-prd` and `faber-new-feature` must load `rules/documentation-rules.md` on demand and apply the same PRD authoring rules for template resolution and preflight, recording uncertainty, and the final check for template placeholders, instruction prose, and example rows. Keep the common instructions in that rule file. Each skill names its own required templates and its own output and evidence rules.
- Resolve templates in the order of `FR-02`. When the selected template is unreadable or no template is available, stop before writing and report the path or paths checked and how to proceed. `faber-new-feature` applies this preflight to both the PRD and acceptance criteria templates before writing either file or the feature index.
- Record unverified product claims as gaps and agreed exclusions as non-goals. Preserve the Master PRD's evidence and status rules from `FR-11` and the feature PRD's open-question, decision, and FR-to-AC rules from `FR-04`.

### 4.1 Architecture Concern Catalog

> Normative content of `rules/architecture-concerns.md` (`FR-08`). **Applies to:** `All`, or the archetypes or component kinds the concern applies to; for other archetypes the concern is `N/A` with a one-line reason unless repository evidence or an agreed greenfield design shows it (`FR-07`). Every concern also gets a **Rule for New Code** where the evidence supports one (`FR-09`).

#### Category A — System Context & Architecture Style (template sections 1–2; `ARC-01` in section 1, the others in section 2)

| ID | Concern | Questions the guide must answer | Where to look | Applies to |
| :--- | :--- | :--- | :--- | :--- |
| `ARC-01` | System purpose & context | What does the system do and for whom? Which users, external systems and devices interact with it, and over which channels? | README, docs, compose and deployment files, environment variables naming external URLs | All |
| `ARC-02` | Architecture style | Which style or styles does each component follow (layered, hexagonal / ports and adapters, onion / clean, MVC / MVVM, modular monolith, microservices, serverless, event-driven, pipeline, plugin, library)? What evidence shows it? Is the style mixed across components? | Top-level and module folder names (`domain`, `application`, `infrastructure`, `adapters`, `ports`, `controllers`, `services`, `repositories`), framework module system, DI wiring | All |
| `ARC-03` | Layers & dependency direction | Which layers exist, what may depend on what, and in which direction? Is the direction enforced (lint boundary rules, dependency-cruiser, architecture tests, workspace tags, package boundaries)? Where is it violated? | Import graph, lint configuration, architecture tests, workspace manifests | All |
| `ARC-04` | Repository structure & workspace | Is it a single package or a monorepo? Which workspace tool, which package groups, which shared packages? | Root manifests, workspace files (`pnpm-workspace.yaml`, `nx.json`, `turbo.json`, `go.work`, Cargo workspace, solution files) | All |
| `ARC-05` | Languages, runtimes & frameworks | Which languages, runtime versions and main frameworks does each component use, and where are the versions pinned? | Manifests, lock files, version files (`.nvmrc`, `.tool-versions`, `mise.toml`, `global.json`), Dockerfiles | All |

#### Category B — Runtime & Deployment (template section 4)

| ID | Concern | Questions the guide must answer | Where to look | Applies to |
| :--- | :--- | :--- | :--- | :--- |
| `ARC-06` | Runtime components | Which components are deployed or operated on their own, with entry point, start, storage and stack (`FR-06`)? | Workspace manifests, app folders, container and compose files, CI jobs | All |
| `ARC-07` | Process model & startup | Which startup modes, flags, worker types, child processes, threads and locks exist? How does the process shut down gracefully? | Entry points, start scripts, worker files, signal handlers | Server, worker, service, CLI |
| `ARC-08` | Deployment & hosting | How is each component packaged and deployed (images, compose, Kubernetes or Helm, Terraform, serverless configuration, app stores)? Which hosting target does the repository configure? (A hosting account not described in the repository is `GAP-XX`.) | Dockerfiles, compose, `k8s/`, `helm/`, `terraform/`, platform configuration, release workflows | All deployed components |
| `ARC-09` | Environments | Which environments exist (local, test, staging, production)? How do they differ, and how is a local development environment started? | Environment files and examples, compose overrides, CI environments, configuration per environment | All |
| `ARC-10` | CDN & static delivery | How are static assets built and served (CDN, static hosting, served by the server)? (Cache lifetimes and headers belong to `ARC-29`.) | Web build configuration, server static middleware, hosting and CDN configuration | Web clients, servers serving assets |
| `ARC-11` | CI/CD & release | Which pipelines run on change and release, and what do they build and publish? How is a release rolled back? (Version numbers and compatibility belong to `ARC-45`.) | `.github/workflows`, other CI files, release configuration, changelog tooling | All |

#### Category C — Code Organization & Conventions (template section 5)

| ID | Concern | Questions the guide must answer | Where to look | Applies to |
| :--- | :--- | :--- | :--- | :--- |
| `ARC-12` | Module boundaries | Which modules exist, what is each responsible for, and which dependencies are allowed (`FR-06`)? | Source folders, module files, package manifests | All |
| `ARC-13` | Code placement & change recipes | Where does each common kind of new code go (endpoint, page, job, entity, migration, test), which files change together, and which existing file is the exemplar? | Recent feature folders, a complete existing vertical slice | All |
| `ARC-14` | Naming conventions | How are files, folders, types, functions, variables, database tables and columns, routes, environment variables and events named (casing, suffixes such as `.service.ts`)? | Lint naming rules, majority patterns in source, schema files | All |
| `ARC-15` | Coding rules & enforcement | Which linters, formatters, type strictness, pre-commit hooks, commit conventions, code owners and contribution or agent instruction files apply? | Lint and formatter configuration, `tsconfig`, hook configuration, `CONTRIBUTING.md`, `AGENTS.md`, `CLAUDE.md`, `CODEOWNERS` | All |
| `ARC-16` | Dependency injection & composition | Is there a DI container or manual wiring? Where is the composition root, and how is a new service registered? | Framework module files, container setup, entry points | All with services |
| `ARC-17` | Shared helpers & utilities | Which shared helpers must new code reuse (logging, HTTP client, dates, result or error types, ID generation)? | `common/`, `shared/`, `utils/`, `lib/` folders, widely imported modules | All |
| `ARC-18` | Generated code | Which code is generated (SDKs, API clients, ORM types, protobuf), from which source of truth, by which command? Which files must not be edited by hand? | Generator configuration, scripts, folders named `generated` or `gen`, headers saying "do not edit" | All |
| `ARC-61` | UI system & accessibility | Which component library or design system, styling approach and accessibility checks does each client use? | UI component folders, style configuration, accessibility lint rules or tests | Web, mobile and desktop clients |
| `ARC-67` | Dependency & supply-chain policy | How are dependencies added, pinned and updated (lock files, update bots, zero-dependency rules)? Are vulnerability or license checks run? | Lock files, manifests, update bot configuration, audit steps in CI, contribution rules | All |

#### Category D — Request & Execution Pipeline (template section 6)

| ID | Concern | Questions the guide must answer | Where to look | Applies to |
| :--- | :--- | :--- | :--- | :--- |
| `ARC-19` | Request lifecycle | In which order does a request or command pass through middleware, guards, interceptors, pipes, filters and handlers until the response? | Server bootstrap, middleware registration, framework module files | Servers, services, CLIs |
| `ARC-20` | Input validation | Where and how is input validated (DTO validation, schema libraries, framework pipes)? At the boundary or in the domain? What does a validation failure return? | DTOs, schema files, validation pipes or middleware | All with external input |
| `ARC-21` | Error handling | Is there a global exception handler? Which error types or codes exist? How are errors mapped to responses or exit codes, and what is the error response shape? How do clients handle errors (error boundaries, interceptors)? Are there process-level crash handlers? | Exception filters, error middleware, error classes, client error boundaries, `process.on` handlers | All |
| `ARC-22` | API style & serialization | Is the API REST, GraphQL, gRPC or RPC? How are DTOs mapped, dates and IDs serialized, lists paginated, filtered and sorted? | Controllers, resolvers, proto files, DTO mappers | Servers, services |
| `ARC-23` | Real-time communication | Are WebSockets, server-sent events or other live in-app channels used? With which library, channels and events? (Device push notifications belong to `ARC-41`.) | Gateway files, socket setup, client subscriptions | All with live updates |

#### Category E — Data & State (template section 7)

| ID | Concern | Questions the guide must answer | Where to look | Applies to |
| :--- | :--- | :--- | :--- | :--- |
| `ARC-24` | Persistence | Which data stores does each component use (engine and version), and for what? | Compose services, connection setup, drivers in manifests | All |
| `ARC-25` | Data access pattern | ORM, query builder or raw SQL? Repository or DAO layer? Where do queries live, and where must a new query go? | Repository folders, ORM configuration, query files | All with persistence |
| `ARC-26` | Schema & migrations | Where is the schema defined? Which migration tool is used, and how is a migration created and applied? Are there seeds? | Schema folders, migration folders, ORM configuration, scripts | All with persistence |
| `ARC-27` | Transactions & consistency | Where do transactions start and end? Is there a unit of work, an isolation level, optimistic locking, an outbox or another cross-store consistency mechanism? | Transaction helpers, repository code, decorators | All with persistence |
| `ARC-28` | Concurrency & locking | Which locks (advisory, distributed, mutex) or other race-condition protections exist, and where? | Lock helpers, database advisory locks, queue concurrency settings | Servers, workers |
| `ARC-29` | Caching | Which caching layers exist (in-memory, Redis or similar, HTTP cache, CDN, client cache)? What are the keys, lifetimes and invalidation rules? Is work done incrementally (only changed inputs are processed again), and how is that tracked? | Cache modules, cache libraries in manifests, HTTP cache headers, client query caches | All |
| `ARC-30` | File & blob storage | Where are files and binary objects stored (local file system, S3-compatible or other object storage)? How do uploads and downloads flow, and what are the paths and size limits? | Storage repositories or adapters, upload handlers, compose volumes | All handling files |
| `ARC-31` | Client-side state & offline | Which state management, local storage, offline support and sync does each client use? | Stores, providers, local databases, sync services | Web, mobile and desktop clients |
| `ARC-32` | Search | Is there full-text, vector or external search? Which engine, and how is the index kept up to date? | Search modules, database extensions, search services in compose | All |
| `ARC-33` | Data lifecycle & privacy | How is personal data handled, and is data classified by sensitivity? Are there retention, deletion, export or anonymization rules? | Deletion jobs, retention settings, privacy documentation | All storing user data |

#### Category F — Integrations & Async Work (template section 8)

| ID | Concern | Questions the guide must answer | Where to look | Applies to |
| :--- | :--- | :--- | :--- | :--- |
| `ARC-34` | External services | Which third-party APIs and services are used (for example maps, AI models, analytics)? Through an SDK or HTTP? (Email and push, identity providers, file storage and payments have their own concerns: `ARC-41`, `ARC-54`, `ARC-30`, `ARC-42`; list them here only by name and link.) Where does the client code live, and how are credentials supplied? | SDK dependencies, HTTP client modules, environment variables with external URLs or keys | All |
| `ARC-35` | Resilience of outbound calls | Which timeouts, retries, backoff, circuit breakers and fallbacks apply to calls to other services? (Retries of queued jobs belong to `ARC-36`.) | HTTP client setup, retry helpers, queue retry options | All with outbound calls |
| `ARC-36` | Messaging & queues | Which broker and queues exist? Which job types, producers and consumers? How are retries and dead letters handled? | Queue modules, job processors, broker services in compose | All |
| `ARC-37` | Events | Are there internal or domain events, or an event bus? Which events exist, and who handles them? | Event emitters, event handler decorators, event name enums | All |
| `ARC-38` | Scheduling | Which scheduled or periodic jobs exist? Where are they defined, and with which scheduler? | Cron decorators, scheduler configuration, platform cron files | All |
| `ARC-39` | Webhooks | Does the system receive or send webhooks? How are signatures verified and deliveries retried? | Webhook controllers, signing helpers, delivery jobs | All with HTTP integrations |
| `ARC-40` | Idempotency | How are repeated requests, job runs, webhook deliveries or payments made safe (idempotency keys, deduplication, unique constraints)? | Idempotency middleware, unique keys, job IDs | All with retries or external callbacks |
| `ARC-41` | Notifications | Which email, push or SMS channels exist, through which providers and templates? | Notification services, provider SDKs, template folders | All |
| `ARC-42` | Payments | Is there payment collection or processing, and through which provider? | Payment SDKs, checkout or billing modules, webhook handlers | All |

#### Category G — Public Interfaces, Contracts & Versioning (template section 9)

| ID | Concern | Questions the guide must answer | Where to look | Applies to |
| :--- | :--- | :--- | :--- | :--- |
| `ARC-43` | Public interfaces | Which CLI commands and flags, MCP tools, resources and prompts, programmatic exports, HTTP or event contracts and storage or artifact formats do users and other tools rely on? | CLI definitions, routes, exports, MCP registration, file format code | All |
| `ARC-44` | Contract source & documentation | Where is each contract defined (OpenAPI, GraphQL schema, protobuf, JSON Schema)? Is it written by hand or generated, and which is the source of truth? | Spec files, generator configuration, documentation sites | All with public interfaces |
| `ARC-45` | Versioning & compatibility | How are APIs versioned (path, header, none)? How are packages and apps versioned and released? How are schema versions and client compatibility (for example a minimum mobile app version) handled? | Route prefixes, version headers, release configuration, compatibility checks | All |

#### Category H — Operational Concerns (template section 10)

| ID | Concern | Questions the guide must answer | Where to look | Applies to |
| :--- | :--- | :--- | :--- | :--- |
| `ARC-46` | Configuration | Where does configuration come from (environment, files, flags, remote configuration)? Where is it loaded, typed and validated at startup, and what are the defaults? How must new code read configuration? | Configuration modules, environment examples, settings classes | All |
| `ARC-47` | Secrets management | Where do secrets come from (environment, secret files, vault, platform secrets)? How are they kept out of the repository? | Environment examples, secret mounts, ignore files, deployment configuration | All |
| `ARC-48` | Feature flags | Is there a feature flag system (library, service, configuration)? Where are flags evaluated and how are they named? Does the repository document how flags are removed? | Flag libraries, configuration keys, flag checks in code | All |
| `ARC-49` | Logging | Which logging library or helper is used? Are logs structured, with which levels and context fields (request or correlation ID)? Where do logs go, and are sensitive values redacted? How must new code log? | Logger modules and helpers, logging libraries in manifests, console usage | All |
| `ARC-50` | Monitoring & metrics | Which metrics are collected, with which library and exporter (Prometheus, OpenTelemetry, vendor agent)? Are there dashboards or alerts in the repository? | Telemetry modules, metrics endpoints, monitoring configuration | Servers, workers, services |
| `ARC-51` | Tracing | Is there distributed tracing? How are trace and correlation IDs created and propagated across components? | Tracing setup, middleware adding IDs, OpenTelemetry configuration | Servers, workers, services |
| `ARC-52` | Error reporting | Is there crash or error reporting (Sentry or similar), and in which components? | Reporting SDKs, initialization code | All |
| `ARC-53` | Health checks | Which health, liveness and readiness checks exist, and what do they check? | Health endpoints, container health checks, probes | Servers, workers, services |
| `ARC-54` | Authentication & identity | How are users and machines authenticated (sessions, tokens, OAuth or OIDC, API keys)? Which identity provider? Where is authentication enforced? | Auth guards and middleware, identity provider configuration, login flows | All with users or remote callers |
| `ARC-55` | Authorization | Which model decides access (roles, permissions, ownership, attributes)? Where is it checked, and how is a new endpoint or action protected? | Permission enums, guards, policy modules | All with users or remote callers |
| `ARC-56` | Web & transport security | Which trust boundaries exist (public internet, internal network, third parties), and which CORS, CSP, CSRF, TLS, security header and rate limiting settings guard them? How is output escaped or input sanitized? | Server bootstrap, security middleware, web server and proxy configuration | Servers, web clients |
| `ARC-57` | Multi-tenancy | Does the system serve several tenants or organizations? How is their data isolated? | Tenant IDs in schema, scoping middleware | All storing user data |
| `ARC-58` | Internationalization & localization | Which i18n library, translation files and locale handling exist? How is a new text added? | Translation folders, i18n setup | All with user-facing text |
| `ARC-59` | Date, time & time zones | Which time source and library are used? Are times stored in UTC? Is there a clock abstraction for tests? | Date helpers, clock services, schema column types | All |
| `ARC-60` | Audit trail | Are user and system actions recorded for later review (who did what and when)? Where? | Audit tables, activity logs, event history | All with user actions |
| `ARC-68` | Cryptography & data protection | Which hashing, signing and encryption are used (passwords, tokens, data at rest and in transit)? Through which library, and where are keys kept? | Crypto libraries in manifests, hashing helpers, encryption configuration, key mounts | All storing secrets or user data |

#### Category I — Quality, Testing & Build (template section 11)

| ID | Concern | Questions the guide must answer | Where to look | Applies to |
| :--- | :--- | :--- | :--- | :--- |
| `ARC-62` | Testing strategy | Which test levels exist (unit, integration, end-to-end, contract)? With which frameworks, locations and naming? How are fixtures, factories, mocks and test databases set up? How must a test for new code be written? | Test folders, test configuration, fixtures and factories, test helpers | All |
| `ARC-63` | Quality gates | Which checks must pass before merge or release (lint, type check, tests, coverage thresholds, security scans)? | CI workflows, coverage configuration; branch protection lives outside the repository (`GAP-XX` when it cannot be seen) | All |
| `ARC-64` | Performance & scalability | Which limits, batch sizes, pagination caps, concurrency settings or scaling mechanisms exist? Which known bottlenecks or service level objectives are documented? | Configuration defaults, queue concurrency, scaling configuration, performance tests | All |
| `ARC-65` | Availability & recovery | Which backup, restore, graceful degradation and disaster recovery mechanisms does the repository define (jobs, scripts, configuration, documentation)? Plans kept outside the repository are `GAP-XX`. | Backup jobs and scripts, restore documentation, retry and fallback code | All deployed components |
| `ARC-66` | Build, run & test commands | Which verified install, build, start and test commands does each component have (`FR-06`)? | Manifests, task runners, Makefiles, CI files | All |

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Developer installs faber-spec plugin"] --> B["Opens any repository in Antigravity"]
    B --> C{"Existing codebase or new feature?"}
    C -->|Existing codebase| D["Run faber-init-arch -> faber-init-master-prd -> faber-extract-features"]
    C -->|New feature| E["Talk through feature in chat -> confirm outline -> write spec"]
    D --> F["Verified docs/ created in target repo"]
    E --> F
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Atlas MCP not installed** | Skills fall back cleanly to direct repository inspection without error. |
| **Target repo already has `docs/architecture.md`, `docs/master-prd.md`, or `docs/features/`** | `faber-init-arch` and `faber-init-master-prd` update only changed sections, preserve `status` on minor wording/date fixes, move `verified` to `in_review` on substantive refreshes (never `draft`); `faber-extract-features` skips duplicating existing feature folders and continues `<NN>` numbering. |
| **Empty / greenfield repository** | `faber-init-arch` and `faber-init-master-prd` stop to talk through the design in plain chat first and confirm a short outline before drafting instead of using a fixed questionnaire or hallucinating a codebase. |
| **Small single-package library** | Every catalog concern is still answered; concerns that do not apply to a library (for example deployment, authentication or real-time channels) are grouped in the Not Applicable Concerns table at the end with a one-line reason each, so the category sections stay short without skipping a concern. |
| **Concern handled differently by components** | One row per component for that concern (`FR-07`), for example server logging through a helper and mobile logging through a different library. |
| **Inconsistent convention in the code** | The row is `Partial` and names the dominant way and where the other way remains. Only an explicit rule gives a Rule for New Code; without one, the rule cell says there is no single convention and the dominant way is information only (`FR-09`). |
| **Guide too long for one file** | Large components or categories move to detail documents under `docs/architecture/`; the main guide keeps a three-to-five-fact summary and a link for each, and the sections `FR-10` lists in full (`FR-10`). |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Whether to add a square SVG logo for Antigravity UI cards | Visual polish | `Open` |
| **OQ-02** | Whether the architecture guide needs a length budget, or whether splitting is enough for large repositories | Reading cost for agents | `Resolved` — main guide plus linked component and topic detail documents with short summaries (`FR-10`) |
| **OQ-03** | Whether to pilot a small fixed-question catalog for the Master PRD | Consistent product coverage and reading cost | `Open` — `FR-11` proposes a focused product pilot with its own evidence check. Consider a broader catalog after observing the pilot. |
| **OQ-04** | Where `N/A` concerns go in a guide where many concerns do not apply | Reading cost for small repositories | `Resolved` — one Not Applicable Concerns table at the end of each document (`FR-07`) |
| **OQ-05** | Feature 08 must move its architecture benchmark keys and absence checks from the earlier infrastructure checklist to catalog IDs, and define the success measures for the new format, before the next architecture benchmark run (`NG-04`, D-1) | Benchmark validity | `Resolved` (2026-12-10): feature 08 `FR-18` defines the catalog keys, scoring and success measures |

---

## 8. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-07 | waiver | FR-04 (`faber-new-feature` talk-first entry gate and outline confirmation), greenfield edge case (`faber-init-arch`, `faber-init-prd`); AC-06, AC-07, AC-08, AC-09 | owner | none | Talk-first writer gate and outline confirmation; discussion waived by the owner | private |
| 2026-12-07 | approval | FR-04 (`faber-new-feature` talk-first entry gate and outline confirmation), greenfield edge case (`faber-init-arch`, `faber-init-prd`); AC-06, AC-07, AC-08, AC-09 | Gemini 4 Neon (medium) | none | Approved by the owner | private |
| 2026-12-07 | discussion | §2.2, FR-02 (repo-local `docs/templates/` precedence, wider placeholder invariant with grammar code-span exemption), FR-03 (existing-doc refresh status lifecycle), FR-04 (`faber-extract-features` >6 new slices stop & `<NN>` continuation, `faber-new-feature` existing-spec change branch, closed BDD matrix status rules with evidence, cross-reference to `faber-discuss` Phase 2 exemption), §6 existing-docs row; AC-10..AC-23 | Gemini 4 Neon (medium) | Claude Opus | done | private |
| 2026-12-07 | approval | items of the 2026-12-07 discussion row | Gemini 4 Neon (medium) | none | Approved by the owner | private |
| 2026-12-08 | discussion | FR-02 (template example values), FR-04 (release precedence, BDD template without guidance, full-coverage `Verified`, post-write scenario self-check), FR-05, FR-06, scope matrix rows; AC-24..AC-49 | claude-opus-5-5 | codex gpt-6.2-sol (medium) | budget | private |
| 2026-12-08 | approval | items of the 2026-12-08 discussion row | claude-opus-5-5 | none | Approved by the owner | private |
| 2026-12-08 | waiver | items of the 2026-12-08 discussion row (FR-02, FR-04, FR-05, FR-06, scope matrix rows; AC-24..AC-49) | owner | none | Discussion ended on budget; the owner waives further discussion for the whole discussed scope after the cross-model pull request review | private |
| 2026-12-08 | approval | items of the 2026-12-08 discussion and waiver rows | claude-opus-5-5 | none | Approved by the owner | private |
| 2026-12-09 | discussion | FR-04–FR-06; AC-34, AC-35, AC-50–AC-53 | Gemini 4 Neon (medium) | Claude Opus (medium) | done | private |
| 2026-12-09 | approval | items of the 2026-12-09 discussion row | Gemini 4 Neon (medium) | none | Approved by the owner | private |
| 2026-12-10 | discussion | §1 scope matrix rows (FR-07–FR-10), NG-03, NG-04, FR-05 (last two bullets), FR-06 (last bullet), FR-07–FR-10, §4.1 concern catalog, §6 edge-case rows, OQ-02, OQ-03; AC-25, AC-51, AC-54–AC-82 | claude-opus-5-5 (high) | gemini-4-neon-medium | done | private |
| 2026-12-10 | discussion | §1 scope matrix rows (FR-07–FR-10), NG-03, NG-04, FR-05 (last two bullets), FR-06 (last bullet), FR-07–FR-10, §4.1 concern catalog, §6 edge-case rows, OQ-02–OQ-05; AC-25, AC-51, AC-54–AC-115 (except the 'None' definition in FR-08 and the controlled-stop row rule in FR-08, AC-116, AC-117, changed after the last answered round) | claude-opus-5-5 (high) | codex gpt-6.2-sol (medium) | cap | private |
| 2026-12-10 | waiver | items of the 2026-12-10 codex discussion row left out of its scope ('None' definition and controlled-stop row rule in FR-08; AC-116, AC-117) | owner | none | Discussion ended on the round cap after all findings were accepted and fixed; the owner waives a further round | private |
| 2026-12-10 | approval | items of the 2026-12-10 discussion rows and the waiver row (§1 scope matrix rows, NG-03, NG-04, FR-05–FR-10, §4.1, §6 edge-case rows, OQ-02–OQ-05; AC-25, AC-51, AC-54–AC-117) | claude-opus-5-5 | none | Approved by the owner | private |
| 2026-12-12 | discussion | FR-04 (`faber-new-feature` scaled discovery, no-repo-scan limit, Step 3 internal gap check and Assumptions boundary, Step 4 mapping, `faber-discuss` Phase 2 exemption); AC-118..AC-120 | Gemini 4 Neon (medium) | agy claude-opus-5-5-medium | done | private |
| 2026-12-12 | approval | items of the 2026-12-12 discussion row (FR-04 scaled discovery and gap check; AC-118..AC-120) | Gemini 4 Neon (medium) | none | Approved by the owner | private |
| 2026-12-13 | waiver | FR-04 (brownfield extraction scope and preflight, explicit refresh, preservation, implementation gaps and resume), AC-131..AC-139 | owner | none | Owner chose to proceed directly to implementation and a focused fixture check. | private |
| 2026-12-13 | approval | Scope of the extraction and refresh waiver (FR-04 and AC-131..AC-139) | owner | none | Approved by the owner | private |
| 2026-12-13 | waiver | Master PRD rename and authoring alignment (FR-02, FR-03, FR-05 name references; FR-11–FR-13; AC-01, AC-04, AC-08–AC-11, AC-16, AC-17, AC-38, AC-45, AC-121–AC-130) | owner | none | Owner directed the team to skip spec review and proceed to testing | private |
| 2026-12-13 | approval | Scope of the 2026-12-13 waiver | owner | none | Owner approved proceeding with implementation and tests | private |
