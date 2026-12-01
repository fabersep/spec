# Features

Index of FaberSEP Spec capabilities. Each feature folder contains a `prd.md` (intended behavior) and `acceptance_criteria.md` (atomic Given-When-Then BDD scenarios).

| Feature | Status | Summary |
| :--- | :--- | :--- |
| [01-antigravity-spec-plugin](01-antigravity-spec-plugin/prd.md) | `draft` | Core Antigravity plugin (`faber-spec`), 4 project-agnostic templates, documentation rules, and 4 `faber-*` skills (`v0.1.0`). |
| [02-cli-installer-and-cross-model-discuss](02-cli-installer-and-cross-model-discuss/prd.md) | `draft` | Zero-dependency interactive CLI installer (`npx @fabersep/spec init`) for Antigravity, Claude Code/Desktop, Codex, and Cursor, plus model-agnostic `faber-discuss` (`v0.2.0`). |
| [03-pr-review](03-pr-review/prd.md) | `verified` | Spec-aware deep pull request review skill (`faber-pr-review`) with `standalone` and read-only `cross-model` modes, confidence filtering, and bounded `1+1` fix verification (`v0.3.0`). |
| [04-coding-standards](04-coding-standards/prd.md) | `verified` | Tiered universal and stack-specific coding standards (`standards/`), stable Rule IDs, deterministic `resolve.mjs`, on-demand `faber-standards` skill (`v0.3.0`), and deferred per-engine always-on opt-in (`v0.3.x`). |
