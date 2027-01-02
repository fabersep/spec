---
id: project.architecture
type: architecture
status: draft # draft | in_review | verified | stale | deprecated
last_updated: <YYYY-MM-DD>
---

# <Project Name> — Architecture Guide

> [Each concern row: the components it covers after the concern name (or `All components`), then a status (`Implemented`, `Partial`, `None`, `GAP-XX`, `Planned`), the pattern or library, repository paths (for `None`, the places checked), and, only if the evidence shows one, the rule with its authority and source. A `None` or `GAP-XX` row without a rule says `Local info`: no verified rule. Rows marked `N/A` move to the Not Applicable Concerns table; an empty category keeps its heading and points there.]

## 1. System Context & Purpose

> [The system, its users and the external systems around it.]

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-01` | System purpose & context | | | | |

## 2. Architecture Style & Layering

> [The layers, their dependency direction and what enforces it.]

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-02` | Architecture style | | | | |
| `ARC-03` | Layers & dependency direction | | | | |
| `ARC-04` | Repository structure & workspace | | | | |
| `ARC-05` | Languages, runtimes & frameworks | | | | |

## 3. Rules for New Code

> [About ten to twenty one-line `Explicit requirement` and `Scoped default` rules (exclude `Local info`), fewer when fewer qualify, each with its authority first and a link to its concern row through an anchor for that ID and component, such as `#arc-49-api`.]

- [Rule with a link to its concern row]

## 4. Runtime Components & Deployment

> [The deployed system and how its components communicate.]

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-06` | Runtime components | | [Runtime Components](#runtime-components) | | |
| `ARC-07` | Process model & startup | | | | |
| `ARC-08` | Deployment & hosting | | | | |
| `ARC-09` | Environments | | | | |
| `ARC-10` | CDN & static delivery | | | | |
| `ARC-11` | CI/CD & release | | | | |

### Runtime Components

> [One row per component deployed or operated on its own. Link large components to their documents under `docs/architecture/`. Keep this table and cross-component flows in the main guide.]

| Component | Kind | Entry Point | How It Starts | Storage | Stack |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Component] | [Kind] | [Path] | [Command or host, startup modes and coordination] | [Storage or `None`] | [Framework, ORM or driver, state management or DI] |

## 5. Code Organization & Conventions

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-12` | Module boundaries | | [Module Boundaries](#module-boundaries) | | |
| `ARC-13` | Code placement & change recipes | | | | |
| `ARC-14` | Naming conventions | | | | |
| `ARC-15` | Coding rules & enforcement | | | | |
| `ARC-16` | Dependency injection & composition | | | | |
| `ARC-17` | Shared helpers & utilities | | | | |
| `ARC-18` | Generated code | | | | |
| `ARC-61` | UI system & accessibility | | | | |
| `ARC-67` | Dependency & supply-chain policy | | | | |

### Module Boundaries

| Module / Directory | Responsibility | Allowed Dependencies | Notes |
| :--- | :--- | :--- | :--- |
| [Module or path] | [Responsibility] | [Internal or external modules] | [Constraints or entry points] |

## 6. Request & Execution Pipeline

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-19` | Request lifecycle | | | | |
| `ARC-20` | Input validation | | | | |
| `ARC-21` | Error handling | | | | |
| `ARC-22` | API style & serialization | | | | |
| `ARC-23` | Real-time communication | | | | |

### Core Data & Execution Flows

> [At least one end-to-end flow per component and the main cross-component flows, with exact file names.]

- [Flow showing the trigger, steps, data and outcome]

## 7. Data & State

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-24` | Persistence | | | | |
| `ARC-25` | Data access pattern | | | | |
| `ARC-26` | Schema & migrations | | | | |
| `ARC-27` | Transactions & consistency | | | | |
| `ARC-28` | Concurrency & locking | | | | |
| `ARC-29` | Caching | | | | |
| `ARC-30` | File & blob storage | | | | |
| `ARC-31` | Client-side state & offline | | | | |
| `ARC-32` | Search | | | | |
| `ARC-33` | Data lifecycle & privacy | | | | |

## 8. Integrations & Async Work

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-34` | External services | | | | |
| `ARC-35` | Resilience of outbound calls | | | | |
| `ARC-36` | Messaging & queues | | | | |
| `ARC-37` | Events | | | | |
| `ARC-38` | Scheduling | | | | |
| `ARC-39` | Webhooks | | | | |
| `ARC-40` | Idempotency | | | | |
| `ARC-41` | Notifications | | | | |
| `ARC-42` | Payments | | | | |

## 9. Public Interfaces, Contracts & Versioning

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-43` | Public interfaces | | [Public Interfaces](#public-interfaces) | | |
| `ARC-44` | Contract source & documentation | | | | |
| `ARC-45` | Versioning & compatibility | | | | |

### Public Interfaces

> [Everything users or other tools rely on: CLI, MCP, exports, HTTP and event contracts, storage formats.]

| Component | Interface | Contract | Where |
| :--- | :--- | :--- | :--- |
| [Component] | [Interface name and kind] | [Inputs, outputs and compatibility details] | [Defining repository path] |

## 10. Operational Concerns

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-46` | Configuration | | | | |
| `ARC-47` | Secrets management | | | | |
| `ARC-48` | Feature flags | | | | |
| `ARC-49` | Logging | | | | |
| `ARC-50` | Monitoring & metrics | | | | |
| `ARC-51` | Tracing | | | | |
| `ARC-52` | Error reporting | | | | |
| `ARC-53` | Health checks | | | | |
| `ARC-54` | Authentication & identity | | | | |
| `ARC-55` | Authorization | | | | |
| `ARC-56` | Web & transport security | | | | |
| `ARC-57` | Multi-tenancy | | | | |
| `ARC-58` | Internationalization & localization | | | | |
| `ARC-59` | Date, time & time zones | | | | |
| `ARC-60` | Audit trail | | | | |
| `ARC-68` | Cryptography & data protection | | | | |

## 11. Quality, Testing & Build

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ARC-62` | Testing strategy | | | | |
| `ARC-63` | Quality gates | | | | |
| `ARC-64` | Performance & scalability | | | | |
| `ARC-65` | Availability & recovery | | | | |
| `ARC-66` | Build, run & test commands | | [Build, Run & Test](#build-run--test) | | |

### Build, Run & Test

> [Verified commands, one component and operation per row, and one row per distinct test level or gate command. Use a repository-relative working directory (`.` for the repository root). For a shared command write `see <Component>/<Operation>` and leave the other cells blank.]

| Component | Operation | Command | Working Directory | Defined In | Tool |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Component] | [Install / Build / Start / Test] | [Command] | [Directory] | [Defining file] | [Runner or build tool] |

## 12. Invariants, Decisions & Technical Debt

### Architectural Invariants

- [Invariant the system must preserve]

### Anti-Patterns

- [Prohibited practice and reason]

### Decision Records

> [Optional. One linked ADR from `docs/decisions/` per line, in number order.]

- [ADR number, title, status and link]

### Technical Debt & Open Architectural Questions

- [Debt item or GAP-XX with what is missing and where to verify it]

[See Coding Standard Exceptions](#coding-standard-exceptions).

## Coding Standard Exceptions

> [Optional. Intentional exceptions to `faber-standards` rules, with gitignore-style globs from the repository root.]

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| [Rule ID] | [Scope glob] | [Reason for the exception] |

## Further Concerns

> [Use this section only when a repository-local template has no place for some concerns; otherwise omit it.]

| ID | Concern | Status | Approach | Where | Rule for New Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Catalog ID] | [Concern] | | | | |

## Not Applicable Concerns

> [One reason per row; name the components or use `All`.]

| ID | Concern | Components | Reason |
| :--- | :--- | :--- | :--- |
| [Catalog ID] | [Concern] | [Components or All] | [One-line reason] |

## Review & Approval Record

> [**Optional:** delete this section if the project does not record reviews for this document. One row per event, appended, never rewritten. Kinds, outcomes and rules: `rules/documentation-rules.md` §6.]

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
