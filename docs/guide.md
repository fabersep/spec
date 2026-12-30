# FaberSEP Spec — User Guide and Reference

The [README](../README.md) tells you what FaberSEP Spec is and how to start, and [How it works](how-it-works.md) walks through each workflow step by step. This guide is the reference: what gets installed where, every command and flag, the options of each skill, and how to update, remove or hack on it.

- [What gets installed](#what-gets-installed)
- [Supported AI coding tools](#supported-ai-coding-tools)
- [Commands and flags](#commands-and-flags)
- [The documents it writes](#the-documents-it-writes)
- [The skills](#the-skills)
- [Coding standards (`faber-standards`)](#coding-standards-faber-standards)
- [faber-discuss in detail](#faber-discuss-in-detail)
- [faber-pr-review in detail](#faber-pr-review-in-detail)
- [faber-pr-review-and-fix in detail](#faber-pr-review-and-fix-in-detail)
- [Updating and removing](#updating-and-removing)
- [Safety: what it never touches](#safety-what-it-never-touches)
- [Working from source](#working-from-source)
- [Troubleshooting](#troubleshooting)

---

## What gets installed

After `npm install -g @fabersep/spec`, running `faber-spec init` does two things:

1. **Stages one copy** of the package in `~/.faber/spec/`: the documentation rules (`rules/`), the coding standards (`standards/`), the templates (`templates/`), the nine `faber-*` skills (`skills/`), both plugin manifests (`plugin.json` for Antigravity, `.claude-plugin/plugin.json` for Claude Code) and a marker file `.faber-spec-meta.json` with the version and skill list.
2. **Links each selected tool** to that copy: a plugin link for Antigravity and Claude Code. For Codex and Cursor it also stages `~/.faber/spec-skills/`, a copy of the nine skills whose `rules`, `templates` and `standards` link back to `~/.faber/spec/`, and links each skill there. That folder has no plugin manifest above it, so Codex lists the skills by their plain names (`faber-pr-review`, not `faber-spec:faber-pr-review`). If you keep a `.claude-plugin/plugin.json` of your own in a folder above it, such as your home folder, `init` and `status` name it, because Codex may then still add a prefix. Where the system does not allow links (for example Windows without developer mode), it copies the files instead and says `copy`; a local standards pack added later then reaches Codex and Cursor after the next `init`.

Nothing is written into your project repositories, unless you ask: `faber-spec init --scaffold-agents` creates a missing `AGENTS.md` and `CLAUDE.md`, and skills write only the `docs/` files you ask them for.

## Supported AI coding tools

| Tool | Detected by | Installed at | Layout |
| :--- | :--- | :--- | :--- |
| **Antigravity** | `~/.gemini` | `~/.gemini/config/plugins/faber-spec` | Plugin (`plugin.json`, skills, rules) |
| **Claude Code** (CLI and desktop app) | `~/.claude` | `~/.claude/skills/faber-spec` | Plugin (`.claude-plugin/plugin.json`, skills) |
| **OpenAI Codex** | `~/.codex` | `~/.codex/skills/faber-*` | One link per skill into `~/.faber/spec-skills/` |
| **Cursor** | `~/.cursor` | `~/.cursor/skills/faber-*` | One link per skill into `~/.faber/spec-skills/` |

Each skill finds the rules and templates next to itself (`../../rules/`, `../../templates/`) and falls back to `~/.faber/spec/`, so plugin and per-skill layouts behave the same. Codex and Cursor links made by 0.13.0 or earlier point straight into `~/.faber/spec/skills/`; the next `init` for those tools relinks them into `~/.faber/spec-skills/` without backups (`--preview` lists them as relinks). With `--link`, Codex and Cursor link into your checkout, whose plugin manifest makes Codex show `faber-spec:` names there.

To check that a tool really loads the plugin:

```bash
agy plugin list                     # Antigravity: faber-spec (enabled, 0.10.0), 9 skills, 4 rules
claude plugin validate ~/.faber/spec  # Claude Code: lists the 9 faber-spec:* skills
```

## Commands and flags

Install once globally with `npm install -g @fabersep/spec` (or prefix any command below with `npx @fabersep/spec` for one-off runs):

| Command | What it does |
| :--- | :--- |
| `faber-spec init` | Finds your AI tools, shows a checklist (found tools pre-ticked), then the pins checklist, and installs only after both are answered. Unticking an installed tool removes it. |
| `faber-spec init --yes` | Installs into every found tool without asking. |
| `faber-spec init --engine <list>` | Installs into the tools you name: `antigravity`, `claude-code`, `codex`, `cursor` (comma-separated). Skips only the tools checklist; the pins checklist still appears in a terminal unless you pass `--pins` or `--yes`. |
| `faber-spec init --preview` | Shows what would change, including every folder or link it would back up, and writes nothing. `--dry-run` is the same. |
| `faber-spec init --apply` | Same as plain `init` (kept for scripts written for other FaberSEP tools). |
| `faber-spec init --link` | Links your tools to the current checkout instead of `~/.faber/spec/` (for contributors). |
| `faber-spec init --pins <ids\|all\|none>` | Sets the global pins without asking (see [Pins](#pins-always-on-rules)). Without it, `init` keeps each tool's pins. |
| `faber-spec init --scaffold-agents` | Also creates `AGENTS.md` and a one-line `CLAUDE.md` (`@AGENTS.md`) in the Git repository you run it in. Files that already exist are never changed; nothing is created without this flag (or the unchecked item on the interactive screen). |
| `faber-spec init --undo` | Same as `uninstall`. |
| `faber-spec status` | Shows the installed version, the skills and each tool's state: `installed`, `detected (not linked)`, `not detected`, or `not managed` when a folder FaberSEP Spec did not create sits at its path. An installed tool also lists any `faber-*` skill folders that are not its own. |
| `faber-spec pins` | Lists every skill and rule file with its pin and whether it is on; `--json` for scripts. |
| `faber-spec pins on\|off <id…\|all>` | Turns pins on or off in every installed tool's global instruction file (`--engine` narrows, `--preview` shows the change). |
| `faber-spec pins on\|off\|reset <id…\|all> --repo <path>` | The same for one repository's `AGENTS.md`; `off` there overrides a global pin, `reset` removes the repository's entry. |
| `faber-spec uninstall [--engine <list>]` | Removes FaberSEP Spec from all tools (or the ones named); removes `~/.faber/spec/` once no tool uses it. An unknown tool name stops it before anything changes. |
| `faber-spec --version` | Prints the version. |

Keys in the checklists: `↑`/`↓` move, `Space` toggles, `a` toggles all, `Enter` confirms, `q`/`Esc`/`Ctrl+C` cancels. Cancelling either checklist changes nothing on disk. Pressing `Enter` on the pins checklist without changing it keeps each tool's own pins.

## The documents it writes

FaberSEP Spec keeps three kinds of truth apart, each in its own file:

| File | Answers | Written by |
| :--- | :--- | :--- |
| `docs/architecture.md` | **How** the system is built: modules, data flow, entry points, checked against the code | `faber-init-arch` |
| `docs/master-prd.md` | **What** the product does and **why**: users, journeys, capabilities, non-goals (`NG-XX`), gaps (`GAP-XX`) | `faber-init-master-prd` |
| `docs/features/<NN>-<slug>/prd.md` | One feature's requirements (`FR-XX`), edge cases and non-goals | `faber-new-feature`, `faber-extract-features` |
| `docs/features/<NN>-<slug>/acceptance_criteria.md` | How to check that feature: atomic `GIVEN / WHEN / THEN` scenarios (`AC-XX`), each mapped to an `FR-XX` | `faber-new-feature`, `faber-extract-features` |
| `docs/features/README.md` | Index of all features | `faber-extract-features`, `faber-new-feature` |

The full rule set is in [`rules/documentation-rules.md`](../rules/documentation-rules.md); the templates are in [`templates/`](../templates/). Two rules matter most: skills verify real files before writing (evidence first), and whatever they cannot verify is written down as a `GAP-XX` instead of guessed.

## The skills

Each skill has its own full reference page under [`docs/skills/`](skills/README.md) with invocation examples (simple to advanced), parameters, defaults, and step-by-step flows:

| Skill | Use it when | Output |
| :--- | :--- | :--- |
| [`faber-init-arch`](skills/faber-init-arch.md) | Documenting an existing codebase, or drafting the architecture of a new one | `docs/architecture.md` |
| [`faber-init-agents`](skills/faber-init-agents.md) | Giving every coding agent one short entry file for the repository | `AGENTS.md` (+ `CLAUDE.md` with `@AGENTS.md`) |
| [`faber-init-master-prd`](skills/faber-init-master-prd.md) | Writing down the product's vision, users, journeys, non-goals and KPIs | `docs/master-prd.md` |
| [`faber-extract-features`](skills/faber-extract-features.md) | Bringing an existing repository up to the standard, feature by feature | `docs/features/README.md` + one `prd.md` and `acceptance_criteria.md` per feature |
| [`faber-new-feature`](skills/faber-new-feature.md) | After talking through a feature in chat: confirms a short outline, then writes the spec | `docs/features/<NN>-<slug>/{prd.md, acceptance_criteria.md}` |
| [`faber-discuss`](skills/faber-discuss.md) | A second opinion from another AI model on a design and its spec | Review ledger + reviewed PRD and BDD |
| [`faber-pr-review`](skills/faber-pr-review.md) | Deep spec-aware review of a pull request or local branch (`standalone` or `cross-model`, read-only `review` or `fix`, `full` or `compact` output) | Verdict report + out-of-repo ledger with `result.json` under `~/.faber/reviews/` |
| [`faber-pr-review-and-fix`](skills/faber-pr-review-and-fix.md) | Review, settle disputed findings with a second model, then fix and verify in bounded cycles | Uncommitted fixes + compact summary + ledger under `~/.faber/reviews/` |
| [`faber-standards`](skills/faber-standards.md) | Before writing or changing code: loads universal + matching stack coding standards and repo exceptions | Active Rule ID checklist (rulebooks loaded on demand) |

Skills load only when you call them, so they cost no tokens in a chat that does not use them. If [FaberSEP Atlas](https://github.com/fabersep/atlas) is connected as an MCP server, `faber-init-arch`, `faber-init-master-prd` and `faber-extract-features` use its code map and read far fewer files.

## Coding standards (`faber-standards`)

FaberSEP Spec ships tiered coding standards under `standards/` (staged into `~/.faber/spec/standards/`):

- **`standards/universal.md`** — 49 compact, stack-agnostic engineering invariants (`<= 8 KB`) with stable Rule IDs across seven domains (`DATA`, `ERR`, `SEC`, `ARCH`, `CODE`, `API`, `TEST`).
- **`standards/stacks/*.md`** — [JavaScript, TypeScript and Node.js packs](standards/packs/README.md) matched deterministically by walking upward from each target path to the nearest ancestor directory whose `detect` manifests match.
- **`standards/topics/*.md`** — optional cross-cutting topic packs loaded when explicitly requested.

`faber-standards` runs the bundled zero-dependency resolver (`skills/faber-standards/resolve.mjs --root <repo> <paths...>`) to resolve active packs, deprecated IDs, and repository exceptions.

For implementation, the agent reads the relevant project contracts and [critical rule pages](../skills/faber-standards/references/README.md) before editing. It turns each decision into a check, reviews the actual change and reports evidence or gaps. Ask for a checklist to skip the pages, or ask for one ID to read just that rule. See [principles and sources](standards/SOURCES.md).

### Project-level exceptions

To except a specific rule within a scope, add a `## Coding Standard Exceptions` table to your repository-root `docs/architecture.md`:

```markdown
## Coding Standard Exceptions

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| `DATA-03` | `scripts/**` | One-off migration scripts iterate full tables intentionally. |
```

`Scope` uses gitignore-style globs relative to the repository root (`**` crosses directories, `*` matches within one path segment). Unknown rule IDs or malformed rows emit warnings and are ignored without breaking resolution.

## faber-discuss in detail

`faber-discuss` runs only when you ask for it. Your current agent (the **author**) briefs a second model through its CLI (the **reviewer**: `agy` for Gemini models, `claude` for Claude models, `codex` for OpenAI models) and they go through numbered findings (`F-1`, `F-2`, …) round by round.

- **Read-only reviewer.** File edits and writes are denied on every reviewer CLI, with tool-specific limits: `claude` runs in plan mode with only `Read`, `Glob` and `Grep` (edits, shell, subagents and web denied); `agy` denies `write_file`, `edit_file`, `command`, MCP tools and URL access, while web search, subagents, workflows, schedules and MCP resources are forbidden only by the prompt; `codex` runs in a read-only sandbox whose shell can read and search without writing, and can read any folder your user can.
- **Two phases.** Phase 1 discusses the design; phase 2 writes the PRD and BDD and has the reviewer check them against the decisions.
- **Budgets.** The two phases share 500K uncached reviewer tokens by default. You can specify a different total or an optional attempt cap (`"claude opus, 3 rounds, 300K"`).
- **Ledger.** Every prompt, reply, ruling and token count is saved outside the repository under `~/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` (with `decisions.md`, `stats.md` and `summary.md`) so owner constraints are never accidentally committed to public repositories; pass an explicit `ledger` path if you want it inside the repo.
- **The end.** You get a short summary to approve with yes or no, numbered owner questions (`OQ-n`) with recommended answers, and the stats.
- **The record.** A run that reviewed spec text appends one row to the feature PRD's **Review & Approval Record** (scope, both models, outcome, ledger reference or `private`). A behavior change reaches code only after a `done` row or your waiver, then your approval row (`rules/documentation-rules.md` §6). Small wording fixes need no discussion, and a change to an existing spec is discussed on the changed items only.
- **Testing the skill** passes `--test`, which allows only the cheapest models (`gemini-4-hydrogen-low` / `haiku` / `gpt-6-luna`).

Needs Python 3 and the reviewer's CLI (`agy`, `claude` or `codex`) signed in.

## faber-pr-review in detail

`faber-pr-review` runs only when you ask for it on a PR number/URL, a local branch, or an explicit `working-tree` target.

- **Two engine modes.** `standalone` (default) runs entirely inside your active agent; it needs Git and Python 3 (for the `result.json` writer and secret masking), and a remote PR also needs `gh`, `glab` or `az` signed in. `cross-model` also sends a secret-masked review packet to a read-only external reviewer CLI (`claude` or `agy`, or `codex` when you name it) via the shared `discuss_round.py` runner rooted at a temporary worktree for remote PRs and commit-based local targets (or in place for an explicit `working-tree` target or a caller-owned worktree).
- **Three turns, one question at a time.** A free review, six more angles, then a comparison with the project's own documents and one list of all findings.
- **Base-commit trust.** Governance files (`AGENTS.md`, `CLAUDE.md`, `docs/architecture.md`) and linked feature specs are read from the base commit so a PR cannot relax its own rules. Findings are verified on disk with a `0–100` confidence rubric (`>= 80` by default; low-confidence `BLOCKER` and `security` items are never dropped).
- **Safe defaults.** Default `action=review` is strictly read-only. The change is built and tried in a throwaway copy, without a question only when GitHub confirms that its author and everyone who pushed has write permission; otherwise the exact commands are shown first. The copy is not a sandbox. Nothing runs in your own checkout. Remote PR comments are never posted without showing a full secret-redacted preview and getting confirmation.
- **Surgical `fix` mode (`1+1` cap).** `action=fix` patches only verified technical `BLOCKER`/`MAJOR` findings in your working tree (leaving `MINOR`, `Existing Debt`, and `OQ-n` untouched) and runs at most one short verification pass (`verify=on` default, hard cap 2 passes total).
- **Out-of-repo ledger.** Written by default under `~/.faber/reviews/` (`0700` permissions), outside both your repository and `~/.faber/spec/`, so your repo stays clean and review ledgers survive `init` updates and `uninstall`.
- **Compact output and handoff file.** `output=compact` prints only the verdict, verified `BLOCKER`/`MAJOR` findings, unconfirmed items, owner questions, uncovered files, and the ledger path. Every run writes a secret-masked `result.json` (schema version `1`) that other tools can read; `review_result.py check <file>` validates one.

## faber-pr-review-and-fix in detail

`faber-pr-review-and-fix` runs only when you ask for it. It performs the `faber-pr-review` steps itself (`output=compact`), so it works the same in every AI tool, and then:

- **Stops early.** `APPROVE`: done, no edits, no extra model calls. `NEEDS_DECISION`: no edits, only the owner questions, unconfirmed items, and uncovered files. A closed or merged PR, or a local checkout that is not at the PR head, also stops before any edit.
- **Agrees first (`cross-model`).** Findings the active agent disputes on disk are debated on the same reviewer conversation while the prompt cache is warm (`debate_rounds`, default `5`). A finding still held after the second rejection becomes `STALEMATE` and an owner question; it is never fixed. `standalone` has no debate.
- **Fixes in bounded cycles.** Each cycle patches only settled `BLOCKER`/`MAJOR` findings, re-runs the checks you confirmed (asked once per run, again only after a test/build/CI edit), and verifies the fix in the same review worktree. It stops when nothing is open (`clean`), when a cycle does not lower the open count (`zero progress`), at `max_fix_cycles` (default `5`), or before a reviewer round that would exceed the shared `budget` (default `500000` uncached tokens for review, debate, and verification together).
- **Leaves you in charge.** Edits stay uncommitted; nothing is committed, pushed, or merged; owner questions are always listed and the PR is never called clean while any remain. The helper commands live in `faber-discuss/discuss_log.py` (`budget`, `cycle`, `redact`).

## Pins (always-on rules)

Skills load only when the agent calls them, so a rule inside a skill is skipped whenever the agent does not think of it. A **pin** is the short part of a skill's, rule file's or template's rules that should hold in every session. The **default-on** pins (`docs`, `coding`, `standards`, `context`, the `template-*` pins, `lesson`) are on after a first install and cost **778 tokens** per session together; `init --pins none` or `faber-spec pins off <id>` turns them off, and an upgrade never turns a pin back on that you turned off. The other pins are off until you turn them on.

| Pin | From | Applies when |
| :--- | :--- | :--- |
| `new-feature` | `faber-new-feature` | the repository has `docs/features/`: build a new capability only from an approved spec |
| `coding` (default-on) | `rules/coding.md` | Every code change, even a small fix without project docs or skills. Inspect similar work, reuse what fits, preserve unrelated behavior and check the result. |
| `standards` (default-on) | `faber-standards` | Before non-trivial code, run the available skill once per task. Project rules take priority where they apply. |
| `docs` (default-on) | `rules/documentation-rules.md` | editing FaberSEP documents: keep IDs stable, never mark a spec `verified` without the owner |
| `release` | `rules/release-rules.md` | the repository has `release-please-config.json`: Conventional Commit titles, no hand edits to the version or `CHANGELOG.md` |
| `context` (default-on) | `rules/project-context.md` | the repository has `docs/master-prd.md` or `docs/architecture.md`: treat them as the constitution, read the relevant parts before changing code or specs, check `docs/decisions/` and `docs/lessons/` before proposing an alternative; your current instructions win |
| `template-master-prd`, `template-architecture`, `template-feature-prd`, `template-feature-bdd` (default-on) | `templates/*.pin.md` | writing that document: follow the FaberSEP template in `~/.faber/spec/templates/`, or the repository's own in `docs/templates/` |
| `adr` (off by default) | `templates/adr.pin.md` | an architectural choice is settled: propose an ADR in one line, write it in `docs/decisions/` only if you agree. Off by default for now: on the cheapest model agents wrote the ADR without asking first ([agent checks](../bench/results/2026-12-06-agent-checks-pins/SUMMARY.md)) |
| `lesson` (default-on) | `templates/lesson.pin.md` | a fix taught something non-obvious: propose a lesson in one line, write it in `docs/lessons/` only if you agree; never commits on its own |

```bash
faber-spec pins                              # every skill, its pin text, on/off, and the block size
faber-spec pins on docs release              # on in every tool's global instruction file
faber-spec pins off coding                   # keep standards and context unchanged
faber-spec pins off standards --repo ~/work/shop   # off in that repository only
faber-spec pins --repo ~/work/shop           # global state, repository entry and result per pin
```

- **Global pins** go into a managed block in `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md`. Cursor keeps global rules in its app settings, so it gets repository pins only.
- **Repository pins** go into the repository's `AGENTS.md`. Claude Code reads it only when `CLAUDE.md` has the line `@AGENTS.md`; the command prints that line when it is missing.
- The block sits between `<!-- faber-spec:pins:start -->` and `<!-- faber-spec:pins:end -->`; everything outside it is left byte for byte. Its heading names the version that wrote it; `init` refreshes global blocks after an upgrade, `faber-spec pins --repo` reports repository blocks with old text.
- `uninstall` removes the global blocks but never repository blocks: `npx @fabersep/spec pins reset all --repo <path>` removes one.

## Updating and removing

```bash
npm install -g @fabersep/spec@latest && faber-spec init --yes  # update every detected tool: refreshes ~/.faber/spec/ and the links
faber-spec uninstall                                           # remove from every tool and delete ~/.faber/spec/
faber-spec uninstall --engine cursor                           # remove from one tool only
npm uninstall -g @fabersep/spec                                # remove the global command
```

`uninstall` removes `~/.faber/spec-skills/` with the last Codex or Cursor install. It leaves review and discussion records under `~/.faber/reviews/` and `~/.faber/discuss/`, `.bak.<timestamp>` backups and repository pins in place; see [what remains after removal](trust-privacy-cost.md#6-what-remains-after-removal).

`init --yes` installs into **every tool it detects**, not only the ones you used before; use `--engine <list>` to name the tools instead. Start a new chat in your AI tool after updating so it loads the new skills.

**Renamed skill.** Up to 0.9.0 the Master PRD skill was `faber-init-prd`; from 0.10.0 it is `faber-init-master-prd`. There is no alias, so ask for the new name after updating.

**Update every tool you use at once.** When a newer version drops or renames a skill, `init` removes the old link only from the Codex and Cursor tools it is installing into. If you update one tool (`--engine codex`) and leave another (`cursor`) on the old setup, the other keeps a link to a skill that no longer exists, and `faber-spec status` shows it with one skill missing (for example `7/8 skills`). Run `faber-spec init --engine <that tool>` (or `init --yes`) to clean it up, then check with `faber-spec status`. Antigravity and Claude Code use one plugin link, so they pick up the change with the shared copy.

### Recovering a skill backup

When a Codex or Cursor skill at an install path belongs to you, `init` saves it under `~/.faber/spec-skill-backups/<engine>/<skill>.bak.<timestamp>/` before installing the shipped skill. The command prints the actual location. The backup is outside the engine's skills directory and survives updates, `uninstall` and `init --undo`.

1. Read `recovery.json` in the reported bundle. It gives the original skill path and lists the links whose text was changed to keep reaching the same content while in the backup.
2. Run `faber-spec uninstall --engine codex` or `faber-spec uninstall --engine cursor` for the affected engine. Check that the original path is free, including checking for a dangling link. Move any newer occupant to its own safe location before restoring. If an original link went into an unmanaged store that was also backed up, restore that store or its required content first.
3. Move the bundle's `skill` entry back to the recorded original path. If it is a symlink, move the link itself. For each entry in `recovery.json`'s `links` array, unlink the rebased link itself and move the matching original symlink from `.original-links/<index>` into its place (indices start at zero). The recorded relative path is inside the restored skill. An empty path means the skill entry itself is the link. You can also recreate the original link from the recorded `text` and `type`. Check the restored links before removing the remaining backup bundle.

An older `<skill>.bak.<timestamp>` entry inside the engine's skills directory can still show up in its catalog. The installer reports possible conflicts there and keeps them in place. To retire one from discovery, move it manually outside the skills directory after recording its path and checking any relative symlinks. If a relative link would change destination after the move, record its original text and preserve its destination at the new location before discarding the old copy. For recovery, return the entry to its original skill path after removing any managed skill there, and restore any relative link text you recorded.

## Safety: what it never touches

- **Your repositories.** `init` and `uninstall` never write to or delete anything in a project; `docs/` folders stay as they are. Only `faber-spec init --scaffold-agents` (creates `AGENTS.md` and `CLAUDE.md` when they do not exist, never overwrites) and an explicit `faber-spec pins … --repo <path>` writes a repository's `AGENTS.md`.
- **Folders and links that are not its own.** A `faber-*` name or a `SKILL.md` file is not enough: a path counts as FaberSEP Spec's only when it carries the `.faber-spec-meta.json` marker (or, for a plugin folder, the `faber-spec` plugin manifest), or is a link into FaberSEP Spec's own store or a FaberSEP Spec checkout. A conflicting path is backed up before `init` links. Codex and Cursor skill backups go outside discovery as described above. Plugin-path backups use `<path>.bak.<timestamp>`. The backups survive `uninstall`. Backups are never removed.
- **`~/.faber/spec/` when it is not its own.** If that folder holds files FaberSEP Spec did not write, `init` moves it to `~/.faber/spec.bak.<timestamp>` and `uninstall` leaves it alone. A new store is built next to the old one first; if anything fails, the previous one stays in place. If one of your links reaches your own files through `~/.faber/spec/`, `init` and `uninstall` stop and say which link to move.
- **`~/.faber/spec-skills/` when it is not its own.** The same rules apply: `status` says `not managed`, `uninstall` keeps it, and `init` for Codex or Cursor moves it to `~/.faber/spec-skills.bak.<timestamp>` (an init for Antigravity or Claude Code alone leaves it untouched). The store is updated first and the skills folder second; if the second step fails, both are put back as they were.
- **Other packages' `faber-*` skills.** The update cleanup removes only links into FaberSEP Spec's own store or skills folder.

## Working from source

```bash
git clone https://github.com/fabersep/spec.git
cd spec
npm test                      # Node installer tests + Python faber-discuss and PR review tests
node src/cli.mjs init --link  # your tools now read this checkout directly
node src/cli.mjs status       # shows "Linked checkout: <path>"
```

See [CONTRIBUTING.md](../CONTRIBUTING.md) for the rules (specs first, zero dependencies, a small measured idle footprint).

## Troubleshooting

| What you see | What to do |
| :--- | :--- |
| `No supported AI coding tools were auto-detected` | Name the tool: `faber-spec init --engine claude-code`. |
| The skills don't show up in your AI tool | Start a new chat (or restart the tool). Then run `faber-spec status`. |
| `status` says `not managed` | Something else is at that path. Run `init` for that tool: it moves the folder to a `.bak` backup and links FaberSEP Spec. |
| `backed up … (not created by FaberSEP Spec) to: …` | `init` found a folder or link it did not create and kept it there. Look inside; delete it when you no longer need it. |
| `installed only partially: the pins block in … was not changed` | The skills are linked, but that file has a broken pins block (a start or end marker is missing or repeated). Fix or delete the block, then run `init` again. |
| A review says there are no changes to review | The range is empty: the branch has no commits beyond its base. Commit your change, name a commit range, or ask for the `working-tree` target to review uncommitted edits. |
| `python3` is missing, or a skill says Python 3 is required | Install Python 3. `faber-pr-review` needs it even in standalone mode (result file and masking); `faber-discuss` and `cross-model` need it for the reviewer runner. |
| A remote PR review stops naming `gh`, `glab` or `az` | Sign in to that command-line tool, or check out the branch and review it locally. |
| `status` shows a tool with fewer skills than the store (`7/8 skills`) after an update | That tool was not part of the update. Run `faber-spec init --engine <that tool>`; it adds the new skills and removes links to dropped ones. |
| `faber-discuss` or a `cross-model` run stops with a quota, sign-in or "not found" error | A failure, not a decision: the run stopped and nothing was approved, and open findings stay open. Install or sign in to the reviewer's CLI (`agy`, `claude` or `codex`), or choose a fallback per skill: `/faber-discuss continue` (or another reviewer) for `faber-discuss`; accept the offered `standalone` continuation for `faber-pr-review`; or accept `standalone` / resume with `faber-pr-review-and-fix continue <ledger>` for the fix loop. |
| A run stops because the token allowance is used up | A planned stop, not an approval: the report lists what is still open. For `faber-discuss`, continue with an extra allowance (`continue budget=200K`); for `faber-pr-review`, finish in `standalone` mode; for `faber-pr-review-and-fix`, the run stops before dispatch and reports usage—start a new run with a higher budget or finish the remaining items in `standalone` mode. |
| A discussion round reports an invalid or changed snapshot | The spec files changed after the round sealed them, so that reply is not used as evidence. Let the skill seal a new pair and run the round again; earlier rounds are kept. |
| A run asks you a question and waits (owner question, dirty working tree, a detected secret, running checks) | A pause, not a failure. Answer it; the run continues from where it stopped. |
| A run was interrupted (closed chat, timeout) | Its record stays under `~/.faber/discuss/` or `~/.faber/reviews/`. Ask to continue it (`/faber-discuss continue`, `faber-pr-review-and-fix continue <ledger>`); a review whose target changed meanwhile starts over. |

Still stuck? [Open an issue](https://github.com/fabersep/spec/issues).
