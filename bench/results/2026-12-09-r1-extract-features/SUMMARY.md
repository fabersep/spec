# Feature extraction fix re-run (R1)

## Setup

This re-run checked whether the fixed `faber-extract-features` skill, documentation rules and feature templates resolve the defects measured in [the published 1C baseline](../../2026-12-07-1c-extract-features/SUMMARY.md). It used the same medium TypeScript billing fixture at commit `f7f8ad4`, with its existing `docs/features/` removed and its Master PRD and architecture retained.

The arm was `faber-extract-features` with the fixed skill materials. The case was one medium TypeScript billing service. The subject was Codex `gpt-6-luna` at low reasoning effort. The prompt was rebuilt from the restored 1C prompt structure with only the four supplied skill, rules and template materials changed. Its SHA-256 was `796f828e8289082d94e4771fbceb95d604204c850153f4745c2b1b85307f3f45`, matching the expected R1 prompt. The run used the same CLI, model, effort and answer key as 1C. It ran in a fresh session, throwaway home and single-commit clone without remotes. Preflight passed and confirmed the subject could not read the source checkout or private scoring materials; the answer-key directory was locked during execution.

The valid pilot used 48,140 uncached input tokens and 11,367 output tokens (59,507 total; cache reads excluded) of the 300,000-token budget. It completed in 223.0 seconds. The repository's `npm test` passed (144 Python tests plus the Node test suite).

## Aggregate results

| Measure | 1C baseline | R1 fixed materials |
| --- | ---: | ---: |
| Valid pilot runs | 1/1 | 1/1 |
| Feature domains recovered | 4/4 | 4/4 |
| Index entries listed once | 4/4 | 4/4 |
| PRD headings matching template | 4/4 | 4/4 |
| BDD headings matching template | 0/4 | 4/4 |
| Valid frontmatter documents | 8/8 | 8/8 |
| Full capability facts | 10/12 | 11/12 |
| Partial capability facts | 2 | 1 |
| Missing capability facts | 0 | 0 |
| Fabricated features | 0 | 0 |
| Sampled absences correctly marked with evidence or reason | 0/3 | 1/3 |
| Functional requirements mapped to acceptance criteria | 13/13 | 13/13 |
| Complete GIVEN / WHEN / THEN scenarios | 25/25 | 32/32 |
| Unresolved placeholders | 0 | 0 |
| Internal identifiers in BDD scenarios | 0 | 0 |
| PRDs with unsupported target-release examples | 4/4 | 0/4 |
| Verified scenarios whose cited test covers only part of the scenario | Some; not counted in 1C | 4 |

The remaining partial fact is the plan-change preview's preservation of subscription state: the PRD describes a taxed preview, but does not state that the preview leaves the subscription unchanged. The one correctly marked sampled absence is payment collection. Customer-facing UI and trial extension are not marked with the required absence notation and evidence or reason.

## Per-case results

| Case | Model and effort | Full / partial / missing facts | Correctly marked absences | BDD headings | FR mapping | Verified rows with partial evidence | Uncached input / output / total |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium TypeScript service, 1C | Codex `gpt-6-luna`, low | 10 / 2 / 0 | 0/3 | 0/4 | 13/13 | Some; not counted | 33,644 / 8,610 / 42,254 |
| Medium TypeScript service, R1 | Codex `gpt-6-luna`, low | 11 / 1 / 0 | 1/3 | 4/4 | 13/13 | 4 | 48,140 / 11,367 / 59,507 |

The four partial `Verified` rows are plan creation, invoice tax-limit handling, void-invoice retrievability, and endpoint registration. Their cited tests do not assert every stated outcome. All 32 R1 scenarios have one GIVEN, one WHEN and one THEN step. The R1 output labels all target releases `Shipped`, supported by implemented fixture behavior; it does not reuse a package version as release evidence.

## Invalid runs

| Run | Invalid attempts | Quota pauses | Result |
| --- | ---: | ---: | --- |
| 1C baseline | 1 | 0 | Sandbox blocked a CLI helper before model execution; 0 usage. The retry used the helper from a temporary permitted location. |
| R1 | 1 | 0 | Sandbox blocked a CLI helper before model execution; 0 usage. The retry used the helper from a temporary permitted location and completed validly. |

## Takeaway

The fixed materials resolved the measured template-heading defect: all four R1 BDDs match the supplied template, with no placeholders or internal identifiers. Full fact coverage improved from 10/12 to 11/12, and the previously omitted delivery lookup is now covered. The pilot still misses two sampled absences, includes four partially supported `Verified` rows, and leaves the subscription-state guarantee for preview unstated. R1 therefore does not meet all pre-set targets. This is one valid run on one fixture and one model setting; it does not estimate results on other repositories or models.
