---
id: feature.cli-installer-and-cross-model-discuss.prd
type: prd
feature: cli-installer-and-cross-model-discuss
status: in_review
last_updated: 2026-12-14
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
- Non-interactive flags control which screens are skipped: `--engine <list>` skips only the tool selection screen (the interactive pins screen still runs in a TTY when at least one selected tool supports global pins and neither `--yes` nor `--pins` is given, so `--engine cursor` skips it); `--pins <ids|all|none>` skips only the pins screen; `--yes`, `--preview` / `--dry-run`, or a non-TTY stdin skip both interactive screens. `--apply` is accepted as a backwards-compatible alias of the default behavior.
- An empty tool list (for example `--engine=`) must be rejected with the list of supported tools instead of reporting a successful install.
- Interactive `init` must resolve both the tool selection screen and, when at least one selected tool supports global pins and `--pins` was not given, the global pins selection screen before mutating disk. If the user deselects every installed tool and selects none, the pins screen is skipped and only the deselected tools are removed. Cancelling either screen (`q`, `Esc`, `Ctrl+C`) exits cleanly with zero filesystem changes (preserving absent files, canonical store, previous links, pins, handwritten settings, and deselected integrations) and prints no installation success or next steps.
- `--preview` / `--dry-run` must remain read-only and report planned unmanaged-path backups (including conflicting per-skill paths in mixed directories and unowned store/template paths) or refusals alongside planned links, stale removals, and pins.

### FR-02: Single Canonical Store & Safe Multi-Agent Wiring
- The installer must stage one canonical copy of the rules, templates, manifests, and `faber-*` skills under `~/.faber/spec/` with version metadata.
- Antigravity and Claude Code / Desktop must be wired as full plugin directories; OpenAI Codex and Cursor must have each `faber-*` skill linked cleanly into their global skills directories.
- If a target directory, symlink, or `~/.faber/spec/` already exists and is not owned by FaberSEP Spec (evaluated before any mutation in that run), the installer must stage the new store into a temporary location first, then move the unowned path to a collision-safe timestamped `.bak` backup (appending a numeric suffix on name collision) rather than overwriting or deleting it silently. If any known tool target (whether selected in the current command or not) holds an unmanaged symlink that traverses `~/.faber/spec/` to reach external user content (so replacing or removing the store would break or repoint it), both `init` and `uninstall` must refuse before replacing or removing `~/.faber/spec/` and exit non-zero with a clear recovery message, leaving both the store and the user link resolving to the original user directory. If staging or backup fails, the existing path stays untouched; if a swap/publish step fails after moving an existing path (unowned or previously working managed install), the installer restores that path from its backup before exiting non-zero and reports any earlier completed steps honestly. Backups (whether directories, symlinks, or copies carrying markers) must never be removed as stale skills.
- In `--link` mode, the installer never modifies the linked checkout; when wiring `~/.faber/spec/templates` (symlink or copy fallback on platforms without symlinks), it backs up an unowned `~/.faber/spec/` parent directory as a whole to `~/.faber/spec.bak.<timestamp>` (or, when `~/.faber/spec/` is already owned, backs up an unowned `templates` child entry outside the replaceable store to `~/.faber/spec-templates.bak.<timestamp>` so later `init` or `uninstall` runs cannot delete it; if that unowned `templates` entry is a symlink, the relocated backup must preserve access to the original target across later store replacement or removal—for example by resolving a relative external symlink to its absolute target—or refuse non-zero before moving if the target lies inside `~/.faber/spec/` or cannot be preserved), marks any copy fallback with the install marker, retains the shared `templates` entry on selective `uninstall` while another managed tool still depends on it, and on final `uninstall` removes only the managed `templates` entry (leaving `~/.faber/spec/` intact if unrelated user files share that parent directory).
- All five `faber-*` skills must resolve rules and templates cleanly both in plugin layout and in standalone per-skill layout.
- When a newer version no longer ships a skill, re-running `init` must remove that skill's managed link from per-skill tools (Codex, Cursor), so no broken links stay behind.
- The plugin manifests must pass each tool's own plugin validator (for Antigravity: every rule declares a trigger, at most three suggested prompts).

### FR-03: Status Diagnostics & Clean Uninstall
- `npx @fabersep/spec status` must report the installed canonical version, skill list, and per-tool detection and installation state. A folder or link at a target path that FaberSEP Spec does not own is reported as not managed, never as installed; when a per-skill tool directory contains both managed and unmanaged `faber-*` entries, `status` must surface the unmanaged count/paths alongside the installed count rather than hiding them. A contributor install made with `--link` is reported as linked to its checkout.
- Ownership is evaluated against pre-mutation filesystem state using positive evidence only:
  - **Canonical store (`~/.faber/spec/`):** owned only when it contains a valid `.faber-spec-meta.json` JSON object with `name: "@fabersep/spec"`, OR (for a `--link`-only store) contains only a managed `templates` entry (symlink pointing to a verified FaberSEP Spec checkout's `templates/` or a copy carrying a valid `.faber-spec-meta.json`).
  - **Plugin or per-skill target:** owned only when it is (a) an existing symlink whose canonical resolved path (`realpath`) is the exact expected plugin root or `skills/<name>` directory inside an owned `~/.faber/spec/` store or a verified FaberSEP Spec checkout (whose `package.json` has `name: "@fabersep/spec"` and `plugin.json` has `name: "faber-spec"`), so an intermediate symlink escaping to user content outside the verified root never counts as owned, (b) a dangling symlink whose literal target is `<ownedCanonicalRoot>/skills/<retired-name>` inside an owned `~/.faber/spec/` store (narrow exception for retired-skill cleanup under `AC-11`), or (c) a directory carrying a valid `.faber-spec-meta.json` (`name: "@fabersep/spec"`) or, for a plugin directory, a valid `plugin.json` with `name: "faber-spec"` alongside shipped `skills/` or `rules/`.
  - A `faber-*` folder name or `SKILL.md` file alone never proves ownership; malformed or unrelated metadata never proves ownership; a dangling symlink pointing outside an owned store or into an unowned store never proves ownership. Unowned folders, links, and an unowned canonical store are left untouched by `uninstall` and `init --undo`, and backed up by `init`.
- `npx @fabersep/spec uninstall` (and its alias `init --undo`, which removes managed artifacts and does not auto-restore `.bak` backups) must validate the complete `--engine` list before any mutation (including global pin block removal under Feature 06 `FR-10`), rejecting empty (`--engine=`), unknown, or mixed valid/unknown engine lists with the supported list and zero filesystem changes. When valid, it removes managed links/files and removes an owned canonical store only when no other managed tools remain, no pin block removal failed, and no known tool target holds an unmanaged symlink traversing `~/.faber/spec/` to external user content — without touching any project repository's `docs/` folder.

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
- **Phase 2 outline-gate exemption:** After Phase 1, proceed directly to writing and reviewing the spec when no critical owner decision remains unanswered. Low-risk assumptions recorded by the author do not require a separate outline confirmation. Critical decisions pause the dependent work and return numbered questions to the owner; resume after the answers without treating the answers as spec approval. An unresolved technical disagreement remains visible and cannot be closed merely by choosing a default.
- **Direct `phase=spec` handoff without `decisions.md`:** `faber-discuss` `phase=spec` must accept an existing feature spec path directly without requiring an earlier `decisions.md` (enabling handoff from `faber-new-feature`). Scope determination follows `rules/documentation-rules.md` §6 deterministically: a spec counts as **new** when it has no `approval` rows in its Review & Approval Record and is absent on the base branch (reviewed as `whole spec`); a **change to an existing spec** identifies changed items from the diff against the base branch or from the `faber-new-feature` handoff list (reviewed on the changed items and what they touch); when unsure, fall back to `whole spec`.
- **Out-of-repo default ledger:** `faber-discuss`'s default ledger directory must live outside the repository under `${FABER_USER_HOME:-~}/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` (appending `-2`, `-3` on collision, outside `~/.faber/spec/` so it survives `init` and `uninstall`; in-repo paths are used only on explicit user request), preventing accidental commits of verbatim owner quotes in public repositories. The PRD Review & Approval Record records `private` for out-of-repo ledgers.
- **Project context for the reviewer:** when the target repository has `docs/architecture.md` (its `Rule for New Code` rows, architecture concerns and decision records) or `docs/master-prd.md` (its non-goals), `faber-discuss` lists them among the files the reviewer reads in both phases. When they are absent, the brief says so and the review continues; no project rule is invented in their place.
- **Risk-based owner boundary:** Ask the owner before settling an unresolved choice with material financial consequences; database loss, destructive migration or retention consequences; authentication, permission or security exposure; consequential external platform settings; or substantial scope changes. The topic alone is not the risk: a harmless naming choice in a database feature can be low-risk. For low-risk, reversible choices within the requested scope, choose the best-supported option, record its reason and effect, continue, and report the choice at the end. Previously supplied owner decisions take precedence; do not ask again. Explicit user instructions govern whether to ask or proceed within the authorized scope, without granting unrequested external actions. In a cross-model run the reviewer checks the chosen assumptions; in a single-model run label them as not independently reviewed. This does not change the scope-clarification workflow of `faber-new-feature`.
- **Phase 2 review evidence:** Preserve the exact PRD and acceptance criteria snapshots supplied to the reviewer for every attempt. Only intact snapshots can support the recorded discussion scope.
- **Spec coverage check:** the Phase 2 boundaries check also asks whether the feature-shaping concerns that fit the feature (scope, interaction with existing features or data, state lifecycle, access and security, failure and concurrency, observability and limits) are covered by requirements or recorded as open questions or checked concerns.
- **Missing required input:** when the spec path given to `phase=spec` or the ledger named by `continue` does not exist or cannot be read, `faber-discuss` stops before any round or file write and names the missing path and how to recover (create the spec with `faber-new-feature`, or pick a listed ledger).

- **Execution context:** Run the full author loop in a fresh subagent of the same model and effort when the main session contains substantial unrelated history. Do not inherit the main transcript: pass only the brief and referenced files. A new session dedicated to this discussion may run the loop directly; record why it qualifies. An explicit user choice of execution context takes precedence. The designated loop author does not delegate the same loop again. If isolation is needed but unsupported, disclose main-context growth before running in the main session.
- **Standard brief:** Before round 1, save a compact `brief.md` outside the repository with these headings: Goal; Scope and non-goals; Confirmed decisions; Rejected alternatives; Owner constraints; Open questions and proposed assumptions; Files and review scope; Execution settings and limits; Resume state. Settings identify the author/reviewer models and effort, phase, any explicit attempt cap or phase allocation, total reviewer budget, execution context, and user instructions on questions. For a direct spec review, keep the same header with the spec paths and changed scope; no raw chat transcript. Preserve relevant owner constraints verbatim with an English gloss, excluding secrets. Mark unused sections `None` or `N/A` with a reason.
- **Assumptions and technical closure:** Give each defaulted choice a stable identifier and record the choice, evidence or rationale, effect, and reviewer disposition in `decisions.md`. Do not label an agent assumption as an owner answer or approval. Apply the choice to the spec before reviewer verification. A finding closes only when the underlying concern is resolved; an unresolved `BLOCKER` or `MAJOR` still prevents `done`. Agreed low-risk assumptions alone do not prevent `done`. Keep the existing discussion outcomes and the separate owner-approval gate; update the shared documentation rules to express this distinction before changing runtime behavior.
- **Critical-question pause and cache:** Save the phase, next round, open findings, assumptions, remaining budget, reviewed snapshots, and author/reviewer session identifiers before handing questions to the main session. A critical unanswered choice already in the brief is checkpointed before the first reviewer call. A choice discovered during review is checkpointed before another round. The main session asks the owner and forwards the answers verbatim to the same author subagent when the host supports resuming it. Preserve any existing reviewer conversation and use the existing vendor-specific warm/cold policy. When an author session cannot resume, create a fresh author from the checkpoint; do not start a new reviewer conversation solely because the author changed. Disclose session replacement and any unavailable cache measurements; cache retention is not guaranteed.
- **Total reviewer budget:** A new run defaults to one allowance of 500,000 uncached reviewer tokens across phases and attempts. Charge recorded per-round usage against the shared total. Proceed while the next estimated round fits and review requires another round. Stop before launch if the total is exhausted or the estimate exceeds the remainder. An explicit per-phase attempt cap or Phase 1 token ceiling remains available. A new run applies neither by default. Keep the existing completion, stalemate, no-progress, critical-question and reviewer-failure stops.
- **Continue contract:** Accept an explicit ledger path as well as an unambiguous reference to the current run. Ask which ledger only if the target is ambiguous. A spec-only run can resume from its run record, latest snapshots and summary even without earlier Phase 1 decisions. Persist subsequent assumptions and decisions when created. Continue numbering with unused tags for all attempts, including retries. Discuss enables the runner's unique-tag check, which rejects a used tag before starting a reviewer, including when an earlier attempt was interrupted before logging its result. An explicit continue budget is additional reviewer allowance: persist the increment and check the cumulative spent total against the initial allowance plus authorized increments. Continue with the saved remaining allowance when no increment is given. Without an explicit increment, add neither reviewer tokens nor attempts. For runs without an attempt cap, continue within the saved total allowance and any explicit phase ceiling. For older ledgers with a recorded cap or phase allocation, honor those saved limits unless the owner explicitly changes them. Keep earlier outcomes and append later discussion events.
- **Compact return and cost reporting:** Return approximately 400 words of narrative to the main session plus a compact statistics table and ledger reference: outcome, critical unanswered questions, all defaulted choices with effects and reviewer disposition, open minor findings, review coverage, and next step. Keep full details in `summary.md`; if the assumption list cannot fit, include a concise complete decision table separately rather than omit choices. Distinguish measured reviewer usage, measured author usage when available, and main-context growth. Label unavailable measurements unknown; the reviewer budget is not a total-cost guarantee. The actual loop author model is recorded as the author.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Developer runs npx @fabersep/spec init"] --> B["Detect installed AI tools"]
    B --> P{"--preview / --dry-run?"}
    P -->|Yes| PR["Print planned store, backups, links, and pins;<br/>exit read-only (zero disk changes)"]
    P -->|No| C["Screen 1: Interactive tool checklist<br/>(skipped by --engine, --yes, non-TTY)"]
    C -->|Cancel| E["Exit cleanly, zero disk changes"]
    C -->|All deselected, 0 selected| R["Remove deselected tools only and exit"]
    C -->|Selected tools| D["Screen 2: Interactive global pins checklist<br/>(skipped by --pins, --yes, non-TTY, or no global-pin tools)"]
    D -->|Cancel| E
    D -->|Confirm| F["Stage ~/.faber/spec/ (backing up unowned paths),<br/>wire selected tools, apply pins"]
    F --> G["Print summary + next step (or partial-completion warning on block error)"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **No supported AI tools detected in `--yes` mode** | Prints a clear message with `--engine` usage and exits with non-zero status without modifying disk. |
| **Unknown `--engine` name** | Rejects immediately with the list of supported engines. |
| **User cancels interactive prompt (`q`, `Esc`, `Ctrl+C`) on tool or pins screen** | Restores terminal mode cleanly, makes zero filesystem changes (including no store, links, deselection removals, or pins), and prints no installation success or next steps. |
| **Platform denies symlink creation (e.g. Windows without developer mode)** | Falls back cleanly to copying the files and reports `copy` mode. |
| **Unmanaged directory, symlink, or independent `faber-*` skill with `SKILL.md` exists at a target path** | Ownership is checked pre-mutation; `status` reports it as not managed (even in a mixed tool directory); `--preview` reports the planned backup; `init` moves it to a collision-safe timestamped `.bak` backup before linking (and never removes that backup as stale); `uninstall` and `init --undo` leave it untouched (`--undo` does not auto-restore backups). |
| **Unowned `~/.faber/spec/` directory or unowned `templates/` exists** | `uninstall` and `init --undo` leave it untouched; `init --preview` (including `--link --preview`) reports the planned backup; `init` stages the new store first and backs up the unowned path before swapping, leaving it intact on failure. |
| **Empty, unknown, or mixed `--engine` list on `uninstall` or `init --undo`** | Validates all engine names before any mutation, exits non-zero with the supported list, and leaves global pin blocks, links, and the store untouched. |
| **A user's own link sits at a skill or plugin path** | `uninstall` leaves it in place; `status` reports it as not managed. |
| **Empty tool list (`--engine=`)** | Rejects with the list of supported tools and exits non-zero without modifying disk. |
| **`codex` not installed or not signed in** | The round stops with the CLI's error (exit `2`), calls no other model, and the skill offers `standalone` mode. |
| **`faber-discuss` spec path or resume ledger missing** | Stops before any round or write, names the missing path and the recovery step. |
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
| 2026-12-12 | waiver | `FR-04` (project context, risk-based decisions, isolated author, standard brief, checkpoint/resume, continuation allowance, compact reporting); `AC-24`, `AC-28`..`AC-50`; associated shared discussion-outcome clarification | Codex (model not reported) | none | Owner explicitly waived discussion and requested implementation of the current draft | private |
| 2026-12-12 | approval | items of the preceding waiver row | Codex (model not reported) | none | Approved by the owner for implementation | private |
| 2026-12-13 | waiver | FR-04 (shared token allowance and optional attempt limits); AC-51..AC-55 | Codex | none | Owner waived spec discussion to use the shared reviewer token budget as the default limit and remove default attempt caps. | private |
| 2026-12-13 | approval | Scope of the preceding waiver | Codex | none | Approved by the owner for implementation. | private |
| 2026-12-14 | discussion | `FR-01` (two-screen interactive flow, flag skip rules, cancel safety, preview backups), `FR-02` (safe staging, collision-safe backups, escaping-symlink refusal, `--link` template backup/retention), `FR-03` (pre-mutation positive ownership evidence, mixed-directory status, full `--engine` validation on `uninstall`/`init --undo`), §5 diagram, §6 edge cases; `AC-56`–`AC-76` | Gemini 4 Neon (medium) | Codex gpt-6.2-sol (medium) | done | private |
| 2026-12-14 | approval | items of the preceding 2026-12-14 discussion row | Claude Opus 5.5 | none | Approved by the owner for implementation | private |
