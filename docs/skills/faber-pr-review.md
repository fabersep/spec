# `faber-pr-review` — Pull Request Review

Asks your assistant for a full peer review of a change, then compares the change with your project's own specs. One short instruction, no helper scripts.

It runs only when you ask for it by name.

## How to use it

> *"Run `faber-pr-review` on this branch."*
> *"Run `faber-pr-review` on PR #42."*
> *"Run `faber-pr-review` on my uncommitted changes."*
> *"Run `faber-pr-review` on PR #42. You may run the code."*
> *"Run `faber-pr-review` on this branch with Codex."*

Without a target it reviews the current branch against the default branch. A remote pull request needs your Git host's command-line tool (for example `gh`) signed in.

## What happens

1. **Review.** Your assistant gets the purpose first: after the merge no user should lose data, publish something by accident, or be told that something worked when it did not. It looks for breaks of this and for every other real problem in its own way, and writes down severity, place, evidence, consequence and a proposed fix. It says what it ran and what it only read.
2. **Compare with the specs.** Only then it reads the repository instructions, the PRD and acceptance criteria of the features the change touches, and the related architecture and decisions, **as they were before the change**. A project without them skips this step.
3. **Report.** Each problem is checked once more. You see a verdict, the problems with the worst first, questions only you can answer, and what was not checked.

The report ends by asking which problems to fix. Nothing is fixed before you answer.

| Severity | Meaning |
| :--- | :--- |
| `BLOCKER` | Security, data loss, a crash or a silently wrong answer in ordinary use |
| `MAJOR` | Must be fixed before merging |
| `MINOR` | True, but the merge does not depend on it |

## Another model

Name another model or its command-line tool (`claude`, `agy`, `codex`) and that model does step 1, read-only, under its own account. Your assistant does the rest. See [Trust, privacy and cost](../trust-privacy-cost.md) for what the second provider can read.

## Limits

- Your checkout is not changed. Nothing is committed, pushed, merged or posted unless you ask.
- The change runs only in a throwaway copy, and your assistant asks first unless you agreed or wrote the change. The copy is **not a sandbox**: the code runs with your rights.
- The list and the report are saved in a new folder under `~/.faber/reviews/`. They can quote your code, so treat them as sensitive.
- These are instructions to a model, not enforced controls.

## Does it find more than a plain request?

Not clearly. In our [trials on real changes](../../bench/results/2026-12-30-pr-review-trials/SUMMARY.md) it found about as many known defects as a plain request to the same model, and one or two more conflicts with the project's specs. Saying the purpose in the first sentence helped one of three models in a [later trial](../../bench/results/2027-01-02-pr-review-purpose/SUMMARY.md). No review found everything.

## Coming from an earlier version

Removed: `faber-pr-review-and-fix`, `action=fix`, `output=compact`, `confidence`, `result.json` and its helper scripts. Ask your assistant to fix the problems you choose, then ask for another review if you want one.
