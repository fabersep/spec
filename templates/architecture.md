---
id: project.architecture
type: architecture
status: draft # draft | in_review | verified | stale | deprecated
last_updated: YYYY-MM-DD
---

# <Project Name> — Architecture Guide

> **Purpose:** Documents the verified technical architecture of the repository — runtime environment, module boundaries, key data flows, external interfaces, and architectural invariants. Grounded strictly in codebase reality.

---

## 1. System Overview & Runtime Topology

Brief description of how the system runs (single CLI/library, local stdio MCP server, client-server web app, multi-tier monorepo, etc.), its primary language/runtime, and external dependencies.

```mermaid
flowchart TD
    Entry["Entry Point (CLI / MCP / API / UI)"] --> Core["Core Domain / Engine"]
    Core --> Storage["Local Files / Cache / Database / External APIs"]
```

### Runtime Components

> One row per independently deployed or operated component. Check startup modes and coordination (flags, locks, child processes and worker types). With more than four components, this guide can serve as a concise index: link each component name to its own file under `docs/architecture/`, retaining the overview, shared tables and cross-component flows here. Put component-specific startup, storage and flow details in the linked files.

| Component | Kind | Entry Point | How It Starts | Storage | Stack |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Component] | [Server / Web client / Mobile app / Worker / Service] | `<path>` | [Command or host, startup modes and coordination] | [Database, files, cache, or `None` with where checked] | [Framework, ORM or driver, state management or dependency injection as applicable] |

---

## 2. Module Boundaries

> Focus on high-level module responsibilities and allowed dependencies; avoid embedding full file trees that drift quickly.

| Module / Directory | Responsibility | Allowed Dependencies | Notes |
| :--- | :--- | :--- | :--- |
| `<path>` | [Single clear responsibility] | [Internal/external modules] | [Constraints or entry points] |

---

## 3. Core Data & Execution Flows

Trace at least one end-to-end flow per runtime component, plus the most important flows that cross components (using exact module/file names verified from source).

### Flow 1: <Primary Pipeline / Request Flow>
```mermaid
sequenceDiagram
    participant Caller
    participant Entry as Entry Module
    participant Core as Core Module
    participant Out as Output / Storage
    Caller->>Entry: Invoke command / request
    Entry->>Core: Validate & execute
    Core->>Out: Persist / format result
    Out-->>Caller: Structured response
```

---

## 4. Public Interfaces & Contracts

Document the external surfaces that users or other tools rely on (keep only the subsections that apply):

- **CLI Commands & Flags:** [Command names, key options, exit codes]
- **MCP Tools / Resources / Prompts:** [Tool names, inputs, outputs]
- **Programmatic API / Exports:** [Main exported functions/types]
- **HTTP / Event Contracts / Schemas:** [Endpoints, JSON schemas, versioned formats]
- **Storage / Artifact Formats:** [On-disk cache, config files, database schema]

---

## 5. Build, Run & Test

> Verified commands only. Use one component and operation per row. Record the underlying runner or build tool, the repository-relative working directory (`.` for the repository root), and the file that defines the command. For a shared command, use `see <Component>/<Operation>` in the Command cell, using the target row's exact component and operation names. Leave the working directory, defining file and tool empty on the referencing row. If no command applies, use `None` (say where you checked) or `N/A` (one-line reason).

| Component | Operation | Command | Working Directory | Defined In | Tool |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Component] | [Install / Build / Start / Test] | `<command>` | `<directory>` | `<file>` | [Underlying runner or build tool] |

---

## 6. Cross-Cutting Concerns

> Status for an absent concern (`rules/documentation-rules.md` §2, item 1): `None` with the places checked in the Location column, `N/A` with a one-line reason, or `GAP-XX` when the evidence is not enough.

| Concern | Status | Implementation / Approach | Location |
| :--- | :--- | :--- | :--- |
| **Error Handling** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Configuration & Defaults** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Caching & Incrementality** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Security & Privacy** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Logging & Diagnostics** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Testing & Quality Gates** | `[Implemented / Partial / None / N/A]` | [Test runner, golden tests, CI] | `<path>` |

### Infrastructure Checklist

> Check every category against source and configuration. Name what was checked in each absent row so a reader can cite that row as evidence. Use this checklist as the source for R2 architecture absence categories.

| Concern | Status | Implementation / Approach | Location |
| :--- | :--- | :--- | :--- |
| **Persistence** | [Status] | [Database or durable state] | `<path>` |
| **Blob / Object Storage** | [Status] | [Media and other binary objects] | `<path>` |
| **Broker / Queue** | [Status] | [Message delivery or background jobs] | `<path>` |
| **Scheduler** | [Status] | [Scheduled jobs] | `<path>` |
| **Payments** | [Status] | [Payment collection and processing] | `<path>` |
| **Identity** | [Status] | [Authentication and identity provider] | `<path>` |
| **Telemetry** | [Status] | [Metrics, tracing or analytics] | `<path>` |

---

## 7. Architectural Invariants & Anti-Patterns

### Invariants (Must Hold)
- [e.g., Zero network calls during local scan; strict TypeScript compilation; schema compatibility.]

### Prohibited Practices
- ❌ **[Anti-pattern 1]:** [What to avoid and why]
- ❌ **[Anti-pattern 2]:** [What to avoid and why]

---

## Coding Standard Exceptions

> Optional: list intentional, scoped exceptions to `faber-standards` rules (relative to the repository root; gitignore-style globs). Omit this section if the project has no exceptions.

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| `DATA-03` | `scripts/**` | [Why this rule does not apply within this scope] |

---

## Decision Records

> One line per architecture decision record in `docs/decisions/`, in number order. Omit this section until the project has its first ADR.

- [ADR 0001: <title>](decisions/0001-<slug>.md) — `accepted`

---

## 8. Technical Debt & Open Architectural Questions

- **GAP-01:** [Known architectural debt, missing coverage, or unresolved scaling question]

---

## Review & Approval Record

> **Optional:** delete this section if the project does not record reviews for this document; the discussion gate applies only to feature specs. One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
