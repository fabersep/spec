---
trigger: manual
id: faber.coding
type: coding_rules
status: in_review
# x-release-please-start-version
version: 0.13.2
# x-release-please-end
description: A short coding reminder for every code change, including small corrections.
metadata:
  pin-id: coding
  pin-default: on
  pin-since: 0.12.0
  pin-condition: "When writing or changing code,"
  pin-rule: "follow project rules and inspect similar code first. Reuse suitable components. Make the simplest change that meets the request and preserves unrelated behavior. Avoid speculative features, dependencies and abstractions. Check the result against the request."
---

# Coding

Follow project rules and inspect similar code first. Reuse suitable components. Make the simplest change that meets the request and preserves unrelated behavior. Avoid speculative features, dependencies and abstractions. Check the result against the request.

Apply this even for a one-line edit without project documents or skills. For a label correction, check how adjacent labels are formatted, make the correction and verify the neighboring labels still render as before. A prose-only edit falls outside this rule.
