---
id: faber.template-pin.architecture
type: template_pin
description: Points agents to the FaberSEP architecture template whenever they write or restructure docs/architecture.md, with or without a skill.
metadata:
  pin-id: template-architecture
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "When you write or restructure docs/architecture.md:"
  pin-rule: "follow the FaberSEP architecture template at ~/.faber/spec/templates/architecture.md; if the repository has docs/templates/architecture.md, follow that one instead."
---

# Template pin: architecture

Declares the `template-architecture` pin for `templates/architecture.md`. The declaration lives here, not in the template, because a template's frontmatter is copied into every document written from it.
