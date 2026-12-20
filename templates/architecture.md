---
id: project.architecture
type: architecture
status: draft # draft | in_review | verified | stale | deprecated
last_updated: <YYYY-MM-DD>
---

# <Project Name> — Architecture Guide

> [Describe the system from repository evidence or an agreed greenfield design. Fill the catalog rows and scope them by component. Use `None` with places checked, `GAP-XX` with missing evidence, and `Planned` only for agreed greenfield approaches. Move `N/A` concerns to the Not Applicable Concerns table. Keep any resulting empty category heading and point to that table.]

## 1. System Context & Purpose

> [Describe the system, its users and the external systems it interacts with. Add a C4 context diagram if helpful.]

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-01` | System purpose & context [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |

## 2. Architecture Style & Layering

> [Describe the layers, their dependency direction and its enforcement. Add diagrams or supporting detail beneath the concern table.]

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-02` | Architecture style [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-03` | Layers & dependency direction [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-04` | Repository structure & workspace [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-05` | Languages, runtimes & frameworks [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |

## 3. Rules for New Code

> [List around ten to twenty key `Explicit requirement` and `Scoped default` rules as one-line items (exclude `Local info`). Start each item with its authority prefix (`Explicit requirement` or `Scoped default`) and link it to its concern ID and component scope using the matching row anchor.]

- [Rule with a link to its concern row]

## 4. Runtime Components & Deployment

> [Describe the deployed system and how components communicate. Add a C4 container diagram if helpful.]

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-06` | Runtime components [Component scope] | [Status] | [Runtime Components](#runtime-components) | [Checked locations for None] | [Rule and evidence, if any] |
| `ARC-07` | Process model & startup [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-08` | Deployment & hosting [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-09` | Environments [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-10` | CDN & static delivery [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-11` | CI/CD & release [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |

### Runtime Components

> [Use one row per independently deployed or operated component. Link large components to their detail documents under `docs/architecture/`. Keep this table and cross-component flows in the main guide.]

| Component | Kind | Entry Point | How It Starts | Storage | Stack |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Component] | [Component kind] | [Repository path] | [Command or host, startup modes and coordination] | [Storage or None with places checked] | [Framework, ORM or driver, state management or dependency injection as applicable] |

## 5. Code Organization & Conventions

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-12` | Module boundaries [Component scope] | [Status] | [Module Boundaries](#module-boundaries) | [Checked locations for None] | [Rule and evidence, if any] |
| `ARC-13` | Code placement & change recipes [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-14` | Naming conventions [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-15` | Coding rules & enforcement [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-16` | Dependency injection & composition [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-17` | Shared helpers & utilities [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-18` | Generated code [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-61` | UI system & accessibility [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-67` | Dependency & supply-chain policy [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |

### Module Boundaries

| Module / Directory | Responsibility | Allowed Dependencies | Notes |
| :--- | :--- | :--- | :--- |
| [Module or path] | [Responsibility] | [Internal or external modules] | [Constraints or entry points] |

## 6. Request & Execution Pipeline

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-19` | Request lifecycle [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-20` | Input validation [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-21` | Error handling [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-22` | API style & serialization [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-23` | Real-time communication [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |

### Core Data & Execution Flows

> [Trace at least one end-to-end flow per runtime component and the main cross-component flows. Cite exact module and file names from source. Keep cross-component flows here when splitting the guide.]

- [Flow showing the trigger, steps, data and outcome]

## 7. Data & State

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-24` | Persistence [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-25` | Data access pattern [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-26` | Schema & migrations [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-27` | Transactions & consistency [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-28` | Concurrency & locking [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-29` | Caching [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-30` | File & blob storage [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-31` | Client-side state & offline [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-32` | Search [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-33` | Data lifecycle & privacy [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |

## 8. Integrations & Async Work

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-34` | External services [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-35` | Resilience of outbound calls [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-36` | Messaging & queues [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-37` | Events [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-38` | Scheduling [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-39` | Webhooks [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-40` | Idempotency [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-41` | Notifications [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-42` | Payments [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |

## 9. Public Interfaces, Contracts & Versioning

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-43` | Public interfaces [Component scope] | [Status] | [Public Interfaces](#public-interfaces) | [Checked locations for None] | [Rule and evidence, if any] |
| `ARC-44` | Contract source & documentation [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-45` | Versioning & compatibility [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |

### Public Interfaces

> [Cover the surfaces users or other tools rely on, including CLI commands and flags, MCP tools, resources and prompts, programmatic exports, HTTP and event contracts, and storage or artifact formats where applicable.]

| Component | Interface | Contract | Where |
| :--- | :--- | :--- | :--- |
| [Component] | [Interface name and kind] | [Inputs, outputs and compatibility details] | [Defining repository path] |

## 10. Operational Concerns

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-46` | Configuration [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-47` | Secrets management [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-48` | Feature flags [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-49` | Logging [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-50` | Monitoring & metrics [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-51` | Tracing [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-52` | Error reporting [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-53` | Health checks [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-54` | Authentication & identity [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-55` | Authorization [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-56` | Web & transport security [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-57` | Multi-tenancy [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-58` | Internationalization & localization [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-59` | Date, time & time zones [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-60` | Audit trail [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-68` | Cryptography & data protection [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |

## 11. Quality, Testing & Build

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-62` | Testing strategy [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-63` | Quality gates [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-64` | Performance & scalability [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-65` | Availability & recovery [Component scope] | [Status] | [Pattern, library or mechanism] | [Repository paths or checked locations] | [Rule and evidence, if any] |
| `ARC-66` | Build, run & test commands [Component scope] | [Status] | [Build, Run & Test](#build-run--test) | [Checked locations for None] | [Rule and evidence, if any] |

### Build, Run & Test

> [Use verified commands with one component and operation per row. Record one row per distinct test level or gate command (for example unit, integration, end-to-end, accessibility, lint, or typecheck) rather than collapsing them into a single `Test` row. Record the underlying tool, repository-relative working directory (`.` for the repository root), and defining file. For a shared command, use `see <Component>/<Operation>` with the target row's exact names and leave the working directory, defining file and tool blank. If a command is absent or inapplicable, use `None` with places checked, `GAP-XX` when CI-only or external and not runnable locally, or `N/A` with a one-line reason.]

| Component | Operation | Command | Working Directory | Defined In | Tool |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Component] | [Install / Build / Start / Test] | [Command] | [Directory] | [Defining file] | [Runner or build tool] |

## 12. Invariants, Decisions & Technical Debt

### Architectural Invariants

- [Invariant the system must preserve]

### Anti-Patterns

- [Prohibited practice and reason]

### Decision Records

> [Optional. List one linked ADR from `docs/decisions/` per line in number order. Omit this subsection until the first ADR exists.]

- [ADR number, title, status and link]

### Technical Debt & Open Architectural Questions

- [Debt item or GAP-XX with what is missing and where to verify it]

[See Coding Standard Exceptions](#coding-standard-exceptions).

## Coding Standard Exceptions

> [Optional. List intentional, scoped exceptions to `faber-standards` rules. Use gitignore-style globs relative to the repository root. Omit this section if there are no exceptions.]

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| [Rule ID] | [Scope glob] | [Reason for the exception] |

## Further Concerns

> [Use this section only when a repository-local template has no place for some catalog concerns. Omit it from guides based on the shipped template.]

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Catalog ID] | [Concern and component scope] | [Status] | [Approach] | [Repository paths or checked locations] | [Rule and evidence, if any] |

## Not Applicable Concerns

> [Group inapplicable concerns here by catalog ID. Name the components or use `All`, with one reason per row.]

| ID | Concern | Components | Reason |
| :--- | :--- | :--- | :--- |
| [Catalog ID] | [Concern] | [Components or All] | [One-line reason] |

## Review & Approval Record

> [**Optional:** delete this section if the project does not record reviews for this document; the discussion gate applies only to feature specs. One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.]

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
