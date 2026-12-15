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

## Corrections (2026-12-15)

A later audit of this summary found three statements that the published totals do not support. The totals above are unchanged.

- **Per-run rounds and tokens.** 119 rounds and 5.28 M tokens over all 27 runs give about 4.4 rounds and 196k tokens per run. The 4.8 and ~211k in the table match a denominator of about 25 runs. Which runs had complete round and usage data could not be re-established from the retained ledgers, so only the totals are supported.
- **Reviewer pairing.** The reviewer was always a separate session from the author, but not always a different model family: in the 5 runs with a separate Claude session, author and reviewer were both Claude models. A different family reviewed 22 of the 27 runs.
- **Wrong claims and out-of-scope findings.** These two counts come from the reason recorded with a ruling. They overlap the `ACCEPT`, `PARTIAL` and `OWNER` counts and are not extra findings.
