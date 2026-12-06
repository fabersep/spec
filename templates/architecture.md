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

---

## 2. Module Boundaries

> Focus on high-level module responsibilities and allowed dependencies; avoid embedding full file trees that drift quickly.

| Module / Directory | Responsibility | Allowed Dependencies | Notes |
| :--- | :--- | :--- | :--- |
| `<path>` | [Single clear responsibility] | [Internal/external modules] | [Constraints or entry points] |

---

## 3. Core Data & Execution Flows

Trace the 1–3 most important end-to-end execution paths through the codebase (using exact module/file names verified from source).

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

## 5. Cross-Cutting Concerns

| Concern | Status | Implementation / Approach | Location |
| :--- | :--- | :--- | :--- |
| **Error Handling** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Configuration & Defaults** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Caching & Incrementality** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Security & Privacy** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Logging & Diagnostics** | `[Implemented / Partial / None / N/A]` | [Strategy] | `<path>` |
| **Testing & Quality Gates** | `[Implemented / Partial / None / N/A]` | [Test runner, golden tests, CI] | `<path>` |

---

## 6. Architectural Invariants & Anti-Patterns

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

## 7. Technical Debt & Open Architectural Questions

- **GAP-01:** [Known architectural debt, missing coverage, or unresolved scaling question]

---

## Review & Approval Record

> **Optional:** delete this section if the project does not record reviews for this document; the discussion gate applies only to feature specs. One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
