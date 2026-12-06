# Features

Index of FaberSEP Spec capabilities. Each feature folder contains a `prd.md` (intended behavior) and `acceptance_criteria.md` (atomic Given-When-Then BDD scenarios).

| Feature | Status | Summary |
| :--- | :--- | :--- |
| [01-antigravity-spec-plugin](01-antigravity-spec-plugin/prd.md) | `draft` | Core Antigravity plugin (`faber-spec`), 4 project-agnostic templates, documentation rules, and 4 `faber-*` skills (`v0.1.0`). |
| [02-cli-installer-and-cross-model-discuss](02-cli-installer-and-cross-model-discuss/prd.md) | `draft` | Zero-dependency interactive CLI installer (`npx @fabersep/spec init`) for Antigravity, Claude Code/Desktop, Codex, and Cursor, plus model-agnostic `faber-discuss` (`v0.2.0`). |
| [03-pr-review](03-pr-review/prd.md) | `verified` | Spec-aware deep pull request review skill (`faber-pr-review`) with `standalone` and read-only `cross-model` modes, confidence filtering, and bounded `1+1` fix verification (`v0.3.0`). |
| [04-coding-standards](04-coding-standards/prd.md) | `verified` | Tiered universal and stack-specific coding standards (`standards/`), stable Rule IDs, deterministic `resolve.mjs`, on-demand `faber-standards` skill (`v0.3.0`), and deferred per-engine always-on opt-in (`v0.3.x`). |
| [05-pr-review-handoff-and-fix-loop](05-pr-review-handoff-and-fix-loop/prd.md) | `verified` | Compact output (`output=compact`) and secret-redacted `result.json` handoff for `faber-pr-review`, plus the `faber-pr-review-and-fix` orchestration skill with fast-path exit, bounded cross-model alignment, and iterative surgical fix cycles (`v0.4.0`, implemented). |
| [06-pins](06-pins/prd.md) | `verified` | Pins: short, conditional always-on rules declared by skills, rule files and templates, off by default except the default-on project context and template pins (`v0.8`, implemented), listed with their exact text, turned on globally or per repository with `faber-spec pins` (`v0.5.0`, implemented); supersedes `04` `FR-02`. |
| [07-spec-review-record](07-spec-review-record/prd.md) | `verified` | Review & approval record in every feature PRD and a discussion gate: a behavior change needs a recorded cross-model discussion (scoped to the change) or the owner's waiver, plus approval, before code (`v0.6.0`). |
| [08-benchmark-suite](08-benchmark-suite/prd.md) | `draft` | Stage-by-stage benchmark suite for the spec-driven loop (context packet, `faber-new-feature`, `faber-discuss`, coding standards, `faber-pr-review`) with hidden keys, code-map tools off, blind judging and honest per-stage takeaways (`bench-1`). |
| [09-decision-records-and-lessons](09-decision-records-and-lessons/prd.md) | `in_review` | Decisions section in feature PRDs, ADRs under `docs/decisions/` and lessons under `docs/lessons/`, each from a FaberSEP template; default-on `adr` and `lesson` pins propose a record and write it only on the developer's approval (`v0.8`, implemented; the ADR proposal step fails its agent check, other agent checks pending). |
