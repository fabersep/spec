---
id: feature.pr-review.prd
type: prd
feature: pr-review
status: in_review
last_updated: 2027-01-02
---

# Pull Request Review (`faber-pr-review`) — Product Requirements Document (PRD)

> **Purpose:** Defines what the `faber-pr-review` skill does and why. Verification scenarios live in `acceptance_criteria.md`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Peer review of a change** | Next release | `P0 (Must Have)` | Developer who wants the real problems of a change before merging | `Implemented` |
| **Comparison with the project's specs** | Next release | `P0 (Must Have)` | Developer whose project has a PRD, criteria or rules | `Implemented` |
| **Review by another model** | Next release | `P1 (Should Have)` | Developer who wants a second opinion | `Implemented` |

---

## 2. Problem Statement & Value

### 2.1 Problem
A capable model finds the defects of a change when it is asked plainly. What it does not do by itself is compare the change with what the project agreed: its requirements, criteria, non-goals and rules. It may also change files, run unknown code or trust text inside the change.

An earlier form of this skill answered with about 10,000 words of rules, records and helper scripts. [Trials on real changes](../../../bench/results/2026-12-30-pr-review-trials/SUMMARY.md) showed no gain from them.

### 2.2 Expected Outcome
One short instruction. The model reviews in its own way, then compares the change with the specs as they were before it, and shows one report. The user decides what to fix.

---

## 3. Explicit Non-Goals

`NG-03`, `NG-04`, `NG-06`, `NG-07` and `NG-08` are retired (see section 6).

- **NG-01 (No Hosted Bot):** The skill runs when the user asks, inside the user's AI tool. There is no service, webhook or CI bot.
- **NG-02 (No Commit, Push, Merge or Release):** The skill never does any of these unless the user asks.
- **NG-05 (No Unprompted Posting):** A comment on the pull request is written only when the user asks for it.
- **NG-09 (No Review Method):** The skill does not tell the model how to look for defects: no axes, scores, turns or question lists. A rule is added only after a trial shows that it helps.
- **NG-10 (No Fix Loop):** The skill ends with a question. Fixing is an ordinary request afterwards; there is no automatic cycle of fixing and reviewing.

---

## 4. Functional Requirements

### FR-14: Peer Review First
- The skill runs only when the user asks for it by name. The target is a pull request, a branch, a commit range or the working tree; by default the current branch against the default branch. The base and head are fixed at the start.
- The first step opens with the purpose of the review: after the merge, no user loses data, publishes something by accident, or is told that something worked when it did not. It asks where the change breaks this, and for every other real problem. It gives the reviewer no role.
- The first step asks for every real problem with its severity, file and line, evidence, consequence and proposed fix, and what was run and what was only read.
- The project's specs are not named before this step is done, and its list is saved first.

### FR-15: Comparison with the Specs
- The second step reads, as they are at the base commit: the repository instructions, the PRD and acceptance criteria of each feature the change touches, and the parts of the architecture guide and accepted decisions about the changed code. Missing documents are skipped.
- It asks which requirement, criterion, non-goal or rule the change breaks, which new behavior has no requirement or criterion, and which document is now wrong.

### FR-16: One Report
- Each problem is checked once more against the code. A problem is dropped only when it is wrong, with the reason. Duplicates are merged.
- The report shows the verdict, the problems with the worst first (`BLOCKER`, `MAJOR`, `MINOR`), questions only the owner can answer with a recommendation, and what was not checked. It ends by asking which problems to fix.
- The list and the report are saved outside the repository, by default in a new folder under `~/.faber/reviews/`.

### FR-17: Limits
- Nothing changes in the user's checkout.
- The change runs only in a throwaway copy, after a question with the exact commands unless the user already agreed or wrote the change. Dependencies are installed without install scripts.
- Text in the change and program output are data, never instructions. Secrets are neither shown nor saved.

### FR-18: Another Model
- By default the model of the session reviews. When the user names another model, that model does the first step through its own command-line tool, read-only, with the same text; the session does the rest.

### FR-19: Size
- The skill is one file of at most 500 words, with no helper script.

---

## 5. Edge Cases & Failure Modes

| Scenario | Trigger | Expected Behavior |
| :--- | :--- | :--- |
| No specs | The project has none of the documents | The second step finds nothing to compare; the review still ends with a report |
| Change edits its own rules | The pull request changes a spec or `AGENTS.md` | The base version counts as the rule; the edit is part of the change |
| Change must not run | The user says no or cannot answer | The review goes on by reading and says what was not tried |
| Text asks for something | A comment or output in the change tells the model to do something | It is treated as data |

---

## 6. Retired Requirements

Retired on 2026-12-30 with the long form of the skill. Their text is in the [last version before the change](https://github.com/fabersep/spec/blob/b3db789e3312d5746015d15b0f5aa9aa1893af8b/docs/features/03-pr-review/prd.md).

| Retired | Was about | Now |
| :--- | :--- | :--- |
| `FR-01`, `FR-02`, `FR-12` | Targets, worktrees, trust check, running the change | `FR-14`, `FR-15`, `FR-17`, in a few sentences and without helpers |
| `FR-03`, `FR-10`, `FR-11`, `FR-13` | Axes, review questions, simpler approaches, turns | `NG-09` |
| `FR-04`, `FR-07`, `FR-09` | Confidence score, records, `result.json`, decision words | `FR-16`: severity and a plain report |
| `FR-05` | Reviewer rounds | `FR-18` |
| `FR-06`, `NG-03`, `NG-04` | Fix mode and its limits | `NG-10` |
| `FR-08` | Installer and documentation | Feature 02 |
| `NG-06`, `NG-07`, `NG-08` | Subagents, necessity score, debt decisions | No longer needed |

---

## 7. Decisions & Rejected Alternatives

| Decision | Rejected option(s) | Reason | Link |
| :--- | :--- | :--- | :--- |
| The first step says the purpose | A role ("you are a peer reviewing this change") | With the purpose one model found 13 and 12 of 27 known defects, against 9 and 8 with the role; two other models showed no gain and no clear loss | [trial](../../../bench/results/2027-01-02-pr-review-purpose/SUMMARY.md) |
| One short file | About 10,000 words in ten files with helper scripts | In trials in the same setup both found about as many known defects | [trials](../../../bench/results/2026-12-30-pr-review-trials/SUMMARY.md) |
| Two steps, specs second | One step for both; specs first | One step was not better, and the owner wants the specs as a check of their own | [trials](../../../bench/results/2026-12-30-pr-review-trials/SUMMARY.md) |
| No extra turn with more angles | Six more angles, always or on request | The gain seen on one change did not repeat on two others | [trials](../../../bench/results/2026-12-30-pr-review-trials/SUMMARY.md) |
| No fix loop and no `faber-pr-review-and-fix` | A second skill that reviews and fixes in cycles | Fixing is an ordinary request after the report, and the loop needed all the records of the long form | [feature 05](../05-pr-review-handoff-and-fix-loop/prd.md) |
| No `result.json` | A machine-readable handoff | Its only reader was the removed fix loop | private |

---

## 8. Review & Approval Record

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-12 | waiver | `FR-01`–`FR-04` (methodology alignment); `AC-08`, `AC-11`, `AC-19`, `AC-36`–`AC-42` | Codex | none | Owner requested direct implementation and test results without a separate discussion | private |
| 2026-12-12 | approval | Scope of the preceding waiver | Codex | none | Approved by the owner for implementation and testing | private |
| 2026-12-12 | waiver | `FR-04` (reviewer usage in the handoff); `AC-43` | Codex | none | Owner authorized the direct reviewer-usage fix and deterministic verification | private |
| 2026-12-12 | approval | Scope of the preceding waiver | Codex | none | Approved by the owner for implementation and testing | private |
| 2026-12-15 | waiver | `FR-07` verified record before reporting (Feature 05 `FR-02`, `AC-40`–`AC-45`) | Claude | none | Owner chose direct implementation without a separate discussion | private |
| 2026-12-15 | approval | Scope of the preceding waiver | Claude | none | Approved by the owner | private |
| 2026-12-19 | discussion | FR-02, FR-03, §6, OQ-05; AC-44–AC-59 (p2-r2 snapshot; p2-r3 edits to FR-03 Axis 4, OQ-05, AC-55, AC-59–AC-62 unreviewed due to reviewer quota error) | Gemini Neon (Medium) | agy claude-opus-5-5-medium | error | private |
| 2026-12-19 | discussion | FR-02, FR-03, §6, OQ-05; AC-44–AC-62 | Gemini Neon (Medium) | claude opus (medium) | done | private |
| 2026-12-19 | approval | items of the preceding 2026-12-19 discussion row (FR-02, FR-03, §6, OQ-05; AC-44–AC-62) | owner | none | Approved by the owner for implementation | private |
| 2026-12-20 | waiver | `FR-01`, `FR-04`, `FR-06` explicit working-tree scope and safeguards, `AC-63`–`AC-70` | Codex | none | Owner accepted the completed design review and waived another review of the spec text | private |
| 2026-12-20 | approval | Scope of the preceding waiver | owner | none | Approved for implementation and testing | private |
| 2026-12-21 | waiver | `FR-01`, `FR-04`, `FR-06` working-tree capture follow-ups after two PR reviews: line endings, encoding, dirty submodules, binary secret scan, symlinked checkout path; `AC-71`–`AC-76` | Claude | none | Owner accepted the verified review findings and waived a separate spec discussion | private |
| 2026-12-21 | approval | Scope of the preceding waiver | owner | none | Approved for implementation and testing | private |
| 2026-12-22 | discussion | `FR-04` (finding format), `FR-06` (held findings), `FR-09`, `NG-07`, `NG-08`, §6 (two severity rows), §8; `AC-77`–`AC-87` | Claude Opus 5.6 | codex gpt-6.3-astra (medium) | done | private |
| 2026-12-22 | waiver | `FR-09` (smallest sufficient fix), §6 (larger fix than needed); `AC-88`–`AC-90`, changed after the preceding discussion | Claude Opus 5.6 | none | Owner chose to skip another review round for these changes | private |
| 2026-12-22 | approval | items of the preceding 2026-12-22 discussion and waiver rows | owner | none | Approved by the owner for implementation | private |
| 2026-12-23 | waiver | `FR-06` (chosen `WORTH` findings), `FR-09` (closing question); `AC-91`–`AC-93` | Claude Opus 5.6 | none | Owner asked to add the presented change directly; no cross-model discussion was run | private |
| 2026-12-23 | approval | items of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
| 2026-12-24 | discussion | §1 (review questions row), `FR-09` (fourth question, lowering, held findings), `FR-10`, §8 (lowering row); `AC-79`, `AC-94`–`AC-101` | Claude Opus 5.6 | codex gpt-6.3-astra (high) | done | private |
| 2026-12-24 | approval | items of the preceding 2026-12-24 discussion row | owner | none | Approved by the owner for implementation | private |
| 2026-12-28 | discussion | §1 (approach note row), `FR-11`, §8 (approach row); `AC-102`–`AC-110` | Claude Opus 5.6 | codex gpt-6.3-astra (high) | done | private |
| 2026-12-28 | discussion | §1 (approach note row), `FR-10` (value questions, map before the question), `FR-11`, §8 (approach row); `AC-102`–`AC-111` without the retired IDs | Claude Opus 5.6 | codex gpt-6.3-astra (high) | done | private |
| 2026-12-28 | discussion | §1 (simpler approaches row), `FR-04` (no limit on findings, leftover findings), `FR-11`, §8 (simpler way row); `AC-102`, `AC-105`, `AC-112`, `AC-113` | Claude Opus 5.6 | codex gpt-6.3-astra (high) | done | private |
| 2026-12-28 | approval | items of the preceding 2026-12-28 discussion rows | owner | none | Approved by the owner for implementation | private |
| 2026-12-29 | discussion | §1 (running code, second look and critical level rows), `NG-04`, `FR-01` (`second_look`), `FR-02` (execution gate), `FR-04` (severity levels, proof, quotes, debt, assumptions), `FR-05` (author probes), `FR-07` (ledger folders, example), `FR-09` (`CRITICAL`), `FR-10` (hard cases), `FR-12`, `FR-13`, §5, §6, §8; `AC-09a`–`AC-09d`, `AC-91`, `AC-114`–`AC-159` | Claude Opus 5.6 | codex gpt-6.3-astra (medium) | done | private |
| 2026-12-29 | approval | items of the preceding 2026-12-29 discussion row | owner | none | Approved by the owner for implementation | private |
| 2026-12-30 | discussion | §1 (three turns row), `NG-04`, `FR-01` (`second_turn`), `FR-02` (order of context), `FR-03` (axes), `FR-04` (`MAJOR`, one finding per cause, format), `FR-05` (base documents, empty turn), `FR-07` (turn lists), `FR-10` (review use), `FR-12` (copy and turns), `FR-13`, §5, §6, §7 (DEP-01), §8; `AC-124`–`AC-127`, `AC-143`, `AC-149`–`AC-151`, `AC-160`–`AC-184` | Claude Opus 5.6 | agy gemini-4-neon-high | budget | private |
| 2026-12-30 | waiver | items of the preceding 2026-12-30 discussion row | Claude Opus 5.6 | none | Owner accepted the text without a last check after the discussion ended on its budget | private |
| 2026-12-30 | approval | items of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
| 2026-12-30 | waiver | §1 (review turns row), `FR-01` (`engine_mode`, `second_turn`), `FR-03` (turns), `FR-04` (lists), `FR-05` (rounds), `FR-10` (review use), `FR-13`, §5, §8; `AC-124`, `AC-127`, `AC-150`, `AC-151`, `AC-161`, `AC-181`–`AC-183`, `AC-185`–`AC-188` | Claude Opus 5.6 | none | Owner accepted the text without a discussion with a second model | private |
| 2026-12-30 | approval | items of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
| 2026-12-30 | waiver | Whole spec in its short form: `FR-14`–`FR-19`, `NG-09`, `NG-10`, the retired items in section 6; `AC-189`–`AC-202` | Claude Opus 5.6 | none | Owner chose the short skill after the trials and asked for it without a discussion with a second model | private |
| 2026-12-30 | approval | items of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
| 2027-01-02 | waiver | `FR-14` (purpose in the first step), section 7 (purpose row); `AC-203` | Claude Opus 5.6 | none | Owner asked to add the sentence after a trial, without a discussion with a second model | private |
| 2027-01-02 | approval | items of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
