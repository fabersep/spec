---
trigger: manual
description: Architecture concern questions, repository evidence hints, and applicability for faber-init-arch.
---

# Architecture Concern Catalog

Use this catalog with the selected architecture template when running `faber-init-arch`. Check each category for every component. Write the evidence and answers in the guide and keep the questions and search hints here. Give new concerns the next free ID and mark retired IDs deprecated.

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
| `ARC-61` | UI system & accessibility | Which component library or design system, styling approach, static accessibility lint rules, and runtime or interactive journey accessibility verification (automated or recorded manual) does each client use? Separate static lint from runtime journey checks; mark absent runtime checks `None` (checked locations) or `Partial` with `GAP-XX` without prescribing a framework. | UI component folders, style configuration, accessibility lint rules, UI/a11y test suites | Web, mobile and desktop clients |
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
| `ARC-62` | Testing strategy | Which test levels exist per component (unit, integration, end-to-end, contract), with which existing tools, locations and naming? How are UI or background-job test harnesses, fixtures, factories, isolated persistence, test doubles and clock control set up? Surface missing levels as `None` or `GAP-XX` without prescribing a framework or coverage percentage. | Test folders, test configuration, fixtures and factories, UI and worker test helpers | All |
| `ARC-63` | Quality gates | Which PR/merge gates, release/deploy gates, and advisory or manual checks must pass (lint, type check, tests, security scans, and coverage thresholds only when evidenced in repository configuration)? Record external or unobservable gates (branch protection, external CI, staging-only suites, external QA sign-off) as `GAP-XX` with where to verify them. | CI workflows, release workflows, coverage configuration; external gates such as branch protection are `GAP-XX` when not evidenced in the repository | All |
| `ARC-64` | Performance & scalability | Which limits, batch sizes, pagination caps, concurrency settings or scaling mechanisms exist? Which known bottlenecks or service level objectives are documented? | Configuration defaults, queue concurrency, scaling configuration, performance tests | All |
| `ARC-65` | Availability & recovery | Which backup, restore, graceful degradation and disaster recovery mechanisms does the repository define (jobs, scripts, configuration, documentation)? Plans kept outside the repository are `GAP-XX`. | Backup jobs and scripts, restore documentation, retry and fallback code | All deployed components |
| `ARC-66` | Build, run & test commands | Which verified install, build, start, and distinct test-level or gate commands (unit, integration, end-to-end, accessibility, lint, typecheck) does each component have (`FR-06`)? Record one row per distinct command; mark absent commands `None` and CI-only or external commands `GAP-XX`. | Manifests, task runners, Makefiles, CI files | All |
