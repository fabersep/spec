---
id: standard.stack.typescript
type: standard
tier: stack
applies_to: ["typescript"]
detect: [["tsconfig.json"], ["tsconfig.*.json"]]
# x-release-please-start-version
version: 0.11.1
# x-release-please-end
summary: Type boundaries, compiler settings, runtime validation of typed data and narrowing caught values.
---

# TypeScript

### NODE-01 — Avoid `any` and unsafe type assertions at module boundaries
- **Violation:** Code uses `any`, `as any`, or unvalidated `as MyType` casts instead of `unknown` plus runtime narrowing or schema validation.

### NODE-02 — Enable strict TypeScript compiler checks
- **Violation:** `tsconfig.json` disables `strict` (or bypasses null/implicit-any checks) to silence type errors instead of fixing types.

### NODE-03 — Validate external JSON, request, and environment payloads at runtime
- **Violation:** `JSON.parse`, HTTP bodies, or `process.env` values are cast directly to TypeScript interfaces without runtime checks.

### NODE-07 — Treat caught values as `unknown` and narrow before accessing properties
- **Violation:** `catch (err)` assumes `err` is an `Error` instance and reads `err.message` or `err.code` without narrowing.
