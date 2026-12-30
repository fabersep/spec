---
id: feature.pins.prd
type: prd
feature: pins
status: in_review
last_updated: 2026-12-30
---

# Pins: Always-On Skill Rules (`faber-spec pins`) — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, user goals, functional requirements (`FR-01`–`FR-14`), boundaries, and edge cases for **pins**: short, conditional rules that a skill or rule file declares and that the user can turn on so they apply in every agent session, even when the skill itself is never invoked (**WHAT** and **WHY**). Verification scenarios live in [acceptance_criteria.md](acceptance_criteria.md) (`PIN-` prefix). Builds on `02-cli-installer-and-cross-model-discuss` (`init`, `status`, `uninstall`) and generalizes and supersedes `04-coding-standards` `FR-02` (the single-purpose standards always-on block, never built).

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Pin declaration in skills and rule files** | `v0.5` | `P0 (Must Have)` | FaberSEP Spec maintainer, skill author | `Implemented` |
| **Pin listing with exact text (`init`, `pins`)** | `v0.5` | `P0 (Must Have)` | Developer using AI coding agents | `Implemented` |
| **Turn pins on and off (most off by default, core pins default-on)** | `v0.5` | `P0 (Must Have)` | Developer using AI coding agents | `Implemented` |
| **Global pins (managed block in each tool's global instruction file)** | `v0.5` | `P0 (Must Have)` | Developer who works on many repositories from one place | `Implemented` |
| **Repository pins and per-repository overrides** | `v0.5` | `P0 (Must Have)` | Developer who wants pins only in chosen repositories, or not in one | `Implemented` |
| **First pins: spec-first, coding standards, documentation rules, release rules** | `v0.5` | `P0 (Must Have)` | Developer using AI coding agents | `Implemented` |
| **Stale install warning (staged skills or pin text older than the package)** | `v0.5` | `P1 (Should Have)` | Developer who upgrades the package | `Implemented` |
| **Default-on pins (preselected at install, added once on upgrade)** | `v0.8` | `P0 (Must Have)` | Developer using AI coding agents | `Implemented` |
| **Project context pin (Master PRD and architecture as the project's constitution)** | `v0.8` | `P0 (Must Have)` | Developer using AI coding agents | `Implemented` |
| **Independent coding reminder for every code change** | Next release | P0 | Developers and coding agents | `Implemented` |
| **Template pins (one per FaberSEP document template)** | `v0.8` | `P0 (Must Have)` | Developer using AI coding agents | `Implemented` |
| **Local web page to browse skills and toggle pins** | `v0.6` | `P2 (Later)` | Developer who prefers a visual list | `Planned` |

---

## 2. Problem Statement & Value

### 2.1 Problem
- Skills load only when the agent decides to call them. Some of their rules matter exactly at moments when no skill is being called: before building a capability (is there an approved spec?), before writing code (load the coding standards), while editing a spec document by hand (do not mark it approved), and while writing a commit or pull request title in a repository that releases automatically. Because these rules live inside the skill body, agents skip them whenever they do not think of the skill.
- Repository instruction files (`AGENTS.md`, `CLAUDE.md`) are not a reliable home either: an agent session started in one folder does not load the instruction files of other repositories it edits, so a developer who works on many repositories from one main project never gets those rules.
- Putting whole rule sets (for example the 8 KB universal coding standards) into every session would cost tokens and attention in every session and would clash with repositories that define their own standards.
- The project's Master PRD and architecture document are read only inside the skills that need them. In everyday work outside a skill, an agent opens them only when it happens to think of them: in a controlled run with the documents present in the repository but not pointed to, the agent opened them in 1 of 18 runs. A project's direction and its recorded decisions then do not reach the agent at all. Putting the full documents into every prompt is not the answer either: in a large project they are long, and most of them do not bear on a given task.
- Document templates are read only inside the skills. When an agent writes or reshapes a FaberSEP document in a normal conversation (for example at the end of a design talk), nothing tells it that a template exists, so the document's shape is left to the model.

### 2.2 Expected Outcome
- Each skill or rule file may declare one short **pin**: the part of its rules that must hold in every session. Most skills declare none.
- The developer sees every skill, its description and the exact pin text, and turns pins on one at a time (or all at once). Most pins are off until the developer turns them on; a few pins that every FaberSEP project needs are **default-on**: preselected at install and easy to turn off (`FR-11`).
- A default-on **project context pin** tells the agent that the Master PRD and architecture document are the project's constitution, to read the parts that bear on its task, and to check recorded decisions and lessons before proposing an alternative (`FR-12`). The pin points to the documents; it never carries their content.
- Default-on **template pins**, one per document template, tell the agent which FaberSEP template to follow when it writes that kind of document, with or without a skill (`FR-13`).
- Turned-on pins are written once, as a small managed block, into each installed tool's global instruction file (global pins), and/or into a chosen repository's `AGENTS.md` (repository pins). A repository can turn a global pin off, or a pin on, for itself.
- Every pin names the condition under which it applies (for example "in a repository that has `docs/features/`"), so a global pin never misfires in a repository it does not fit.

---

## 3. Explicit Non-Goals

- **NG-01:** No full rule sets or document content in the always-on block. A pin is a condition and rule (`FR-01` limits), never the body of a skill, the full coding standards, a template, or the text of a project's Master PRD or architecture document.
- **NG-02:** No machine evaluation of pin conditions. The agent reads the condition and applies it; the installer does not inspect repositories to decide which pins apply.
- **NG-03:** No change to how skills are installed, discovered or invoked. Skills stay installed by default and load on demand exactly as before.
- **NG-04:** No editing of repository files by `init` or `uninstall`. Only an explicit `faber-spec pins … --repo <path>` command writes to a repository (`02-cli-installer-and-cross-model-discuss` `NG-02` stays true for `init` and `uninstall`, apart from the explicit opt-in scaffold of `10-agents-md-scaffold`, which creates `AGENTS.md` and `CLAUDE.md` only when absent and never writes a pins block).
- **NG-05:** No stored "scope" mode and no separate state file. What is pinned is read from the managed blocks themselves (`FR-06`).
- **NG-06:** No web page in `v0.5`. The local web page (scope matrix, `P2`) is a later release.
- **NG-07:** No new release automation in this feature. The release-rules pin describes the convention; installing a release workflow into a repository is a separate feature.
- **NG-08:** No migration of the `04-coding-standards` `FR-02` block: it was specified but never released.
- **NG-09:** No check command for template conformance. A template pin tells the agent which template to follow; whether the result fits is left to review (owner decision, 2026-12-06).
- **NG-10:** No default-on state for the remaining opt-in first pins (`new-feature`, `release`); they stay off until turned on (`docs` and `standards` ship default-on in `v0.8` via `FR-11`).

---

## 4. Functional Requirements

### FR-01: Pin Declaration
- A skill (`skills/<name>/SKILL.md`) or a rule file (`rules/<name>.md`) may declare at most one pin in its frontmatter with three parts: a stable **pin ID**, a **condition** (when the pin applies), and a **rule** (what the agent does). A source without a pin declares nothing and is shown as having no pin.
- A document template (`templates/<name>.md`) may also have one pin (`FR-13`). Because a template's frontmatter is copied into every document written from it, the pin is not declared in the template file: it is declared in a companion declaration file next to it (`templates/<name>.pin.md`), with the same frontmatter fields a rule file uses. The pins listing reads these files as a third kind of source (skills, rule files, templates), they are staged with the templates, and the template file itself carries no pin text.
- A pin may be declared **default-on** together with the package version from which it is default-on (`pin-since`, `FR-11`).
- The block line for a pin is the condition followed by the rule, so every pin line states where it applies and is safe in any repository and with any tool that reads the file without the skill.
- Limits, checked by the package's own tests:
  - Condition plus rule at most 500 characters per pin, in English, plain sentences. The limit keeps a pin from turning into a skill body; it is never a reason to drop part of a rule. A pin must carry the rule's full meaning; when it does not fit, the full rule moves into its source file and the pin points there.
  - No limit on all pins together: the developer chooses which pins are on, and the listing (`FR-04`) and `init` (`FR-11`) show the size of the resulting block.
  - No home-folder path (`/Users/`, `/home/`, `C:\Users\`), no e-mail address, and no text matching the secret patterns the package already masks.
- The pin ID is the short name the user types (`new-feature`, `standards`, `docs`, `release`) and never changes once released.
- A rule file that declares a pin keeps the frontmatter that `rules/documentation-rules.md` already has (`trigger: manual`, `id`, `type`, `status`, `version` moving with the package version).

### FR-02: First Pins Shipped in `v0.5`

| Pin ID | Source | Condition | Rule (intent; final wording within `FR-01`) |
| :--- | :--- | :--- | :--- |
| `new-feature` | `faber-new-feature` skill | If the `faber-new-feature` skill is available and the repository has `docs/features/` | Before building a new capability, an approved spec must exist there; if none exists, run `faber-new-feature` first. When behavior changes, update that feature's PRD and acceptance criteria in the same change. |
| `standards` | `faber-standards` skill | If the `faber-standards` skill is available | Run it once per task before writing or changing non-trivial code. Follow project standards first and apply compatible rules to the remaining concerns. |
| `docs` | `rules/documentation-rules.md` | When editing FaberSEP documents (`docs/architecture.md`, `docs/master-prd.md`, `docs/features/`) | Keep frontmatter and IDs stable, update `last_updated`, and never set `status` to `verified` without the owner's approval. |
| `release` | new `rules/release-rules.md` | In a repository with `release-please-config.json` | Pull request titles and commit subjects follow Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:` …); never edit the package version or `CHANGELOG.md` by hand. |

- `faber-init-arch`, `faber-init-master-prd`, `faber-extract-features`, `faber-pr-review` and `faber-discuss` ship without a pin: their rules apply only while they run, and their "start only when the user asks" rule is already in their always-loaded description.
- `rules/release-rules.md` is a new rule file holding the full release convention (the pin is its summary). It is packaged and staged like `rules/documentation-rules.md`.
- Pins added later: the project context pin (`FR-12`), the template pins (`FR-13`), and the decision record and lesson pins of `09-decision-records-and-lessons`.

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
- After a first install, only the default-on pins (`FR-11`) are on; every other pin is **off**. Skills stay installed regardless of pin state.
- After a first install that leaves every pin off, `init` prints one line saying that pins are available and off, naming `faber-spec pins`, followed by the link to the user guide's pins section.
- Interactive `init` keeps the pins step short: a checklist with one line per pin (its ID and the skill or rule file it comes from), on a first install the default-on pins checked and every other pin unchecked, on later runs each pin in its current global state, and one line pointing to the user guide's pins section on GitHub and to `faber-spec pins` for the full text. Submitting the interactive checklist unchanged (the exact initial checked set) preserves distinct per-tool global pin settings and matches `--preview` for equivalent installation plans, while still applying first-time inheritance for newly installed tools from tools that remain installed (excluding any tool deselected in the same run). It prints no skill descriptions and no pin text (owner feedback after `v0.5.0`, 2026-12-02).
- Commands (global, on every target tool):
  - `faber-spec pins on <id> [<id> …]` and `faber-spec pins off <id> [<id> …]`
  - `faber-spec pins on all` and `faber-spec pins off all`
  - `init --pins <id,…|all|none>` sets the global selection non-interactively.
- `init --yes` without `--pins` turns the default-on pins on for a tool installed for the first time, and keeps each existing tool's global block (sticky across upgrades), apart from the one-time addition of newly shipped default-on pins (`FR-11`). A tool that `init` installs for the first time while other tools already have global pins gets the union of the pins on in those blocks, and `init` names the pins it added.
- An unknown pin ID, or the name of a skill without a pin, is rejected with the list of valid pin IDs; nothing is written; the exit status is non-zero.
- `--preview` / `--dry-run` prints the exact block lines that would be added, changed or removed in each target file without writing.

### FR-06: Managed Block Contract
- The block is delimited by exact markers `<!-- faber-spec:pins:start -->` and `<!-- faber-spec:pins:end -->`.
- Its first line inside the markers is a heading that names the package version that wrote it: `FaberSEP pinned rules (@fabersep/spec <version>)`.
- In a **global** block, the heading is followed by one line: "A repository's own FaberSEP pins block in its AGENTS.md overrides these pins; when you work in another repository, check that file." Then one line per turned-on pin, tagged with its pin ID.
- In a **repository** block, the heading is followed by one line per entry, each tagged with its pin ID: a turned-on pin (its full condition and rule) or an override that turns a global pin off ("Ignore the global FaberSEP pin `<id>` in this repository.").
- The block in each file is the only record of that file's pins; there is no separate state file (`NG-05`).
- Turning every pin off in a global file removes the block. A repository block is removed only by `faber-spec pins reset` (`FR-07`).
- All `04-coding-standards` `FR-02` file-handling guarantees apply unchanged: create the file in UTF-8 with `\n` when missing; preserve every byte outside the block, including CRLF or LF line endings and files with 0, 1, or 2+ trailing newlines (without adding any separate state file, `NG-05`): adding a block to a non-empty file inserts a single line ending before the block, removing an EOF block strips the block's trailing line ending plus exactly one preceding line ending when present (so newly added EOF blocks round-trip byte-for-byte across 0, 1, or 2+ trailing newlines, and a legacy EOF block preceded by a blank line leaves the user's trailing line ending intact; because `NG-05` forbids a separate state file, a hand-edited EOF block with only a single preceding line ending is byte-identical to a block appended to a no-trailing-newline file and deterministically strips that single separator), and removing a non-EOF block (with user text after it) removes only the block and its trailing line ending without stripping preceding line endings; delete a file only if it is empty (whitespace only) after removal; a malformed block (start without end, or more than one block) is reported and left untouched; one file's error never stops other tools or skill linking; the exit status is non-zero if any block operation failed; and when a malformed block causes `init` to fail, `init` reports partial completion and the affected file accurately instead of printing clean-success "all pins off" or next-step messaging.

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

### FR-11: Default-On Pins
- A pin declared default-on is turned on in every global block that a first install writes, unless the developer unchecks it in the interactive step or passes `--pins` (`--pins none` turns every pin off).
- On an upgrade, `init` turns a default-on pin on for a tool only when the previous install predates the version from which the pin is default-on (`pin-since`): the tool's global block was written by a package version older than `pin-since`, or, when the tool has no global block, the previously staged package (read before `init` replaces it) is older than `pin-since`. A tool with no block and a previously staged package at or above `pin-since` had every pin turned off by the developer and stays without a block. This upgrade rule applies only to tools FaberSEP Spec was already installed for.
- A tool that `init` installs for the first time, while other tools are already installed, is a first install for that tool: it gets the default-on pins (unless unchecked or `--pins` says otherwise) together with the union of pins on in the other tools' blocks (`FR-05`). Pins the developer turned off in another tool's block are not carried over as "off". It names each pin it added and prints the command that turns it off (`faber-spec pins off <id>`). A default-on pin that the developer turned off later stays off on every following upgrade, because the block is then written by a version at or above the pin's `pin-since`.
- When a global block written by a version at or above a default-on pin's `pin-since` lacks that pin, the developer turned it off; `init` leaves it off.
- Repository blocks never change on their own (`NG-04`); default-on applies only to global blocks.
- After writing default-on pins, `init` prints one line with their IDs, the size of the block (characters and approximate tokens), and the command that lists them with their full text (`faber-spec pins`).
- The default-on pins (`v0.8`) are the `docs` and `standards` pins (`FR-02`), the project context pin (`FR-12`), the template pins (`FR-13`), and the lesson pin of `09-decision-records-and-lessons`; `new-feature`, `release`, and the decision record pin (`adr`, until its agent check passes per `09` `FR-04`) stay off by default.
- The next release adds `coding` under FR-14. The other pins keep their existing defaults.

### FR-12: Project Context Pin
- A new rule file, `rules/project-context.md`, holds the full rule: the Master PRD (`docs/master-prd.md`) and the architecture document (`docs/architecture.md`) are the project's constitution, written by the people who direct the project; before a task that changes code or specs, the agent reads the parts that bear on the task — including architecture §3 (`Rules for New Code`), matching component rows, and any linked detail documents under `docs/architecture/` (for example `ARC-22` and `ARC-43` for an API list or pagination change); before proposing an alternative, it checks the decisions and lessons the project has recorded (`docs/decisions/`, `docs/lessons/`, and the feature PRD's decisions section); the developer's current instructions take precedence over the documents, and when the two conflict the agent says so and asks instead of choosing silently; when a document is missing or plainly out of date, the agent says so and does not invent the missing part.
- `rules/project-context.md` (including its §1 constitution and §2.3 adherence statements) also aligns with the producer authority contract (`01-antigravity-spec-plugin` `FR-09`, `FR-10`): treat `Explicit requirement` entries as binding in scope (subject only to documented scoped exceptions), follow `Scoped default` entries by default or record a brief rationale in the PR description, commit message, code comment, or linked spec/decision when departing from them for review evaluation, treat `Local info` entries as informative context only, and on older unprefixed or stale guides verify backing evidence against current code, configuration and published contracts instead of assuming every prose note is binding.
- Its pin, `context`, is default-on. Condition: the repository has `docs/master-prd.md` or `docs/architecture.md`. Because `rules/project-context.md` is manual-triggered, the `context` pin is reworded to 495 characters (condition plus space plus rule, under the 500-character `FR-01` limit, vs 461 characters previously) so pin-only agents receive the split-guide and authority cue directly while preserving every `PIN-63` phrase and full details stay in `rules/project-context.md` (refreshing the measured default block size in §7 / `PIN-71` at implementation):

  > If the repository has docs/master-prd.md or docs/architecture.md: treat them as the project's constitution. Before changing code or specs, read the parts that bear on it (including §3 and docs/architecture/ links); check docs/decisions/, docs/lessons/ and the feature PRD's decisions before alternatives. Local info is non-binding; explain Scoped default departures. The developer's current instructions take precedence; on a conflict, say so and ask. Report missing or stale docs; never invent.

  Every existing meaning (`PIN-63`) is preserved verbatim alongside the new `PIN-99` cue: (1) constitution role → *"treat them as the project's constitution"*; (2) read-before-change step + §3 and split links → *"Before changing code or specs, read the parts that bear on it (including §3 and docs/architecture/ links)"*; (3) recorded decisions and lessons before alternatives → *"check docs/decisions/, docs/lessons/ and the feature PRD's decisions before alternatives"*; (4) authority-tier cue → *"Local info is non-binding; explain Scoped default departures"*; (5) developer's current instructions take precedence & say so and ask on conflict → *"The developer's current instructions take precedence; on a conflict, say so and ask"*; (6) missing or stale docs, never invent → *"Report missing or stale docs; never invent"*.
- The pin points to the documents and never carries their content (`NG-01`). Reading only the parts that bear on the task (including only the linked detail documents relevant to the touched component) keeps large documents affordable.
- Its effect is checked by running an agent session in a fixture repository whose Master PRD holds a rule relevant to the task and whose `docs/decisions/` holds a rejected alternative for it, and observing in the session transcript that the agent opens the Master PRD before its first edit and that it does not build or propose the rejected alternative without naming the record that rejected it.

### FR-13: Template Pins
- Each FaberSEP document template declares one default-on pin, named `template-<template name>`: `template-master-prd`, `template-architecture`, `template-feature-prd` and `template-feature-bdd` in this feature. The ADR and lesson templates of `09-decision-records-and-lessons` declare the `adr` and `lesson` pins instead, which also say when to propose such a record and to write it only on the developer's approval.
- Condition: the agent writes or restructures that kind of document (for example a feature PRD under `docs/features/`). Rule: follow the FaberSEP template for it at the staged template path (`~/.faber/spec/templates/<name>.md`); if the repository has its own template for that document in `docs/templates/`, follow that one instead.
- The pin applies with or without a skill, so a document written at the end of a normal conversation gets the same shape as one written by `faber-new-feature`. Its effect is checked by asking an agent, with the pin on and no skill invoked, to write a feature PRD, and comparing the result's section headings with the template's.
- Every install mode (copy or `--link`) makes the templates readable at the path the pins name.
- A template pin is turned off like any other pin, globally or per repository (`FR-05`, `FR-07`).

### FR-14: Independent coding reminder

- Declare `coding` in a separate manual rule file, `rules/coding.md`. Set it default-on from the first version that ships it, under FR-01 and FR-11. Include it in the measured block and published size. Apply existing explicit selections, one-time upgrades, opt-outs and repository overrides.
- Set `pin-condition` to `When writing or changing code,` and `pin-rule` to the remaining text starting with `follow`. Keep the combined line within 500 characters.

  > When writing or changing code, follow project rules and inspect similar code first. Reuse suitable components. Make the simplest change that meets the request and preserves unrelated behavior. Avoid speculative features, dependencies and abstractions. Check the result against the request.

- This reminder applies even to trivial edits and projects without skills or project documents. It adds no requirement to install a skill or create documents. When architecture setup exists, `context` (`FR-12`) directs the agent to architecture §3, relevant component rows and linked detail documents, and `standards` (`FR-02`) loads task-level rule pages for non-trivial changes; when no architecture setup exists (or on a small edit where `standards` is not invoked), `coding` still directs the agent to follow project rules, inspect similar code first, reuse suitable components, make the simplest change that meets the request and preserves unrelated behavior, and check the result against the request. A documentation-only task does not trigger it. Keep `context` and `standards` independent, with their own conditions and controls. The installer renders the text. The agent evaluates the condition.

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
| **First install with `--yes` and no `--pins`** | Skills installed; only the default-on pins turned on; one line naming them, the block size and the command to list them (`FR-11`). |
| **First install with `--pins none`** | Skills installed, no pin turned on, no block written, one-line pins hint. |
| **Upgrade to a version that ships a new default-on pin** | The pin is added once to each global block written by an older version; `init` names it and prints how to turn it off. |
| **Default-on pin turned off by the developer, then upgrade** | Stays off: the block was written by a version at or above the pin's `pin-since`. |
| **Repository without `docs/master-prd.md` or `docs/architecture.md`** | The context pin's condition does not hold; the agent ignores it there, while the `coding` pin (`FR-14`) still guides code changes to inspect similar code, reuse suitable components, and preserve unrelated behavior. |
| **Split architecture guide (`docs/architecture/` detail documents)** | With `context` on, the agent starts at `docs/architecture.md` §3 and component summaries, follows only the links relevant to the touched component/concerns, and applies each row's authority tier (`FR-12`). |
| **Repository with its own template in `docs/templates/`** | The template pin sends the agent to the repository's template instead of the FaberSEP one. |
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

- For FR-14, refresh the measured default block size in the Master PRD, README and guide under the same fixed reference version as PIN-71. Explain how `coding`, `standards` and `context` differ and how to turn them off individually.

- `CONTRIBUTING.md`: the "Zero idle tokens" bullet allows the opt-in pins block (instead of "at most one managed trigger line").
- `docs/architecture.md`: the always-on opt-in row and invariant point to pins; module table adds the pins command.
- `docs/guide.md` and `README.md`: a short pins section with the list command and an example.
- With `FR-11`–`FR-13` (including `docs` and `standards` moving to default-on in `v0.8`): `docs/master-prd.md` (the differentiator line and `KPI-03` "zero idle tokens on default install" change: a default install now loads only the default-on pins block; its size in characters and approximate tokens is measured by a package test on every release, with a fixed reference version (`0.00.0`) in the heading so a release that only changes the version cannot change the measured number, and the test fails when the number stated in the Master PRD (`KPI-03`), `README.md` or `docs/guide.md` differs from it; `--pins none` keeps the old zero-token install), `CONTRIBUTING.md` ("Zero idle tokens" bullet), `docs/architecture.md` (always-on invariant), `README.md` and `docs/guide.md` (idle-token claims, stated token counts, and the pins section), and `rules/documentation-rules.md` §3 (the layout gains `docs/decisions/`, `docs/lessons/` and the optional `docs/templates/`).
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
| **OQ-08** | Should the Master PRD and architecture document be put into every prompt? | No. A default-on pin names them as the project's constitution and the agent reads the parts that bear on its task (`FR-12`); large documents are never pasted into every session (owner, 2026-12-06). | `Resolved` |
| **OQ-09** | One pin for all templates, or one per template? | One per template, so a template added later brings its own pin and each can be turned off alone (owner, 2026-12-06). | `Resolved` |
| **OQ-10** | Keep the 300-character pin limit and the 1,500-character total? | No total limit; 500 characters per pin, and a rule is never cut to fit (owner, 2026-12-06). | `Resolved` |
| **DEP-01** | `09-decision-records-and-lessons` defines `docs/decisions/` and `docs/lessons/`, which the context pin points to. | Both specs land together; the context pin's text names the folders even before a project has any record. | `Open` |
| **OQ-11** | How should the default-on `context` pin (currently 461 characters, 39 spare under the 500-character `FR-01` limit) convey split-guide links and authority tiers despite `rules/project-context.md` being `trigger: manual`? Options with measured lengths: **(a) Recommended (495 chars):** reword the whole `context` pin preserving every existing meaning and `PIN-63` phrase plus the split-guide (`§3` and `docs/architecture/` links) and authority cue (`Local info` non-binding; explain `Scoped default` departures), staying under 500 chars with no `FR-01` cap exception; **(b) Pointer only (513 chars):** append the staged rule-file path (`~/.faber/spec/rules/project-context.md`) with no cue text (exceeds 500 chars by 13); **(c) Raise cap (~535 chars):** append the cue verbatim and exempt `context` from the 500-character cap. | Option (a) chosen (owner, 2026-12-19): 495-character verbatim pin text quoted in `FR-12`, preserving every existing meaning (`OQ-10`, `PIN-63`), updating `rules/project-context.md` §1/§2.3 to match, and refreshing `PIN-71` measured block size in §7 at implementation (spec approval still requires the §6 gate). | `Resolved` |

---

## 9. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-06 | discussion | FR-01 (limits, template pin declaration), FR-02 (later pins), FR-05 (default-on changes), FR-11, FR-12, FR-13, NG-01, NG-09, NG-10, section 2 additions, edge cases added 2026-12-06, section 7 (FR-11–FR-13 bullet), OQ-08–OQ-10, DEP-01; PIN-01, PIN-02, PIN-15, PIN-16, PIN-18, PIN-53–PIN-75 | Claude Opus 5.5 (high) | Codex gpt-6-sol (medium) | done | private |
| 2026-12-06 | approval | every item of the 2026-12-06 discussion row | Claude Opus 5.5 | none | Approved by the owner | private |
| 2026-12-07 | waiver | FR-11 (first default-on pins: adr off by default) | owner | none | Follows the 09 FR-04 change; owner: "Waive, go ahead" | private |
| 2026-12-07 | approval | items of the 2026-12-07 waiver row | Claude Opus 5.5 | none | Approved by the owner | private |
| 2026-12-07 | discussion | §1 scope row, `NG-10`, `FR-01` (`pin-since`), `FR-11` (`docs` and `standards` default-on in `v0.8`, `pin-since` upgrade wording), §6 upgrade row, §7 token-count note; `PIN-15`, `PIN-21`, `PIN-76`, `PIN-77` | Gemini 4 Neon (medium) | Claude Opus | done | private |
| 2026-12-07 | approval | items of the 2026-12-07 discussion row (including `0.7` -> `0.8` upgrade adding `docs` and `standards` once) | Gemini 4 Neon (medium) | none | Approved by the owner | private |
| 2026-12-14 | discussion | `FR-05` (unchanged interactive pins checklist preserving per-tool settings, deselected-tool inheritance exclusion, equivalent-plan preview parity), `FR-06` (malformed-block partial-completion reporting, deterministic single-line-ending EOF/non-EOF block removal under `NG-05`); `PIN-78`–`PIN-84` | Gemini 4 Neon (medium) | Codex gpt-6.2-sol (medium) | done | private |
| 2026-12-14 | approval | items of the preceding 2026-12-14 discussion row | Claude Opus 5.5 | none | Approved by the owner for implementation | private |
| 2026-12-14 | waiver | `FR-11` package size test (§9 `KPI-03` measurement uses fixed reference version `0.00.0`); `PIN-71` | Claude Opus 5.5 | none | Owner waived discussion: the 0.10.0 release PR failed `PIN-71` only because the longer version string added one token | private |
| 2026-12-14 | approval | items of the preceding waiver row | Claude Opus 5.5 | none | Approved by the owner for implementation | private |
| 2026-12-16 | discussion | `FR-02` standards pin condition and rule, `PIN-85` | GPT-6 | Gemini 4 Neon (medium) | done | private |
| 2026-12-16 | approval | items of the preceding 2026-12-16 discussion row | GPT-6 | none | Approved by the owner for implementation | private |
| 2026-12-16 | discussion | §1 coding reminder, FR-11 coding default, FR-14, §7 coding measurements, PIN-86–PIN-94 | GPT-6 | Gemini 4 Neon (medium) | done | private |
| 2026-12-16 | approval | Items in the immediately preceding 2026-12-16 discussion row | GPT-6 | none | Approved by the owner for implementation | private |
| 2026-12-19 | discussion | FR-12, FR-14, §6, OQ-11; PIN-95–PIN-99 (p2-r2 snapshot; p2-r3 edits to FR-12, OQ-11, PIN-96, PIN-97, PIN-99, PIN-100 unreviewed due to reviewer quota error) | Gemini Neon (Medium) | agy claude-opus-5-5-medium | error | private |
| 2026-12-19 | discussion | FR-12 (495-char context pin text), FR-14, §6, OQ-11; PIN-95–PIN-100 | Gemini Neon (Medium) | claude opus (medium) | done | private |
| 2026-12-19 | approval | items of the preceding 2026-12-19 discussion row (FR-12, FR-14, §6, OQ-11; PIN-95–PIN-100) | owner | none | Approved by the owner for implementation | private |
| 2026-12-30 | waiver | The list of skills without a pin: `faber-pr-review-and-fix` removed | Claude Opus 5.6 | none | Owner decided to remove the skill without a discussion with a second model | private |
| 2026-12-30 | approval | items of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
