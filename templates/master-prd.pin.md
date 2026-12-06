---
id: faber.template-pin.master-prd
type: template_pin
description: Points agents to the FaberSEP Master PRD template whenever they write or restructure docs/master-prd.md, with or without a skill.
metadata:
  pin-id: template-master-prd
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "When you write or restructure docs/master-prd.md:"
  pin-rule: "follow the FaberSEP Master PRD template at ~/.faber/spec/templates/master-prd.md; if the repository has docs/templates/master-prd.md, follow that one instead."
---

# Template pin: master-prd

Declares the `template-master-prd` pin for `templates/master-prd.md`. The declaration lives here, not in the template, because a template's frontmatter is copied into every document written from it.
