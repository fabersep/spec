---
id: standard.stack.typescript
type: standard
tier: stack
applies_to: ["typescript"]
detect: [["tsconfig.json"], ["tsconfig.*.json"]]
# x-release-please-start-version
version: 0.15.0
# x-release-please-end
summary: Type boundaries, compiler settings, runtime validation of typed data and narrowing caught values.
---

# TypeScript

### NODE-01 — Narrow unknown values at TypeScript boundaries
- **Violation:** An unchecked cast or unbounded any hides missing runtime guarantees.

### NODE-02 — Preserve compiler safeguards and prefer strict checks
- **Violation:** A type error is hidden by weakening project checks.

### NODE-03 — Validate external payloads at runtime
- **Violation:** An interface or assertion alone is used as proof of input shape.

### NODE-07 — Narrow caught values before use
- **Violation:** Error handling assumes every thrown value has a message.
