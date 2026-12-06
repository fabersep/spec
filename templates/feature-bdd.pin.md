---
id: faber.template-pin.feature-bdd
type: template_pin
description: Points agents to the FaberSEP acceptance criteria template whenever they write or restructure a feature's acceptance criteria (docs/features/*/acceptance_criteria.md), with or without a skill.
metadata:
  pin-id: template-feature-bdd
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "When you write or restructure a feature's acceptance criteria (docs/features/*/acceptance_criteria.md):"
  pin-rule: "follow the FaberSEP acceptance criteria template at ~/.faber/spec/templates/feature-bdd.md; if the repository has docs/templates/feature-bdd.md, follow that one instead."
---

# Template pin: feature-bdd

Declares the `template-feature-bdd` pin for `templates/feature-bdd.md`. The declaration lives here, not in the template, because a template's frontmatter is copied into every document written from it.
