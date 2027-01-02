# A purpose instead of a role in `faber-pr-review`

2027-01-01 and 2027-01-02. Question: does the review find more when its first sentence says what the review is for, instead of giving the model a role?

## In short

- **One model found more.** Opus 5.6 medium found 13 of 27 known important defects with the purpose, against 9 and 7 in two rounds with the role.
- **Two other models did not.** Astra 6.3 medium stayed at 8 of 15. Neon medium went from 6 to 5 of 16, which is within chance.
- **Cost stayed about the same** for Opus.
- **Decision:** the purpose replaces the role. Every review still misses about half of the known defects or more.

## What changed

Only the first sentence of step 1. The rest of the skill is the same.

> Before: You are a peer reviewing this change before it is merged.
>
> After: After this merge, no user should lose data, publish something by accident, or be told that something worked when it did not. Find where the change breaks this, and every other real problem.

## What was reviewed

Changes B and E of the [earlier trials](../2026-12-30-pr-review-trials/SUMMARY.md). For E, two implementations written by models from the same approved spec were reviewed: E1 (by Sonnet 5.6) and E2 (by Sol 6.2). Both pass their tests and all acceptance scenarios. Names, commits and defect lists stay private, because some defects may still be open.

| Change | Known important defects | Where the list comes from |
| :--- | ---: | :--- |
| E1 | 15 | Later fixes and earlier reviews, each tried on the code. **Not neutral:** it favors the earlier runs of Astra and Opus, which used the role |
| E2 | 12 | The same |
| B | 16 | An earlier review by another model, frozen before all runs |

## Results

| Reviewer | Change | Role, 2026-12-30 | Role again, 2027-01-02 | Purpose | USD, role (2026-12-30) → purpose |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Opus 5.6 medium | E1 (15) | 4 | 4 | 7 | 2.59 → 2.71 |
| Opus 5.6 medium | E2 (12) | 5 | 3 | 6 | 2.52 → 2.22 |
| **Opus, both** | **27** | **9** | **7** | **13** | 5.11 → 4.93 |
| Astra 6.3 medium | E1 (15) | 8 | not run | 8 | 1.23 → 1.49 |
| Neon medium | B (16) | 6 | not run | 5 | not recorded → 1.20 |
| Neon high | B (16) | not run | not run | 6 | 2.70 |

- USD is the API list price of the tokens. The second Opus round with the role cost 2.08 and 2.32.
- In the second round, one more defect on E1 stood under "dropped after checking". Counting it gives 8 instead of 7.
- Astra found the same eight defects with both texts.
- Neon high has no run with the role on B, so its row shows the effort, not the sentence. It took 704 seconds, Neon medium 271.
- Each of the five reviews with the purpose reported at least one case in which the tool says that something worked when it did not. The test suites passed in all of them.
- Six important findings on E1 that were not on the list were tried on the code, and all were real. They are not counted, because a second run with the role might have found them too.

## How it was decided

The rules were written before each step: a difference below 4 is chance; at 4 or more, the old text runs again; at 10 or fewer for the old text, the sentence goes in.

## Limits

- Two implementations of one task carry the result for Opus, with one run per implementation for the new text.
- Matches were made by one agent that knew which run it read.
- Wrong findings were not counted in a regular way. None was seen.
