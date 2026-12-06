---
id: faber.template-pin.lesson
type: template_pin
description: Tells agents to propose a lesson when a fix or task taught something non-obvious and reusable, and to write it from the FaberSEP template only when the developer agrees.
metadata:
  pin-id: lesson
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "In a repository with docs/master-prd.md, docs/architecture.md or docs/features/, when you finish a fix or task:"
  pin-rule: "decide whether it taught something non-obvious likely to catch someone again (never a routine fix). If so, check docs/lessons/ and end your report with one line asking whether to record or update a lesson; write it only after an explicit yes, from ~/.faber/spec/templates/lesson.md (or docs/templates/lesson.md) in the fix's working-tree change. A yes is not permission to commit."
---

# Template pin: lesson

Declares the `lesson` pin for `templates/lesson.md` (feature 09 `FR-06`). The declaration lives here, not in the template, because a template's frontmatter is copied into every document written from it.
