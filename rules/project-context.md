---
trigger: manual
id: faber.project-context
type: project_context_rules
status: verified
# x-release-please-start-version
version: 0.12.0
# x-release-please-end
description: The Master PRD and the architecture document are the project's constitution; read the parts that bear on a task before changing code or specs, and check recorded decisions and lessons before proposing an alternative.
metadata:
  pin-id: context
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "If the repository has docs/master-prd.md or docs/architecture.md:"
  pin-rule: "treat them as the project's constitution. Before a task that changes code or specs, read the parts that bear on it; before proposing an alternative, check docs/decisions/, docs/lessons/ and the feature PRD's decisions section. The developer's current instructions take precedence; on a conflict, say so and ask. If a document is missing or out of date, say so and do not invent the missing part."
---

# FaberSEP Project Context Rules

> **Purpose:** Like a new team member who is told what the company does and how the product is built before getting a task, an agent works better when it knows the project's direction and structure first. These rules say which documents carry that knowledge and how an agent uses them.

---

## 1. The Constitution

- `docs/master-prd.md` says **what** the product is for and **why**: its vision, users, core journeys, capabilities, non-goals and the rules the product must keep.
- `docs/architecture.md` says **how** it is built: module boundaries, data flows, interfaces, invariants and the list of architecture decision records.
- Both are written by the people who direct the project. They outrank the agent's own preferences and any convention it brings from elsewhere.

## 2. Before Changing Code or Specs

1. Read the parts of the Master PRD and the architecture document that bear on the task: the capability, the module, the rule or the non-goal it touches. Large documents do not need to be read in full.
2. When the task touches a feature that has a spec under `docs/features/`, read that feature's PRD and acceptance criteria.
3. Follow what they say. When the task would break a stated rule, non-goal or invariant, say so before changing anything.

## 3. Before Proposing an Alternative

- Check what the project has already decided and learned: the feature PRD's **Decisions & Rejected Alternatives** section, the architecture decision records in `docs/decisions/`, and the lessons in `docs/lessons/`.
- Do not propose, and do not build, an option a record has rejected unless you name that record and the developer reopens the decision.

## 4. Precedence and Conflicts

- The developer's current instructions take precedence over the documents.
- When an instruction conflicts with the documents, say so in one line, name the document and the part, and ask which applies. Do not choose silently.
- When a document is missing, or plainly out of date against the code, say so. Do not invent the missing part; record it as a gap if you are editing the document.
