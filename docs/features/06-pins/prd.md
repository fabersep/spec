---
id: feature.pins.prd
type: prd
feature: pins
status: verified
last_updated: 2026-12-02
---

# Pins: Always-On Skill Rules (`faber-spec pins`) — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, user goals, functional requirements (`FR-01`–`FR-10`), boundaries, and edge cases for **pins**: short, conditional rules that a skill or rule file declares and that the user can turn on so they apply in every agent session, even when the skill itself is never invoked (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`PIN-` prefix). Builds on `02-cli-installer-and-cross-model-discuss` (`init`, `status`, `uninstall`) and generalizes and supersedes `04-coding-standards` `FR-02` (the single-purpose standards always-on block, never built).

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Pin declaration in skills and rule files** | `v0.5` | `P0 (Must Have)` | FaberSEP Spec maintainer, skill author | `Implemented` |
| **Pin listing with exact text (`init`, `pins`)** | `v0.5` | `P0 (Must Have)` | Developer using AI coding agents | `Implemented` |
| **Turn pins on and off, all off by default** | `v0.5` | `P0 (Must Have)` | Developer using AI coding agents | `Implemented` |
| **Global pins (managed block in each tool's global instruction file)** | `v0.5` | `P0 (Must Have)` | Developer who works on many repositories from one place | `Implemented` |
| **Repository pins and per-repository overrides** | `v0.5` | `P0 (Must Have)` | Developer who wants pins only in chosen repositories, or not in one | `Implemented` |
| **First pins: spec-first, coding standards, documentation rules, release rules** | `v0.5` | `P0 (Must Have)` | Developer using AI coding agents | `Implemented` |
| **Stale install warning (staged skills or pin text older than the package)** | `v0.5` | `P1 (Should Have)` | Developer who upgrades the package | `Implemented` |
| **Local web page to browse skills and toggle pins** | `v0.6` | `P2 (Later)` | Developer who prefers a visual list | `Planned` |

---

## 2. Problem Statement & Value

### 2.1 Problem
- Skills load only when the agent decides to call them. Some of their rules matter exactly at moments when no skill is being called: before building a capability (is there an approved spec?), before writing code (load the coding standards), while editing a spec document by hand (do not mark it approved), and while writing a commit or pull request title in a repository that releases automatically. Because these rules live inside the skill body, agents skip them whenever they do not think of the skill.
- Repository instruction files (`AGENTS.md`, `CLAUDE.md`) are not a reliable home either: an agent session started in one folder does not load the instruction files of other repositories it edits, so a developer who works on many repositories from one main project never gets those rules.
- Putting whole rule sets (for example the 8 KB universal coding standards) into every session would cost tokens and attention in every session and would clash with repositories that define their own standards.

### 2.2 Expected Outcome
- Each skill or rule file may declare one short **pin**: the part of its rules that must hold in every session. Most skills declare none.
- The developer sees every skill, its description and the exact pin text, and turns pins on one at a time (or all at once). Nothing is pinned until they do.
- Turned-on pins are written once, as a small managed block, into each installed tool's global instruction file (global pins), and/or into a chosen repository's `AGENTS.md` (repository pins). A repository can turn a global pin off, or a pin on, for itself.
- Every pin names the condition under which it applies (for example "in a repository that has `docs/features/`"), so a global pin never misfires in a repository it does not fit.

---

## 3. Explicit Non-Goals

- **NG-01:** No full rule sets in the always-on block. A pin is a short condition and rule (`FR-01` limits), never the body of a skill or the full coding standards.
- **NG-02:** No machine evaluation of pin conditions. The agent reads the condition and applies it; the installer does not inspect repositories to decide which pins apply.
- **NG-03:** No change to how skills are installed, discovered or invoked. Skills stay installed by default and load on demand exactly as before.
- **NG-04:** No editing of repository files by `init` or `uninstall`. Only an explicit `faber-spec pins … --repo <path>` command writes to a repository (`02-cli-installer-and-cross-model-discuss` `NG-02` stays true for `init` and `uninstall`).
- **NG-05:** No stored "scope" mode and no separate state file. What is pinned is read from the managed blocks themselves (`FR-06`).
- **NG-06:** No web page in `v0.5`. The local web page (scope matrix, `P2`) is a later release.
- **NG-07:** No new release automation in this feature. The release-rules pin describes the convention; installing a release workflow into a repository is a separate feature.
- **NG-08:** No migration of the `04-coding-standards` `FR-02` block: it was specified but never released.

---

## 4. Functional Requirements

### FR-01: Pin Declaration
- A skill (`skills/<name>/SKILL.md`) or a rule file (`rules/<name>.md`) may declare at most one pin in its frontmatter with three parts: a stable **pin ID**, a **condition** (when the pin applies), and a **rule** (what the agent does). A source without a pin declares nothing and is shown as having no pin.
- The block line for a pin is the condition followed by the rule, so every pin line states where it applies and is safe in any repository and with any tool that reads the file without the skill.
- Limits, checked by the package's own tests:
  - Condition plus rule at most 300 characters per pin, in English, plain sentences.
  - All pins shipped in a release together at most 1,500 characters.
  - No home-folder path (`/Users/`, `/home/`, `C:\Users\`), no e-mail address, and no text matching the secret patterns the package already masks.
- The pin ID is the short name the user types (`new-feature`, `standards`, `docs`, `release`) and never changes once released.
- A rule file that declares a pin keeps the frontmatter that `rules/documentation-rules.md` already has (`trigger: manual`, `id`, `type`, `status`, `version` moving with the package version).

### FR-02: First Pins Shipped in `v0.5`

| Pin ID | Source | Condition | Rule (intent; final wording within `FR-01`) |
| :--- | :--- | :--- | :--- |
| `new-feature` | `faber-new-feature` skill | If the `faber-new-feature` skill is available and the repository has `docs/features/` | Before building a new capability, an approved spec must exist there; if none exists, run `faber-new-feature` first. When behavior changes, update that feature's PRD and acceptance criteria in the same change. |
| `standards` | `faber-standards` skill | If the `faber-standards` skill is available and the repository does not define its own coding standards | Run it once per task before writing or changing non-trivial code. |
| `docs` | `rules/documentation-rules.md` | When editing FaberSEP documents (`docs/architecture.md`, `docs/master-prd.md`, `docs/features/`) | Keep frontmatter and IDs stable, update `last_updated`, and never set `status` to `verified` without the owner's approval. |
| `release` | new `rules/release-rules.md` | In a repository with `release-please-config.json` | Pull request titles and commit subjects follow Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:` …); never edit the package version or `CHANGELOG.md` by hand. |

- `faber-init-arch`, `faber-init-prd`, `faber-extract-features`, `faber-pr-review`, `faber-pr-review-and-fix` and `faber-discuss` ship without a pin: their rules apply only while they run, and their "start only when the user asks" rule is already in their always-loaded description.
- `rules/release-rules.md` is a new rule file holding the full release convention (the pin is its summary). It is packaged and staged like `rules/documentation-rules.md`.

### FR-03: Target Tools
- `faber-spec pins` acts on the tools where FaberSEP Spec is installed (as `faber-spec status` reports them) and accepts `--engine <list>` to narrow them, with the same tool names as `init`.
- Run before any install (or after `uninstall`), it prints that FaberSEP Spec is not installed, names `faber-spec init`, writes nothing, and exits non-zero. The one exception is `faber-spec pins reset <id|all> --repo <path>`, which only removes entries from a repository's `AGENTS.md` and works without an install, so repository blocks can be cleaned up after `uninstall` (`FR-10`).
- Global instruction files per tool, as in `04-coding-standards` `FR-02`: Claude Code `~/.claude/CLAUDE.md`, Codex `~/.codex/AGENTS.md`, Antigravity `~/.gemini/GEMINI.md`. Cursor has no global file: a global pin command for Cursor alone prints that Cursor global rules live in its app settings, writes nothing, and exits `0`; repository pins work for Cursor through `AGENTS.md`.

### FR-04: Listing Skills and Pins
- `faber-spec pins` lists every staged skill and rule file with: its name, its one-line description, its pin ID, condition and rule (or `—` when it has none), and its global state (`on` or `off`).
- When the installed tools' global blocks disagree about a pin, its state shows per tool (for example `on: claude-code; off: antigravity`).
- The list ends with the size of the block that the currently turned-on pins produce (characters and an approximate token count).
- `faber-spec pins --json` prints the same data as JSON for scripts and for the later web page.

### FR-05: Turning Global Pins On and Off
- All pins are **off** after a first install. Skills stay installed regardless of pin state.
- After a first install that leaves every pin off, `init` prints one line saying that pins are available and off, naming `faber-spec pins`, followed by the link to the user guide's pins section.
- Interactive `init` keeps the pins step short: a checklist with one line per pin (its ID and the skill or rule file it comes from), every pin unchecked on a first install and in its current global state on later runs, and one line pointing to the user guide's pins section on GitHub and to `faber-spec pins` for the full text. It prints no skill descriptions and no pin text (owner feedback after `v0.5.0`, 2026-12-02).
- Commands (global, on every target tool):
  - `faber-spec pins on <id> [<id> …]` and `faber-spec pins off <id> [<id> …]`
  - `faber-spec pins on all` and `faber-spec pins off all`
  - `init --pins <id,…|all|none>` sets the global selection non-interactively.
- `init --yes` without `--pins` keeps each tool's existing global block (sticky across upgrades). A tool that `init` installs for the first time while other tools already have global pins gets the union of the pins on in those blocks, and `init` names the pins it added.
- An unknown pin ID, or the name of a skill without a pin, is rejected with the list of valid pin IDs; nothing is written; the exit status is non-zero.
- `--preview` / `--dry-run` prints the exact block lines that would be added, changed or removed in each target file without writing.

### FR-06: Managed Block Contract
- The block is delimited by exact markers `<!-- faber-spec:pins:start -->` and `<!-- faber-spec:pins:end -->`.
- Its first line inside the markers is a heading that names the package version that wrote it: `FaberSEP pinned rules (@fabersep/spec <version>)`.
- In a **global** block, the heading is followed by one line: "A repository's own FaberSEP pins block in its AGENTS.md overrides these pins; when you work in another repository, check that file." Then one line per turned-on pin, tagged with its pin ID.
- In a **repository** block, the heading is followed by one line per entry, each tagged with its pin ID: a turned-on pin (its full condition and rule) or an override that turns a global pin off ("Ignore the global FaberSEP pin `<id>` in this repository.").
- The block in each file is the only record of that file's pins; there is no separate state file (`NG-05`).
- Turning every pin off in a global file removes the block. A repository block is removed only by `faber-spec pins reset` (`FR-07`).
- All `04-coding-standards` `FR-02` file-handling guarantees apply unchanged: create the file in UTF-8 with `\n` when missing; preserve every byte outside the block, including CRLF or LF line endings; remove only the block; delete a file only if it is empty (whitespace only) after removal; a malformed block (start without end, or more than one block) is reported and left untouched; one file's error never stops other tools or skill linking; the exit status is non-zero if any block operation failed.

### FR-07: Repository Pins and Overrides
- `faber-spec pins on <id> --repo <path>` adds that pin to the repository's block (creating the block and, if needed, `AGENTS.md`).
- `faber-spec pins off <id> --repo <path>` records an override that turns the global pin off in that repository (and removes the same pin's `on` entry if the repository had one).
- `faber-spec pins reset <id|all> --repo <path>` removes that pin's entry (or every entry) from the repository block; an empty repository block is removed.
- `faber-spec pins --repo <path>` lists, per pin: its global state, the repository entry (`on`, `off`, or none), and the effective result.
- `--repo` must point inside a Git repository; the block goes into `AGENTS.md` at the repository root. Otherwise the command prints a clear error, writes nothing, and exits non-zero.
- When Claude Code is installed and the repository has no `CLAUDE.md`, or a `CLAUDE.md` that does not import `AGENTS.md`, the command prints the one line to add (`@AGENTS.md`) so Claude Code sees the block. The block itself is written only to `AGENTS.md` (shared rules live in one place; `CLAUDE.md` imports `AGENTS.md`).

### FR-08: Pin Text Upgrades
- When a newer package changes the condition or rule of a turned-on pin, the next `init` (interactive or `--yes`) rewrites each global block with the new text and the new version heading, and lists the changed pins.
- `init` also updates the heading of every global block written by an older version, even when no pin text changed; unchanged pins are not listed as updated.
- When a newer package no longer ships a pin, `init` removes its line from every global block and names it.
- Repository blocks are not rewritten by `init` (`NG-04`). `faber-spec pins --repo <path>` reports a repository block written by an older version whose pin text differs from the installed text, and prints the command that refreshes it (`faber-spec pins on <id> --repo <path>`, which rewrites the entry with the current text).

### FR-09: Stale Install Warning
- `faber-spec status` and `init` compare the installed package version with: the staged skills and rules (`~/.faber/spec/`), or for a `--link` install the linked checkout's package version; and the version in each global block heading.
- When any of them is older than the installed package, `status` prints one warning line naming what is stale and the command that fixes it (`faber-spec init`, or for a `--link` install, updating the linked checkout and running `faber-spec init --link`).
- `init` refreshes the staged store and global blocks itself (`FR-08`) and reports what it refreshed instead of warning; it warns only for what it cannot refresh (a `--link` checkout older than the installed package) and, under `--preview`, lists what it would refresh.

### FR-10: Status and Uninstall
- `faber-spec status` shows, per tool: the global block state (`on` with pin IDs, `off`, `malformed`, or `unsupported` for Cursor) and the version in its heading.
- `faber-spec uninstall` removes the global blocks before deleting the staged store (`04-coding-standards` `FR-02` order); if a block cannot be removed, the store is kept, the file is named, and the exit status is non-zero. `uninstall --engine <id>` removes only that tool's block.
- `uninstall` never touches repository blocks (`NG-04`); it prints one line saying that repository blocks stay and that `npx @fabersep/spec pins reset all --repo <path>` removes one.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Developer runs faber-spec init"] --> B["Choose tools (existing step)"]
    B --> C["Pins step: list skills, descriptions,<br/>pin condition and rule, block size"]
    C --> D{"Turn pins on globally?"}
    D -->|Some or all| E["Write managed block into each<br/>tool's global instruction file"]
    D -->|None| F["No global block; one-line hint"]
    F --> G["faber-spec pins on id --repo path"]
    G --> H["Write managed block into that repository's AGENTS.md"]
    E --> I["Every agent session loads the pinned rules;<br/>each rule applies only where its condition holds"]
    H --> I
    E --> J["faber-spec pins off id --repo path<br/>records a repository override"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **First install with `--yes` and no `--pins`** | Skills installed, no pin turned on, no block written, one-line pins hint. |
| **Upgrade with `--yes` and no `--pins`** | Each tool's global block kept; changed pin text refreshed (`FR-08`). |
| **New tool added on upgrade while others have pins** | It gets the union of pins on in the other blocks; `init` names them. |
| **`pins` before any install** | Error naming `faber-spec init`; nothing written; non-zero exit. |
| **Unknown pin ID, or a skill without a pin** | Rejected with the list of valid pin IDs; nothing written; non-zero exit. |
| **Malformed markers (start without end, two blocks)** | That file reported `malformed` and left untouched; other files continue; non-zero exit. |
| **`--repo` path outside a Git repository** | Clear error; nothing written; non-zero exit. |
| **Repository without `CLAUDE.md`, or with one that does not import `AGENTS.md`, and Claude Code installed** | Block written to `AGENTS.md`; the command prints the `@AGENTS.md` line to add. |
| **Cursor is the only target of a global pin command** | Notice that Cursor global rules live in its app settings; nothing written; exit `0`. |
| **Global blocks disagree between tools** | `pins` shows the state per tool; `pins on/off` brings every target tool to the same state. |
| **Agent session started in another folder** | Global block applies and tells the agent to check the target repository's `AGENTS.md` pins block; the override is followed when the agent reads it (documented limitation). |
| **`--link` install** | Stale check uses the linked checkout's version (`FR-09`); pins work the same. |

---

## 7. Docs and Contracts to Update at Implementation

- `CONTRIBUTING.md`: the "Zero idle tokens" bullet allows the opt-in pins block (instead of "at most one managed trigger line").
- `docs/architecture.md`: the always-on opt-in row and invariant point to pins; module table adds the pins command.
- `docs/guide.md` and `README.md`: a short pins section with the list command and an example.
- `04-coding-standards/prd.md`: `FR-02` marked superseded by this feature (done with this spec).

---

## 8. Open Questions & Dependencies

| ID | Question / Dependency | Resolution | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Should a repository pins command also write the block into `CLAUDE.md`? | No. The intended convention is that `CLAUDE.md` imports `AGENTS.md`, so shared rules live in one place. Write only to `AGENTS.md`; print the import line when it is missing (`FR-07`). | `Resolved` |
| **OQ-02** | Name of the feature and commands. | "Pins" / `faber-spec pins`, pin IDs `new-feature`, `standards`, `docs`, `release`. | `Resolved` |
| **OQ-03** | Repository pins in `v0.5`, or only global pins with overrides? | Both, using the same block contract. | `Resolved` |
| **OQ-04** | Mark `04-coding-standards` `FR-02` superseded? | Yes (done with this spec). | `Resolved` |
| **OQ-05** | One-line hint after a first install that pins are available but off? | Yes (`FR-05`). | `Resolved` |
| **OQ-06** | Store a `global` or `repository` scope mode? | No. Global commands manage global blocks, `--repo` commands manage repository blocks; blocks are the only record (`NG-05`). Same user choice as decided, without a state file. | `Resolved` |
| **OQ-07** | How is a repository override cleared, as opposed to turned off? | `faber-spec pins reset <id|all> --repo <path>` (`FR-07`); `pins off --repo` always means "off in this repository". | `Resolved` |
