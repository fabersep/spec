---
id: adr.<NNNN>
type: adr
status: accepted # proposed | accepted | superseded | deprecated
date: YYYY-MM-DD
supersedes: none # or adr.<NNNN>
superseded_by: none # or adr.<NNNN>
---

# ADR <NNNN>: <Short title of the decision>

> **When to write an ADR:** a choice that cuts across features or modules, is costly to reverse, and had real alternatives (for example a storage engine, a module boundary, a communication protocol, a major dependency, a security model). A choice inside one feature goes into that feature PRD's **Decisions & Rejected Alternatives** section instead.
>
> **Status:** a choice already settled in the conversation is written as `accepted`; a draft for a choice still open is `proposed` and supersedes nothing until it is accepted. An accepted ADR is never rewritten: a changed decision is a new ADR that names this one in `supersedes`, and this one becomes `superseded` with a link to it, in the same change.
>
> **File:** `docs/decisions/<NNNN>-<slug>.md`, numbered in order, and listed in `docs/architecture.md` under **Decision Records**. Keep it short; delete this guidance block when writing.

---

## 1. Context

The problem and the forces at play: what needs deciding, why now, and the constraints (scale, cost, team, compatibility, security) that shape the answer.

## 2. Options Considered

### Option A: <name>
- **Main advantage:** [...]
- **Main drawback:** [...]

### Option B: <name>
- **Main advantage:** [...]
- **Main drawback:** [...]

## 3. Decision

The option chosen and why, in a few sentences. Name the deciding force.

## 4. Consequences

- **Easier:** [what this makes simpler]
- **Harder:** [what this makes costlier or rules out]
- **Follow-up:** [work this creates, if any]

## 5. Scope

The modules, layers or paths this decision applies to.
