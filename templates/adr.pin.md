---
id: faber.template-pin.adr
type: template_pin
description: Tells agents to propose an architecture decision record when an architectural choice is settled, and to write it from the FaberSEP template only when the developer agrees.
metadata:
  pin-id: adr
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "In a repository with docs/master-prd.md, docs/architecture.md or docs/features/, when an architectural choice that cuts across features and is costly to reverse is settled:"
  pin-rule: "ask in one line whether to record it as an ADR, then wait; agreeing to the choice is not a yes to the ADR. Only after an explicit yes, write it from ~/.faber/spec/templates/adr.md (or docs/templates/adr.md) as docs/decisions/NNNN-slug.md and list it in docs/architecture.md. Ask once per choice; a no is final."
---

# Template pin: adr

Declares the `adr` pin for `templates/adr.md` (feature 09 `FR-04`). The declaration lives here, not in the template, because a template's frontmatter is copied into every document written from it.
