# Features

Index of FaberSEP Spec capabilities. Each feature folder contains a `prd.md` (intended behavior) and `acceptance_criteria.md` (atomic Given-When-Then BDD scenarios).

Three different states are tracked, and they do not have to match:

- **Status** in the table below is the status of the specification document itself (`draft`, `in_review`, `verified`; see [documentation rules §4](../../rules/documentation-rules.md#4-document-status-lifecycle)). It is copied from each PRD's frontmatter and says whether the owner has approved the written intent, not whether code exists.
- **Delivery** (`Implemented`, `In Progress`, `Planned`) is in each PRD's Capability Scope Matrix and in the [Master PRD capability table](../master-prd.md#5-capability-overview). A shipped capability can still have a `draft` spec.
- **Verification** of each scenario is in the Scenario Coverage Matrix of its `acceptance_criteria.md`, with the test name or recorded run as evidence. Rows without such evidence stay `Pending`.

| Feature | Status | Summary |
| :--- | :--- | :--- |
| [01-antigravity-spec-plugin](01-antigravity-spec-plugin/prd.md) | `draft` | Core Antigravity plugin (`faber-spec`), 4 project-agnostic templates, documentation rules, and 4 `faber-*` skills (`v0.1.0`). |
| [02-cli-installer-and-cross-model-discuss](02-cli-installer-and-cross-model-discuss/prd.md) | `in_review` | Zero-dependency interactive CLI installer (`npx @fabersep/spec init`) for Antigravity, Claude Code/Desktop, Codex, and Cursor, plus model-agnostic `faber-discuss` (`v0.2.0`). |
| [03-pr-review](03-pr-review/prd.md) | `in_review` | Spec-aware deep pull request review skill (`faber-pr-review`) with `standalone` and read-only `cross-model` modes, confidence filtering, and bounded `1+1` fix verification (`v0.3.0`). |
| [04-coding-standards](04-coding-standards/prd.md) | `in_review` | Universal and stack-specific coding standards, stable rule IDs and on-demand resolution. The catalog covers 49 core rules, ten rules split across JavaScript, TypeScript and Node.js, local rule pages, task guidance and links from scenarios to evidence. |
| [05-pr-review-handoff-and-fix-loop](05-pr-review-handoff-and-fix-loop/prd.md) | `in_review` | Compact output (`output=compact`) and secret-redacted `result.json` handoff for `faber-pr-review`, plus the `faber-pr-review-and-fix` orchestration skill with fast-path exit, bounded cross-model alignment, and iterative surgical fix cycles (`v0.4.0`, implemented). |
| [06-pins](06-pins/prd.md) | `in_review` | Pins: short, conditional always-on rules declared by skills, rule files and templates, off by default except the default-on `docs`, `standards`, `context`, template and `lesson` pins (`v0.8`, implemented), listed with their exact text, turned on globally or per repository with `faber-spec pins` (`v0.5.0`, implemented); supersedes `04` `FR-02`. The separate default-on `coding` reminder applies to all code changes. |
| [07-spec-review-record](07-spec-review-record/prd.md) | `verified` | Review & approval record in every feature PRD and a discussion gate: a behavior change needs a recorded cross-model discussion (scoped to the change) or the owner's waiver, plus approval, before code (`v0.6.0`). |
| [08-benchmark-suite](08-benchmark-suite/prd.md) | `draft` | Single-claim component benchmark suite in four waves (doc generation with fix re-runs and a docs-only comprehension test, Master PRD orientation, spec-loop skills, decision records; large-repo exploration retired to FaberSEP Atlas) with hidden keys, other FaberSEP tools off, blind judging and honest per-stage takeaways (`bench-1`). |
| [09-decision-records-and-lessons](09-decision-records-and-lessons/prd.md) | `in_review` | Decisions section in feature PRDs, ADRs under `docs/decisions/` and lessons under `docs/lessons/`, each from a FaberSEP template; `adr` and `lesson` pins propose a record and write it only on the developer's approval; `lesson` is default-on and `adr` is off by default because its proposal step fails its agent check (`v0.8`, implemented; several other agent checks passed, for example `DEC-13`, `DEC-18` and `DEC-31`, and the rest are pending). |
| [10-agents-md-scaffold](10-agents-md-scaffold/prd.md) | `verified` | A shared `AGENTS.md` template, an opt-in `init --scaffold-agents` step that creates `AGENTS.md` and a one-line `CLAUDE.md` without overwriting anything, and the `faber-init-agents` skill that fills and refreshes `AGENTS.md` from the repository and its FaberSEP documents. |
| [11-flow-map](11-flow-map/prd.md) | `in_review` | Optional flow map (`docs/flows.md`) that finds real problems in how a product behaves: steps nobody owns, rules nothing enforces and promises the code does not keep. It shows the main flows, what each state means and one owner per step. The template and the `faber-init-flows` skill are under `experimental/`; packaging, pins and checks in existing skills are approved and not built yet. |

## Example: following one requirement to its evidence

Why is the `adr` pin off by default while `lesson` is on?

1. **Requirement:** [09 `FR-04`](09-decision-records-and-lessons/prd.md#fr-04-adr-pin) says the pin is off by default and becomes default-on only when scenario `DEC-12` passes.
2. **Decision:** the same PRD records it as `OQ-06` (resolved) and in its [Review & Approval Record](09-decision-records-and-lessons/prd.md#8-review--approval-record) as an owner waiver and approval dated 2026-12-07.
3. **Scenarios:** in the [coverage matrix](09-decision-records-and-lessons/acceptance_criteria.md#1-scenario-coverage--traceability-matrix), `DEC-11` (the pin ships off) and `DEC-31` (with the pin off, no ADR is proposed) are `Implemented`; `DEC-12` (a settled choice gets a one-line proposal) is `Failing (agent check)`; `DEC-17` (the `lesson` pin ships default-on) is `Implemented`.
4. **Evidence:** `DEC-11` is checked by the package test `DEC-11: the adr pin ships off by default from the ADR template` in `tests/test_decision_records.test.mjs`. The failing `DEC-12` agent check is recorded in [the pin agent checks](../../bench/results/2026-12-06-agent-checks-pins/SUMMARY.md): in 6 runs the agent never asked first and in 4 it wrote the ADR at once; the same record shows `DEC-31` passing.
5. **Still open:** `DEC-12` has to pass before the default can change, and the other `Pending agent check` rows in feature 09 have no recorded run yet.
