# faber-discuss in real use — ledger count, 2026-12-06

What a second model found when it reviewed real feature specs with `faber-discuss` (and its predecessor), counted from the run ledgers. Only aggregate numbers are published; the specs themselves belong to private projects.

## Source

- **Runs:** 27 spec reviews of real features (November 13 – December 6, 2026), every run that left a `rulings.jsonl` ledger. Runs without one (early prototype format) are left out.
- **Pairs:** the author was a Claude model; the reviewer was a different model family in every run: Gemini (17 runs), GPT through Codex (5), and a separate Claude session (5).
- **Fields used:** `rounds.jsonl` (findings per round, severities, owner questions, tokens) and `rulings.jsonl` (the last ruling per finding: `ACCEPT`, `PARTIAL`, `OWNER`, and its reason).

## Results

| Metric | Total | Per run |
| :--- | ---: | ---: |
| Findings raised by the reviewer model | 479 | 17.7 |
| — of which `BLOCKER` | 71 | 2.6 |
| — of which `MAJOR` | 297 | 11.0 |
| — of which `MINOR` | 91 | 3.4 |
| Findings accepted in full (`ACCEPT`) | 443 (92.5%) | |
| Findings accepted in part (`PARTIAL`) | 32 (6.7%) | |
| Findings sent to the owner (`OWNER`) | 4 (0.8%) | |
| Findings judged a wrong claim | 2 (0.4%) | |
| Findings judged out of scope | 3 (0.6%) | |
| Owner questions (`OQ-n`) raised | 160 | 5.9 |
| Review rounds | 119 | 4.8 |
| Uncached reviewer tokens | 5.28 M | ~211k |

Severity is known for 459 of the 479 findings (one run recorded rulings without per-round severities).

## What this shows and what it does not

- **Shows:** on every real spec, a second model found problems the authoring model had missed: on average 2.6 blockers and 11 major issues per spec, plus about 6 product questions that went to the owner. Accepted findings were applied to the design or the PRD and acceptance criteria before any code was written.
- **Does not show (yet):** that each accepted finding was worth fixing. The rulings were made by the authoring model, so the 99% acceptance rate measures agreement, not independent value. The ledgers have an outcome field (`right` / `wrong`) for later checks, but it was never filled in.
- **Next:** an independent check on a blind sample of findings (a judge model of a third family plus an owner spot check, each finding graded *real defect / useful clarification / noise*), and a controlled run on specs with seeded gaps that compares one model with two. Both are part of the benchmark suite in [`docs/features/08-benchmark-suite`](../../../docs/features/08-benchmark-suite/prd.md).
