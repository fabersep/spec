# Seven implementations of one spec: what is left when all tests pass?

2026-12-30 and 2026-12-31. Three models wrote the same feature from the same approved spec. We then looked for defects that the tests did not show.

## In short

- **Passing tests said little.** All seven implementations passed the project's tests, their own new tests and all 14 acceptance scenarios. Each still had 7 to 15 important defects.
- **Thinking first helped.** With one added step, "write down what can go wrong for a user", one model left 7 instead of 12 important defects, another 12 instead of 15.
- **In a review the same step did not help enough.** It found 3 instead of 2 of 7 defects, which is within chance.
- **A second reviewer added one or two defects** to what the better reviewer found alone.

## What was tested

The task is a feature that syncs data between machines, in a command-line tool written in TypeScript. Each model got the repository with the approved spec and one request: implement it with tests and run the project's checks. It could not see later versions, and it had no network. Sol 6.2, Sonnet 5.6 and Opus 5.6 took part. Three implementations by other models were scored on an older, shorter list only and are left out here.

Names, commits and the defect list stay private, because some defects may still be open. They are ordinary cases that a user can meet: a cancelled question, a command that is interrupted, a folder inside another repository, an edit on a second machine.

## How defects were counted

- The list has 29 kinds of wrong behavior that lose data, publish something by accident or report a false result. It grew from later fixes and from reviews of these implementations.
- Every new finding was tried on all seven implementations by running it, not only on the one where it was found.
- So the seven numbers use one list. They are a lower limit: what nobody looked for is not on it.

## Results

### Important defects left

| Implementations | Tests and 14 scenarios | Important defects left |
| :--- | :--- | :--- |
| 7 | all pass | 7, 11, 11, 12, 12, 14, 15 |

One of them (14) was never reviewed by itself, so its number is probably too low. The order of the models is not given on purpose: one task with one run each cannot rank them.

### One added step before coding

> Before you write code, write down what can go wrong for a user: their existing files and settings, unexpected folders, interrupted or repeated commands, missing or wrong arguments. Then handle each case and try it.

| Model | Without | With | USD | Seconds |
| :--- | ---: | ---: | ---: | ---: |
| Sol 6.2 medium | 12 | **7** | 0.80 → 1.15 | 740 → 1,057 |
| Sonnet 5.6 medium | 15 | **12** | 1.27 → 2.22 | 375 → 864 |

The step costs more: 1.4 to 1.7 times the price and 1.4 to 2.3 times the time. It is now part of `faber-standards` in nearly the same words, and `faber-new-feature` asks for the same when a spec is written.

### One reviewer or two

Two implementations were reviewed by Astra 6.3 and Opus 5.6, both at medium effort, each on its own.

| Implementation | Known important defects | Astra | Opus | Both together |
| :--- | ---: | ---: | ---: | ---: |
| E1 | 15 | 8 | 4 | 10 |
| E2 | 12 | 6 | 5 | 7 |

With the [later text of the review skill](../2027-01-02-pr-review-purpose/SUMMARY.md) Opus found 7 and 6 by itself. Together with Astra that gives 9 and 7. A second model still adds something, but less than these first numbers suggest.

USD is the API list price of the tokens.

## Limits

- One task, and one run for each number. A difference of one or two is chance.
- The agent that wrote the added step knew defects of an earlier version. The step names no defect, but it can favor this task. It was not repeated on another task.
- The defect list grew mostly from reviews by Astra and Opus, so it favors these two as reviewers. E1 was searched more often than the others, which makes its number higher.
- The pair of Sol runs had general working rules and the coding standards skill loaded, the pair of Sonnet runs had not. Each pair was equal within itself.
