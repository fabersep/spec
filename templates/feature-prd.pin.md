---
id: faber.template-pin.feature-prd
type: template_pin
description: Points agents to the FaberSEP feature PRD template whenever they write or restructure a feature PRD (docs/features/*/prd.md), with or without a skill.
metadata:
  pin-id: template-feature-prd
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "When you write or restructure a feature PRD (docs/features/*/prd.md):"
  pin-rule: "follow the FaberSEP feature PRD template at ~/.faber/spec/templates/feature-prd.md; if the repository has docs/templates/feature-prd.md, follow that one instead."
---

# Template pin: feature-prd

Declares the `template-feature-prd` pin for `templates/feature-prd.md`. The declaration lives here, not in the template, because a template's frontmatter is copied into every document written from it.
