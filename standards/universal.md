---
id: standard.universal
type: standard
tier: universal
applies_to: ["*"]
# x-release-please-start-version
version: 0.10.0
# x-release-please-end
summary: Compact, technology-agnostic engineering invariants covering data, errors, security, architecture, code hygiene, APIs, and tests.
---

# Universal Coding Standards

Technology-agnostic invariants with stable rule IDs and observable violation signals.

## Data Access (DATA)

### DATA-01 — Never query or fetch per item inside a loop
- **Violation:** A loop or per-item callback issues individual data queries or remote reads instead of batching.

### DATA-02 — Push filtering, sorting, and aggregation to the data store
- **Violation:** Code loads a full table or collection into memory to filter, sort, count, or sum in application code.

### DATA-03 — Bound every list query with an explicit limit or pagination
- **Violation:** A query over growth-bounded records lacks a max page size, cursor, or hard row limit.

### DATA-04 — Wrap dependent multi-entity writes in an atomic transaction
- **Violation:** Related writes that must succeed or fail together run as separate uncommitted operations.

### DATA-05 — Project only the fields required by the caller
- **Violation:** Queries fetch full wide records or large blobs when only a few summary fields are needed.

### DATA-06 — Guard concurrent updates to shared mutable records
- **Violation:** Read-modify-write flows overwrite shared state without optimistic versioning, conditional writes, or locking.

## Error Handling & Resilience (ERR)

### ERR-01 — Never swallow errors with empty or no-op catch blocks
- **Violation:** An error handler ignores a failure silently without logging, rethrowing, or returning a typed error.

### ERR-02 — Never mask failures with fabricated fallback data
- **Violation:** On a failed read or dependency error, code returns invented defaults (like an empty list) as if valid.

### ERR-03 — Set explicit timeouts on every outbound I/O or network call
- **Violation:** A network request, RPC call, or external command waits indefinitely with no timeout or deadline.

### ERR-04 — Never expose raw stack traces or internal details to end users
- **Violation:** External responses or UI views leak stack traces, query fragments, file paths, or raw internal errors.

### ERR-05 — Validate inputs and preconditions at system boundaries first
- **Violation:** Invalid input travels deep into business logic before causing a late crash or partial side effect.

### ERR-06 — Preserve root cause context when wrapping or rethrowing errors
- **Violation:** A caught error is replaced with a generic message that drops the original cause or operation context.

## Security & Privacy (SEC)

### SEC-01 — Never hardcode secrets, tokens, or credentials in source
- **Violation:** Literal passwords, private keys, API keys, or tokens appear in committed code or templates.

### SEC-02 — Parameterize all queries, commands, and dynamic templates
- **Violation:** Untrusted input is concatenated or interpolated directly into queries, shell commands, or markup.

### SEC-03 — Enforce auth and resource ownership on protected operations
- **Violation:** A handler trusts a client-supplied ID without verifying caller identity, role, and resource ownership.

### SEC-04 — Validate untrusted inputs with strict allowlists and bounds
- **Violation:** Raw payloads flow straight into persistence or state updates (mass assignment) or use only denylists.

### SEC-05 — Never write secrets, tokens, or sensitive PII to logs
- **Violation:** Logs, error reports, or telemetry include passwords, auth headers, tokens, payment data, or unmasked PII.

### SEC-06 — Confine user-supplied file paths to an allowed root
- **Violation:** File operations join untrusted path segments without resolving and verifying containment under the root.

## Architecture & Boundaries (ARCH)

### ARCH-01 — Keep domain logic independent of transport, UI, and storage
- **Violation:** Core business rules import controllers, UI widgets, or concrete persistence drivers directly.

### ARCH-02 — Keep transport and UI handlers thin
- **Violation:** Route handlers, CLI parsers, or UI callbacks contain multi-step business rules or direct data queries.

### ARCH-03 — Separate read queries from state-mutating commands
- **Violation:** A read or query operation silently mutates persistent state or triggers external side effects.

### ARCH-04 — Centralize environment and configuration reads
- **Violation:** Environment variables or config files are read ad hoc across modules instead of one validated boundary.

### ARCH-05 — Never put test or dry-run bypass flags in core domain logic
- **Violation:** Production business functions branch on test/mock flags instead of injecting collaborators at boundaries.

### ARCH-06 — Keep dependency direction inward toward stable domain types
- **Violation:** Core modules depend on outer callers, or two modules form a circular dependency.

## Code Clarity & Change Hygiene (CODE)

### CODE-01 — Favor small, focused functions with early returns
- **Violation:** A function mixes unrelated jobs or nests deeply where guard clauses and helpers clarify flow.

### CODE-02 — Keep diffs surgical and free of dead code or unrelated edits
- **Violation:** A change leaves commented-out code, leftover debug logs, or unrequested refactors in unrelated modules.

### CODE-03 — Wait for three concrete cases before abstracting
- **Violation:** A premature shared helper or base class couples two unrelated flows just to save a few lines.

### CODE-04 — Name symbols for their exact behavior and intent
- **Violation:** Names hide side effects, contradict behavior, or use vague placeholders like `data`, `temp`, or `handle`.

### CODE-05 — Keep abstraction levels uniform within a function
- **Violation:** High-level orchestration mixes inline low-level parsing, byte math, or formatting.

### CODE-06 — Prefer composition over deep inheritance hierarchies
- **Violation:** Behavior is shared through multi-level subclassing instead of composing small collaborators.

## APIs & External Integrations (API)

### API-01 — Make retryable state-mutating operations idempotent
- **Violation:** Retrying a timed-out create, charge, or dispatch call duplicates records or repeats side effects.

### API-02 — Bound concurrency and retries on external calls
- **Violation:** Code fans out unbounded parallel requests or retries without backoff and a hard attempt cap.

### API-03 — Return consistent, predictable error contracts
- **Violation:** Similar failures return inconsistent shapes, wrong status codes, or success envelopes containing errors.

### API-04 — Preserve backward compatibility on published interfaces
- **Violation:** A public endpoint, CLI flag, or schema renames or removes fields without versioning or migration.

### API-05 — Isolate third-party payloads behind internal boundary types
- **Violation:** Raw external API response structures propagate unchecked across internal domain and UI layers.

## Verification & Testing (TEST)

### TEST-01 — Cover empty, boundary, and error paths alongside happy paths
- **Violation:** Tests assert only nominal success and omit invalid inputs, empty results, or failure handling.

### TEST-02 — Assert observable behavior rather than mocked internals
- **Violation:** Tests mock out the unit under test or assert private call choreography so broken behavior still passes.

### TEST-03 — Keep tests deterministic and isolated from shared state
- **Violation:** Tests depend on execution order, timing races, live external networks, or uncleaned filesystem state.

### TEST-04 — Add a regression test for every bug fix
- **Violation:** A defect fix changes production code without a test that fails before the fix and passes after it.

### TEST-05 — Never disable, skip, or weaken assertions to make a suite pass
- **Violation:** Failing tests are skipped, deleted, or loosened instead of fixing the defect or updating an approved spec.
