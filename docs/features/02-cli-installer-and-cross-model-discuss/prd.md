---
id: feature.cli-installer-and-cross-model-discuss.prd
type: prd
feature: cli-installer-and-cross-model-discuss
status: verified
last_updated: 2026-12-12
---

# Multi-Agent CLI Installer & Cross-Model Discuss — Product Requirements Document (PRD)

> **Purpose:** Defines the `v0.2.x` capabilities of `@fabersep/spec`: a one-command interactive CLI installer supporting Antigravity, Claude Code / Desktop, OpenAI Codex, and Cursor, plus the model-agnostic `faber-discuss` review skill. Verification scenarios live in `acceptance_criteria.md`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Interactive Multi-Agent Installer (`npx @fabersep/spec init`)** | `v0.2.0` | `P0 (Must Have)` | Developer setting up AI coding tools | `Implemented` |
| **Status & Clean Uninstall (`status`, `uninstall`)** | `v0.2.0` | `P0 (Must Have)` | Developer inspecting or removing setup | `Implemented` |
| **Claude Code / Desktop Plugin Support** | `v0.2.0` | `P0 (Must Have)` | Developer using Claude Code or Desktop | `Implemented` |
| **Cross-Model Design & Spec Review (`faber-discuss`)** | `v0.2.0` | `P0 (Must Have)` | Developer wanting a second-model review | `Implemented` |
| **Codex as a reviewer CLI (`faber-discuss`, `faber-pr-review` cross-model)** | `v0.7.0` | `P1 (Should Have)` | Developer whose second model is OpenAI Codex | `Implemented` |

---

## 2. Problem Statement & Value

### 2.1 Problem
Manual `git clone` and symlink instructions create friction for new users and only covered Antigravity in `v0.1.0`. Additionally, teams using multiple AI coding tools (Claude Code, Antigravity, Codex, Cursor) need one consistent installation path and a model-agnostic way to run cross-model design and spec reviews before coding.

### 2.2 Expected Outcome
A developer runs a single command (`npx @fabersep/spec init`), sees their installed AI coding tools pre-selected in a checklist, presses Enter, and immediately gets all five `faber-*` skills wired into every selected tool — with zero manual symlinks and zero clutter inside their project repositories.

---

## 3. Explicit Non-Goals

- **NG-01:** Running an MCP server or automated spec linter CLI (deferred to `v0.3`).
- **NG-02:** Editing user repository files during `init` or `uninstall`.
- **NG-03:** Allowing the `faber-discuss` reviewer to edit files, or (for `agy` and `claude`) to execute shell commands. Codex's read-only shell is the one exception (`OQ-02`).

---

## 4. Functional Requirements

### FR-01: Auto-Detection & Interactive Tool Selection
- Running `npx @fabersep/spec init` must detect which supported AI coding tools are present on the user's machine (Antigravity, Claude Code / Desktop, OpenAI Codex, Cursor).
- In an interactive terminal, the installer must show a checkbox list with detected tools pre-checked so the user can toggle any tool on or off before installing.
- Running `init` applies the installation directly (no separate confirm or setup step); unmanaged paths are backed up and `init --undo` reverses it.
- Non-interactive flags (`--yes`, `--engine <list>`, `--preview` / `--dry-run`) must allow scripted or preview-only runs without prompting. `--apply` is accepted as a backwards-compatible alias of the default behavior.
- An empty tool list (for example `--engine=`) must be rejected with the list of supported tools instead of reporting a successful install.

### FR-02: Single Canonical Store & Safe Multi-Agent Wiring
- The installer must stage one canonical copy of the rules, templates, manifests, and `faber-*` skills under `~/.faber/spec/` with version metadata.
- Antigravity and Claude Code / Desktop must be wired as full plugin directories; OpenAI Codex and Cursor must have each `faber-*` skill linked cleanly into their global skills directories.
- If a target directory already exists and is not managed by FaberSEP Spec, the installer must back it up rather than overwriting it silently.
- All five `faber-*` skills must resolve rules and templates cleanly both in plugin layout and in standalone per-skill layout.
- When a newer version no longer ships a skill, re-running `init` must remove that skill's managed link from per-skill tools (Codex, Cursor), so no broken links stay behind.
- The plugin manifests must pass each tool's own plugin validator (for Antigravity: every rule declares a trigger, at most three suggested prompts).

### FR-03: Status Diagnostics & Clean Uninstall
- `npx @fabersep/spec status` must report the installed canonical version, skill list, and per-tool detection and installation state. A folder or link at a target path that FaberSEP Spec does not own is reported as not managed, never as installed. A contributor install made with `--link` is reported as linked to its checkout.
- A path counts as owned by FaberSEP Spec only when it (or, for a link, the folder it points to) carries the FaberSEP Spec install marker, the `faber-spec` plugin manifest, or a `faber-*` skill; any other folder or link is left untouched by `init` (backed up) and `uninstall` (skipped).
- `npx @fabersep/spec uninstall` (and `init --undo`) must remove managed links/files and the canonical store without touching any project repository's `docs/` folder.

### FR-04: Model-Agnostic Cross-Model Review (`faber-discuss`)
- `faber-discuss` must support the `agy`, `claude` and `codex` CLIs as read-only reviewers, enforcing strict read-only permissions: no file writes, and no shell execution for `agy` and `claude`. Codex reads files only through its shell tool, so it keeps the shell inside a read-only sandbox (it can read and search, never write; see `OQ-02`).
- Every round must record normalized token usage, verdict, and findings in a structured run ledger and support a `--test` guard restricted to the cheapest test models.
- **Codex reviewer (`v0.7.0`):** `discuss_round.py` must also accept `--cli codex` and run OpenAI Codex as a read-only reviewer, so every skill that calls it (`faber-discuss`, `faber-pr-review` and `faber-pr-review-and-fix` in `cross-model` mode) can use Codex.
  - **Read-only run:** `codex exec -c sandbox_mode="read-only" -c approval_policy="never" --json --skip-git-repo-check` with the round prompt on stdin (`-`), the model by `-m` and the effort by `-c model_reasoning_effort=<effort>`. The sandbox is set by config because `codex exec resume` has no `--sandbox` flag; the read-only sandbox can read every folder, so `--add-dir` needs no Codex flag. The run is never `--ephemeral`, because later rounds resume it.
  - **Warm conversation:** round 1 records the session id from Codex's JSON events as the conversation id; later rounds run `codex exec resume <id> -` with the same read-only flags. An answer in a different session is reported like the other CLIs (exit `5`, `NEW CONVERSATION`).
  - **Usage and status:** the last Codex completion event supplies the cumulative counters. On resume, subtract the prior recorded counters for the same conversation to report per-round uncached input, output, reasoning and cache reads. The ledger retains the raw totals for audit. If the baseline is missing or a counter decreases, use the reported tokens and flag the fallback in the ledger and stats. Round reports, stats and budget checks use the recorded round cost. The last agent message supplies the reply text. A quota, usage-limit or sign-in error stops the round like the other CLIs.
  - **Reviewer context:** resume Codex and Claude after short gaps. Apply the measured seven-minute cache window to Antigravity. In resumed spec-review rounds after the first, give the reviewer the snapshot diff first and direct it to the changed line ranges in the current snapshots.
  - **Models:** default `gpt-6-sol` with effort `medium`; `--test` allows only `gpt-6-luna` (effort `low`). A model name starting with `gpt-6` or `gpt-5` selects `codex` when `--cli` is omitted (`gpt-oss-*` stays with `agy`).
  - **Choosing the reviewer:** with no `--cli` and no model, the reviewer stays the opposite vendor of the author as today; Codex is used when the user names it (`cli=codex`) or names a Codex model. The skill docs list `codex` beside `agy` and `claude`.
- **Test models (`agy`):** `--test` allows `gemini-4-hydrogen-low` and `gemini-4-hydrogen-medium` (Gemini 3.8 Flash is no longer offered).
- **Phase 2 outline-gate exemption:** In `faber-discuss`, an **`OWNER` item** is any finding routed to `OWNER` or `STALEMATE` in `decisions.md` that requires an owner decision. When Phase 1 ends with zero `OWNER` items remaining, `faber-discuss` Phase 2 is explicitly exempt from the talk-first outline confirmation hard stop (`01-antigravity-spec-plugin` `FR-04`) and proceeds directly to writing and reviewing the spec (keeping the reviewer's prompt cache warm, with `decisions.md` acting as the confirmed outline). If one or more `OWNER` items remain after Phase 1, `faber-discuss` stops, presents the outline and owner questions, and resumes writing spec files only after the owner answers and says yes.
- **Direct `phase=spec` handoff without `decisions.md`:** `faber-discuss` `phase=spec` must accept an existing feature spec path directly without requiring an earlier `decisions.md` (enabling handoff from `faber-new-feature`). Scope determination follows `rules/documentation-rules.md` §6 deterministically: a spec counts as **new** when it has no `approval` rows in its Review & Approval Record and is absent on the base branch (reviewed as `whole spec`); a **change to an existing spec** identifies changed items from the diff against the base branch or from the `faber-new-feature` handoff list (reviewed on the changed items and what they touch); when unsure, fall back to `whole spec`.
- **Out-of-repo default ledger:** `faber-discuss`'s default ledger directory must live outside the repository under `${FABER_USER_HOME:-~}/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` (appending `-2`, `-3` on collision, outside `~/.faber/spec/` so it survives `init` and `uninstall`; in-repo paths are used only on explicit user request), preventing accidental commits of verbatim owner quotes in public repositories. The PRD Review & Approval Record records `private` for out-of-repo ledgers.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Developer runs npx @fabersep/spec init"] --> B["Detect installed AI tools"]
    B --> C["Show interactive checklist<br/>(detected pre-checked)"]
    C --> D{"Confirm?"}
    D -->|Cancel| E["Exit cleanly, no changes"]
    D -->|Enter| F["Stage ~/.faber/spec/<br/>and wire selected tools"]
    F --> G["Print summary + first skill prompt"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **No supported AI tools detected in `--yes` mode** | Prints a clear message with `--engine` usage and exits with non-zero status without modifying disk. |
| **Unknown `--engine` name** | Rejects immediately with the list of supported engines. |
| **User cancels interactive prompt (`q`, `Esc`, `Ctrl+C`)** | Restores terminal mode cleanly and makes zero filesystem changes. |
| **Platform denies symlink creation (e.g. Windows without developer mode)** | Falls back cleanly to copying the files and reports `copy` mode. |
| **Unmanaged directory exists at a target path** | Moves the existing directory to a timestamped `.bak` backup before linking. |
| **A user's own link sits at a skill or plugin path** | `uninstall` leaves it in place; `status` reports it as not managed. |
| **Empty tool list (`--engine=`)** | Rejects with the list of supported tools and exits non-zero without modifying disk. |
| **`codex` not installed or not signed in** | The round stops with the CLI's error (exit `2`), calls no other model, and the skill offers `standalone` mode. |
| **Codex answers in a new session instead of resuming** | Reported as `NEW CONVERSATION` (exit `5`), like `agy` and `claude`. |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Impact | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Whether to add Windsurf or Gemini CLI standalone skill targets in `v0.3` | Additional engines | `Open` |
| **OQ-02** | Codex's `read-only` sandbox still lets the reviewer run read-only shell commands (for example `rg`, `git log`), which `NG-03` forbids for `agy` and `claude`. Owner's answer 2026-12-06: same rules as `agy`, no risk seen. Codex has no separate file-reading tool; with its shell tool turned off it cannot read the repository at all (checked), so the read-only sandbox is the boundary and read-only shell commands are allowed. | Reviewer safety boundary | `Answered` |

---

## 8. Review & Approval Record

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-06 | waiver | `FR-04` (Codex reviewer, Hydrogen test models), `NG-03`, §6 Codex rows, `OQ-02`, `AC-07`, `AC-16`..`AC-20` | Claude Opus 5.5 | none | Owner waived the cross-model discussion: a small extension of the reviewer list, wanted quickly, no risk seen in a read-only sandbox | private |
| 2026-12-06 | approval | `FR-04`, `NG-03`, §6 Codex rows, `OQ-02`, `AC-07`, `AC-16`..`AC-20` | Claude Opus 5.5 | none | Approved by the owner | private |
| 2026-12-07 | discussion | `FR-04` (Phase 2 outline-gate exemption, direct `phase=spec` handoff without `decisions.md`, out-of-repo default ledger); `AC-21`..`AC-25` | Gemini 4 Neon (medium) | Claude Opus | done | private |
| 2026-12-07 | approval | items of the 2026-12-07 discussion row | Gemini 4 Neon (medium) | none | Approved by the owner | private |
| 2026-12-12 | waiver | `FR-04` (Codex resume token deltas, reviewer context); `AC-26`..`AC-27` | Gemini 4 Neon (medium) | none | Owner waived the cross-model discussion for this token accounting fix | private |
| 2026-12-12 | approval | `FR-04` (Codex resume token deltas, reviewer context); `AC-26`..`AC-27` | Gemini 4 Neon (medium) | none | Approved by the owner | private |
