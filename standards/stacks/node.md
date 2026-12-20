---
id: standard.stack.node
type: standard
tier: stack
applies_to: ["node"]
detect: [["package.json"]]
# x-release-please-start-version
version: 0.13.0
# x-release-please-end
summary: Node.js event loop, built-in imports and process execution. Check for Node.js runtime use in the target code.
---

# Node.js

### NODE-05 — Keep busy Node.js request paths responsive
- **Violation:** Blocking work stalls unrelated requests on the event loop.

### NODE-08 — Prefer node: imports where supported
- **Violation:** An import fails on a supported runtime or conflicts with a required project convention.

### NODE-09 — Separate trusted commands and validated arguments
- **Violation:** Dynamic text reaches a shell or can become an unintended option.
