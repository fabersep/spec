---
id: standard.stack.javascript
type: standard
tier: stack
applies_to: ["javascript", "typescript"]
detect: [["package.json"], ["tsconfig.json"], ["tsconfig.*.json"]]
# x-release-please-start-version
version: 0.11.1
# x-release-please-end
summary: Promise handling, cancellation, cleanup and nullish values shared by JavaScript and TypeScript.
---

# JavaScript fundamentals

### NODE-04 — Always await or explicitly handle every returned Promise
- **Violation:** An async call is left floating (unawaited with no `.catch()`), causing unhandled rejections or silent race conditions.

### NODE-06 — Propagate `AbortSignal` and clean up timers, streams, and listeners
- **Violation:** Outbound fetches, intervals, streams, or event listeners outlive cancelled requests or leak handles across runs.

### NODE-10 — Handle `null` and `undefined` explicitly rather than relying on truthy coercion
- **Violation:** Checks like `if (value)` unintentionally treat `0`, `""`, or `false` as missing instead of checking `value == null` or using `??`.
