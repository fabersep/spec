# FaberSEP Spec — Skill Reference

Each skill body and full rulebook in `@fabersep/spec` loads only on demand (between calls, only enabled pins are loaded; `--pins none` keeps zero idle tokens). Pick a skill below for invocation examples (from simplest to advanced), full parameter tables, step-by-step workflows, and output details.

| Skill | Purpose | Typical Stage | Reference |
| :--- | :--- | :--- | :--- |
| **`faber-init-arch`** | Reverse-engineer (or draft) `docs/architecture.md` from verified code | Onboarding / Refresh | [faber-init-arch.md](faber-init-arch.md) |
| **`faber-init-master-prd`** | Synthesize `docs/master-prd.md` (vision, personas, journeys, non-goals, gaps) | Onboarding / Refresh | [faber-init-master-prd.md](faber-init-master-prd.md) |
| **`faber-init-agents`** | Create or refresh `AGENTS.md` and the `CLAUDE.md` import from the code and project docs | Onboarding / Refresh | [faber-init-agents.md](faber-init-agents.md) |
| **`faber-extract-features`** | Extract per-feature `prd.md` + `acceptance_criteria.md` from an existing codebase | Brownfield adoption | [faber-extract-features.md](faber-extract-features.md) |
| **`faber-new-feature`** | Write a short feature PRD and acceptance examples (BDD) after talking through a feature in chat and confirming an outline | Before coding | [faber-new-feature.md](faber-new-feature.md) |
| **`faber-discuss`** | Cross-model second-opinion design & spec review loop with a read-only external reviewer | Before coding (high-risk / complex) | [faber-discuss.md](faber-discuss.md) |
| **`faber-standards`** | Load universal + matching stack coding standards and repo exceptions | Start of implementation | [faber-standards.md](faber-standards.md) |
| **`faber-pr-review`** | PR / branch review, first free and then against the specs (`standalone` or `cross-model`, `review` or `fix`, `full` or `compact` output, `result.json` handoff) | Before merging | [faber-pr-review.md](faber-pr-review.md) |
| **`faber-pr-review-and-fix`** | Review, settle disputed findings with the second model, then fix and verify in bounded cycles; stops when nothing verified is open, a cycle makes no progress, the cycle cap is reached or the allowance runs out | Before merging (fix it for me) | [faber-pr-review-and-fix.md](faber-pr-review-and-fix.md) |

See also: [Main README](../../README.md) · [How it works](../how-it-works.md) · [User Guide & CLI Reference](../guide.md)
