---
id: standard.stack.javascript
type: standard
tier: stack
applies_to: ["javascript", "typescript"]
detect: [["package.json"], ["tsconfig.json"], ["tsconfig.*.json"]]
# x-release-please-start-version
version: 0.13.3
# x-release-please-end
summary: Promise handling, cancellation, cleanup and nullish values shared by JavaScript and TypeScript.
---

# JavaScript fundamentals

### NODE-04 — Supervise every promise
- **Violation:** Discarded asynchronous work can fail without a handler.

### NODE-06 — Propagate cancellation and release owned resources
- **Violation:** Work survives cancellation or leaks a timer, stream or listener on exit.

### NODE-10 — Preserve meaningful falsy values
- **Violation:** A default replaces a valid zero, empty string or false.
