# One more question for the reviewer of a spec

2027-01-02. Question: does a second model find more in a spec when it is asked what could pass every scenario and still harm the user?

## In short

- **On one spec, yes.** Three runs with the question named 10, 10 and 8 of 16 known defects. Three runs without it named 6 each.
- **On another spec, a small difference** in the same direction: 9 against 7 of 29, one run each.
- **Only one model was compared.** All these runs used Opus 5.6 medium.
- **Something was lost too.** Two smaller problems, about unclear output, were named only without the question.
- **Decision:** the question goes into `faber-discuss`, for specs only.

## What changed

One paragraph more in the prompt of the reviewer. The rest is the same.

> Describe implementations that pass every scenario and still lose a user's data, publish something by accident, or report success after a failure. Each one you find is a missing scenario: report it as a finding with the scenario that would exclude it.

## What was reviewed

Two specs of command-line tools, each as it was before any code existed. The known defects are those that reviews later found in code written from that spec. So a hit means that the defect could have been ruled out before the code. Names, commits and defect lists stay private, because some defects may still be open.

| Spec | Scenarios | Known defects | Where the list comes from |
| :--- | ---: | ---: | :--- |
| S1 | 43 | 16 | A code review by another model, frozen before these runs |
| S2 | 14 | 29 | Later fixes and reviews of several implementations |

The reviewer got the spec, the project around it and a short brief, with read-only tools. It did not see the code or the lists.

## Results

| Spec | Question | Known defects named | Findings | USD | Seconds |
| :--- | :--- | ---: | ---: | ---: | ---: |
| S1 (16) | without | 6, 6, 6 | 29, 29, 30 | 1.33, 1.32, 1.33 | 155, 155, 150 |
| S1 (16) | **with** | **10, 10, 8** | 32, 31, 34 | 1.30, 1.66, 1.34 | 156, 189, 189 |
| S2 (29) | without | 7 | 16 | 1.37 | 136 |
| S2 (29) | **with** | **9** | 21 | 1.58 | 182 |

- One defect of S1 was named in all three runs with the question and in none without it.
- With the question the replies hold ready scenarios (18 to 28 lines with `GIVEN` on S1, against 0 or 1). They were about a quarter longer.
- USD is the API list price of the tokens.
- Neon medium got the question on S2 once and named 2 of 29. It was not run without the question, so this says nothing about the question.

## How it was decided

S2 came first. The rule was a gain of 3 or more, and it was not met. S1 was then tried with a rule written before the runs: both runs with the question must name more than both without it, then a third pair, and all three must beat all three. When the question has no effect, this order comes up by chance in 1 of 20 cases.

A separate session of a small model (Haiku 5.5 medium) counted each reply twice, without knowing which prompt it came from. Where its two passes differed, or where it judged the same proposal differently in two replies, the text was read and one decision was used for all. Counting only what both passes agreed on gives the same order: 9, 9 and 7 against 6, 5 and 4.

## Limits

- Two specs and one model. This is too little to give the size of the gain.
- A list from code reviews is not complete. Other findings were not checked one by one, so wrong findings are not counted.
- S1 had been discussed with a model once before. Its record of that was removed for all runs alike.
- On S2, another count by an agent that knew the prompts gave 8 against 6.
- The prompt was sent directly, not through the runner of the skill.
- Nobody has tested yet whether code written from the improved spec has fewer defects.
