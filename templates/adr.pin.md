---
id: faber.template-pin.adr
type: template_pin
description: Tells agents to propose an architecture decision record when an architectural choice is settled, and to write it from the FaberSEP template only when the developer agrees.
metadata:
  pin-id: adr
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "In a repository with docs/master-prd.md, docs/architecture.md or docs/features/, when the conversation settles an architectural choice that cuts across features, is costly to reverse and had real alternatives:"
  pin-rule: "propose in one line to record it as an ADR; write it only if the developer agrees, from ~/.faber/spec/templates/adr.md (or docs/templates/adr.md), as docs/decisions/NNNN-slug.md listed in docs/architecture.md. Propose once per choice; a no is final."
---

# Template pin: adr

Declares the `adr` pin for `templates/adr.md` (feature 09 `FR-04`). The declaration lives here, not in the template, because a template's frontmatter is copied into every document written from it.
