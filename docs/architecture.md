---
id: project.architecture
type: architecture
status: draft
last_updated: 2026-12-30
---

# FaberSEP Spec — Architecture Guide

> **Purpose:** Documents the verified technical architecture of `fabersep/spec` (`@fabersep/spec`) — zero-dependency CLI installer, canonical `~/.faber/spec/` store, multi-agent plugin/skill layout, tiered coding standards with deterministic resolution, shared cross-model runner (`faber-discuss` / `faber-pr-review`), and architectural invariants. Grounded strictly in repository reality.

---

## 1. System Overview & Runtime Topology

FaberSEP Spec (`0.10.0` at this refresh) combines:
1. **A pure-Markdown spec & standards kit** (`rules/`, `standards/`, `templates/`, `skills/faber-*/`) plus native plugin manifests (`plugin.json` for Antigravity, `.claude-plugin/plugin.json` for Claude Code / Desktop).
2. **A zero-dependency Node.js (>=20) CLI installer & standards resolver** (`src/cli.mjs`, `src/installer.mjs`, `src/pins.mjs`, `src/pins-cli.mjs`, `src/scaffold.mjs`, `src/prompt.mjs`, `src/term.mjs`, `skills/faber-standards/resolve.mjs`) distributed as `@fabersep/spec` on npm. It stages a single canonical copy under `~/.faber/spec/` and links it into whichever AI coding tools the user selects (Antigravity, Claude Code / Desktop, OpenAI Codex, Cursor).
3. **Python 3 standard-library helpers**: the read-only reviewer runner (`skills/faber-discuss/discuss_round.py`, `discuss_log.py`, with `ledger_safety.py` for owner-only ledgers and `usage_ledger.py` for reviewer usage accounting) used when the user explicitly invokes `faber-discuss` or a `cross-model` review, which starts a reviewer CLI (`agy`, `claude` or `codex`) with read-only tools; the handoff writer and validator `skills/faber-pr-review/review_result.py` and the turn helper `skills/faber-pr-review/review_turns.py`, used by `faber-pr-review` in both modes; and the fix-loop state helper `skills/faber-pr-review-and-fix/fix_state.py` (continuation and shared allowance). `faber-pr-review` reuses the sibling runner at `../faber-discuss/discuss_round.py` (with `--cwd` for temporary PR-head worktrees and `--verdicts` for PR review verdicts) so no non-`faber-*` shared skill directory is introduced, and writes its default out-of-repo run ledgers under `~/.faber/reviews/` (`0700`) so they survive `init` updates and `uninstall`. `faber-discuss` ledgers go to `~/.faber/discuss/` and are created owner-only (`0700`/`0600`) from the first write via `ledger_safety.py`.

No background daemon, database, build step, or runtime npm dependencies are required.

```mermaid
flowchart TD
    CLI["npx @fabersep/spec init<br/>(Node.js >= 20, zero deps)"] -->|Stages canonical copy| Store["~/.faber/spec/<br/>(rules, templates, skills, manifests)"]
    Store -->|Plugin symlink| AGY["Antigravity<br/>~/.gemini/config/plugins/faber-spec"]
    Store -->|Plugin symlink| CC["Claude Code / Desktop<br/>~/.claude/skills/faber-spec"]
    Store -->|Skill copies; rules, templates, standards linked back| Tree["~/.faber/spec-skills/<br/>(no plugin manifest above it)"]
    Tree -->|Per-skill symlinks| CDX["OpenAI Codex<br/>~/.codex/skills/faber-*"]
    Tree -->|Per-skill symlinks| CUR["Cursor<br/>~/.cursor/skills/faber-*"]
    AGY & CC & CDX & CUR -->|Writes generated docs only| Target["Target Repo: docs/"]
```

---

## 2. Module Boundaries

| Module / Directory | Responsibility | Allowed Dependencies | Notes |
| :--- | :--- | :--- | :--- |
| `src/` | Interactive CLI installer, engine detection, staging, status, uninstall, pins (managed always-on blocks, feature 06), terminal styling (`term.mjs`) | Node.js built-ins only (`fs`, `os`, `path`, `readline`, `url`) | Zero runtime dependencies, zero build step |
| `plugin.json`, `.claude-plugin/plugin.json` | Native plugin manifests for Antigravity and Claude Code/Desktop | None | Versions stay synchronized with `package.json` |
| `rules/` | Documentation, release, coding and project context rules, loaded on demand | None | Only their pins load on idle turns, when on |
| `standards/` | Tiered coding standards (`universal.md`, `stacks/*.md`, `topics/*.md`) with stable Rule IDs | None | Loaded on demand by `faber-standards`; version synced with `package.json` |
| `templates/` | Canonical Markdown skeletons for generated project docs | None | Project-type agnostic; zero stack-specific hardcoding |
| `skills/faber-*/` | Procedural instructions for each workflow command (including `faber-standards/resolve.mjs` zero-dep deterministic resolver) | `rules/`, `standards/`, `templates/`, optional Atlas MCP; `resolve.mjs` uses Node built-ins; `faber-discuss` and `faber-pr-review` (`cross-model`) share Python 3 stdlib `../faber-discuss/discuss_round.py` + `agy`/`claude` CLI | All skills prefixed with `faber-`; 3-step lookup (`../../`, symlink-resolved `../../`, `~/.faber/spec/`); no non-`faber-*` shared skill dir |
| `tests/` | Automated Node + Python test suites | `node:test`, Python `unittest` | Zero external test framework dependencies; not in the npm package |
| `bench/` | Benchmark harnesses and published results (feature 08) | Python 3, the agent CLIs under test | Development only; not in the npm package (`package.json` `files`) |
| `experimental/` | Skills and templates under trial | None | Not in the npm package and not installed by `init` |
| `.github/workflows/` | CI (`test.yml`) and release (`release.yml`) | GitHub Actions, release-please, npm Trusted Publishing | See Cross-Cutting Concerns |
| `docs/` | Living specs for `fabersep/spec` itself, user guide and skill pages, recorded test runs (`docs/testing/`) | Follows `templates/` and `rules/` | Dogfooding reference; not in the npm package |

---

## 3. Core Data & Execution Flows

### Flow 1: One-Command Install (`npx @fabersep/spec init`)
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as src/cli.mjs
    participant Inst as src/installer.mjs
    participant Store as ~/.faber/spec/
    participant Tools as Agent Config Dirs
    Dev->>CLI: npx @fabersep/spec init
    CLI->>Inst: detectEngines()
    Inst-->>CLI: Detected tools (~/.gemini, ~/.claude, ~/.codex, ~/.cursor)
    CLI->>Dev: Interactive checkbox list (detected pre-checked)
    Dev-->>CLI: Toggle & press Enter
    CLI->>Inst: installEngines(selected)
    Inst->>Store: Stage rules, templates, skills, manifests + meta
    Inst->>Tools: Link plugin dir (Antigravity/Claude) or skill dirs (Codex/Cursor)
    Inst-->>Dev: Summary + next step prompt
```

### Flow 2: Running a `faber-*` Skill in Any Target Project
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Agent as Coding Agent
    participant Store as ~/.faber/spec (or plugin root)
    participant Atlas as Atlas MCP (Optional)
    participant Repo as Target Project Repo
    Dev->>Agent: Invoke faber-init-arch / faber-init-master-prd / etc.
    Agent->>Store: Read skills/<skill>/SKILL.md
    Agent->>Store: Read rules/documentation-rules.md & templates/*.md
    opt Atlas MCP connected
        Agent->>Atlas: map / hubs / brief
        Atlas-->>Agent: Compact structural map
    end
    Agent->>Repo: Inspect source files / existing docs
    Agent->>Repo: Write docs/*.md (no template clutter)
    Agent-->>Dev: Summary + GAP-XX items for review
```

---

## 4. Public Interfaces & Contracts

- **CLI (`faber-spec` / `npx @fabersep/spec`):**
  - `init [--yes|-y] [--engine <list>] [--pins <ids|all|none>] [--dry-run] [--link] [--undo]` — Interactive or non-interactive multi-agent setup; keeps each tool's pins block unless `--pins` is given, refreshes its text and heading
  - `status` — Prints `~/.faber/spec/` version, the state of the per-skill tree `~/.faber/spec-skills/` (managed, absent or not managed), skills, per-engine link status, each tool's pins block state, and stale-install warnings
  - `pins [on|off <id…|all>] [--engine <list>] [--repo <path>] [--json] [--preview]` and `pins reset <id…|all> --repo <path>` — Lists skills with their pins; turns pins on or off in the global instruction files (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`) or in a repository's `AGENTS.md`
  - `uninstall [--engine <list>] [--dry-run]` — Removes the global pins blocks first, then managed links, `~/.faber/spec-skills/` with the last Codex or Cursor install, and `~/.faber/spec/` (kept if a block cannot be removed)
  - `--help`, `--version`
- **Plugin Manifests:**
  - `plugin.json` (Antigravity) and `.claude-plugin/plugin.json` (Claude Code / Desktop), synchronized with the `package.json` version
- **Agent Skills (`skills/faber-*/SKILL.md`, 9 total):**
  - `faber-init-arch` -> writes `docs/architecture.md`
  - `faber-init-agents` -> writes `AGENTS.md` (and a one-line `CLAUDE.md` when absent)
  - `faber-init-master-prd` -> writes `docs/master-prd.md`
  - `faber-extract-features` -> writes `docs/features/README.md` and `docs/features/<NN>-<slug>/{prd.md,acceptance_criteria.md}`
  - `faber-new-feature` -> verifies the feature was talked through in chat, confirms a short outline, writes `docs/features/<NN>-<slug>/{prd.md,acceptance_criteria.md}`, updates `docs/features/README.md`, and hands off to `faber-standards`
  - `faber-discuss` -> runs a read-only cross-model design/spec review loop via `discuss_round.py` and logs structured stats via `discuss_log.py`
  - `faber-pr-review` -> runs a PR/branch review in one conversation: free, then against the project's documents, with six more angles on request (`review_turns.py` hands out one question at a time and numbers every finding; the record must account for each) in `standalone` (default) or `cross-model` mode (via sibling `../faber-discuss/discuss_round.py --cwd <worktree> --verdicts DONE`), writes out-of-repo ledgers under `~/.faber/reviews/` (`0700`) with a schema-versioned, secret-masked `result.json` handoff derived from and checked against a `verified.json` record saved at verification (`skills/faber-pr-review/review_result.py` `record`/`write`/`check`, with `--local-checkout` for Git verification on write and pre-fix check, and `working-tree-fingerprint` for explicit local edits), prints `full` or `compact` output, accepts a caller-owned worktree, and supports optional `fix` mode with bounded `1+1` verification. Tries the change in a throwaway copy (`probe.py`: separate repository, empty home, no secrets, time limits; not a security boundary), without a question only when `trust_check.py` confirms through `gh` that the author and every pusher has write permission. Ledger paths come from `discuss_log.py new-ledger` (`review_ledger.py`), and one run at a time owns a review ledger (run ID, `ledger_safety.require_owner`)
  - `faber-pr-review-and-fix` -> performs the `faber-pr-review` steps itself (no skill-calls-skill), owns one review worktree and one ledger for the run, debates disputed findings on the same reviewer conversation, and runs bounded fix/verify cycles using `discuss_log.py budget`, `cycle`, and `redact`
  - `faber-standards` -> loads universal and nearest-ancestor stack coding standards plus repo-root `docs/architecture.md` exceptions via `skills/faber-standards/resolve.mjs`. Separates JavaScript, TypeScript and Node.js candidates by target. Uses local `references/` pages for critical decisions and checks the resulting change
- **Cross-Model Runner (`skills/faber-discuss/discuss_round.py`):**
  - Shared by `faber-discuss`, `faber-pr-review`, and `faber-pr-review-and-fix` (`cross-model` mode). Masks known secret patterns in every saved reply (`discuss_log.redact_text`).
  - Supports `--cwd <dir>` to review a temporary PR-head worktree (`claude` and `codex` start there; `agy` starts in an empty folder and reads it by absolute path; none of them loads the settings of that folder) and `--verdicts <csv>` (default `CONTINUE,DONE`) so the turns of a PR review accept `DONE`, and fix verification accepts `APPROVE,REQUEST_CHANGES,NEEDS_DECISION` (including zero-finding `APPROVE` replies without format-error retries).
  - Enforces `--test` cheapest-model guard and structured exit codes: `0` success, `2` quota, auth or missing reviewer CLI, `3` timeout, `4` malformed reply, CLI error or reused round tag, `5` resume opened a new conversation, `6` a sealed Phase 2 spec snapshot is missing or changed (checked before dispatch, and the reply is invalidated if the snapshot changed during review), `7` budget stop and `8` unsafe ledger or unknown usage (both before dispatch). A discussion launch reserves its estimate under a per-ledger lock before dispatch; `--caller pr-review|fix` keeps those flows' own dispatch and reservation.
  - Keeps a `claude` conversation in `<ledger>/claude-session/` when a host sandbox blocks Claude Code's own session folder, using the existing sign-in, so later rounds can resume it.
- **Generated Document Frontmatter Contract:** Every generated document starts with YAML frontmatter containing `id`, `type`, `status`, and `last_updated`.

---

## 5. Cross-Cutting Concerns

| Concern | Status | Implementation / Approach | Location |
| :--- | :--- | :--- | :--- |
| **Error Handling** | `Implemented` | Explicit CLI exit codes, unknown-engine validation, Windows symlink-to-copy fallback, non-destructive `.bak` backup for unmanaged directories, positive-evidence ownership check (install marker, plugin manifest, or a link into an owned store or verified checkout; never a `faber-*` name or `SKILL.md` alone) so `init` backs up, and `uninstall` and update cleanup leave alone, anything FaberSEP Spec did not create; staged store swap with restore on failure; engine lists validated before any change; both interactive `init` screens answered before any change; structured exit codes (`0`, `2`–`8`) in `discuss_round.py` | `src/cli.mjs`, `src/installer.mjs`, `skills/faber-discuss/discuss_round.py` |
| **Configuration & Defaults** | `Implemented` | Zero-config engine auto-detection (`~/.gemini`, `~/.claude`, `~/.codex`, `~/.cursor`) + `FABER_USER_HOME` override for isolated tests and `~/.faber/reviews/` ledger location | `src/installer.mjs`, `skills/faber-pr-review/SKILL.md` |
| **Caching & Incrementality** | `Implemented` | On-demand skill loading (always-on text added by FaberSEP Spec is limited to the pins that are on: the default-on pins unless the user turns them off; the host still lists installed skill descriptions); `agy` warm prompt-cache window of 7 minutes tracked in `discuss_round.py` | `skills/`, `skills/faber-discuss/discuss_round.py` |
| **Security & Privacy** | `Implemented` | Installer and helpers run locally with zero telemetry and zero external npm dependencies; owner-only run ledgers from the first write (`ledger_safety.py`: validated path components, `0700`/`0600`, no-follow tightening); skills run in the user's own assistant, which sends what it reads to its provider; only `faber-discuss` and `cross-model` review (`faber-pr-review`, `faber-pr-review-and-fix`) start a separate reviewer CLI session, which may use the same provider as the author; `agy` and `claude` get strict read-only tool allow/deny lists, `codex` reads through its shell inside a read-only sandbox (`sandbox_mode="read-only"`), so it can read whatever that sandbox permits; secret masking covers briefs and saved records, not files a reviewer can open; base-commit rule/spec trust, temp worktree isolation, untrusted-check gate, and secret redaction in `faber-pr-review` | Entire repo, `skills/faber-discuss/discuss_round.py`, `skills/faber-pr-review/SKILL.md` |
| **Logging & Diagnostics** | `Implemented` | Structured per-run JSONL ledger (`run.json`, `rounds.jsonl`, `rulings.jsonl`, `cycles.jsonl`, `stats.md`) for `faber-discuss` (owner-only `0700`/`0600` under `~/.faber/discuss/`) and `faber-pr-review-and-fix`; out-of-repo `0700` review ledgers under `~/.faber/reviews/` with `result.json` for `faber-pr-review`; `faber-spec status` for install diagnostics | `skills/faber-discuss/discuss_log.py`, `skills/faber-pr-review/SKILL.md`, `src/cli.mjs` |
| **Testing & Quality Gates** | `Implemented` | Built-in Node.js test suites (`tests/*.test.mjs`) + Python unittest suites (`tests/test_*.py`) run via `npm test`; CI runs `npm test` on Node 20 and 22 with Python 3.12 for every push to `main` and every pull request. Live agent behavior is recorded separately under `docs/testing/results/` and `bench/results/`; a passing suite does not establish it | `tests/`, `.github/workflows/test.yml` |
| **CI/CD & Release** | `Implemented` | On every push to `main`, release-please opens or updates the release pull request (version bump and `CHANGELOG.md`); on the same push the publish job checks whether the `package.json` version is on npm and, if not, runs `npm test`, publishes with npm Trusted Publishing (`--provenance`) and creates the missing `v<version>` tag and GitHub release. Versions and the changelog are never edited by hand | `.github/workflows/release.yml`, `release-please-config.json` |
| **Dependencies** | `Implemented` | No runtime or development npm dependencies; Python helpers and tests use the standard library only; reviewer CLIs (`agy`, `claude`, `codex`) and the Git host CLI are external tools the user installs | `package.json`, `skills/*/*.py` |
| **Local Artifacts & Data Lifecycle** | `Implemented` | `init` stages `~/.faber/spec/` and, for Codex or Cursor, the manifest-free per-skill tree `~/.faber/spec-skills/` (skill copies whose `rules`, `templates` and `standards` link back to the store, so Codex does not prefix skill names with the Claude plugin name), links each selected tool and writes a pins block into the global instruction file of Claude Code, Codex and Antigravity (Cursor has no global file; its pins work through a repository's `AGENTS.md`); `uninstall` removes blocks, links, the tree and the store but keeps `.bak` backups, repository pins, and review and discussion ledgers under `~/.faber/` | `src/installer.mjs`, `src/pins.mjs`, `docs/guide.md` |
| **Not applicable** | `N/A` | HTTP APIs, databases, authentication, multi-tenancy, payments, notifications, localization and hosted deployment: a local npm package and Markdown kit with no server | Entire repo |

---

## 6. Architectural Invariants & Anti-Patterns

### Invariants (Must Hold)
- **Zero target-repo pollution:** Skills write only generated project docs under `docs/`; they never copy templates, rules, or plugin manifests into the user's repository.
- **Small, measured idle footprint:** rules and coding standards load only when a `faber-*` skill runs. The only always-on text FaberSEP Spec adds is pins (feature 06): the default-on pins (an estimated 778 tokens per session; 0 with `--pins none`) plus any the user turns on, in a small managed block between `<!-- faber-spec:pins:start -->` and `<!-- faber-spec:pins:end -->` whose lines each state the condition under which they apply; the blocks are the only record of what is pinned.
- **Zero runtime npm dependencies:** `src/` uses only Node.js >=20 standard library modules so `npx @fabersep/spec init` stays fast and auditable.
- **Collision-safe naming:** Every skill name must start with `faber-`.
- **Single source of truth:** All four supported agent environments read the same canonical `~/.faber/spec/` (or local checkout with `--link`) without duplicating content across `rules/`, `standards/` and `templates/`. Codex and Cursor reach it through `~/.faber/spec-skills/`, which copies only the skill folders (no plugin manifest may sit above a skill Codex loads) and links the shared folders back to the store.

### Prohibited Practices
- ❌ **Hardcoding stack or domain assumptions in core templates:** Never require mobile monetization, specific cloud vendors, or UI screens in base templates.
- ❌ **Embedding internal agent-engine macros:** Never use non-standard engine directives that external coding agents cannot execute.
- ❌ **Overwriting unmanaged user directories silently:** Always back up any non-managed directory before linking.

---

## 7. Technical Debt & Open Architectural Questions

- **GAP-01:** Automated GitHub Actions CI workflow and thin MCP server (`@fabersep/spec mcp`) for deterministic external spec linting are deferred to a later release (`v0.3`). *(2026-12-15: the CI part is resolved by `.github/workflows/test.yml` and `.github/workflows/release.yml`; the MCP server is still planned with no release set.)*
- **GAP-02 (Resolved in v0.2.0):** Multi-agent support (Claude Code / Desktop `.claude-plugin/plugin.json`, OpenAI Codex, and Cursor) is now implemented via the interactive `npx @fabersep/spec init` installer.
- **GAP-03 (Layout):** This guide keeps the seven-section layout it was written in; the current architecture template has twelve sections with a fixed concern catalog (`ARC-01`–`ARC-68`). Concerns are mapped into the existing sections above. This refresh gives partial coverage in the existing layout. Moving to the template layout is a separate decision: `faber-init-arch` migrates an earlier guide into the twelve sections, keeping existing content, when the shipped template is used; a refresh without that migration keeps section order (`rules/documentation-rules.md` §2 item 6).
