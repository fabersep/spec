---
id: feature.agents-md-scaffold.acceptance_criteria
type: acceptance_criteria
feature: agents-md-scaffold
status: verified
last_updated: 2026-12-24
---

# AGENTS.md Scaffold and `faber-init-agents` — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for the `AGENTS.md` template, the optional `init` scaffold step and the `faber-init-agents` skill using atomic **GIVEN / WHEN / THEN** scenarios. Discussions and approvals of these scenarios are recorded in the PRD's **Review & Approval Record** ([prd.md](prd.md)), not here. Fixture: a throwaway home folder (`FABER_USER_HOME`) and a temporary Git repository.

---

## 1. Scenario Coverage & Traceability Matrix

> Status values (closed set for new or edited rows): `Pending` (default), `Verified` (only with named test or recorded manual-run evidence in the `Evidence` column), `Failed`, `Deprecated`.

| Scenario ID | Requirement | Group | Summary | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `AGS-01` | `FR-01` | Packaging | The template has the five sections in order, no frontmatter, and the scaffold marker | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-01) |
| `AGS-02` | `FR-02` | Happy Path | `--scaffold-agents` creates `AGENTS.md` and a one-line `CLAUDE.md` in an empty repository | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-02) |
| `AGS-03` | `FR-02` | Boundary | Existing `AGENTS.md` and `CLAUDE.md` are left byte for byte as they were | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-03) |
| `AGS-04` | `FR-02` | Boundary | With only `AGENTS.md` present, only `CLAUDE.md` is created | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-04) |
| `AGS-05` | `FR-02` | Boundary | A `CLAUDE.md` without the import is kept and the line to add is printed | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-05) |
| `AGS-06` | `FR-02` | Boundary | A symlink at either path counts as existing | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-06) |
| `AGS-07` | `FR-02` | Happy Path | Run from a subfolder, the files go to the repository root | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-07) |
| `AGS-08` | `FR-02` | Error Handling | `--scaffold-agents` outside a Git repository fails before installing anything | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-08) |
| `AGS-09` | `FR-02` | Boundary | `--preview` with the flag lists the files and writes nothing | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-09) |
| `AGS-10` | `FR-02` | Boundary | `init --yes` without the flag writes nothing into the repository | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-10) |
| `AGS-11` | `FR-02` | Happy Path | The interactive checklist offers the step unchecked, only in a repository missing a file | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-11) |
| `AGS-12` | `FR-03` | Packaging | The skill exists with the `faber-` name and is installed with the other skills | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-12) |
| `AGS-13` | `FR-03` | Happy Path | The skill reads the repository, Master PRD and architecture and fills the five sections | `Verified` | [hand test 2026-12-24](../../testing/results/2026-12-24-init-agents-haiku-low.md) |
| `AGS-14` | `FR-03` | Boundary | A refresh keeps people's text | `Verified` | [hand test 2026-12-24](../../testing/results/2026-12-24-init-agents-haiku-low.md) |
| `AGS-15` | `FR-04` | Packaging | The guide page, skills index, README and user guide list the skill | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-15) |
| `AGS-16` | `FR-05` | Packaging | The skill declares no pin and the default-on pin block size is unchanged | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-16) |
| `AGS-17` | `FR-06` | Boundary | `uninstall` leaves scaffolded files in place | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-17) |
| `AGS-18` | `FR-07` | Error Handling | A file created between check and write is not overwritten | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-18) |
| `AGS-19` | `FR-02` | Boundary | The interactive item is hidden when both files exist | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-19) |
| `AGS-20` | `FR-02` | Boundary | The interactive item is hidden outside a Git repository | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-20) |
| `AGS-21` | `FR-02` | Boundary | Cancelling the interactive screen writes nothing | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-21) |
| `AGS-22` | `FR-02` | Error Handling | A failed pins step leaves no repository file | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-22) |
| `AGS-23` | `FR-02` | Boundary | A `CLAUDE.md` that is a directory is skipped without a crash or a hint | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-23) |
| `AGS-24` | `FR-02` | Boundary | In a worktree (`.git` is a file) the files go to the worktree root | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-24) |
| `AGS-25` | `FR-02` | Boundary | A `CLAUDE.md` with a CRLF `@AGENTS.md` line counts as importing | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-25) |
| `AGS-26` | `FR-02` | Error Handling | `--scaffold-agents --preview` outside a Git repository fails non-zero | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-26) |
| `AGS-27` | `FR-01` | Boundary | A repository's own `docs/templates/agents.md` replaces the shipped template | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-27, scaffold step) |
| `AGS-28` | `FR-02` | Error Handling | An unreadable template writes nothing and exits non-zero | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-28, apply step); [hand test 2026-12-24](../../testing/results/2026-12-24-init-agents-haiku-low.md) |
| `AGS-29` | `FR-03` | Boundary | The skill creates `CLAUDE.md` when it is absent | `Verified` | [hand test 2026-12-24](../../testing/results/2026-12-24-init-agents-haiku-low.md) |
| `AGS-30` | `FR-03` | Boundary | A pins-only `AGENTS.md` gets the five sections above the untouched block | `Verified` | [hand test 2026-12-24](../../testing/results/2026-12-24-init-agents-haiku-low.md) |
| `AGS-31` | `FR-04` | Packaging | `faber-spec status` lists `faber-init-agents` | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-31) |
| `AGS-32` | `FR-08` | Packaging | Features 02 and 06 carry the opt-in carve-out | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-32) |
| `AGS-33` | `FR-06` | Packaging | The uninstall closing note names `AGENTS.md` and `CLAUDE.md` | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-33) |
| `AGS-35` | `FR-03` | Boundary | A refresh keeps the pins block byte for byte | `Verified` | [hand test 2026-12-24](../../testing/results/2026-12-24-init-agents-haiku-low.md) |
| `AGS-36` | `FR-03` | Boundary | A missing Master PRD gives a visible gap line | `Verified` | [hand test 2026-12-24](../../testing/results/2026-12-24-init-agents-haiku-low.md) |
| `AGS-37` | `FR-03` | Boundary | The skill leaves an existing `CLAUDE.md` unchanged until the user agrees | `Verified` | [hand test 2026-12-24](../../testing/results/2026-12-24-init-agents-haiku-low.md) |
| `AGS-34` | `FR-03` | Packaging | The skill's description allows it to start only on the user's request | `Verified` | `tests/test_agents_scaffold.test.mjs` (AGS-34) |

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

#### Scenario AGS-34: User-invoked only
- **GIVEN:** `skills/faber-init-agents/SKILL.md`
- **WHEN:** its description is read
- **THEN:** it says to use the skill when the user runs it or asks for it by name, like the other `faber-init-*` skills, and names no automatic trigger

#### Scenario AGS-31: Status lists the skill
- **GIVEN:** a throwaway home with a completed `init`
- **WHEN:** `faber-spec status` runs
- **THEN:** its skill list contains `faber-init-agents`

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
- **WHEN:** `init` reaches the scaffold screen
- **THEN:** one item is shown, unchecked

#### Scenario AGS-19: No offer when both files exist
- **GIVEN:** a terminal session in a repository with both files
- **WHEN:** `init` runs
- **THEN:** no scaffold item is shown

#### Scenario AGS-20: No offer outside a repository
- **GIVEN:** a terminal session in a folder outside any Git repository
- **WHEN:** `init` runs
- **THEN:** no scaffold item is shown

#### Scenario AGS-21: Cancel
- **GIVEN:** a terminal session in a repository missing both files
- **WHEN:** the user cancels the screen
- **THEN:** `init` stops, and neither skills nor repository files were written

#### Scenario AGS-22: Pins failure
- **GIVEN:** a global instruction file with a malformed pins block and `--scaffold-agents`
- **WHEN:** `init` runs in an empty repository
- **THEN:** it exits non-zero and neither repository file exists

#### Scenario AGS-23: Directory at CLAUDE.md
- **GIVEN:** `CLAUDE.md` is a directory
- **WHEN:** `init … --scaffold-agents` runs
- **THEN:** the directory is unchanged, `init` does not crash, and no `@AGENTS.md` hint is printed

#### Scenario AGS-24: Worktree
- **GIVEN:** a Git worktree whose `.git` is a file
- **WHEN:** `init … --scaffold-agents` runs in a subfolder of it
- **THEN:** the files are created in the worktree root

#### Scenario AGS-25: CRLF import
- **GIVEN:** `CLAUDE.md` contains the line `@AGENTS.md` ending in CRLF
- **WHEN:** `init … --scaffold-agents` runs
- **THEN:** no hint is printed and the file is unchanged

#### Scenario AGS-26: Preview outside a repository
- **GIVEN:** a folder outside any Git repository
- **WHEN:** `init --scaffold-agents --preview` runs
- **THEN:** it exits non-zero with a message that names the problem

#### Scenario AGS-27: Repository template
- **GIVEN:** a repository with `docs/templates/agents.md` and no `AGENTS.md`
- **WHEN:** the user asks for `faber-init-agents`
- **THEN:** the new `AGENTS.md` follows the repository template

#### Scenario AGS-28: Unreadable template
- **GIVEN:** the packaged template cannot be read
- **WHEN:** `init … --scaffold-agents` runs
- **THEN:** no repository file is written and the exit status is non-zero

#### Scenario AGS-32: Specs carry the carve-out
- **GIVEN:** the repository specs
- **WHEN:** `02` `NG-02` and `06` `NG-04` are read
- **THEN:** each names the explicit opt-in scaffold of `10` as the one exception

#### Scenario AGS-33: Uninstall note
- **GIVEN:** an installed throwaway home
- **WHEN:** `uninstall` runs
- **THEN:** its closing note names `AGENTS.md` and `CLAUDE.md` as untouched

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

#### Scenario AGS-14: Refresh keeps people's text
- **GIVEN:** an `AGENTS.md` with a paragraph written by a person under Rules
- **WHEN:** the user asks for `faber-init-agents` again
- **THEN:** the paragraph is unchanged

#### Scenario AGS-35: Refresh keeps the pins block
- **GIVEN:** an `AGENTS.md` with a pins block between its markers
- **WHEN:** the user asks for `faber-init-agents`
- **THEN:** the block is byte for byte unchanged

#### Scenario AGS-36: Unverifiable fact
- **GIVEN:** a repository with no Master PRD
- **WHEN:** the user asks for `faber-init-agents`
- **THEN:** the Project section holds a visible gap line instead of an invented fact

#### Scenario AGS-29: CLAUDE.md created
- **GIVEN:** a repository with `AGENTS.md` and no `CLAUDE.md`
- **WHEN:** the user asks for `faber-init-agents`
- **THEN:** `CLAUDE.md` is created containing exactly `@AGENTS.md`

#### Scenario AGS-37: CLAUDE.md kept
- **GIVEN:** a repository with a `CLAUDE.md` that lacks the import
- **WHEN:** the user asks for `faber-init-agents`
- **THEN:** `CLAUDE.md` is unchanged until the user agrees to the change

#### Scenario AGS-30: Pins-only AGENTS.md
- **GIVEN:** an `AGENTS.md` that holds only a pins block
- **WHEN:** the user asks for `faber-init-agents`
- **THEN:** the five sections stand above the block and the block is byte for byte unchanged
