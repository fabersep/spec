---
id: standard.stack.node-typescript
type: standard
tier: stack
applies_to: ["node", "typescript"]
detect: [["package.json", "tsconfig.json"]]
# x-release-please-start-version
version: 0.11.0
# x-release-please-end
summary: Quality invariants for Node.js and TypeScript codebases covering type safety, async discipline, resource cleanup, and runtime boundaries.
---

# Node.js & TypeScript Coding Standards

Stack-specific invariants for Node.js + TypeScript repositories (`package.json` + `tsconfig.json`).

## Type Safety & Contracts (NODE)

### NODE-01 — Avoid `any` and unsafe type assertions at module boundaries
- **Violation:** Code uses `any`, `as any`, or unvalidated `as MyType` casts instead of `unknown` plus runtime narrowing or schema validation.

### NODE-02 — Enable strict TypeScript compiler checks
- **Violation:** `tsconfig.json` disables `strict` (or bypasses null/implicit-any checks) to silence type errors instead of fixing types.

### NODE-03 — Validate external JSON, request, and environment payloads at runtime
- **Violation:** `JSON.parse`, HTTP bodies, or `process.env` values are cast directly to TypeScript interfaces without runtime checks.

### NODE-04 — Always await or explicitly handle every returned Promise
- **Violation:** An async call is left floating (unawaited with no `.catch()`), causing unhandled rejections or silent race conditions.

### NODE-05 — Avoid blocking the event loop with synchronous I/O in request paths
- **Violation:** Long-lived servers or hot async paths call `*Sync` filesystem, crypto, or child-process APIs during request handling.

### NODE-06 — Propagate `AbortSignal` and clean up timers, streams, and listeners
- **Violation:** Outbound fetches, intervals, streams, or event listeners outlive cancelled requests or leak handles across runs.

### NODE-07 — Treat caught values as `unknown` and narrow before accessing properties
- **Violation:** `catch (err)` assumes `err` is an `Error` instance and reads `err.message` or `err.code` without narrowing.

### NODE-08 — Use `node:` protocol imports for Node.js built-in modules
- **Violation:** Built-in modules are imported as bare names (`'fs'`, `'path'`) instead of `'node:fs'`, `'node:path'` in ESM/modern Node code.

### NODE-09 — Avoid `exec` with interpolated strings; use `execFile` or `spawn` with argument arrays
- **Violation:** Shell commands are built via template strings passed to `exec` or `spawn(..., { shell: true })` with dynamic arguments.

### NODE-10 — Handle `null` and `undefined` explicitly rather than relying on truthy coercion
- **Violation:** Checks like `if (value)` unintentionally treat `0`, `""`, or `false` as missing instead of checking `value == null` or using `??`.
