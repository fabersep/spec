# Decision summary

The owner often decides on a subject outside their expertise and reads this, not the spec.

## What to show

1. **Decisions the owner must make**, first.
2. **Settled decisions**, one line each, with any effect a user would notice.
3. **Limits you added** that the owner did not ask for, one line each.

Each owner decision, in about 100 words and plain language: what happens, the effect on them and the worst likely result, the rejected options with reasons, whether it can be changed later, what each model said, what it rests on (tested, documented, seen in the code, or only a model's view), and your recommendation with how sure you are.

## Save, then show

- `log decision <ledger> --text - --feature <feature>` saves the text and prints it; show it unchanged. Add `--settled` when no answer is needed.
- `log comment <ledger> --text - --answers D-n` saves the owner's own words before you act on them. "Yes to all" covers only the questions of the last summary. When it is unclear what an answer covers, ask again.
- An answer to a decision approves neither the spec nor a code change. Ask for those separately.
- A comment that is not an answer is saved the same way, without `--answers`. Afterwards `log comment-result <ledger> C-n --changed "<what changed>"`.
- Never copy the owner's words into the repository; write the resulting decision there.

## Rules can be questioned

Keep who made each rule: the owner, a document or an agent. Question any of them when evidence shows a mistake or harm, and never close a finding only because an agent once set a limit. Follow a rule until the owner changes it, and bring a rejected option back only with new evidence.

When a problem appears after a decision, record it with `log decision-outcome <ledger> D-n --problem "<what>" --evidence "<proof>" --missed-at <step>`.
