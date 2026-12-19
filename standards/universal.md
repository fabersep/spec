---
id: standard.universal
type: standard
tier: universal
applies_to: ["*"]
# x-release-please-start-version
version: 0.11.1
# x-release-please-end
summary: Compact, technology-agnostic engineering invariants covering data, errors, security, architecture, code hygiene, APIs, and tests.
---

# Universal Coding Standards

Technology-agnostic invariants with stable rule IDs and observable violation signals.

## DATA

### DATA-01 — Batch related reads when possible
- **Violation:** A loop repeats avoidable reads or launches unlimited individual calls.

### DATA-02 — Filter, sort and aggregate growing data at source
- **Violation:** The caller loads everything to compute a subset or requests needless totals.

### DATA-03 — Bound list reads and responses by default
- **Violation:** An ordinary list lacks a default or maximum. Full results require explicit intent.

### DATA-04 — Keep dependent writes consistent
- **Violation:** Partial completion leaves invalid state without rollback or recovery.

### DATA-05 — Fetch only needed fields
- **Violation:** A summary loads unrelated large or sensitive fields.

### DATA-06 — Guard competing writes
- **Violation:** Concurrent operations lose updates or exceed shared limits.

### DATA-07 — Keep shared data compatible through migrations
- **Violation:** A migration loses newer values or breaks supported clients or rollback.

## ERR

### ERR-01 — Handle failures deliberately
- **Violation:** An error disappears without recovery, propagation or a justified ignore.

### ERR-02 — Distinguish failed reads from empty results
- **Violation:** A failed lookup returns fabricated data as success.

### ERR-03 — Set outbound deadlines and decide retry safety
- **Violation:** A call can hang or repeat after a permanent error, unsafe effect or deadline.

### ERR-04 — Explain user impact and safe next steps
- **Violation:** Feedback hides failure, leaks internals or claims an uncertain result.

### ERR-05 — Validate prerequisites at the boundary
- **Violation:** Invalid input reaches a side effect before rejection.

### ERR-06 — Preserve causes when adding context
- **Violation:** A replacement error loses what failed or why.

### ERR-07 — Record terminal failures once with safe context
- **Violation:** A failed operation has no diagnostic or duplicate reports.

## SEC

### SEC-01 — Keep credentials out of source
- **Violation:** Code or templates contain live secrets.

### SEC-02 — Separate data from instructions by context
- **Violation:** Input can change query, command or markup structure.

### SEC-03 — Authorize each protected operation
- **Violation:** The trusted boundary skips action, resource or tenant checks.

### SEC-04 — Allow only permitted fields and values
- **Violation:** Unchecked input changes protected fields or exceeds valid bounds.

### SEC-05 — Exclude sensitive data from diagnostics
- **Violation:** Logs, traces or reports reveal secrets or private data.

### SEC-06 — Confine effective file access
- **Violation:** A path or link redirects access outside the allowed root.

### SEC-07 — Return only authorized fields
- **Violation:** A response exposes internal or restricted values.

### SEC-08 — Limit abuse per operation
- **Violation:** Requests can exhaust attempts, paid quotas or concurrent capacity.

### SEC-09 — Enforce trusted values and workflow state
- **Violation:** The server trusts submitted totals or allows a forbidden transition.

## ARCH

### ARCH-01 — Isolate business rules from providers
- **Violation:** Replacing an equivalent provider requires changing business decisions.

### ARCH-02 — Keep handlers thin
- **Violation:** Transport or UI code owns policy other callers need.

### ARCH-03 — Make business mutations explicit
- **Violation:** A read unexpectedly changes business state.

### ARCH-04 — Centralize and validate configuration
- **Violation:** Callers disagree on defaults or use invalid settings.

### ARCH-05 — Keep test bypasses out of business rules
- **Violation:** A test flag skips production decisions.

### ARCH-06 — Respect module boundaries
- **Violation:** Dependencies form cycles or point from core to callers.

## CODE

### CODE-01 — Keep functions focused and the main path clear
- **Violation:** Unrelated work or avoidable nesting obscures the decision.

### CODE-02 — Limit edits to the task
- **Violation:** A change includes unrelated cleanup, dead code or speculative features.

### CODE-03 — Share decisions that change together
- **Violation:** Policy copies diverge or unrelated cases are coupled to save lines.

### CODE-04 — Name behavior honestly
- **Violation:** A name hides an effect or misstates the result.

### CODE-05 — Keep steps at a readable level of detail
- **Violation:** Low-level mechanics obscure the main sequence.

### CODE-06 — Prefer composition when it reduces coupling
- **Violation:** Inheritance forces unrelated behavior onto a consumer.

### CODE-07 — Offer narrow, reliable contracts
- **Violation:** An implementation cannot honor a promised operation.

## API

### API-01 — Prevent duplicate effects for the same intent
- **Violation:** Concurrent submissions or retries repeat an effect or distinct intents collide.

### API-02 — Bound concurrent calls and retries
- **Violation:** Fan-out is unbounded or retries multiply across layers.

### API-03 — Follow project request and response conventions
- **Violation:** Equivalent operations disagree on formats or failure meanings.

### API-04 — Preserve published behavior or plan migration
- **Violation:** A public interface breaks consumers without a transition.

### API-05 — Validate and translate provider data at entry
- **Violation:** Unchecked provider details spread into business decisions.

### API-06 — Keep contracts and clients in sync
- **Violation:** Documentation or generated clients disagree with the authoritative contract.

## TEST

### TEST-01 — Unit test decisions and boundaries
- **Violation:** Checks omit meaningful branches, limits or errors.

### TEST-02 — Assert observable behavior
- **Violation:** A test passes when the real outcome is broken.

### TEST-03 — Isolate tests for repeatable results
- **Violation:** Order, clocks or shared state change the verdict.

### TEST-04 — Protect fixes with regression checks
- **Violation:** A fix lacks a repeatable check for the original defect.

### TEST-05 — Preserve assertion strength
- **Violation:** A failing check is weakened or skipped without justification.

### TEST-06 — Choose checks by risk and project gates
- **Violation:** A critical boundary or required flow remains untested.

### TEST-07 — Trace affected behavior to evidence
- **Violation:** A scenario lacks a clear test link or claims more than the checks prove.
