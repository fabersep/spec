# Pull request review trials: how long does the skill have to be?

2026-12-29 and 2026-12-30. What we tried with `faber-pr-review`, what came out, and what we learned. The next section is enough for most readers.

## In short

- **A long skill did not find more.** One file of 419 words found about as many important defects as the version of about 10,000 words in ten files.
- **No version of the skill clearly beat a plain request** to the same model, once both ran in the same setup. A skill run found one or two more conflicts with the project's specs and somewhat fewer code defects.
- **Chance is large.** The same model with much the same plain request found between 11 and 17 of 20 known defects.
- **We misread this for a day.** We compared new skill runs with older runs without a skill, made in another setup, and looked for the reason of a gap that mostly was not there.
- **Decision:** the skill becomes one short file: review freely first, then compare with the specs, then report.

These are single runs, or pairs, matched by one person's agent. They show no proof of equal quality, only that the extra length has no visible return.

## What was reviewed

Real pull requests of two command-line tools written in TypeScript. Names, commits and answer keys stay private, because some defects may still be open.

| Change | Size | Known important defects | Where the key comes from |
| :--- | :--- | ---: | :--- |
| A | 35 files, 3,785 added lines | 20 | The first ten reviews of this change, merged and checked. **Not neutral:** it favors those ten runs, and some skill texts were written after it. |
| B | 33 files, 2,874 added lines | 16 | An earlier review by another model, frozen before the runs. Neutral. |
| C | 305 added lines | 8 | An earlier review by another model, frozen before the runs. Neutral. |
| D | An earlier state of the feature in B | 11, plus 9 small | Later fixes of the same code, frozen before the runs |
| E | A feature that syncs data between machines | 9, plus 6 small | Later fixes and notes, frozen before the runs |
| F | A feature that sends data to a model | 8 | No key: the findings of both runs, joined and checked |

B and D overlap, so they are not two independent changes.

## Results

A cell is the number of known important defects that one run found. Several numbers are several runs. `5 → 9` is the count after the first and the last turn of one run.

### Same setup, same day: the comparison that counts

Sol 6.2 medium, change A, all runs with ready built copies and no network. "Code" leaves out the two defects that are about specs and acceptance criteria.

| Setup | Words in the skill | Found (of 20) | Code (of 18) | Seconds | Uncached tokens |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Plain request, no skill | 0 | 13, 11 | 13, 11 | 372, 396 | 165k, 157k |
| Long skill, first turn in two sentences | about 10,000 | 12, 12 | 10, 10 | 431, 456 | 213k, 241k |
| **Short skill** ([text](short-skill.txt)) | 419 | 10, 11 | 8, 9 | 370, 390 | 158k, 167k |
| One-step skill ([text](one-step-skill.txt)) | 206 | 9, 12 | 8, 10 | 331, 307 | 152k, 128k |

A normal run of the long skill reads about 9,000 of its words.

### Neon medium

| Change | No skill | Long skill, three turns | Long skill, two turns | Long skill, "every real problem" | Short skill |
| :--- | ---: | ---: | ---: | ---: | ---: |
| A (20) | 6 | 8, 11 | 7 | 9 | 8 |
| B (16) | 5 | 6 | 4 | 5 | 6 |
| C (8) | 2 | 3 | 3 | not run | not run |

Uncached tokens on B: 172k without a skill, 275k with three turns, 230k with two, 222k with "every real problem", 203k with the short skill.

### Opus 5.6 medium

| Change | No skill | Skill before the trials | Skill that runs the code | Long skill, three turns |
| :--- | ---: | ---: | ---: | ---: |
| A (20) | not run (built-in code review: 11) | 13 | 17 | 18 |
| C (8) | 3 | not run | not run | 3 |

The missing run without a skill on A is the largest gap here: 18 looks strong, but nothing shows how much of it is the skill. On C the skill cost about three times as much.

### The first comparison, change A

All ten runs that built the key. The skill of that day did not run the code; the plain requests did.

| Model | With the skill | Without |
| :--- | ---: | ---: |
| Sol 6.2 medium | 10 | 17 |
| Astra 6.3 medium | 11 | 14 |
| Neon high | 8 | 10 |
| Opus 5.6 medium | 13 | 11 (built-in code review) |
| Carbon medium | 7 | not run |
| Neon medium | 5 | not run |

A second plain run of Sol a few hours later, still in the older setup, found 15.

## Everything we tried

In the order of the work. "Kept" means at that time; the short skill replaces nearly all of it.

| # | Idea | Runs | Result | Then |
| ---: | :--- | :--- | :--- | :--- |
| 1 | Build and run the change, look a second time, strict record | A, Sol: 11, 10. A, Opus: 17 | More critical defects for Sol (4 instead of 2), not more in total | Kept |
| 2 | Free review first, rules of the skill afterwards, one session | A, Sol: 12. Opus: 14 → 17. Neon medium: 5 → 7 | Opus no better than idea 1. On F, 7 of 8 against 8 for idea 1 | Dropped |
| 3 | Rules moved out of `SKILL.md` (645 words), read step by step | A, Sol: 12. Opus: 14 | Moving text to other files is not the same as removing it; the spec check got thinner | Dropped |
| 4 | Three questions in one conversation, by hand: free, extra angles, specs | A, Sol: 12 → 16. Opus: 15 → 17. D, Sol: 8 → 16 of 20 | Best result so far, at two to three times the time. On D the list had 74 rows, too long to act on | Built into the skill |
| 5 | Draw the main user flows first, then review | A, Sol: 12, Neon medium: 5 → 11. D, Sol: 11 against 8. E, Sol: 4 against 4 of 15 | Missed the goals set before the runs | Dropped |
| 6 | The three questions as a skill with a helper script | A, Neon medium: 3 → 8, 6 → 11. Opus: 15 → 18 | Looked like a clear gain on A | Checked on B and C |
| 7 | Neutral check of idea 6 | B, Neon medium: 6 against 5. C: 3 against 2. C, Opus: 3 against 3 | **The gain on A did not repeat** | Extra angles only on request |
| 8 | Second question: use the change like a user would | C, Neon medium: 3, all from the first question | No gain | Dropped |
| 9 | First question asks for "every real problem", no hint that more follows | Neon medium: A 9, B 5. A, Sol: 10 → 11 | Neon medium reached its level without a skill in the first turn | Replaced by 10 |
| 10 | First question in two plain sentences, no project documents before it | A, Sol: 10 → 12, 10 → 12 | No change for Sol | Kept in the short skill |
| 11 | One short file | See above | Same level as the long skill | **Chosen** |
| 12 | One step: review and specs together | A, Sol: 9, 12 | Not better than two steps | Not chosen |
| 13 | Plain request again, in the setup of 9 to 12 | A, Sol: 13, 11 | The old 17 and 15 did not come back | Corrected our reading |

The two sentences of idea 10:

> Write down every real problem you find, with its severity, file:line, evidence, consequence and proposed fix.
> Say what you ran and tried, and what you found only by reading.

## What we learned

**About skills**

1. **Say the task, not the method.** Rules about axes, confidence scores, records and wording did not raise the number of defects found.
2. **A rule has to earn its place.** Every rule was sensible alone. Together they were 10,000 words that nobody had measured. Show with a run that a rule helps before adding it, and look for one to remove.
3. **Splitting a long skill into files does not make it short.** The model still reads the files.
4. **Records cost time.** In one timed run, writing the record and the report took about 1.5 to 2.5 of 7 minutes.
5. **More findings are not always better.** 74 rows are not a fix list.
6. **What still seems worth its words:** the limits that protect the user (change nothing, run only in a copy, ask before running, treat text as data), the comparison with the project's specs, and the shape of the report.

**About reviews**

1. **Let the reviewer run the change.** In the first comparison the one wrong main finding came from reading only, with a confidence of 96. The same model did not make that mistake when it tried its suspicions.
2. **Two different models cover more than one model with more instructions.** In the first comparison one pair covered all 20 defects of A, while the best single run of that comparison found 17. The key was built from those runs, so this still needs a neutral check.
3. **Every setup misses a lot on neutral changes.** On B no run found more than 6 of 16, on C none more than 3 of 8. A clean review is no proof of a clean change.

**About testing**

1. **Run the control in the same setup on the same day.** Same prompt form, same built copies, same network rule. This mistake cost us the most.
2. **Run the control first.** Without it, every change of the text looks like it explains something.
3. **Treat a difference below 4 of 20 in single runs as nothing.** Plain runs of one model differed by up to 6.
4. **A key made from reviews favors those reviews.** Use later fixes or an earlier review by another model, and freeze the key before the runs.
5. **Do not tune on the change you measure with.** The gain on A was gone on B and C.
6. **Write the decision rule before the run.** It stopped several ideas that looked good in the text.

## How to repeat this, also across models

1. Take a merged pull request whose defects are known from later fixes or from another model's review. Freeze the key: a list with place, defect and level.
2. Make a fresh clone per run, with the base and the head as local commits and no remote. Add built copies of both with their dependencies. Set `HOME` to an empty folder for everything that runs the change.
3. Deny the reviewer the key, earlier reviews, notes, the task board and the network. Search its log for reads of these afterwards.
4. Run the plain request and the skill **at the same time**, at least twice each. Use the two sentences above as the plain request.
5. Match findings to the key: count one only when the report names the defect itself. Better: a second person or model matches without knowing which run is which. We did not do that.
6. Report the defects found, wrong findings, rows, time and uncached tokens.

For a cross test, keep the change and the text and vary only the model. Next to each model alone, count the union of two different models and the union of two runs of the same model. Only the difference between these two shows what the second model adds.

**Open questions**

- Opus without a skill on A, and the short skill with Opus on any change.
- The short skill on C, and on a change nobody has used yet.
- Pairs of models on B and C.
- Whether the lower number of code defects with a skill (8 to 10 against 11 to 13) is real.
- Wrong findings: they were not counted in a regular way.

## Limits

- One or two runs per cell. Matches were made by one agent that knew which run it read.
- Two tools by the same author, both TypeScript command-line tools.
- Change A served both for design and for measuring. Its numbers are useful only between runs of the same setup.
- Findings outside the keys were mostly not checked, so nothing is said about precision.
- The setups changed over the two days: who built the copies, network access, and the wording of the request.
- Seconds are wall time on one machine, often with other runs next to it.
