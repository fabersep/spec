---
trigger: manual
description: Architecture concern questions and applicability for faber-init-arch.
---

# Architecture Concern Catalog

The only home of the questions that `faber-init-arch` answers. Check every category for every component; write the answers into the guide and leave the questions here. IDs are stable: a new concern takes the next free ID, a retired one is marked deprecated.

**Applies to** names the kinds of component a concern is for. For any other kind it is `N/A` with a reason, unless the repository or an agreed design shows it.

#### Category A — System Context & Architecture Style (template sections 1–2; `ARC-01` in section 1, the others in section 2)

| ID | Concern | Questions the guide must answer | Applies to |
| :--- | :--- | :--- | :--- |
| `ARC-01` | System purpose & context | What does the system do and for whom? Which users, external systems and devices interact with it, over which channels? | All |
| `ARC-02` | Architecture style | Which style or styles does each component follow (layered, hexagonal, MVC, modular monolith, event-driven, pipeline, library …), and what shows it? | All |
| `ARC-03` | Layers & dependency direction | Which layers exist and which may depend on which? Is the direction enforced, and by what? If not, what was checked? Where is it violated? | All |
| `ARC-04` | Repository structure & workspace | Single package or monorepo? Which workspace tool, package groups and shared packages? | All |
| `ARC-05` | Languages, runtimes & frameworks | Which languages, runtime versions and main frameworks does each component use, and where are the versions pinned? | All |

#### Category B — Runtime & Deployment (template section 4)

| ID | Concern | Questions the guide must answer | Applies to |
| :--- | :--- | :--- | :--- |
| `ARC-06` | Runtime components | Which components are deployed or operated on their own, with entry point, startup modes and coordination, storage, and stack (framework, ORM or driver, state management or DI)? | All |
| `ARC-07` | Process model & startup | Which startup modes, flags, worker types, child processes, threads and locks exist? How does it shut down gracefully? | Server, worker, service, CLI |
| `ARC-08` | Deployment & hosting | How is each component packaged and deployed, and to which hosting target? (An account not described in the repository is `GAP-XX`.) | All deployed components |
| `ARC-09` | Environments | Which environments exist, how do they differ, and how is the local one started? | All |
| `ARC-10` | CDN & static delivery | How are static assets built and served? (Cache lifetimes and headers: `ARC-29`.) | Web clients, servers serving assets |
| `ARC-11` | CI/CD & release | Which pipelines run on change and release, what do they build and publish, and how is a release rolled back? (Versioning: `ARC-45`.) | All |

#### Category C — Code Organization & Conventions (template section 5)

| ID | Concern | Questions the guide must answer | Applies to |
| :--- | :--- | :--- | :--- |
| `ARC-12` | Module boundaries | Which modules exist, what is each responsible for, and which dependencies are allowed? | All |
| `ARC-13` | Code placement & change recipes | Where does each common kind of new code go (endpoint, page, job, entity, migration, test), which files change together, and which existing file is the example to follow? | All |
| `ARC-14` | Naming conventions | How are files, folders, types, functions, variables, database objects, routes, environment variables and events named? | All |
| `ARC-15` | Coding rules & enforcement | Which linters, formatters, type strictness, hooks, commit conventions, code owners and contribution or agent instructions apply? | All |
| `ARC-16` | Dependency injection & composition | DI container or manual wiring? Where is the composition root, and how is a new service registered? | All with services |
| `ARC-17` | Shared helpers & utilities | Which shared helpers must new code reuse (logging, HTTP, dates, errors, IDs)? | All |
| `ARC-18` | Generated code | Which code is generated, from which source, by which command? Which files must not be edited by hand? | All |
| `ARC-61` | UI system & accessibility | Which component library or design system, styling approach and accessibility checks does each client use? Separate static lint from runtime journey checks (automated or recorded manual); when neither kind of runtime check exists, write `None` or `Partial` with `GAP-XX`. | Web, mobile and desktop clients |
| `ARC-67` | Dependency & supply-chain policy | How are dependencies added, pinned and updated? Are vulnerability or license checks run? | All |

#### Category D — Request & Execution Pipeline (template section 6)

| ID | Concern | Questions the guide must answer | Applies to |
| :--- | :--- | :--- | :--- |
| `ARC-19` | Request lifecycle | In which order does a request or command pass through middleware, guards, filters and handlers until the response? | Servers, services, CLIs |
| `ARC-20` | Input validation | Where and how is input validated, at the boundary or in the domain? What does a failure return? | All with external input |
| `ARC-21` | Error handling | Which error types or codes and which global or process-level handlers exist? How do errors map to responses or exit codes, in which shape? How do clients handle them? | All |
| `ARC-22` | API style & serialization | REST, GraphQL, gRPC or RPC? How are DTOs mapped, dates and IDs serialized, lists paginated, filtered and sorted? | Servers, services |
| `ARC-23` | Real-time communication | Which live in-app channels are used (WebSockets, server-sent events), with which library and events? (Device push: `ARC-41`.) | All with live updates |

#### Category E — Data & State (template section 7)

| ID | Concern | Questions the guide must answer | Applies to |
| :--- | :--- | :--- | :--- |
| `ARC-24` | Persistence | Which data stores does each component use (engine and version), and for what? | All |
| `ARC-25` | Data access pattern | ORM, query builder or raw SQL? Is there a repository or DAO layer? Where do queries live, and where must a new one go? | All with persistence |
| `ARC-26` | Schema & migrations | Where is the schema defined? Which migration tool is used, and how is a migration created and applied? Are there seeds? | All with persistence |
| `ARC-27` | Transactions & consistency | Where do transactions start and end? Which unit of work, isolation level, optimistic locking, outbox or other cross-store mechanism is used? | All with persistence |
| `ARC-28` | Concurrency & locking | Which locks or other protections against race conditions exist, and where? | Servers, workers |
| `ARC-29` | Caching | Which caches exist (memory, shared, HTTP, CDN, client), with which keys, lifetimes and invalidation? Is work done incrementally, and how is that tracked? | All |
| `ARC-30` | File & blob storage | Where are files and blobs stored? How do uploads and downloads flow, with which paths and size limits? | All handling files |
| `ARC-31` | Client-side state & offline | Which state management, local storage, offline support and sync does each client use? | Web, mobile and desktop clients |
| `ARC-32` | Search | Is there full-text, vector or external search? Which engine, and how does the index stay up to date? | All |
| `ARC-33` | Data lifecycle & privacy | How is personal or sensitive data classified and handled? Which retention, deletion, export or anonymization rules exist? | All storing user data |

#### Category F — Integrations & Async Work (template section 8)

| ID | Concern | Questions the guide must answer | Applies to |
| :--- | :--- | :--- | :--- |
| `ARC-34` | External services | Which third-party services are used, through an SDK or HTTP? Where is the client code, and how are credentials supplied? (Only name and link those of `ARC-30`, `ARC-41`, `ARC-42` and `ARC-54`.) | All |
| `ARC-35` | Resilience of outbound calls | Which timeouts, retries, backoff, circuit breakers and fallbacks apply to calls to other services? (Job retries: `ARC-36`.) | All with outbound calls |
| `ARC-36` | Messaging & queues | Which broker, queues, job types, producers and consumers exist? How are retries and dead letters handled? | All |
| `ARC-37` | Events | Which internal or domain events exist, over which bus, and who handles them? | All |
| `ARC-38` | Scheduling | Which scheduled or periodic jobs exist, where are they defined, and with which scheduler? | All |
| `ARC-39` | Webhooks | Which webhooks are received or sent? How are signatures verified and deliveries retried? | All with HTTP integrations |
| `ARC-40` | Idempotency | How are repeated requests, job runs, webhook deliveries or payments made safe? | All with retries or external callbacks |
| `ARC-41` | Notifications | Which email, push or SMS channels exist, through which providers and templates? | All |
| `ARC-42` | Payments | Is payment collected or processed, and through which provider? | All |

#### Category G — Public Interfaces, Contracts & Versioning (template section 9)

| ID | Concern | Questions the guide must answer | Applies to |
| :--- | :--- | :--- | :--- |
| `ARC-43` | Public interfaces | Which CLI commands and flags, MCP tools, resources and prompts, programmatic exports, HTTP or event contracts and storage or artifact formats do users and other tools rely on? | All |
| `ARC-44` | Contract source & documentation | Where is each contract defined? Is it written by hand or generated, and which is the source of truth? | All with public interfaces |
| `ARC-45` | Versioning & compatibility | How are APIs, packages, apps and schemas versioned? How is compatibility with older clients handled? | All |

#### Category H — Operational Concerns (template section 10)

| ID | Concern | Questions the guide must answer | Applies to |
| :--- | :--- | :--- | :--- |
| `ARC-46` | Configuration | Where does configuration come from, and where is it loaded, typed and validated at startup? What are the defaults? How must new code read it? | All |
| `ARC-47` | Secrets management | Where do secrets come from, and how are they kept out of the repository? | All |
| `ARC-48` | Feature flags | Is there a flag system? Where are flags evaluated, and how are they named and removed? | All |
| `ARC-49` | Logging | Which logger is used, with which structure, levels and context fields? Where do logs go, and are sensitive values redacted? How must new code log? | All |
| `ARC-50` | Monitoring & metrics | Which metrics are collected, with which library and exporter? Are dashboards or alerts in the repository? | Servers, workers, services |
| `ARC-51` | Tracing | Is there distributed tracing? How are trace and correlation IDs created and passed on? | Servers, workers, services |
| `ARC-52` | Error reporting | Is there crash or error reporting, and in which components? | All |
| `ARC-53` | Health checks | Which health, liveness and readiness checks exist, and what do they check? | Servers, workers, services |
| `ARC-54` | Authentication & identity | How are users and machines authenticated, by which identity provider, and where is it enforced? | All with users or remote callers |
| `ARC-55` | Authorization | Which model decides access (roles, permissions, ownership)? Where is it checked, and how is a new endpoint or action protected? | All with users or remote callers |
| `ARC-56` | Web & transport security | Which trust boundaries exist, and which CORS, CSP, CSRF, TLS, header and rate limit settings guard them? How is output escaped and input sanitized? | Servers, web clients |
| `ARC-57` | Multi-tenancy | Does the system serve several tenants, and how is their data isolated? | All storing user data |
| `ARC-58` | Internationalization & localization | Which i18n library, translation files and locale handling exist? How is a new text added? | All with user-facing text |
| `ARC-59` | Date, time & time zones | Which time source and library are used? Are times stored in UTC? Is there a clock abstraction for tests? | All |
| `ARC-60` | Audit trail | Are user and system actions recorded (who did what, when), and where? | All with user actions |
| `ARC-68` | Cryptography & data protection | Which hashing, signing and encryption are used, at rest and in transit, through which library? Where are keys kept? | All storing secrets or user data |

#### Category I — Quality, Testing & Build (template section 11)

| ID | Concern | Questions the guide must answer | Applies to |
| :--- | :--- | :--- | :--- |
| `ARC-62` | Testing strategy | Which test levels exist per component, with which tools, locations and naming? How are UI or job harnesses, fixtures, isolated persistence, test doubles and clock control set up? Missing levels are `None` or `GAP-XX`, without prescribing a framework or coverage percentage. | All |
| `ARC-63` | Quality gates | Which PR/merge gates, release/deploy gates and advisory or manual checks must pass? Coverage thresholds only when configured in the repository. Gates outside it (branch protection, external CI, QA sign-off) are `GAP-XX` with where to verify them. | All |
| `ARC-64` | Performance & scalability | Which limits, batch sizes, pagination caps, concurrency or scaling settings exist? Which bottlenecks or service levels are documented? | All |
| `ARC-65` | Availability & recovery | Which backup, restore, graceful degradation and disaster recovery does the repository define? Plans kept outside it are `GAP-XX`. | All deployed components |
| `ARC-66` | Build, run & test commands | Which install, build, start, test-level and gate commands does each component have? Write one row per distinct command; `None` when it is missing (with the places checked), `N/A` when the component needs none, `GAP-XX` when it is CI-only or external and cannot run locally. | All |
