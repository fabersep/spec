---
id: faber.template-pin.lesson
type: template_pin
description: Tells agents to propose a lesson when a fix or task taught something non-obvious and reusable, and to write it from the FaberSEP template only when the developer agrees.
metadata:
  pin-id: lesson
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "In a repository with docs/master-prd.md, docs/architecture.md or docs/features/, when a fix or task taught something non-obvious that is likely to catch someone again:"
  pin-rule: "check docs/lessons/, then propose in one line to record or update a lesson; write it only if the developer agrees, from ~/.faber/spec/templates/lesson.md (or docs/templates/lesson.md), in the same working-tree change as the fix. Agreeing is not permission to commit. Never for routine fixes."
---

# Template pin: lesson

Declares the `lesson` pin for `templates/lesson.md` (feature 09 `FR-06`). The declaration lives here, not in the template, because a template's frontmatter is copied into every document written from it.
