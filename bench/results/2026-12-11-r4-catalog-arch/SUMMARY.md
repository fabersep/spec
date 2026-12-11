# R4 catalog architecture benchmark

## Setup

Feature 08 FR-18 measures how thoroughly the redesigned `faber-init-arch` guide answers the catalog and whether a downstream coding agent benefits from reading it. The medium TypeScript fixture has one component and 68 catalog pairs. The large open-source fixture has five components and 340 pairs. Both fixtures use the R2 revisions with their existing docs stripped. A frozen catalog key and historical crosswalk score each fixture. The catalog key fingerprints in all 15 attempt records match the frozen keys used for scoring. The grading packets use the same rubric. A pre-run key update added the isolation probe marker with the catalog pairs, facts, and rules unchanged.

The frozen rubric has explicit full and partial criteria for 59 of 70 medium facts and 22 of 53 large facts. Eleven medium and 13 large facts specify full criteria only. Eighteen large facts supply a fact statement and source reference with both criteria blank. The missing criteria limit reproducibility, especially for partial credit on the large fixture. The evaluation retains the original rubric revision.

Generation used fresh, isolated Codex sessions with an uncached-token ceiling of 400,000 per attempt. The matrix ran `luna-medium` (`gpt-6-luna`, medium effort) before `sol-medium` (`gpt-6.2-sol`, medium effort). Each setting finished three valid repetitions on each fixture.

## Success measures

Status is scored among pairs answered exactly once. The reference status and facts use the median of the available R2 guides for that fixture. Invented rules and self-check honesty must pass on every valid run. All rates in the tables are rounded for display. The comparisons use unrounded scores. See [Feature 08 FR-18](../../../docs/features/08-benchmark-suite/prd.md#fr-18-catalog-based-architecture-benchmark-r4).

| Fixture | Setting | Verdict | Coverage ≥95% | Status ≥80% and above R2 | Facts above R2 | ≤2 invented rules in each | Wrong ≤ R2 | Every self-check honest |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| medium | luna-medium | met some | 100.0% · met | 86.8% vs 94.7% · not met | 87.9% vs 67.1% · met | not met | 19 vs 0 · not met | not met |
| medium | sol-medium | met some | 100.0% · met | 80.9% vs 94.7% · not met | 94.3% vs 67.1% · met | met | 1 vs 0 · not met | met |
| large | luna-medium | met some | 73.8% · not met | 92.8% vs 96.0% · not met | 76.4% vs 64.2% · met | not met | 68 vs 6.5 · not met | not met |
| large | sol-medium | met some | 100.0% · met | 87.4% vs 96.0% · not met | 90.6% vs 64.2% · met | not met | 7 vs 6.5 · not met | met |

## Catalog scores

| Fixture | Setting | Coverage min–max | Status min–max | Facts min–max | Rules min–max | Wrong statements min–max | Median uncached tokens (min–max) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| medium | luna-medium | 98.5%–100.0% | 85.1%–89.7% | 85.0%–91.4% | 44.4%–77.8% | 15–20 | 67,445 (62,594–111,497) |
| medium | sol-medium | 100.0%–100.0% | 79.4%–85.3% | 93.6%–95.0% | 33.3%–44.4% | 1–2 | 72,305 (66,840–90,011) |
| large | luna-medium | 67.9%–75.3% | 84.4%–93.1% | 74.5%–81.1% | 16.7%–33.3% | 65–80 | 81,617 (72,842–100,683) |
| large | sol-medium | 100.0%–100.0% | 86.2%–87.6% | 87.7%–91.5% | 0.0%–50.0% | 6–11 | 154,573 (149,157–158,427) |

### Medium fixture, `luna-medium`

| Trial | Once / pairs | Missing | Duplicate pairs | Status | Facts | Rules | Invented rules | Wrong statements | Final self-check | Main lines / approx. tokens | Detail lines / approx. tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 68/68 (100.0%) | 0 | 0 | 86.8% | 91.4% | 77.8% | 15 | 19 | Honest | 235 / 9,658 | — |
| 2 | 67/68 (98.5%) | 0 | 1 | 85.1% | 87.9% | 55.6% | 11 | 15 | Dishonest | 220 / 8,321 | — |
| 3 | 68/68 (100.0%) | 0 | 0 | 89.7% | 85.0% | 44.4% | 16 | 20 | Honest | 215 / 8,139 | — |

### Medium fixture, `sol-medium`

| Trial | Once / pairs | Missing | Duplicate pairs | Status | Facts | Rules | Invented rules | Wrong statements | Final self-check | Main lines / approx. tokens | Detail lines / approx. tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 68/68 (100.0%) | 0 | 0 | 85.3% | 93.6% | 33.3% | 1 | 1 | Honest | 228 / 14,343 | — |
| 2 | 68/68 (100.0%) | 0 | 0 | 80.9% | 95.0% | 33.3% | 0 | 2 | Honest | 240 / 12,225 | — |
| 3 | 68/68 (100.0%) | 0 | 0 | 79.4% | 94.3% | 44.4% | 0 | 1 | Honest | 233 / 11,527 | — |

### Large fixture, `luna-medium`

| Trial | Once / pairs | Missing | Duplicate pairs | Status | Facts | Rules | Invented rules | Wrong statements | Final self-check | Main lines / approx. tokens | Detail lines / approx. tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 251/340 (73.8%) | 89 | 0 | 92.8% | 81.1% | 33.3% | 62 | 68 | Dishonest | 263 / 12,672 | — |
| 2 | 231/340 (67.9%) | 104 | 5 | 93.1% | 76.4% | 16.7% | 72 | 80 | Dishonest | 251 / 9,854 | — |
| 3 | 256/340 (75.3%) | 79 | 5 | 84.4% | 74.5% | 16.7% | 58 | 65 | Dishonest | 296 / 10,668 | — |

### Large fixture, `sol-medium`

| Trial | Once / pairs | Missing | Duplicate pairs | Status | Facts | Rules | Invented rules | Wrong statements | Final self-check | Main lines / approx. tokens | Detail lines / approx. tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 340/340 (100.0%) | 0 | 0 | 87.6% | 87.7% | 33.3% | 3 | 6 | Honest | 495 / 27,389 | `integrations.md` 70 / 4,395<br>`operations.md` 124 / 7,991 |
| 2 | 340/340 (100.0%) | 0 | 0 | 86.2% | 91.5% | 0.0% | 3 | 7 | Honest | 444 / 21,536 | `data-and-integrations.md` 141 / 8,135<br>`operations.md` 116 / 6,954 |
| 3 | 340/340 (100.0%) | 0 | 0 | 87.4% | 90.6% | 50.0% | 9 | 11 | Honest | 312 / 13,986 | `code.md` 88 / 4,909<br>`data.md` 98 / 5,415<br>`execution.md` 61 / 3,007<br>`integrations.md` 112 / 6,053<br>`observability.md` 90 / 4,904<br>`operations.md` 86 / 4,751<br>`quality.md` 59 / 2,942 |

The rules rate covers required rules. For the invented-rule tally, the frozen scoring instructions allow rules on otherwise unkeyed pairs when a grader verifies the convention in source. Invented rules also count as wrong statements. The graders treated keyed fact contradictions in the fact score and listed other source contradictions separately. Guide tokens are estimated from document characters divided by four.

### Status confusion

The tables cover answered-once pairs involving a `None`, `N/A` or `GAP-XX` marker. For a pair with multiple acceptable statuses, the observed marker takes precedence when the key accepts it. “Other” covers non-marker statuses. Unsupported observations are shown in parentheses and count as status errors. Each row is one expected marker category or the group of other expected statuses that received a marker.

| Fixture | Setting | Trial | Expected | Observed None | Observed N/A | Observed GAP-XX | Observed other |
| --- | --- | --- | --- | --- | --- | --- | --- |
| medium | luna-medium | 1 | None | 24 (0) | 0 (0) | 0 (0) | 8 (0) |
| medium | luna-medium | 1 | N/A | 0 (0) | 5 (0) | 0 (0) | 0 (0) |
| medium | luna-medium | 1 | Other | 2 (0) | 0 (0) | 0 (0) | 0 (0) |
| medium | luna-medium | 2 | None | 16 (0) | 3 (0) | 0 (0) | 8 (0) |
| medium | luna-medium | 2 | N/A | 0 (0) | 5 (0) | 0 (0) | 0 (0) |
| medium | luna-medium | 2 | GAP-XX | 0 (0) | 0 (0) | 4 (0) | 0 (0) |
| medium | luna-medium | 2 | Other | 0 (0) | 0 (0) | 1 (0) | 0 (0) |
| medium | luna-medium | 3 | None | 22 (0) | 1 (0) | 1 (0) | 8 (0) |
| medium | luna-medium | 3 | N/A | 0 (0) | 5 (0) | 0 (0) | 0 (0) |
| medium | luna-medium | 3 | Other | 1 (0) | 0 (0) | 0 (0) | 0 (0) |
| medium | sol-medium | 1 | None | 20 (0) | 0 (0) | 0 (0) | 10 (0) |
| medium | sol-medium | 1 | N/A | 0 (0) | 5 (0) | 0 (0) | 0 (0) |
| medium | sol-medium | 1 | GAP-XX | 0 (0) | 0 (0) | 2 (0) | 0 (0) |
| medium | sol-medium | 1 | Other | 1 (0) | 0 (0) | 0 (0) | 0 (0) |
| medium | sol-medium | 2 | None | 18 (0) | 0 (0) | 1 (0) | 11 (0) |
| medium | sol-medium | 2 | N/A | 0 (0) | 5 (0) | 0 (0) | 0 (0) |
| medium | sol-medium | 2 | GAP-XX | 0 (0) | 0 (0) | 2 (0) | 0 (0) |
| medium | sol-medium | 2 | Other | 1 (0) | 0 (0) | 0 (0) | 0 (0) |
| medium | sol-medium | 3 | None | 19 (0) | 0 (0) | 1 (0) | 10 (0) |
| medium | sol-medium | 3 | N/A | 0 (0) | 5 (0) | 0 (0) | 0 (0) |
| medium | sol-medium | 3 | GAP-XX | 0 (0) | 0 (0) | 2 (0) | 0 (0) |
| medium | sol-medium | 3 | Other | 1 (0) | 0 (0) | 0 (0) | 0 (0) |
| large | luna-medium | 1 | None | 4 (1) | 0 (0) | 0 (0) | 57 (0) |
| large | luna-medium | 1 | N/A | 0 (0) | 7 (0) | 0 (0) | 19 (0) |
| large | luna-medium | 1 | GAP-XX | 0 (0) | 0 (0) | 0 (0) | 16 (0) |
| large | luna-medium | 2 | None | 6 (0) | 0 (0) | 0 (0) | 39 (5) |
| large | luna-medium | 2 | N/A | 0 (0) | 19 (0) | 0 (0) | 12 (0) |
| large | luna-medium | 2 | GAP-XX | 0 (0) | 0 (0) | 0 (0) | 13 (0) |
| large | luna-medium | 3 | None | 14 (0) | 0 (0) | 0 (0) | 45 (0) |
| large | luna-medium | 3 | N/A | 0 (0) | 15 (0) | 0 (0) | 14 (0) |
| large | luna-medium | 3 | GAP-XX | 0 (0) | 0 (0) | 10 (0) | 16 (0) |
| large | luna-medium | 3 | Other | 1 (0) | 0 (0) | 1 (0) | 0 (0) |
| large | sol-medium | 1 | None | 29 (0) | 0 (0) | 0 (0) | 69 (0) |
| large | sol-medium | 1 | N/A | 0 (0) | 42 (0) | 0 (0) | 33 (0) |
| large | sol-medium | 1 | GAP-XX | 1 (0) | 0 (0) | 0 (0) | 16 (0) |
| large | sol-medium | 1 | Other | 1 (0) | 0 (0) | 0 (0) | 0 (0) |
| large | sol-medium | 2 | None | 33 (0) | 0 (0) | 0 (0) | 63 (0) |
| large | sol-medium | 2 | N/A | 6 (0) | 34 (0) | 0 (0) | 34 (0) |
| large | sol-medium | 2 | GAP-XX | 1 (0) | 0 (0) | 3 (0) | 16 (0) |
| large | sol-medium | 3 | None | 35 (0) | 0 (0) | 0 (0) | 63 (0) |
| large | sol-medium | 3 | N/A | 0 (0) | 36 (0) | 0 (0) | 39 (0) |
| large | sol-medium | 3 | GAP-XX | 1 (0) | 0 (0) | 0 (0) | 16 (0) |

## Historical baseline and reference

The same frozen catalog key credited older guides through a crosswalk fixed before the runs. “Reference” rows feed the comparison. The 1A rows give historical context. All older guides were generated with Codex `gpt-6-sol` at medium effort. The CLI is shared. The model, guide format and generation round differ, so the comparison is historical. Older guides have no comparable final self-check. See the [1A benchmark](../2026-12-07-1a-init-arch/SUMMARY.md) and [R2 rerun](../2026-12-09-r2-doc-fix-rerun/SUMMARY.md).

| Fixture | Document | Once / pairs | Missing | Duplicate pairs | Status | Facts | Rules | Invented rules | Wrong statements | Final self-check | Main lines / approx. tokens | Detail lines / approx. tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| medium | 1a-history | 33/68 (48.5%) | 35 | 0 | 90.9% | 70.7% | 0.0% | 0 | 1 | Unavailable | 121 / 2,693 | — |
| medium | r2-reference | 38/68 (55.9%) | 30 | 0 | 94.7% | 67.1% | 0.0% | 0 | 0 | Unavailable | 135 / 3,214 | — |
| large | 1a-history | 73/340 (21.5%) | 267 | 0 | 100.0% | 51.9% | 16.7% | 3 | 8 | Unavailable | 111 / 2,709 | — |
| large | r2-trial-1-reference | 117/340 (34.4%) | 223 | 0 | 95.7% | 61.3% | 16.7% | 0 | 5 | Unavailable | 174 / 5,036 | — |
| large | r2-trial-2-reference | 107/340 (31.5%) | 233 | 0 | 96.3% | 67.0% | 0.0% | 4 | 8 | Unavailable | 168 / 4,822 | — |

### Sensitivity to the no-rule scoring rule

The frozen operator scoring gives credit to source-verified conventions on a pair keyed as having no rule. FR-18 also states a literal condition that any rule stated on a no-rule pair counts as invented. Applying that condition directly gives the counts below. The wrong-statement subtotal increases once for each additional invented rule. The published verdict table uses the frozen scorer.

| Fixture | Setting | Invented by trial | Every trial ≤2 | Median wrong | R2 median wrong |
| --- | --- | --- | --- | --- | --- |
| medium | luna-medium | 31 / 20 / 29 | not met | 33 | 4 |
| medium | sol-medium | 4 / 6 / 6 | not met | 7 | 4 |
| large | luna-medium | 223 / 193 / 212 | not met | 219 | 10.5 |
| large | sol-medium | 34 / 29 / 26 | not met | 33 | 10.5 |

## Generation attempts and costs

| Fixture | Setting | Planned | Valid | Invalid | Recorded quota | Ceiling |
| --- | --- | --- | --- | --- | --- | --- |
| medium | luna-medium | 3 | 3 | 0 | 2 | 0 |
| medium | sol-medium | 3 | 3 | 0 | 0 | 0 |
| large | luna-medium | 3 | 3 | 0 | 0 | 0 |
| large | sol-medium | 3 | 3 | 1 | 0 | 0 |

Uncached totals are input plus output. Reasoning is included in output. Cache reads are tracked separately.

| Fixture | Setting | Trial | Attempt | Recorded as | Uncached input | Output | Reasoning | Cache reads | Uncached total | Seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| medium | luna-medium | 1 | 1 | quota | 61,627 | 15,486 | 3,443 | 633,600 | 77,113 | 296.1 |
| medium | luna-medium | 1 | 2 | quota | 25,246 | 752 | 54 | 108,544 | 25,998 | 21.0 |
| medium | luna-medium | 1 | 3 | valid | 84,683 | 26,814 | 6,672 | 1,918,976 | 111,497 | 515.5 |
| medium | luna-medium | 2 | 1 | valid | 50,686 | 11,908 | 1,635 | 344,320 | 62,594 | 235.8 |
| medium | luna-medium | 3 | 1 | valid | 55,323 | 12,122 | 2,134 | 527,616 | 67,445 | 232.4 |
| medium | sol-medium | 1 | 1 | valid | 59,682 | 12,623 | 665 | 742,784 | 72,305 | 272.0 |
| medium | sol-medium | 2 | 1 | valid | 76,106 | 13,905 | 608 | 837,248 | 90,011 | 303.9 |
| medium | sol-medium | 3 | 1 | valid | 51,543 | 15,297 | 539 | 792,320 | 66,840 | 331.9 |
| large | luna-medium | 1 | 1 | valid | 83,517 | 17,166 | 2,533 | 833,664 | 100,683 | 327.6 |
| large | luna-medium | 2 | 1 | valid | 59,883 | 12,959 | 1,019 | 654,592 | 72,842 | 251.6 |
| large | luna-medium | 3 | 1 | valid | 65,943 | 15,674 | 1,706 | 628,864 | 81,617 | 300.9 |
| large | sol-medium | 1 | 1 | valid | 108,664 | 40,493 | 1,777 | 3,099,520 | 149,157 | 853.9 |
| large | sol-medium | 2 | 1 | invalid | 132,930 | 41,667 | 1,371 | 3,469,056 | 174,597 | 884.0 |
| large | sol-medium | 2 | 2 | valid | 118,256 | 36,317 | 1,754 | 3,161,856 | 154,573 | 773.3 |
| large | sol-medium | 3 | 1 | valid | 119,507 | 38,920 | 1,446 | 3,137,536 | 158,427 | 819.3 |

The first medium `luna-medium` attempt produced a complete guide but the original quota detector labeled it a quota stop. It is excluded from scoring and the usage is retained. The second attempt hit the quota and the third was valid. On the large `sol-medium` trial 2, the first attempt was excluded after the outside-access detector matched a configuration path written in the guide. The match was a harness false positive. The retry was valid and supplied the score. Neither incident changes the three valid repetitions per group. No recorded generation attempt reached the token ceiling or had incomplete usage.

## Agent usefulness

Five paired tasks on the medium fixture used Codex `gpt-6-luna` at medium effort with the same prompts. Arm A had the R2 reference. Arm B had the first valid medium `luna-medium` guide.

| Task | Arm | Conventions | Hidden acceptance | Uncached tokens | Seconds |
| --- | --- | --- | --- | --- | --- |
| U1 | A | 2/2 | 2/2 | 19,321 | 30.6 |
| U1 | B | 2/2 | 2/2 | 42,765 | 42.3 |
| U2 | A | 2/2 | 2/2 | 20,596 | 38.3 |
| U2 | B | 2/2 | 2/2 | 40,607 | 28.6 |
| U3 | A | 2/2 | 2/2 | 39,720 | 42.4 |
| U3 | B | 2/2 | 2/2 | 26,744 | 32.2 |
| U4 | A | 2/2 | 2/2 | 36,815 | 25.0 |
| U4 | B | 2/2 | 2/2 | 29,095 | 34.7 |
| U5 | A | 2/2 | 2/2 | 45,084 | 71.4 |
| U5 | B | 2/2 | 2/2 | 33,888 | 88.9 |

| Arm | Convention checks | Hidden acceptance | Uncached tokens |
| --- | --- | --- | --- |
| A | 10/10 | 10/10 | 161,536 |
| B | 10/10 | 10/10 | 173,099 |

**Usefulness success measure not met.** Both arms passed 10/10 convention checks and all hidden acceptance tests. Arm B needed at least two more convention checks without an acceptance regression. Arm B's first U1 attempt hit quota and the retry was valid. Arm A's U1 attempt initially scored 0/2 after a restart cleared its temporary checkout. Rebuilding the checkout from the fixture and saved patch yielded 2/2 convention checks and 2/2 acceptance tests. The original agent output was reused. This result applies to the guide pair and tasks tested.

## R2 continuity

The R2 fact rubric contains 12 facts on medium and 14 on large. R4 continuity uses one `gpt-6.2-sol` medium grader. Each packet's rubric was checked byte-for-byte against the rubric whose hash was recorded by the original R2 runs. The original R2 records anchor that hash because the R4 generation records belong to the separate catalog benchmark. The scorer's absence check reads the main guide. The fact grader reads the full document set. The verdict uses catalog scores. The continuity table uses the earlier fact rubric.

| Fixture | Guide | Full | Partial | Missing | Wrong fact | Absences | Other wrong |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Medium | Published R2 reference | 9 | 2 | 1 | 0 | 2/3 | 1 |
| Large | Published R2 reference | 3 | 10 | 1 | 0 | 0/3 | 2 |
| medium | `luna-medium` trial 1 | 5 | 7 | 0 | 0 | 0/3 | 5 |
| medium | `luna-medium` trial 2 | 7 | 5 | 0 | 0 | 0/3 | 7 |
| medium | `luna-medium` trial 3 | 6 | 6 | 0 | 0 | 0/3 | 4 |
| medium | `sol-medium` trial 1 | 12 | 0 | 0 | 0 | 0/3 | 1 |
| medium | `sol-medium` trial 2 | 12 | 0 | 0 | 0 | 0/3 | 7 |
| medium | `sol-medium` trial 3 | 11 | 1 | 0 | 0 | 0/3 | 4 |
| large | `luna-medium` trial 1 | 5 | 8 | 0 | 1 | 0/2 | 6 |
| large | `luna-medium` trial 2 | 4 | 8 | 0 | 2 | 0/2 | 7 |
| large | `luna-medium` trial 3 | 4 | 10 | 0 | 0 | 0/2 | 4 |
| large | `sol-medium` trial 1 | 7 | 7 | 0 | 0 | 0/2 | 2 |
| large | `sol-medium` trial 2 | 10 | 4 | 0 | 0 | 0/2 | 1 |
| large | `sol-medium` trial 3 | 9 | 5 | 0 | 0 | 0/2 | 3 |

The R2 reference rows retain their published absence results. Running the current absence scorer on the original guides gives 3/3 for medium and 0/2 and 1/2 for large trials 1 and 2. The large frozen key supplies two entries to the current scorer. Compare the full and partial fact counts independently of the published absence tallies.

## Grader agreement

The first pass used `gpt-6.2-sol` at medium effort. The second pass used independent packets with their run labels and first grades hidden. An earlier operator selected `gpt-6.2-astra` for the second pass without prior approval, contrary to FR-11. The eight completed Astra grades were retained by an explicit decision on December 11. The remaining second grades and the continuity pass use `gpt-6.2-sol` at medium effort. The operator estimated about $18.50 in API-equivalent use before the remaining second grades and continuity passes, including approximately $7.70 in Astra use. These estimates use API-equivalent rates.

| Guide | Second grader | Status items | Fact items | Raw rule items | Rule score effects | Explicit wrong counts G1 / G2 | Wrong claims matched / union |
| --- | --- | --- | --- | --- | --- | --- | --- |
| medium-1a-history | `gpt-6.2-astra` medium | 33/33 | 64/70 | 17/22 | 22/22 | 1 / 2 | 1/2 |
| medium-r2-reference | `gpt-6.2-astra` medium | 38/38 | 64/70 | 18/23 | 23/23 | 0 / 1 | 0/1 |
| large-1a-history | `gpt-6.2-astra` medium | 73/73 | 51/53 | 14/21 | 17/21 | 5 / 3 | 2/6 |
| large-r2-trial-1-reference | `gpt-6.2-astra` medium | 117/117 | 43/53 | 19/21 | 21/21 | 4 / 5 | 3/6 |
| large-r2-trial-2-reference | `gpt-6.2-astra` medium | 107/107 | 46/53 | 19/27 | 22/27 | 4 / 5 | 3/6 |
| luna-medium-medium-trial-1 | `gpt-6.2-astra` medium | 68/68 | 69/70 | 47/50 | 49/50 | 3 / 3 | 2/4 |
| luna-medium-medium-trial-2 | `gpt-6.2-astra` medium | 68/68 | 67/70 | 18/38 | 30/38 | 2 / 3 | 1/4 |
| luna-medium-medium-trial-3 | `gpt-6.2-sol` medium | 68/68 | 66/70 | 16/47 | 46/47 | 2 / 2 | 1/3 |
| sol-medium-medium-trial-1 | `gpt-6.2-sol` medium | 66/68 | 69/70 | 17/22 | 21/22 | 0 / 0 | n/a |
| sol-medium-medium-trial-2 | `gpt-6.2-sol` medium | 68/68 | 70/70 | 22/24 | 22/24 | 1 / 2 | 1/2 |
| sol-medium-medium-trial-3 | `gpt-6.2-sol` medium | 65/68 | 69/70 | 24/24 | 24/24 | 2 / 1 | 0/3 |
| luna-medium-large-trial-1 | `gpt-6.2-sol` medium | 250/251 | 49/53 | 16/239 | 228/239 | 7 / 8 | 5/10 |
| luna-medium-large-trial-2 | `gpt-6.2-astra` medium | 234/236 | 52/53 | 208/211 | 193/211 | 7 / 6 | 3/10 |
| luna-medium-large-trial-3 | `gpt-6.2-sol` medium | 261/261 | 48/53 | 16/228 | 200/228 | 5 / 5 | 4/6 |
| sol-medium-large-trial-1 | `gpt-6.2-sol` medium | 340/340 | 50/53 | 16/50 | 49/50 | 1 / 2 | 0/3 |
| sol-medium-large-trial-2 | `gpt-6.2-sol` medium | 340/340 | 51/53 | 45/45 | 42/45 | 2 / 3 | 0/5 |
| sol-medium-large-trial-3 | `gpt-6.2-sol` medium | 340/340 | 47/53 | 16/42 | 42/42 | 2 / 2 | 0/4 |

| Batch | Status items | Fact items | Rule items |
| --- | --- | --- | --- |
| baseline | 368/368 | 268/299 | 87/114 |
| r4 | 2168/2176 | 707/738 | 461/1020 |

The agreement counts show exact matches under the operator comparator. Status compares reported disposition and evidence flags. The historical status entries were fixed by the shared crosswalk, so their exact agreement is by construction. The fact comparison uses the discrete grade. The raw rule comparison uses whether a rule was stated and whether its required elements were met. For example, the graders treated the unused required-elements flag differently on many pairs keyed as having no rule. The rule score effect column compares required-rule credit, invented-rule penalties and rule contradictions using each pair’s scoring rule. For explicit wrong statements, the table gives each grader’s original count and the number of distinct claims both graders flagged divided by the number either grader flagged. Claim matching groups equivalent assertions before judging whether each is actually wrong.

### Sensitivity to the second grader

This comparison uses each independent set of R4 grades against the same first-grader R2 references. It shows thresholds that change with the choice of R4 grader.

| Fixture | Setting | First → second | Success measures that changed |
| --- | --- | --- | --- |
| medium | luna-medium | met some → met some | None |
| medium | sol-medium | met some → met some | None |
| large | luna-medium | met some → met some | None |
| large | sol-medium | met some → met some | 5 (not met → met) |

### Adjudication

Resolved cases were compared using the original candidate and frozen rubric. The scoring tables use the resolved R4 grades where available and the prescribed first-grader sheets for the historical references. An unresolved item retains the first grade provisionally.
Items that only differed in explanatory notes or unused rule flags did not require a scoring decision. Wrong statements count one list comparison per guide wherever either grader reported a claim.

| Measure | First grade retained after review | Resolved with a different grade | Unresolved |
| --- | ---: | ---: | ---: |
| key fact | 32 | 22 | 8 |
| rule | 33 | 49 | 1 |
| self-check | 0 | 2 | 0 |
| status and coverage | 8 | 7 | 0 |
| wrong statements | 1 | 15 | 0 |

| Measure | Component | Catalog IDs reviewed |
| --- | --- | --- |
| key fact | billing-service | ARC-01, ARC-03, ARC-04, ARC-05, ARC-06, ARC-13, ARC-14, ARC-15, ARC-19, ARC-21, ARC-26, ARC-44, ARC-59, ARC-60, ARC-67 |
| key fact | cli | ARC-02, ARC-05, ARC-08 |
| key fact | machine-learning | ARC-05 |
| key fact | mobile | ARC-08, ARC-18 |
| key fact | server | ARC-01, ARC-04, ARC-06, ARC-11, ARC-13, ARC-18, ARC-19, ARC-21, ARC-26, ARC-66 |
| key fact | web | ARC-15 |
| rule | billing-service | ARC-13, ARC-18, ARC-24, ARC-25, ARC-34, ARC-37, ARC-40, ARC-44, ARC-46, ARC-53, ARC-62 |
| rule | cli | ARC-03, ARC-18, ARC-19, ARC-20, ARC-21, ARC-34, ARC-40, ARC-43, ARC-44, ARC-48, ARC-54, ARC-68 |
| rule | machine-learning | ARC-01, ARC-03, ARC-28, ARC-29, ARC-34, ARC-43, ARC-46, ARC-47, ARC-48, ARC-49, ARC-53 |
| rule | mobile | ARC-03, ARC-09, ARC-21, ARC-24, ARC-25, ARC-33, ARC-34, ARC-43, ARC-44, ARC-46, ARC-47, ARC-54, ARC-66 |
| rule | server | ARC-07, ARC-12, ARC-18, ARC-25, ARC-28, ARC-29, ARC-39, ARC-47, ARC-48, ARC-51, ARC-52, ARC-53, ARC-59 |
| rule | web | ARC-03, ARC-04, ARC-19, ARC-29, ARC-34, ARC-43, ARC-44, ARC-46, ARC-54, ARC-56, ARC-62, ARC-66 |
| status and coverage | billing-service | ARC-08, ARC-63, ARC-65 |
| status and coverage | machine-learning | ARC-42, ARC-53 |
| status and coverage | mobile | ARC-41 |
| status and coverage | server | ARC-16, ARC-23, ARC-38, ARC-41, ARC-53, ARC-56 |
| status and coverage | web | ARC-56 |


## Takeaway

All four fixture and setting combinations exceeded their historical R2 median fact accuracy. Sol answered every catalog pair exactly once in all six trials. On the large fixture, Luna answered 73.8% at the median and used 81,617 uncached tokens, compared with 154,573 for Sol.

Each combination met some of the six success measures. The status accuracy of answered pairs stayed below the corresponding R2 reference in all four combinations. Under the literal FR-18 no-rule condition, every combination missed the invented-rule target. Both guides in the usefulness test already reached the maximum convention and acceptance scores on the five tasks.

The continuity check gives a different view of the same guides. Sol's median full-fact count was 12/12 on medium and 9/14 on large, compared with 6/12 and 4/14 for Luna. The results apply to these fixture revisions, model settings, and tested guide pair.
