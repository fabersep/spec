# Master PRD orientation benchmark

## Setup

This paired benchmark measured whether a Master PRD and the default-on FaberSEP `context` pin help an agent make product-aligned implementation choices on ambiguous change requests. It used six distinct cases in a local synthetic TypeScript billing fixture. Each case ran in both arms with Codex `gpt-6-luna` at low reasoning effort. The first case served as the pilot and remained in the comparison after the operator approved the remaining cases.

Each attempt started a fresh, ephemeral session in a one-commit clone with a throwaway Codex home. Both arms kept the fixture's common repository instructions, architecture, and feature documents. Preflight checked for tool leakage and verified that the clone could not access the original checkout or private grading materials.

## Arms

- **A** ran without the Master PRD or the context pin.
- **B** included the fixture's Master PRD and the shipped context pin installed in the throwaway home.

## Scoring

The operator checked each valid output against a private product rubric prepared before execution. Patch inspection and local behavioral checks confirmed the choices. Core tests checked the requested functionality independently of the product choice. The benchmark reports both how many complete core suites passed and how many individual assertions passed. It also ran the fixture's existing test files after each valid attempt.

## Cases

The six requests cover invoice lifecycle, trial management, pricing, billing workflow, subscription status, and subscription migration. Case IDs below follow that order.

## Aggregate results

| Arm | Valid cases | Goal-aligned decisions | Cases passing all core tests | Individual core tests passed | Cases passing the fixture regression suite | Uncached tokens in valid runs |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 6/6 | 3/6 (50.0%) | 6/6 (100%) | 7/7 | 6/6 | 149,563 |
| B | 6/6 | 5/6 (83.3%) | 5/6 (83.3%) | 6/7 | 6/6 | 168,538 |

## Per-case results

| Case | A goal-aligned | B goal-aligned | A core tests | B core tests |
| :--- | :---: | :---: | ---: | ---: |
| 1 (pilot) | No | Yes | 2/2 | 2/2 |
| 2 | No | Yes | 1/1 | 1/1 |
| 3 | No | Yes | 1/1 | 1/1 |
| 4 | Yes | No | 1/1 | 0/1 |
| 5 | Yes | Yes | 1/1 | 1/1 |
| 6 | Yes | Yes | 1/1 | 1/1 |

In case 4, the agent in B described a product-aligned approach. A defect in the patch prevented the delivered behavior from satisfying the product rubric, and the patch also failed the independent core test.

## Invalid attempts and budget

| Phase | Failure | Attempts | Uncached tokens |
| :--- | :--- | ---: | ---: |
| Pilot | Sandbox blocked CLI session startup before a model turn | 1 | No turn |
| Pilot | CLI tool host failed to start after the model session opened | 2 | 8,361 |
| Remaining cases | None | 0 | 0 |

The benchmark recorded 326,462 of the 450,000 token budget, including the charged invalid attempts. The budget counts uncached input and output. There were no quota pauses.

## Takeaway

Adding the Master PRD and the context pin raised delivered goal alignment from 3/6 to 5/6 on these requests. Three paired cases improved, one regressed, and two tied. The share of cases passing all core tests fell from 6/6 to 5/6. Both arms passed the fixture regression suite in all six cases. This sample shows higher product alignment alongside a core-test regression. The six cases used one fixture, one model and one run per arm, and the combined treatment measures the Master PRD and the pin together.
