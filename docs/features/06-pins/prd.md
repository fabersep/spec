---
id: feature.pins.prd
type: prd
feature: pins
status: draft
last_updated: 2026-12-02
---

# Pins: Always-On Skill Rules (`faber-spec pins`) — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, user goals, functional requirements (`FR-01`–`FR-09`), boundaries, and edge cases for **pins**: short, conditional rules that a skill or rule file declares and that the user can turn on so they apply in every agent session, even when the skill itself is never invoked (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`PIN-` prefix). Builds on `02-cli-installer-and-cross-model-discuss` (`init`, `status`, `uninstall`) and generalizes and supersedes `04-coding-standards` `FR-02` (the single-purpose standards always-on block, never built).

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Pin declaration in skills and rule files** | `v0.5` | `P0 (Must Have)` | FaberSEP Spec maintainer, skill author | `Planned` |
| **Pin listing with exact text (`init`, `pins`)** | `v0.5` | `P0 (Must Have)` | Developer using AI coding agents | `Planned` |
| **Turn pins on and off, all off by default** | `v0.5` | `P0 (Must Have)` | Developer using AI coding agents | `Planned` |
| **Global scope (managed block in each engine's global instruction file)** | `v0.5` | `P0 (Must Have)` | Developer who works on many repositories from one place | `Planned` |
| **Repository scope and per-repository override** | `v0.5` | `P0 (Must Have)` | Developer who wants pins only in chosen repositories | `Planned` |
| **First pins: spec-first, coding standards, documentation rules, release rules** | `v0.5` | `P0 (Must Have)` | Developer using AI coding agents | `Planned` |
| **Stale install warning (staged skills or pin text older than the package)** | `v0.5` | `P1 (Should Have)` | Developer who upgrades the package | `Planned` |
| **Local web page to browse skills and toggle pins** | `v0.6` | `P2 (Later)` | Developer who prefers a visual list | `Planned` |

---

## 2. Problem Statement & Value

### 2.1 Problem
- Skills load only when the agent decides to call them. Some of their rules matter exactly at moments when no skill is being called: before building a capability (is there an approved spec?), before writing code (load the coding standards), while editing a spec document by hand (keep it `draft` until the owner approves), and while writing a commit or pull request title in a repository that releases automatically. Because these rules live inside the skill body, agents skip them whenever they do not think of the skill.
- Repository instruction files (`AGENTS.md`, `CLAUDE.md`) are not a reliable home either: an agent session started in one folder does not load the instruction files of other repositories it edits, so a developer who works on many repositories from one main project never gets those rules.
- Putting whole rule sets (for example the 8 KB universal coding standards) into every session would cost tokens and attention in every session and would clash with repositories that define their own standards.

### 2.2 Expected Outcome
- Each skill or rule file may declare one short **pin**: the part of its rules that must hold in every session. Most skills declare none.
- The developer sees every skill, its description and the exact pin text, and turns pins on one at a time (or all at once). Nothing is pinned until they do.
- Turned-on pins are written once, as a small managed block, into each selected engine's global instruction file (global scope), or into a chosen repository's `AGENTS.md` (repository scope). A repository can turn a pin off for itself.
- Every pin names the condition under which it applies (for example "in a repository that has `docs/features/`"), so a global pin never misfires in a repository it does not fit.

---

## 3. Explicit Non-Goals

- **NG-01:** No full rule sets in the always-on block. A pin is a short trigger or rule (`FR-01` limits), never the body of a skill or the full coding standards.
- **NG-02:** No machine evaluation of pin conditions. The agent reads the condition and applies it; the installer does not inspect repositories to decide which pins apply.
- **NG-03:** No change to how skills are installed, discovered or invoked. Skills stay installed by default and load on demand exactly as before.
- **NG-04:** No editing of repository files by `init`. Only an explicit repository-scope pins command writes to a repository (`02-cli-installer-and-cross-model-discuss` `NG-02` stays true for `init`).
- **NG-05:** No web page in `v0.5`. The local web page (scope matrix, `P2`) is a later release.
- **NG-06:** No new release automation in this feature. The release-rules pin describes the convention; installing a release workflow into a repository is a separate feature.

---

## 4. Functional Requirements

### FR-01: Pin Declaration
- A skill (`skills/<name>/SKILL.md`) or a rule file (`rules/<name>.md`) may declare at most one pin in its frontmatter: a stable pin ID and the pin text. A source without a pin declares nothing and is shown as having no pin.
- Pin text rules, checked by the package's own tests:
  - At most 300 characters, written in English, as one or two plain sentences.
  - States its own condition (for example "In a repository that has `docs/features/`, …" or "If the `faber-standards` skill is available, …"), so it is safe in any repository and with any tool that reads the file without the skill.
  - Contains no machine paths, personal data, or secrets.
- The total text of all pins shipped in a release stays at or below 1,500 characters, so turning on every pin adds a small, fixed amount to each session.
- The pin ID is the short name the user types (for example `new-feature`, `standards`, `docs`, `release`) and never changes once released.

### FR-02: First Pins Shipped in `v0.5`

| Pin ID | Source | Pin intent (final wording set during implementation, within `FR-01`) |
| :--- | :--- | :--- |
| `new-feature` | `faber-new-feature` skill | In a repository with `docs/features/`: before building a new capability, an approved spec must exist there; if none exists, run `faber-new-feature` first. When behavior changes, update that feature's PRD and acceptance criteria in the same change. |
| `standards` | `faber-standards` skill | If the `faber-standards` skill is available and the repository does not define its own coding standards: run it once per task before writing or changing non-trivial code. |
| `docs` | `rules/documentation-rules.md` | When editing FaberSEP documents (`docs/architecture.md`, `docs/master-prd.md`, `docs/features/`): keep frontmatter and IDs stable, update `last_updated`, and leave `status` as `draft` until the owner approves. |
| `release` | new `rules/release-rules.md` | In a repository with `release-please-config.json`: pull request titles and commit subjects follow Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:` …); never edit the package version or `CHANGELOG.md` by hand. |

- `faber-init-arch`, `faber-init-prd`, `faber-extract-features`, `faber-pr-review`, `faber-pr-review-and-fix` and `faber-discuss` ship without a pin: their rules apply only while they run, and their "start only when the user asks" rule is already in their always-loaded description.
- `rules/release-rules.md` is a new rule file holding the full release convention (the pin is its summary). It is packaged and staged like `rules/documentation-rules.md`.

### FR-03: Listing Skills and Pins
- `faber-spec pins` (and the pins step of interactive `init`) lists every staged skill and rule file with: its name, its one-line description, its pin ID and exact pin text (or `—` when it has none), and the pin's state (`on` or `off`) for the current scope.
- The list ends with the size of the block that the currently selected pins produce (characters and an approximate token count).
- `faber-spec pins --json` prints the same data as JSON for scripts and for the later web page.

### FR-04: Turning Pins On and Off
- All pins are **off** after a first install. Skills stay installed regardless of pin state.
- Interactive `init` shows the pin list (`FR-03`) as a checklist with every pin unchecked on a first install, and with the current state preserved on later runs.
- Commands:
  - `faber-spec pins on <id> [<id> …]` and `faber-spec pins off <id> [<id> …]`
  - `faber-spec pins on all` and `faber-spec pins off all`
  - `init --pins <id,…|all|none>` sets the pin selection non-interactively.
- `init --yes` without `--pins` keeps the existing pin state (sticky across upgrades) and turns nothing on in a first install.
- An unknown pin ID is rejected with the list of valid IDs, and nothing is written.
- `--preview` / `--dry-run` prints the exact block lines that would be added, changed or removed in each target file without writing.

### FR-05: Scope — Global or Repository
- A single setting, `global` (default) or `repository`, chosen in interactive `init` and with `init --pins-scope global|repository`.
- **Global:** turned-on pins are written as one managed block into each selected engine's global instruction file (same targets and Cursor notice as `04-coding-standards` `FR-02`: `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`; Cursor global is unsupported and prints a notice).
- **Repository:** no global block is written (an existing one is removed). The developer turns pins on per repository with `faber-spec pins on <id> --repo <path>`, which writes the managed block into that repository's `AGENTS.md`.
- **Per-repository override:** `faber-spec pins off <id> --repo <path>` (or `on`) records the override in that repository's managed block, whatever the scope. The global block states that a repository's own FaberSEP pins block overrides it, so an agent that reads the repository's `AGENTS.md` follows the repository.
- `faber-spec pins --repo <path>` lists the effective state for that repository: global state, repository override, and the result.

### FR-06: Managed Block Contract
- The block is delimited by exact markers `<!-- faber-spec:pins:start -->` and `<!-- faber-spec:pins:end -->` and contains a one-line heading (`FaberSEP pinned rules`), one line per turned-on pin tagged with its pin ID, and, in a repository block, one line per override.
- The block in each file is the single source of truth for that file's pin state; there is no separate state file that can drift.
- All `04-coding-standards` `FR-02` file-handling guarantees apply unchanged: create the file in UTF-8 with `\n` when missing; preserve every byte outside the block, including CRLF or LF line endings; remove only the block on opt-out; delete a file only if it is empty after removal; never stop other engines or skill linking on one file's error; exit non-zero if any block operation failed; during `uninstall`, remove blocks before deleting the staged store and keep the store if a block cannot be removed.
- Turning every pin off removes the block entirely.
- A repository block is written to `AGENTS.md`. If the repository has a `CLAUDE.md` that does not import `AGENTS.md`, the command says so and prints the one line to add (see `OQ-01`).

### FR-07: Pin Text Upgrades
- When a newer package changes the text of a turned-on pin, the next `init` (interactive or `--yes`) rewrites the block with the new text and lists the changed pins.
- When a newer package removes a pin, `init` removes its line from every block it manages and says so.
- Repository blocks are not rewritten by `init` (`NG-04`); `faber-spec pins --repo <path>` reports a repository block whose pin text is older than the installed package and prints the command that refreshes it.

### FR-08: Stale Install Warning
- `faber-spec status` and `init` compare the installed package version with the version of the staged skills and rules (`~/.faber/spec/`) and with the version recorded in each global block.
- When any of them is older, they print one warning line naming what is stale and the command that fixes it (`faber-spec init`).

### FR-09: Status and Uninstall
- `faber-spec status` shows, per engine: the global block state (`on` with pin IDs, `off`, `malformed`, or `unsupported`) and the pins scope.
- `faber-spec uninstall` removes the global blocks (`FR-06` order). It does not touch repository blocks (there is no state file that lists them, `FR-06`); it prints one line saying that repository blocks stay and how to remove one (`faber-spec pins off all --repo <path>`, run before uninstalling).

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Developer runs faber-spec init"] --> B["Choose tools (existing step)"]
    B --> C["Pins step: list skills, descriptions,<br/>exact pin text, block size"]
    C --> D{"Scope?"}
    D -->|Global| E["Write managed block with turned-on pins<br/>into each tool's global instruction file"]
    D -->|Repository| F["No global block"]
    F --> G["Developer runs faber-spec pins on id --repo path"]
    G --> H["Write managed block into that repository's AGENTS.md"]
    E --> I["Every agent session loads the pinned rules;<br/>each rule applies only where its condition holds"]
    H --> I
    E --> J["Optional: faber-spec pins off id --repo path<br/>records a repository override"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **First install with `--yes` and no `--pins`** | Skills installed, no pin turned on, no block written. |
| **Upgrade with `--yes` and no `--pins`** | Existing pin state kept per file; changed pin text refreshed (`FR-07`). |
| **Unknown pin ID** | Rejected with the list of valid pin IDs; nothing written; non-zero exit. |
| **`pins on` for a source without a pin** | Rejected with "this skill has no pin" and the list of valid pin IDs. |
| **Malformed markers (start without end, duplicate blocks)** | That file is reported `malformed` and left untouched; other files continue; non-zero exit. |
| **`--repo` path is not a Git repository or does not exist** | Rejected with a clear message; nothing written. |
| **Repository has `CLAUDE.md` without an `AGENTS.md` import** | Block written to `AGENTS.md`; the command prints the import line to add (`OQ-01`). |
| **Cursor is the only selected tool with global scope** | Skills installed; notice that Cursor global rules live in app settings; exit `0`. |
| **An older global standards block from `04-coding-standards` `FR-02` exists** | `init` converts it into the pins block with the `standards` pin turned on and removes the old block (the old block was specified but never released, so this is a safeguard only). |
| **Agent session started in another folder** | Global block applies; the repository override is seen only when the agent reads that repository's `AGENTS.md` (documented limitation; global block tells the agent to check it). |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Recommended Default | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Claude Code reads `CLAUDE.md`, not `AGENTS.md`. Should a repository-scope command also write the block into `CLAUDE.md` when it exists without an `AGENTS.md` import? | No: write only to `AGENTS.md` and print the import line to add, so the block exists in one place per repository. | `Open` |
| **OQ-02** | Name of the setting and commands. | "Pins" / `faber-spec pins`, pin IDs `new-feature`, `standards`, `docs`, `release`. | `Open` |
| **OQ-03** | Should repository scope exist in `v0.5`, or only global with per-repository overrides? | Ship both; repository scope reuses the same block contract and is small. | `Open` |
| **OQ-04** | Does `04-coding-standards` `FR-02` get marked superseded by this feature? | Yes: amend `04` to point to `06` and remove the `--standards-always-on` flags from its contract before they are built. | `Open` |
| **OQ-05** | Should `init` print a one-line hint after a first install that pins are available but off? | Yes, one line with `faber-spec pins`. | `Open` |
