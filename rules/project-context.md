---
trigger: manual
id: faber.project-context
type: project_context_rules
status: verified
# x-release-please-start-version
version: 0.14.0
# x-release-please-end
description: The Master PRD and the architecture document are the project's constitution; read the parts that bear on a task before changing code or specs, and check recorded decisions and lessons before proposing an alternative.
metadata:
  pin-id: context
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "If the repository has docs/master-prd.md or docs/architecture.md:"
  pin-rule: "treat them as the project's constitution. Before changing code or specs, read the parts that bear on it (including §3 and docs/architecture/ links); check docs/decisions/, docs/lessons/ and the feature PRD's decisions before alternatives. Local info is non-binding; explain Scoped default departures. The developer's current instructions take precedence; on a conflict, say so and ask. Report missing or stale docs; never invent."
---

# FaberSEP Project Context Rules

> **Purpose:** Like a new team member who is told what the company does and how the product is built before getting a task, an agent works better when it knows the project's direction and structure first. These rules say which documents carry that knowledge and how an agent uses them.

---

## 1. The Constitution

- `docs/master-prd.md` says **what** the product is for and **why**: its vision, users, core journeys, capabilities, non-goals and the rules the product must keep.
- `docs/architecture.md` says **how** it is built: module boundaries, data flows, interfaces, invariants, authority-tagged rules for new code (`Explicit requirement`, `Scoped default`, `Local info`), and the list of architecture decision records (with optional linked detail documents under `docs/architecture/`).
- Both are written by the people who direct the project. Binding requirements outrank the agent's own preferences and any convention it brings from elsewhere.

## 2. Before Changing Code or Specs

1. Read the parts of the Master PRD and the architecture document that bear on the task: the capability, the module, architecture §3 (`Rules for New Code`), matching component rows, and any linked detail documents under `docs/architecture/` (for example `ARC-22` and `ARC-43` for an API list or pagination change). Large documents do not need to be read in full.
2. When the task touches a feature that has a spec under `docs/features/`, read that feature's PRD and acceptance criteria.
3. Follow each architecture row according to its authority tier:
   - `Explicit requirement` entries are binding in their stated scope (subject only to documented scoped exceptions). When a task would break one, a stated non-goal, or an invariant, say so before changing anything.
   - `Scoped default` entries guide new code by default; when departing from one, record a brief rationale in the PR description, commit message, code comment, or linked spec/decision so review can evaluate the departure on its merits.
   - `Local info` entries inform local choices only and are non-binding.
   - For older unprefixed or stale guides, verify backing evidence against current code, configuration, and published contracts rather than assuming every prose note is binding.

## 3. Before Proposing an Alternative

- Check what the project has already decided and learned: the feature PRD's **Decisions & Rejected Alternatives** section, the architecture decision records in `docs/decisions/`, and the lessons in `docs/lessons/`.
- Do not propose, and do not build, an option a record has rejected unless you name that record and the developer reopens the decision.

## 4. Precedence and Conflicts

- The developer's current instructions take precedence over the documents.
- When an instruction conflicts with the documents, say so in one line, name the document and the part, and ask which applies. Do not choose silently.
- When a document is missing, or plainly out of date against the code, say so. Do not invent the missing part; record it as a gap if you are editing the document.
