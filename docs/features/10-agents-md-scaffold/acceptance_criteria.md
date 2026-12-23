---
id: feature.agents-md-scaffold.acceptance_criteria
type: acceptance_criteria
feature: agents-md-scaffold
status: draft
last_updated: 2026-12-23
---

# AGENTS.md Scaffold and `faber-init-agents` — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for the `AGENTS.md` template, the optional `init` scaffold step and the `faber-init-agents` skill using atomic **GIVEN / WHEN / THEN** scenarios. Discussions and approvals of these scenarios are recorded in the PRD's **Review & Approval Record** ([prd.md](prd.md)), not here. Fixture: a throwaway home folder (`FABER_USER_HOME`) and a temporary Git repository.

---

## 1. Scenario Coverage & Traceability Matrix

> Status values (closed set for new or edited rows): `Pending` (default), `Verified` (only with named test or recorded manual-run evidence in the `Evidence` column), `Failed`, `Deprecated`.

| Scenario ID | Requirement | Group | Summary | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `AGS-01` | `FR-01` | Packaging | The template has the five sections in order, no frontmatter, and the scaffold marker | `Pending` | `—` |
| `AGS-02` | `FR-02` | Happy Path | `--scaffold-agents` creates `AGENTS.md` and a one-line `CLAUDE.md` in an empty repository | `Pending` | `—` |
| `AGS-03` | `FR-02` | Boundary | Existing `AGENTS.md` and `CLAUDE.md` are left byte for byte as they were | `Pending` | `—` |
| `AGS-04` | `FR-02` | Boundary | With only `AGENTS.md` present, only `CLAUDE.md` is created | `Pending` | `—` |
| `AGS-05` | `FR-02` | Boundary | A `CLAUDE.md` without the import is kept and the line to add is printed | `Pending` | `—` |
| `AGS-06` | `FR-02` | Boundary | A symlink at either path counts as existing | `Pending` | `—` |
| `AGS-07` | `FR-02` | Happy Path | Run from a subfolder, the files go to the repository root | `Pending` | `—` |
| `AGS-08` | `FR-02` | Error Handling | `--scaffold-agents` outside a Git repository fails before installing anything | `Pending` | `—` |
| `AGS-09` | `FR-02` | Boundary | `--preview` with the flag lists the files and writes nothing | `Pending` | `—` |
| `AGS-10` | `FR-02` | Boundary | `init --yes` without the flag writes nothing into the repository | `Pending` | `—` |
| `AGS-11` | `FR-02` | Happy Path | The interactive checklist offers the step unchecked, only in a repository missing a file | `Pending` | `—` |
| `AGS-12` | `FR-03` | Packaging | The skill exists with the `faber-` name, is user-invoked only and is installed with the other skills | `Pending` | `—` |
| `AGS-13` | `FR-03` | Happy Path | The skill reads the repository, Master PRD and architecture and fills the five sections | `Pending` | `—` |
| `AGS-14` | `FR-03` | Boundary | The skill keeps people's text and the pins block, and marks unverifiable facts as gaps | `Pending` | `—` |
| `AGS-15` | `FR-04` | Packaging | The guide page, skills index, README and user guide list the skill | `Pending` | `—` |
| `AGS-16` | `FR-05` | Packaging | The skill declares no pin and the default-on pin block size is unchanged | `Pending` | `—` |
| `AGS-17` | `FR-06` | Boundary | `uninstall` leaves scaffolded files in place | `Pending` | `—` |
| `AGS-18` | `FR-07` | Error Handling | A file created between check and write is not overwritten | `Pending` | `—` |

---

## 2. Detailed BDD Scenarios

### Group A: Packaging

#### Scenario AGS-01: Template shape
- **GIVEN:** the package
- **WHEN:** `templates/agents.md` is read
- **THEN:** it has no frontmatter, starts with the line `<!-- faber-init-agents: scaffold -->`, and has the headings Project, Map, Gates, Rules, Working here in that order

#### Scenario AGS-12: Skill is installed
- **GIVEN:** a throwaway home and `init --engine codex,claude-code`
- **WHEN:** the per-skill folders are listed
- **THEN:** `faber-init-agents` is present beside the other skills and its frontmatter name is `faber-init-agents`

#### Scenario AGS-15: Docs list the skill
- **GIVEN:** the repository docs
- **WHEN:** the skills index, README and user guide are read
- **THEN:** each names `faber-init-agents`, and `docs/skills/faber-init-agents.md` exists

#### Scenario AGS-16: No pin
- **GIVEN:** the package pins listing
- **WHEN:** it is read
- **THEN:** `faber-init-agents` has no pin and the default-on block size equals its size before this feature

### Group B: Scaffold step

#### Scenario AGS-02: Empty repository
- **GIVEN:** a Git repository with no `AGENTS.md` and no `CLAUDE.md`
- **WHEN:** `init --engine codex --pins none --scaffold-agents` runs in it
- **THEN:** `AGENTS.md` equals the template and `CLAUDE.md` is exactly `@AGENTS.md` followed by a newline

#### Scenario AGS-03: Nothing overwritten
- **GIVEN:** both files exist with their own content
- **WHEN:** `init … --scaffold-agents` runs
- **THEN:** both files are byte for byte unchanged and the output names both as skipped

#### Scenario AGS-04: Only the missing file
- **GIVEN:** `AGENTS.md` exists and `CLAUDE.md` does not
- **WHEN:** `init … --scaffold-agents` runs
- **THEN:** `CLAUDE.md` is created, `AGENTS.md` is unchanged

#### Scenario AGS-05: CLAUDE.md without the import
- **GIVEN:** `CLAUDE.md` exists without an `@AGENTS.md` line
- **WHEN:** `init … --scaffold-agents` runs
- **THEN:** `CLAUDE.md` is unchanged and the output prints `@AGENTS.md` as the line to add

#### Scenario AGS-06: Symlinks
- **GIVEN:** `CLAUDE.md` is a symlink to a missing target
- **WHEN:** `init … --scaffold-agents` runs
- **THEN:** the symlink is unchanged, its target is not created, and the output names it as skipped

#### Scenario AGS-07: Subfolder
- **GIVEN:** the current folder is `<repo>/src`
- **WHEN:** `init … --scaffold-agents` runs
- **THEN:** the files are created in `<repo>`, not in `<repo>/src`

#### Scenario AGS-08: Not a repository
- **GIVEN:** the current folder is outside any Git repository
- **WHEN:** `init … --scaffold-agents` runs
- **THEN:** it exits non-zero with a message that names the problem, and no skill, pin or repository file is written

#### Scenario AGS-09: Preview
- **GIVEN:** an empty repository
- **WHEN:** `init … --scaffold-agents --preview` runs
- **THEN:** the output lists both files as would-create and nothing is written

#### Scenario AGS-10: Not by default
- **GIVEN:** an empty repository
- **WHEN:** `init --yes --engine codex` runs in it
- **THEN:** neither file is created

#### Scenario AGS-11: Interactive offer
- **GIVEN:** a terminal session in a repository missing `CLAUDE.md`
- **WHEN:** `init` reaches the scaffold step
- **THEN:** one item is shown unchecked; with both files present, or outside a repository, no item is shown

#### Scenario AGS-17: Uninstall
- **GIVEN:** scaffolded files in a repository
- **WHEN:** `uninstall` runs
- **THEN:** both files remain

#### Scenario AGS-18: Race
- **GIVEN:** the check says a file is absent but it appears before the write
- **WHEN:** the scaffold writes
- **THEN:** the file keeps its content and is reported as skipped

### Group C: Skill behavior (agent checks)

#### Scenario AGS-13: Fill from evidence
- **GIVEN:** a repository with a scaffolded `AGENTS.md`, `docs/master-prd.md`, `docs/architecture.md` and a test script
- **WHEN:** the user asks for `faber-init-agents`
- **THEN:** the five sections hold facts from those sources, every named command and path exists, and the scaffold marker line is removed

#### Scenario AGS-14: Refresh
- **GIVEN:** an `AGENTS.md` with a pins block and a paragraph written by a person under Rules
- **WHEN:** the user asks for `faber-init-agents` again
- **THEN:** the pins block and the person's paragraph are unchanged, and a fact that cannot be verified appears as a gap line
