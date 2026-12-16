---
id: standard.stack.node
type: standard
tier: stack
applies_to: ["node"]
detect: [["package.json"]]
# x-release-please-start-version
version: 0.11.1
# x-release-please-end
summary: Node.js event loop, built-in imports and process execution. Check for Node.js runtime use in the target code.
---

# Node.js

### NODE-05 — Avoid blocking the event loop with synchronous I/O in request paths
- **Violation:** Long-lived servers or hot async paths call `*Sync` filesystem, crypto, or child-process APIs during request handling.

### NODE-08 — Use `node:` protocol imports for Node.js built-in modules
- **Violation:** Built-in modules are imported as bare names (`'fs'`, `'path'`) instead of `'node:fs'`, `'node:path'` in ESM/modern Node code.

### NODE-09 — Avoid `exec` with interpolated strings; use `execFile` or `spawn` with argument arrays
- **Violation:** Shell commands are built via template strings passed to `exec` or `spawn(..., { shell: true })` with dynamic arguments.
