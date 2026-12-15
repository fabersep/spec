---
id: feature.coding-standards.acceptance_criteria
type: acceptance_criteria
feature: coding-standards
status: in_review
last_updated: 2026-12-15
---

# Coding Standards — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for `coding-standards` using atomic **GIVEN / WHEN / THEN** scenarios. Serves as the shared verification truth for developers, reviewers, and AI coding agents.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `AC-01` | `FR-01` | Happy Path | Universal standard is bounded (`<= 8 KB`, `35–50` rules), stack-agnostic, and uses stable rule IDs | `Passing` |
| `AC-02` | `FR-01` | Happy Path | Published package and staged store contain `standards/universal.md` without modifying cwd or fixture repo | `Passing` |
| `AC-03` | `FR-02` | Happy Path | Default installation writes zero coding-standard rulebooks to global prompts and zero `always_on` rule files | `Verified` (`test_coding_standards.test.mjs: AC-03`) |
| `AC-04` | `FR-02` | Happy Path | `--standards-always-on` writes managed block to supported engines | `Deferred (v0.3.x)` |
| `AC-05` | `FR-02` | Happy Path | Cursor selected with `--standards-always-on` prints a notice and exits `0` | `Deferred (v0.3.x)` |
| `AC-06` | `FR-02` | Happy Path | `uninstall` removes managed blocks before deleting `~/.faber/spec/` and removes newly created empty files | `Deferred (v0.3.x)` |
| `AC-07` | `FR-02` | Happy Path | Plain `init --yes` preserves existing managed blocks (sticky per-engine opt-in) | `Deferred (v0.3.x)` |
| `AC-08` | `FR-02` | Happy Path | Plain `init --yes` leaves a newly detected engine off | `Deferred (v0.3.x)` |
| `AC-09` | `FR-02` | Happy Path | `--no-standards-always-on` removes the managed block while preserving user content and CRLF line endings | `Deferred (v0.3.x)` |
| `AC-10` | `FR-02` | Happy Path | Interactive always-on toggle defaults to on when any selected supported engine has a block | `Deferred (v0.3.x)` |
| `AC-11` | `FR-02` | Happy Path | Unchecking an engine in interactive `init` removes only that engine's managed block | `Deferred (v0.3.x)` |
| `AC-12` | `FR-02` | Happy Path | `--dry-run` prints exact managed-block lines without modifying disk | `Deferred (v0.3.x)` |
| `AC-13` | `FR-02` | Happy Path | `init --link --standards-always-on` persists via the managed block and `status` reports `on` without a staged store | `Deferred (v0.3.x)` |
| `AC-14` | `FR-02` | Happy Path | Partial `uninstall --engine` removes only the specified engine's managed block | `Deferred (v0.3.x)` |
| `AC-15` | `FR-03` | Happy Path | `faber-standards` resolves standards in staged and `--link` installs and loads matching stack pack only | `Passing` |
| `AC-16` | `FR-03` | Happy Path | `faber-standards` loads an explicitly requested topic pack alongside universal standards | `Passing` |
| `AC-17` | `FR-03` | Happy Path | `faber-new-feature` includes a closing handoff note pointing to `faber-standards` | `Passing` |
| `AC-18` | `FR-04` | Happy Path | Normative `## Coding Standard Exceptions` table in repo-root `docs/architecture.md` is honored for matching scope | `Passing` |
| `AC-19` | `FR-05` | Happy Path | Every standard file passes frontmatter, rule-ID regex/width, heading grammar, and global uniqueness validation | `Passing` |
| `AC-20` | `FR-05` | Happy Path | Deprecated rules parse cleanly, keep their IDs reserved, and are omitted from active checklists | `Passing` |
| `AC-21` | `FR-05` | Happy Path | `skills/faber-standards/resolve.mjs` outputs the fixed JSON schema and exits `0` even with warnings | `Passing` |
| `AC-22` | `FR-02` | Edge Case | Symlinked global rules file is updated in place without replacing the symlink | `Deferred (v0.3.x)` |
| `AC-23` | `FR-03` | Edge Case | Graceful fallback with universal core alone when no stack pack matches | `Passing` |
| `AC-24` | `FR-03` | Edge Case | No-shell agent host falls back to manual resolution and labels the checklist `"resolved manually (not verified)"` | `Passing` |
| `AC-25` | `FR-04` | Edge Case | Non-applicable rule categories are marked `N/A` (advisory) by project archetype | `Passing` |
| `AC-26` | `FR-04` | Edge Case | Valid exception for an inactive stack pack produces zero warnings when resolving another area | `Passing` |
| `AC-27` | `FR-05` | Edge Case | Plain JS repository (`package.json` without `tsconfig.json`) does not load `node-typescript` | `Passing` |
| `AC-28` | `FR-05` | Edge Case | Single-area monorepo task loads only the nearest matching stack pack without parent packs | `Passing` |
| `AC-29` | `FR-05` | Edge Case | Multi-area monorepo diff loads all matched stack packs tagged with their covered path prefixes | `Passing` |
| `AC-30` | `FR-02` | Error Handling | Malformed managed-block markers refuse edits, report line numbers, continue other engines, exit non-zero, and show `malformed` in `status` | `Deferred (v0.3.x)` |
| `AC-31` | `FR-02` | Error Handling | Write failure on one engine reports the error, continues remaining engines, and exits non-zero overall | `Deferred (v0.3.x)` |
| `AC-32` | `FR-02` | Error Handling | `uninstall` keeps `~/.faber/spec/` intact when a managed block cannot be removed | `Deferred (v0.3.x)` |
| `AC-33` | `FR-03` | Error Handling | Missing standards across all three lookup paths produces clear recovery guidance without inventing rules | `Passing` |
| `AC-34` | `FR-04` | Error Handling | Unknown rule IDs or malformed rows in `## Coding Standard Exceptions` emit warnings and are ignored | `Passing` |
| `AC-35` | `FR-02` | Boundary | Running `init --yes --pins none` writes no pins block to any global rules file | `Verified` (`test_coding_standards.test.mjs: AC-35`) |
| `AC-36` | `FR-05` | Error Handling | Invalid explicit root produces a diagnostic | `Verified` (`test_coding_standards.test.mjs: AC-36`) |
| `AC-37` | `FR-03` | Error Handling | Malformed resolver output blocks a resolved checklist | `Verified` ([live standards fixture](../../testing/results/2026-12-13-skill-rollout-verification.md#coding-standards)) |
| `AC-38` | `FR-03` | Boundary | Missing exception guidance is reported | `Verified` (`test_coding_standards.test.mjs: AC-38`) |
| `AC-39` | `FR-03` | Boundary | Missing Node uses scoped manual resolution | `Pending` (partial: live skill response to simulated tool and file availability) |
| `AC-40` | `FR-04` | Boundary | Archetype guidance names its applicable scope | `Verified` ([live standards fixture](../../testing/results/2026-12-13-skill-rollout-verification.md#coding-standards)) |
| `AC-41` | `FR-03` | Boundary | Resume resolves the original input again | `Verified` ([live standards fixture](../../testing/results/2026-12-13-skill-rollout-verification.md#coding-standards)) |
| `AC-42` | `FR-04` | Boundary | A directory exception scope matches the directory itself as a target | `Verified` (`test_coding_standards.test.mjs: AC-42`) |

---

## 2. BDD Authoring Rules

1. **Behavior Over Implementation:** Describe observable user, CLI, or agent outcomes — never internal variable names, private functions, or class internals.
2. **Atomic Scenarios:** Each scenario verifies **one** concrete outcome.
3. **Observable Assertions:** Replace vague assertions with concrete, verifiable results.

---

## 3. Detailed BDD Scenarios

### Group A: Core Behavior (Happy Path)

#### Scenario AC-01: Universal standard is bounded, stack-agnostic, and uses stable rule IDs
- **GIVEN:** The shipped `standards/universal.md` file in `@fabersep/spec`
- **WHEN:** An automated check inspects its size, rule count, ID format, and denylist across all seven domains (`DATA`, `ERR`, `SEC`, `ARCH`, `CODE`, `API`, `TEST`)
- **THEN:** The file is at most 8 KB, contains between 35 and 50 rules, every rule uses a unique uppercase prefix-number ID (such as `DATA-01`) with fixed digit width per prefix, an imperative heading, and an observable violation signal, AND it passes the framework/ORM/vendor/language denylist check (backed by human review).

#### Scenario AC-02: Package and staged store include standards without touching project repositories
- **GIVEN:** A developer machine with at least one supported AI coding tool detected, a current working directory, and a temporary fixture git repository
- **WHEN:** An automated check inspects the published npm package file list and runs `npx @fabersep/spec init --yes`
- **THEN:** Both the published file list and `~/.faber/spec/standards/` include `standards/universal.md`, `faber-standards` is wired into the selected tools, AND zero files are created or modified inside the current working directory or the fixture repository.

#### Scenario AC-03: Default install keeps full coding-standard rulebooks on-demand
- **GIVEN:** A clean machine with supported AI coding tools detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes`
- **THEN:** Zero coding-standard rulebook content is written to any global rules file, plugin `rules/` still contains zero `always_on` rule files, AND `faber-standards` loads rulebooks only on demand.

#### Scenario AC-35: Opting out of pins writes zero pins to global rules files
- **GIVEN:** A clean machine with supported AI coding tools detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --pins none`
- **THEN:** No pins block (including no `[standards]` pin line) is written to any global rules file.

#### Scenario AC-04: Explicit always-on opt-in writes managed blocks to supported engines
- **GIVEN:** A clean machine with Claude Code, Antigravity, and OpenAI Codex detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on`
- **THEN:** The delimited managed block (`<!-- faber-spec:standards:start -->` ... `<!-- faber-spec:standards:end -->`) is written to `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`, and `~/.codex/AGENTS.md`.

#### Scenario AC-05: Cursor always-on opt-in prints a notice and exits cleanly
- **GIVEN:** A machine with only Cursor detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on`
- **THEN:** `faber-standards` is linked for Cursor, zero files are written into any project `.cursor/rules` directory, the CLI prints a clear notice that Cursor global always-on is unsupported, AND the command exits with status `0`.

#### Scenario AC-06: Uninstall removes managed blocks before deleting the canonical store
- **GIVEN:** A machine where `npx @fabersep/spec init --yes --standards-always-on` created `~/.claude/CLAUDE.md` containing only the managed block
- **WHEN:** The developer runs `npx @fabersep/spec uninstall`
- **THEN:** The managed block is removed before `~/.faber/spec/` is deleted, and the now-empty `~/.claude/CLAUDE.md` file is deleted cleanly.

#### Scenario AC-07: Plain upgrade preserves existing per-engine opt-in
- **GIVEN:** A machine where Claude Code already has the managed standards block in `~/.claude/CLAUDE.md`
- **WHEN:** The developer runs a plain upgrade `npx @fabersep/spec init --yes` without always-on flags
- **THEN:** The managed block in `~/.claude/CLAUDE.md` remains intact.

#### Scenario AC-08: Plain upgrade leaves a newly detected engine off
- **GIVEN:** A machine where Claude Code has the managed block in `~/.claude/CLAUDE.md` and OpenAI Codex is newly detected with no managed block
- **WHEN:** The developer runs `npx @fabersep/spec init --yes` without always-on flags
- **THEN:** Claude Code keeps its managed block AND `~/.codex/AGENTS.md` does NOT receive a managed block.

#### Scenario AC-09: Explicit opt-out preserves user content and CRLF line endings
- **GIVEN:** `~/.claude/CLAUDE.md` uses CRLF (`\r\n`) line endings, contains custom user instructions, and contains the FaberSEP managed block
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --no-standards-always-on`
- **THEN:** Only the managed block is removed, AND all custom user instructions and CRLF line endings remain intact byte-for-byte.

#### Scenario AC-10: Interactive always-on toggle defaults to current state
- **GIVEN:** A machine where at least one selected supported engine already contains the managed standards block
- **WHEN:** The developer runs interactive `npx @fabersep/spec init`
- **THEN:** The always-on prompt toggle defaults to enabled (and defaults to disabled when no selected supported engine has a managed block).

#### Scenario AC-11: Interactive uncheck removes that engine's managed block
- **GIVEN:** A machine where Claude Code and Antigravity both have the managed standards block
- **WHEN:** The developer runs interactive `npx @fabersep/spec init` and unchecks Claude Code while keeping Antigravity selected
- **THEN:** Only `~/.claude/CLAUDE.md`'s managed block is removed while `~/.gemini/GEMINI.md`'s managed block remains intact.

#### Scenario AC-12: Dry-run prints exact planned managed-block changes without writing
- **GIVEN:** A clean machine with Claude Code detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on --dry-run`
- **THEN:** The CLI prints the exact managed-block lines that would be added to `~/.claude/CLAUDE.md`, AND zero files are created or modified on disk.

#### Scenario AC-13: Linked install persists always-on state and reports it in status
- **GIVEN:** A clean machine with Claude Code detected and no `~/.faber/spec/` canonical store
- **WHEN:** The developer runs `npx @fabersep/spec init --link --yes --standards-always-on` and then runs `npx @fabersep/spec status`
- **THEN:** `status` displays the standards version/count and reports Claude Code's always-on state as `on` without requiring a staged canonical store.

#### Scenario AC-14: Partial uninstall removes only the targeted engine's managed block
- **GIVEN:** A machine where both Claude Code and Antigravity have the managed standards block
- **WHEN:** The developer runs `npx @fabersep/spec uninstall --engine claude-code`
- **THEN:** `~/.claude/CLAUDE.md`'s managed block is removed while `~/.gemini/GEMINI.md`'s managed block remains intact.

#### Scenario AC-15: On-demand skill resolves standards in staged and `--link` installs
- **GIVEN:** A project containing `pubspec.yaml` and an installation (either staged or `--link`) with `standards/universal.md`, `standards/stacks/flutter.md`, and `standards/stacks/node-typescript.md`
- **WHEN:** The developer invokes `faber-standards` (backed by the deterministic resolver) before implementing a feature
- **THEN:** `standards/universal.md` and `standards/stacks/flutter.md` are loaded, `standards/stacks/node-typescript.md` is NOT loaded, and an active checklist with stable rule IDs is presented.

#### Scenario AC-16: Explicit topic pack loading
- **GIVEN:** An installation containing `standards/universal.md` and `standards/topics/caching.md`
- **WHEN:** The developer invokes `faber-standards` and explicitly asks for caching standards
- **THEN:** Both `standards/universal.md` and `standards/topics/caching.md` are loaded and the topic rule IDs appear in the active checklist.

#### Scenario AC-17: Workflow handoff from `faber-new-feature` to `faber-standards`
- **GIVEN:** The shipped `skills/faber-new-feature/SKILL.md`
- **WHEN:** An automated check or developer inspects its closing handoff instructions
- **THEN:** It includes a clear reminder to invoke `faber-standards` before starting implementation.

#### Scenario AC-18: Normative project-level rule exceptions are honored by scope
- **GIVEN:** A repository whose root `docs/architecture.md` includes a `## Coding Standard Exceptions` table recording `DATA-03`, scope `scripts/**`, and a documented reason
- **WHEN:** The deterministic resolver runs for target path `scripts/migrate/backfill.mjs`
- **THEN:** `DATA-03` is annotated as excepted with its documented reason and excluded from enforcement for that path.

#### Scenario AC-19: Deterministic machine-readable schema validation
- **GIVEN:** All Markdown files stored under `standards/` (universal, stack packs, and topic packs)
- **WHEN:** An automated check parses each file's YAML frontmatter and rule entries
- **THEN:** Every file contains valid YAML frontmatter with `id`, `type: standard`, `tier`, `applies_to`, `version` (matching `package.json`), and `summary` (plus non-empty `detect` alternatives for `tier: stack`), every rule matches the deterministic heading and `- **Violation:**` format, AND all rule IDs are globally unique with consistent zero-padded width per prefix.

#### Scenario AC-20: Deprecated rules remain reserved and are excluded from active checklists
- **GIVEN:** A standard file containing a rule marked `- **Deprecated:** true` (for example, `DATA-09`)
- **WHEN:** The schema validator and deterministic resolver process that file
- **THEN:** Validation passes with `DATA-09` still reserved against reuse, AND `DATA-09` is omitted from the active checklist returned for implementation.

#### Scenario AC-21: Resolver CLI outputs the fixed JSON schema and exits `0` even with warnings
- **GIVEN:** A fixture git repository with a valid stack manifest and a `docs/architecture.md` containing one unknown exception ID
- **WHEN:** A caller runs `node skills/faber-standards/resolve.mjs --root /path/to/repo src/index.ts`
- **THEN:** The command exits with status `0` and prints a valid JSON object containing `packs` (`id`, `file`, `scopes`), `active_ids`, `deprecated_ids`, `exceptions`, `warnings`, and `standards_root`.

---

### Group B: Boundary & Edge Cases

#### Scenario AC-22: Symlinked global rules file is edited in place
- **GIVEN:** A developer machine where `~/.claude/CLAUDE.md` is a symlink pointing to a file in a dotfiles directory
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --engine claude-code --standards-always-on`
- **THEN:** `~/.claude/CLAUDE.md` remains a symlink to the same target, the target file receives the managed block atomically, AND the CLI prints the real path that was edited.

#### Scenario AC-23: Graceful fallback when no stack pack matches
- **GIVEN:** A repository using a stack that has no matching `detect` alternative under `standards/stacks/` (for example, a Rust project with `Cargo.toml`)
- **WHEN:** `faber-standards` and the deterministic resolver run for that repository
- **THEN:** `standards/universal.md` loads without error and the output states clearly that no stack-specific pack matched.

#### Scenario AC-24: No-shell host falls back to manual resolution with explicit label
- **GIVEN:** An agent host (such as Claude Desktop without shell execution) invoking `faber-standards`
- **WHEN:** The agent cannot execute `skills/faber-standards/resolve.mjs`
- **THEN:** The agent applies the nearest-ancestor `detect` and exception rules by reading files directly and labels the resulting checklist `"resolved manually (not verified)"`.

#### Scenario AC-25: Non-applicable rule categories marked N/A by project archetype
- **GIVEN:** A stateless local CLI tool with no database and no network endpoints
- **WHEN:** The developer invokes `faber-standards`
- **THEN:** The `DATA` and `API` categories are marked `N/A` (advisory) with a one-line reason while applicable categories (`ERR`, `SEC`, `ARCH`, `CODE`, `TEST`) remain active.

#### Scenario AC-26: Valid exception for an inactive stack pack produces no warning
- **GIVEN:** A monorepo whose root `docs/architecture.md` records a valid exception for `FLUTTER-02` (shipped in `standards/stacks/flutter.md`)
- **WHEN:** The deterministic resolver runs for `api/src/index.ts` (which does not load the Flutter pack)
- **THEN:** `FLUTTER-02` is recognized as a valid shipped ID, ignored silently for `api/src/index.ts`, AND `warnings` is empty.

#### Scenario AC-27: Plain JS repository does not load the Node/TypeScript pack
- **GIVEN:** A repository containing `package.json` without `tsconfig.json`, and `standards/stacks/node-typescript.md` declaring `detect: [["package.json", "tsconfig.json"]]`
- **WHEN:** The deterministic resolver runs for `src/index.js`
- **THEN:** `node-typescript` is NOT loaded and only `standards/universal.md` is returned.

#### Scenario AC-28: Single-area monorepo task stops at the nearest matching ancestor
- **GIVEN:** A monorepo with root `package.json` + `tsconfig.json` and `mobile/pubspec.yaml`, with both Flutter and Node/TypeScript packs installed
- **WHEN:** The deterministic resolver runs for target path `mobile/lib/app.dart`
- **THEN:** Resolution stops at `mobile/` and returns `universal.md` plus the Flutter pack only, without adding the root Node/TypeScript pack.

#### Scenario AC-29: Multi-area monorepo diff loads all matched stack packs with path scopes
- **GIVEN:** A monorepo with `mobile/pubspec.yaml` and `api/package.json` + `api/tsconfig.json`, with both Flutter and Node/TypeScript packs installed
- **WHEN:** The deterministic resolver runs for target paths `mobile/lib/app.dart` and `api/src/index.ts`
- **THEN:** It returns `universal.md` plus both Flutter (tagged `mobile/`) and Node/TypeScript (tagged `api/`) packs.

---

### Group C: Validation & Error Handling

#### Scenario AC-30: Malformed managed-block markers refuse edits safely and report in status
- **GIVEN:** A machine with Claude Code and Antigravity detected where `~/.claude/CLAUDE.md` contains an unpaired `<!-- faber-spec:standards:start -->` marker
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on` and checks `npx @fabersep/spec status`
- **THEN:** `~/.claude/CLAUDE.md` is not modified, the offending line number is printed, skills and Antigravity's managed block still succeed, `init` exits non-zero, AND `status` reports Claude Code's always-on state as `malformed`.

#### Scenario AC-31: Write failure on one engine continues remaining engines and exits non-zero
- **GIVEN:** A machine with Claude Code and Antigravity detected where `~/.claude/CLAUDE.md` is read-only
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on`
- **THEN:** The CLI reports the write error for Claude Code, still installs skills and writes Antigravity's managed block, AND exits with a non-zero status code.

#### Scenario AC-32: Uninstall preserves the canonical store when a managed block cannot be removed
- **GIVEN:** A machine where `~/.claude/CLAUDE.md` contains malformed managed-block markers and `~/.faber/spec/` exists
- **WHEN:** The developer runs `npx @fabersep/spec uninstall`
- **THEN:** `~/.faber/spec/` is NOT deleted, the CLI names `~/.claude/CLAUDE.md` as the file to fix, AND the command exits with a non-zero status code.

#### Scenario AC-33: Clear recovery guidance when standards files are missing
- **GIVEN:** A machine where `faber-standards` is invoked and `standards/universal.md` does not exist at `../../standards/`, the symlink-resolved skill root, or `~/.faber/spec/standards/`
- **WHEN:** The agent attempts to load the coding standards
- **THEN:** It stops without inventing substitute rules and instructs the user to run `npx @fabersep/spec init` to restore the standards files.

#### Scenario AC-34: Unknown rule IDs or malformed rows in exceptions table warn and are ignored
- **GIVEN:** A repository whose root `docs/architecture.md` contains a `## Coding Standard Exceptions` table with an unknown rule ID (`FAKE-99`) and a row missing its `Reason` column
- **WHEN:** The deterministic resolver processes the repository
- **THEN:** Resolution succeeds without crashing, emits warnings naming the unknown ID and malformed row, and ignores both invalid entries.

#### Scenario AC-36: Invalid explicit root produces a diagnostic

- **GIVEN:** the specified repository root does not exist
- **WHEN:** the resolver is run for that root
- **THEN:** it exits nonzero, identifies the root, and emits no checklist JSON.

#### Scenario AC-37: Malformed resolver output blocks a resolved checklist

- **GIVEN:** the resolver is available but returns invalid JSON
- **WHEN:** the skill receives its output
- **THEN:** it reports the root, targets and recovery, with no checklist presented as resolved.

#### Scenario AC-38: Missing exception guidance is reported

- **GIVEN:** an otherwise valid repository has no readable root architecture guide
- **WHEN:** the skill resolves standards
- **THEN:** the checklist contains the applicable packs and names the unchecked exception source.

#### Scenario AC-39: Missing Node uses scoped manual resolution

- **GIVEN:** the host has a shell, Node.js is unavailable, and a topic pack is requested
- **WHEN:** the skill resolves the selected paths
- **THEN:** its manually resolved checklist lists the requested topic and marks any unresolved scope.

#### Scenario AC-40: Archetype guidance names its applicable scope

- **GIVEN:** a task covers two paths where one rule category applies to only one path
- **WHEN:** the skill presents the checklist
- **THEN:** the category and its advisory N/A are scoped to the relevant paths.

#### Scenario AC-41: Resume resolves the original input again

- **GIVEN:** a task stopped during resolution and still has its original root, target paths and topic
- **WHEN:** the caller resumes it
- **THEN:** the completed checklist is resolved from those same inputs.

#### Scenario AC-42: A directory exception scope matches the directory itself as a target

- **GIVEN:** the root architecture guide excepts a valid active rule for scope `src/`
- **WHEN:** the resolver is run with target `src`, `src/` or a file below `src/`
- **THEN:** the exception is reported for that target, and it is not reported for a sibling target `srcx`.
