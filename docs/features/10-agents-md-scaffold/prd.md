---
id: feature.agents-md-scaffold.prd
type: prd
feature: agents-md-scaffold
status: verified
last_updated: 2026-12-24
---

# AGENTS.md Scaffold and `faber-init-agents` — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, user goals, functional requirements (`FR-01`–`FR-08`), boundaries, and edge cases for giving a repository one cross-tool entry file: an `AGENTS.md` template, an optional `init` step that scaffolds `AGENTS.md` and a one-line `CLAUDE.md` without overwriting anything, and a `faber-init-agents` skill that fills and refreshes `AGENTS.md` from the repository and its FaberSEP documents (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`AGS-` prefix). Builds on `02-cli-installer-and-cross-model-discuss` (`init`) and `06-pins` (repository pins also live in `AGENTS.md`).

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **`AGENTS.md` template (Project, Map, Gates, Rules, Working here)** | Next release | `P0 (Must Have)` | Developer and agent starting or onboarding a repository | `Implemented` |
| **Optional `init` step that scaffolds `AGENTS.md` and `CLAUDE.md` without overwriting** | Next release | `P0 (Must Have)` | Developer running `faber-spec init` inside a repository | `Implemented` |
| **`faber-init-agents` skill (fill and refresh `AGENTS.md`)** | Next release | `P0 (Must Have)` | Developer and agent onboarding a repository | `Implemented` |

### Checked Concerns

| Concern | Mark | Evidence or Reason |
| :--- | :--- | :--- |
| Repository files written by `init` before this feature | `None` | `02` `NG-02` forbids it; checked `src/cli.mjs` and `src/installer.mjs`. This feature changes that rule only for an explicit opt-in (`FR-02`). |

---

## 2. Problem Statement & Value

### 2.1 Problem
- Coding agents start each session knowing nothing about a repository. Most of them (Codex, Antigravity, Cursor, Copilot and others) read `AGENTS.md` natively; Claude Code reads `CLAUDE.md` and reads `AGENTS.md` only through an import. A repository with neither file, or with two files that disagree, gives each tool a different picture.
- Writing the file by hand means rediscovering the same facts every time: what the project is, where things live, which commands must pass, which rules bind. Those facts already sit in the code, `docs/master-prd.md` and `docs/architecture.md`.
- `faber-spec pins … --repo` already writes into `AGENTS.md`, but never creates the rest of the file, and prints a hint when `CLAUDE.md` does not import it.

### 2.2 Expected Outcome
- One short `AGENTS.md` per repository with the same five parts everywhere, and a one-line `CLAUDE.md` that imports it, so every tool reads the same file.
- `faber-spec init` can create both files when asked, and never touches a file that exists.
- `faber-init-agents` fills the five parts from evidence and keeps them current, without overwriting what people wrote.

---

## 3. Explicit Non-Goals

- **NG-01:** No overwriting, merging into or deleting an existing `AGENTS.md` or `CLAUDE.md` by the scaffold step.
- **NG-02:** No scaffold by default: `init --yes` and a non-terminal run write nothing into a repository unless `--scaffold-agents` is given.
- **NG-03:** No instruction files for other tools (`GEMINI.md`, Cursor rule files, Copilot files). `AGENTS.md` plus the `CLAUDE.md` bridge is the whole set.
- **NG-04:** No duplication of Master PRD, architecture or coding-standards content in `AGENTS.md`. It summarizes and links.
- **NG-05:** No change to pins: the pins block stays managed by `faber-spec pins`, and `faber-init-agents` leaves it untouched.
- **NG-06:** No scaffold step in `uninstall`, and `uninstall` never removes a scaffolded file.

---

## 4. Functional Requirements

### FR-01: `AGENTS.md` Template
- The package ships `templates/agents.md`: a plain Markdown file with no frontmatter (agents read `AGENTS.md` as ordinary text), five sections in this order: **Project** (what it is, one short paragraph), **Map** (where the main code, docs and tests live), **Gates** (the commands that must pass before a change is done), **Rules** (the binding rules for code and documents, with links), **Working here** (how an agent should proceed: read order, what not to touch).
- The first line is a marker comment (`<!-- faber-init-agents: scaffold -->`) that says the file still holds placeholders. `faber-init-agents` removes it when it has filled the sections. Placeholders are bracketed prompts, never invented facts.
- A repository's own `docs/templates/agents.md` takes the place of the shipped template, as for the other templates.

### FR-02: Optional Scaffold Step in `init`
- `faber-spec init --scaffold-agents` creates, in the root of the Git repository that contains the current folder, `AGENTS.md` from the template (when absent) and `CLAUDE.md` containing exactly the line `@AGENTS.md` and a line feed (when absent). The repository root is the nearest ancestor holding a `.git` entry, a folder or a file, so worktrees and submodules resolve to their own root.
- **Prompt before any change, writes last.** Interactive `init` (a terminal, no `--yes`, no `--preview`) offers the step as one checklist item, unchecked by default, answered together with the other screens before anything on disk changes. It is offered only when the current folder is inside a Git repository, at least one of the two files is absent, and at least one tool remains selected. Cancelling the screen cancels `init` with nothing modified, as before. The files are written only after the skills and the pins were installed successfully; if either fails, or `init` stops early, no repository file is written.
- Neither file is ever overwritten or edited. A file counts as existing when anything is at its path, including a symlink (even a broken one) or a directory; the step then skips it and names it, without reading it.
- If a regular `CLAUDE.md` exists and has no line that imports `AGENTS.md` (`@AGENTS.md` or `@./AGENTS.md`, LF or CRLF), the step leaves it as is and prints the one line to add (`@AGENTS.md`), as `pins --repo` does. For any other entry type (directory, symlink) it prints no hint.
- `--preview` lists what would be created or skipped and writes nothing. `--scaffold-agents` outside a Git repository fails before anything is installed (with or without `--preview`), exits non-zero, with a message naming the problem and no change on disk.
- Each file is reported as created or skipped.

### FR-03: `faber-init-agents` Skill
- A new skill `faber-init-agents` (listed with the other skills and installed with them for every tool) creates or refreshes the repository's `AGENTS.md` from evidence: the repository's manifests, scripts and CI for **Map** and **Gates**, `docs/master-prd.md` for **Project**, `docs/architecture.md` and its rules for new code (and the repository's coding-standard exceptions) for **Rules**.
- It starts only when the user asks for it by name and never as a side effect of another skill.
- It uses the repository's `docs/templates/agents.md`, else the shipped template, for a new file.
- Every command and path it writes is verified to exist; a fact it cannot verify becomes a visible gap line, not a guess.
- On refresh it edits only the five sections, keeps text people added, and leaves the FaberSEP pins block (between its markers) and any other content outside the five sections untouched.
- When `AGENTS.md` exists but holds none of the five sections (for example one that `faber-spec pins --repo` created with only the pins block), it inserts the five sections from the template above the pins block and leaves the block byte for byte as it was.
- It ensures `CLAUDE.md` imports `AGENTS.md` only by asking first when `CLAUDE.md` exists without the import; it creates the one-line file when `CLAUDE.md` is absent.
- `AGENTS.md` stays short: a target of at most about 100 lines, linking to documents instead of copying them.

### FR-04: Packaging
- `skills/faber-init-agents/SKILL.md` follows the skill naming and design rules, `templates/agents.md` ships in the package, and the skill has a guide page under `docs/skills/` listed in the skills index, the README and the user guide.
- The skill appears in `faber-spec status` and in every tool's install like the other skills, with no installer code change beyond the skills list.

### FR-05: Idle Footprint
- The skill declares no pin and adds nothing to the always-on block. `templates/agents.md` ships without a companion pin declaration (`06` `FR-13` applies to FaberSEP documents under `docs/`, not to a tool entry file), and it is read only by the scaffold step and the skill.

### FR-06: Uninstall
- `faber-spec uninstall` never touches a scaffolded `AGENTS.md` or `CLAUDE.md` (they belong to the repository). Its closing note is widened to say that `docs/`, `AGENTS.md` and `CLAUDE.md` in repositories were not touched.

### FR-07: Safe Writes
- The scaffold creates each file with an exclusive-create write, so a file that appears between the check and the write is not overwritten; that file is reported as skipped.

### FR-08: Contracts Updated With This Change
- The same change updates `02` (`NG-02`, `FR-01`: init writes into a repository only for this explicit opt-in, and the checklist gains one screen item) and `06` (`NG-04`: same carve-out), so no spec contradicts another.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["faber-spec init in a repository"] --> B{"--scaffold-agents or checklist item chosen?"}
    B -->|No| Z["Install as before; repository untouched"]
    B -->|Yes| C["Install skills and pins"]
    C --> D{"AGENTS.md at path?"}
    D -->|Yes| E["Skip, name it"]
    D -->|No| F["Create from template"]
    F --> G{"CLAUDE.md at path?"}
    E --> G
    G -->|Yes| H["Skip; hint if no @AGENTS.md import"]
    G -->|No| I["Create with @AGENTS.md"]
    F --> J["User runs faber-init-agents to fill the placeholders"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Not inside a Git repository** | Interactive: the item is not offered. `--scaffold-agents`: fail before installing, nothing written. |
| **`AGENTS.md` and `CLAUDE.md` both exist** | Nothing is written; both are named as skipped. |
| **`CLAUDE.md` exists without the import** | Left as is; the line to add is printed. |
| **`AGENTS.md` is a symlink, broken or not** | Counts as existing; skipped. |
| **Template file unreadable** | The step reports the error, writes nothing and exits non-zero after the install result is printed. |
| **Install or pins failed** | No repository file is written (`FR-02`). |
| **`CLAUDE.md` is a directory or a broken symlink** | Skipped without reading; no hint, no crash. |
| **`AGENTS.md` holds only a pins block** | `faber-init-agents` adds the five sections above the block and leaves the block untouched (`FR-03`). |
| **Repository is read-only or a write fails** | The failed write is reported, the exit code is non-zero, and an already created file stays. |
| **`faber-init-agents` finds no Master PRD or architecture** | Fills what the code shows and marks the rest as visible gaps. |

---

## 7. Decisions & Rejected Alternatives

| Decision | Rejected option(s) | Reason | Link |
| :--- | :--- | :--- | :--- |
| The scaffold is an explicit opt-in (flag or unchecked checklist item) | On by default | `02` `NG-02` says `init` does not edit repositories; an opt-in keeps that true unless asked. | private |
| `CLAUDE.md` is one line importing `AGENTS.md` | A symlink or a copy of the content | An import survives tools and platforms that do not follow links and cannot drift. | private |
| The skill is separate from the scaffold | The scaffold fills the content itself | Filling needs reading the repository, which a deterministic installer step cannot do. | private |

---

## 8. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Should `uninstall` offer to remove scaffolded files? | Scope | `Resolved` (owner, 2026-12-24): no, they belong to the repository (`FR-06`). |

---

## 9. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-23 | discussion | whole spec | Claude Sonnet 5.5 (medium) | Gemini 4 Neon (medium) | done | private |
| 2026-12-23 | approval | whole spec | Claude Sonnet 5.5 | none | Approved by the two-model discussion; the owner decides at the pull request | private |
| 2026-12-24 | approval | whole spec, with `OQ-01` answered: no | - | - | approved by the owner | - |
