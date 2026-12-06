# Changelog

All notable changes to `@fabersep/spec`. Versions follow [Semantic Versioning](https://semver.org/).

## [0.7.0](https://github.com/fabersep/spec/compare/v0.6.0...v0.7.0) (2026-12-06)


### Features

* **discuss:** Codex as a read-only reviewer CLI ([fd19859](https://github.com/fabersep/spec/commit/fd19859f330aa35b4449d9ff0538da981a4b1f99))
* **discuss:** Codex as a read-only reviewer CLI ([6aa0233](https://github.com/fabersep/spec/commit/6aa02338e88ac34df124eaf5b832756218da34c3))


### Bug Fixes

* **discuss:** use Gemini 4 Hydrogen as the agy test models ([aeeb5ed](https://github.com/fabersep/spec/commit/aeeb5ed7231d0b1b3d96699289cdcf10b128916e))
* **discuss:** use Gemini 4 Hydrogen as the agy test models ([4654c0c](https://github.com/fabersep/spec/commit/4654c0c94f182ce33cf2b3978d279c0c3c61789d))

## [0.6.0](https://github.com/fabersep/spec/compare/v0.5.2...v0.6.0) (2026-12-06)


### Features

* review record and discussion gate for feature specs ([722d85c](https://github.com/fabersep/spec/commit/722d85cc5ea664511eb2ad191633e260ab1dff95))
* review record and discussion gate for feature specs ([e6e7fca](https://github.com/fabersep/spec/commit/e6e7fca961a4b73dbfc98308c0af551570719e4d))
* the implementing pull request sets the spec to verified ([835182e](https://github.com/fabersep/spec/commit/835182e0cf9631f92242c00b40f9a44cdf4e66d4))
* the implementing pull request sets the spec to verified ([22087ae](https://github.com/fabersep/spec/commit/22087aecb97ac08b95c7ed8a3b1520e3fc924e91))


### Bug Fixes

* discuss reviewer reads round snapshots; row scope leaves out later edits ([e6da7fa](https://github.com/fabersep/spec/commit/e6da7fa834025ee3267ea35163f826cc677bc6f5))

## [0.5.2](https://github.com/fabersep/spec/compare/v0.5.1...v0.5.2) (2026-12-03)


### Documentation

* show a real review run in the README and report verdict accuracy ([#18](https://github.com/fabersep/spec/issues/18)) ([cc87ba7](https://github.com/fabersep/spec/commit/cc87ba7ec27b706fecda6aa45ae28e4e20c47c4d))

## [0.5.1](https://github.com/fabersep/spec/compare/v0.5.0...v0.5.1) (2026-12-02)


### Bug Fixes

* keep the init pins step short and link to the guide ([#14](https://github.com/fabersep/spec/issues/14)) ([6857eb8](https://github.com/fabersep/spec/commit/6857eb8ca1a995b230c5474e3cb57a93c79e20f0))

## [0.5.0](https://github.com/fabersep/spec/compare/v0.4.0...v0.5.0) (2026-12-02)


### Features

* pins, opt-in always-on rules from skills (feature 06) ([#12](https://github.com/fabersep/spec/issues/12)) ([ecfd5c8](https://github.com/fabersep/spec/commit/ecfd5c81632ef6226e11c938dffb0acd19738d8d))

## 0.4.0 (2026-12-02)

### Added
- `faber-pr-review-and-fix`: reviews a PR, branch, or working tree with the `faber-pr-review` steps (`output=compact`), exits at once on `APPROVE` or `NEEDS_DECISION`, settles disputed findings with the cross-model reviewer on the same warm conversation (`debate_rounds`, default `5`; second rejection becomes `STALEMATE` and an owner question), then fixes and verifies in bounded cycles (`max_fix_cycles`, default `5`) with a strict-progress guard and one shared `budget` (default `500000` uncached tokens). Edits stay uncommitted.
- `faber-pr-review`: `output=compact` (verdict, verified `BLOCKER`/`MAJOR`, unconfirmed items, owner questions, uncovered files, ledger path) and a secret-masked, schema-versioned `result.json` handoff in every ledger, written and checked by `skills/faber-pr-review/review_result.py`; an optional caller-owned `worktree`.
- `discuss_log.py`: `budget` (shared-budget check before a reviewer round), `cycle` (fix-loop decision: `continue`, `clean`, `zero-progress`, `cap`), and `redact` (mask secrets in every ledger file); `review-fix` run phase, `zero-progress` end reason, and `STALEMATE` ruling.

### Changed
- `discuss_round.py` masks known secret patterns in reviewer replies before saving them; `discuss_log.py stats` masks `stats.md` and `transcript.md`.

## 0.3.0

### Added
- Tiered coding standards catalog under `standards/` (`universal.md` with 40 stack-agnostic rules <= 8 KB across `DATA`, `ERR`, `SEC`, `ARCH`, `CODE`, `API`, `TEST`, plus pilot `stacks/node-typescript.md` pack), packaged in npm and staged to `~/.faber/spec/standards/`.
- `faber-standards` on-demand skill (zero idle token cost by default) with 3-step standards lookup, advisory archetype `N/A` filtering, and no-shell manual fallback.
- Zero-dependency deterministic resolver (`skills/faber-standards/resolve.mjs`) supporting nearest-ancestor monorepo stack detection, explicit topic packs, deprecated rule exclusion, and normative `## Coding Standard Exceptions` tables in repo-root `docs/architecture.md`.
- Optional `## Coding Standard Exceptions` table in `templates/architecture.md` and a closing `faber-standards` handoff reminder in `skills/faber-new-feature/SKILL.md`.

## 0.2.1 (unreleased)

### Fixed
- `uninstall` could delete a link you made yourself at a `faber-*` skill path; it now removes only links and folders that FaberSEP Spec created.
- `status` reported any folder at a tool's plugin path as installed; folders FaberSEP Spec did not create now show as `not managed`.
- Updating left broken links behind in Codex and Cursor for skills a newer version no longer ships; `init` now removes them (only its own links, never another package's `faber-*` skills).
- `init --engine=` with an empty list printed "Installed" without wiring any tool; it is now rejected with the list of supported tools.
- After `init --link`, `status` said "not installed"; it now shows the linked checkout and its version.
- Antigravity's `agy plugin validate` rejected the plugin: the documentation rules had no `trigger` (now `manual`, so they still cost zero idle tokens) and the manifest had four suggested prompts where only three are shown.

### Added
- `init --preview` (same as `--dry-run`) shows what would change without writing anything; `--apply` is accepted as an alias of plain `init`, matching `@fabersep/memory` and `@fabersep/atlas`.
- `docs/guide.md` (technical guide and full command reference), `CHANGELOG.md`, `CONTRIBUTING.md` and a CI test workflow.

### Changed
- The README is now a plain-language, story-first introduction; technical detail moved to `docs/guide.md`.

## 0.2.0 (2026-11-27)

- One-command interactive installer (`npx @fabersep/spec init`) for Antigravity, Claude Code, OpenAI Codex and Cursor, with `status` and `uninstall`.
- `faber-discuss`: a read-only, cross-model design and spec review loop (`agy` or `claude` as reviewer).

## 0.1.0 (2026-11-26)

- First release: Antigravity plugin with the documentation rules, four templates and the `faber-init-arch`, `faber-init-prd`, `faber-extract-features` and `faber-new-feature` skills.
