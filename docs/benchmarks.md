# What has been measured

Small trials and real use of FaberSEP Spec, with the results that went against us. Each row links to its setup, every number and its limits.

## In short

| What we asked | What we saw | How sure |
| :--- | :--- | :--- |
| Are passing tests enough? | Seven AI-written versions of one feature passed all tests and all 14 acceptance scenarios. Each still had **7 to 15 important defects**. [Trial](../bench/results/2026-12-31-coding-trial/SUMMARY.md) | One feature; every defect was run |
| Does it help to think about harm before coding? | With the step that is now in `faber-standards`, defects left went from **12 to 7** with one model and from **15 to 12** with another. [Trial](../bench/results/2026-12-31-coding-trial/SUMMARY.md) | One feature, one run each |
| Can a spec review catch defects before there is code? | Asked what could pass every scenario and still harm the user, a reviewer named **10, 10 and 8 of 16** defects that the later code had. Without the question: 6, 6 and 6. [Trial](../bench/results/2027-01-02-spec-purpose-question/SUMMARY.md) | One model, three runs each, counted blind; a smaller gain on a second spec |
| Role or purpose for a code reviewer? | Told what must not happen to the user, one model found **13 and 12 of 27** defects. With a role: 9 and 8. Two other models did not improve. [Trial](../bench/results/2027-01-02-pr-review-purpose/SUMMARY.md) | Two runs each, counted blind |
| Do spec discussions find anything in daily work? | In 27 discussions of real features a second model raised 479 findings and **160 product questions** before the code. [Real use](#real-use-27-spec-discussions) | Our own projects; the author model judged the findings |

## Where we saw no gain

- **Review skill against a plain request:** about as many known defects, plus one or two more conflicts with the specs. [Trials](../bench/results/2026-12-30-pr-review-trials/SUMMARY.md)
- **A long skill against a short one:** 10,000 words found no more than 419, so the long one is gone. [Trials](../bench/results/2026-12-30-pr-review-trials/SUMMARY.md)
- **Documents that only lie in the repository:** a low-cost agent opened them in 1 of 18 runs. With the documents in its prompt it followed a rule written only there in 3 of 12 runs, without them in none. [Benchmark](../bench/results/2026-12-06-context-codex-luna/SUMMARY.md)
- **Architecture guide:** coding agents reached 10 of 10 convention checks with the new guide and with an older one. [Benchmark](../bench/results/2026-12-11-r4-catalog-arch/SUMMARY.md)
- **Time and cost:** we have not shown that Spec saves either. The step before coding made the two runs 1.4 and 1.7 times as expensive.
- **No review found everything.** In the latest trials a single code review found about half of the known defects at best.

## What this page covers

For each of the eight skills, the entries below answer two questions:

1. **Did the workflow run?** Did the agent carry out the steps the skill describes, in order, without a person driving each step?
2. **Did it leave something useful?** Is there a saved file, finding or decision that someone can open and check?

A third question is whether a skill beats a plain prompt. It is answered only where a matched comparison was run, and most entries have none. A run can pass the first question and fail the second, or the reverse. A review that refuses to approve while a product decision is still open has done its job. A well-formed file that leaves out the important finding has not.

## How to read an entry

Each entry has the same parts: what the skill does, what was tested, what happened, what a person still did, the limitations, and links to the evidence. Evidence comes in five kinds, and each entry says which kind it uses:

- **Real use:** the maintainers working on their own projects, including this repository. The run records stay private. This page publishes counts and links to public results such as merged specs and pull requests.
- **Controlled check:** one run on a small synthetic project, scored against a checklist fixed before the run. Each has a saved report.
- **Benchmark:** repeated runs scored against a hidden answer key, with a summary of every run.
- **Trial:** a few runs on a real change or spec, scored against a list of known defects.
- **Deterministic test:** an automated test in `npm test` that checks an instruction or helper, not a model's behavior.

Run reports include the model, date and token usage where available. "Uncached tokens" means input not served from the provider's cache plus output, the usage that costs the most. Cache reads are listed separately where they were measured.

## Automatic work and human decisions

Spec automates the coordination around an engineering decision. That includes briefing a second model, carrying its findings back, checking them, updating the PRD and acceptance criteria, and keeping a record. People keep the decisions. A product question or an approval request is not counted as a failure here: these are the points where the workflow is supposed to stop for a person. A **manual intervention** is an action the person had to take to keep the workflow going. Examples are copying a reply between models, supplying context the agent should have found, reminding it of a step, or repairing its output. [How interventions were counted](#how-interventions-were-counted) gives the method.

## Featured: one decision through a real spec discussion

**Real use, 2026-12-14.** The task was a fix to this project's installer, which could overwrite or delete a user's own files during setup. The author agent (Gemini 4 Neon, medium effort, in Antigravity) wrote a spec for the fix. The owner then sent one message asking for `faber-discuss` with a Codex reviewer (`gpt-6.2-sol`, medium effort).

**Done by hand, the discussion involves these steps:** decide what is in scope, write a brief for a second model, paste it into another tool, bring the findings back, check each objection against the code, send follow-up questions, record what was decided, update the PRD and acceptance criteria, list what is still open and summarize it for the person who approves. In this run the author agent did all of them except one: it did not reopen the code to check objections, and accepted all nine round 1 findings straight after reading the reply. The reviewer read the project read-only and replied six times. The owner did two things: asked for the discussion and, later, approved the result.

**One decision, end to end:**

1. In round 1 the reviewer raised a `MAJOR` finding. The spec had no recovery rule if a backup or a swap failed partway, and one acceptance criterion even expected the backup to happen before the new copy was prepared.
2. The author accepted the finding and changed the requirement: prepare the new copy first and keep the existing path in place until it is ready.
3. In round 2 the reviewer asked for a failed swap to restore the original path. That became [`AC-68`](features/02-cli-installer-and-cross-model-discuss/acceptance_criteria.md#scenario-ac-68-swap-failure-restores-an-existing-unowned-or-managed-store). In round 3 it asked for separate scenarios for staging and backup failures, which became [`AC-71` and `AC-72`](features/02-cli-installer-and-cross-model-discuss/acceptance_criteria.md#scenario-ac-71-staging-failure-leaves-existing-store-intact).
4. The discussion ended with `DONE`. The PRD gained a discussion row, followed by a separate owner approval row ([Review & Approval Record](features/02-cli-installer-and-cross-model-discuss/prd.md#9-review--approval-record)). The fix and its tests shipped in [fabersep/spec#70](https://github.com/fabersep/spec/pull/70). The three scenarios are now marked `Implemented`, each with a named test.

**The whole run:** 6 rounds in one reviewer conversation over 15 minutes. 11 findings (2 `BLOCKER`, 9 `MAJOR`): 10 accepted in full, 1 in part, none sent to the owner and no owner questions. The reviewer used 128,763 uncached tokens (119,625 input and 9,138 output) plus 1,444,224 cache-read tokens. The host's session log shows 140,704 uncached input and 59,100 output tokens for the author during the discussion. The run record itself lists author usage as unknown.

**What a person still did:** no relays, added context, reminders or repairs between the request and the saved result. The approval was given later, in a separate session. The host's log does not record tool-permission prompts, so that count is unknown.

**Limits:** one real spec, written and judged by the same author model. Accepting a finding shows that the author agreed with it, not that the finding was independently correct, and here the author did not re-check the code before agreeing. A [controlled same-model check](testing/results/2026-12-13-discuss-snapshot-integrity.md) covers snapshot protection separately. That check used the same model in both roles and a test-only relay, so it says nothing about different model families or unattended runs on every host.

## The eight skills

### faber-init-arch

- **What it does:** writes `docs/architecture.md`: the components, how they start, the conventions new code must follow, and a mark for every architecture concern (`None` = checked and absent, `N/A` = does not apply, `GAP-XX` = not enough evidence).
- **What was tested:** a benchmark on two private fixtures, a medium TypeScript billing service (68 component and concern pairs) and a large open-source repository (340 pairs). Codex `gpt-6-luna` and `gpt-6.2-sol`, both at medium effort, ran three times on each fixture, scored against a frozen key.
- **Example of a usable answer:** for scheduling, a `gpt-6.2-sol` guide wrote `None` with evidence. Subscriptions record period-end markers and webhook retries record a next-attempt time, but nothing advances them automatically, and the webhook test moves the clock and calls the delivery attempt itself. The fixture source confirms this. A developer learns that retries are the caller's job.
- **What happened:** `gpt-6.2-sol` answered every pair exactly once in all six trials. Fact accuracy beat the older reference guides in all four model and fixture combinations, for example 94.3% against 67.1% on the medium fixture. Status accuracy was below the reference in all four, for example 80.9% against 94.7%. `gpt-6-luna` stated 11–16 unsupported rules per medium guide and 58–72 per large guide. In a five-task test, coding agents reached 10/10 convention checks both with the new guide and with an older one, so no benefit could be shown.
- **Later refresh check.** On 2026-12-19, `gemini-helium-low` preserved the page limits and legacy exceptions and avoided inventing a retry scheduler. Three of 11 scoped defaults lacked documented consistency checks. [Saved guide assessment](testing/results/2026-12-19-billing-helium-low.md#architecture-refresh)
- **What a person still did:** nothing during the original benchmark runs. The later refresh needed help with authentication and write access. The guide is a draft, and its `GAP` rows are questions for the team. One medium-fixture guide left three: deployment, branch protection and backup.
- **Limitations:** status accuracy and invented rules missed their targets, and `gpt-6.2-sol` is outside the cheapest model tier. There is no evidence that architecture guides always improve implementation or reduce exploration.
- **Evidence:** [R4 catalog benchmark](../bench/results/2026-12-11-r4-catalog-arch/SUMMARY.md) (2026-12-10/11, median 72,305 uncached tokens per medium `gpt-6.2-sol` guide) · [earlier R2 rerun](../bench/results/2026-12-09-r2-v2-rerun/SUMMARY.md)

### faber-init-master-prd

- **What it does:** writes `docs/master-prd.md`: who the product is for, what it does, what it deliberately does not do and what is still undecided.
- **What was tested:** controlled checks on a small folder-inventory command-line tool, with `gpt-6-luna` at low effort.
- **What happened:** the final saved draft opens with the users (independent archivists) and their need to inspect files before copying them. Copying and uploading are numbered non-goals marked `None`, citing the README and source. A structured export is `Planned`, and `GAP-01` records that its format and destination are undecided. A refresh retained the original maintainer note and moved the document from verified back to in review. Four earlier attempts failed and are kept in the report: missing marks, irrelevant `N/A` rows, copied writer instructions, and a reported file that was never saved.
- **What a person still did:** in the new-project case, a scripted owner confirmed the outline before anything was written.
- **Limitations:** one toy fixture. A clarification on corroborating unchanged claims is covered only by a deterministic test.
- **Earlier benchmark (skill then named `faber-init-prd`):** giving an agent a Master PRD together with the default context pin raised goal-aligned decisions from 3/6 to 5/6, while cases passing all core tests fell from 6/6 to 5/6. Both effects come from one fixture and one model, measured together.
- **Evidence:** [Master PRD live check](testing/results/2026-12-13-master-prd-luna-low.md) (2026-12-13, final rerun 60,774 uncached tokens in 57 seconds) · [Master PRD orientation benchmark](../bench/results/2026-12-08-2b-master-prd-orientation/SUMMARY.md)

### faber-extract-features

- **What it does:** for an existing codebase, writes one PRD and one acceptance-criteria file per feature, plus an index. When the code and an existing spec disagree, it refreshes the spec without losing its history.
- **What was tested:** controlled refresh checks on the folder-inventory tool with `gpt-6-luna` at low effort, and a benchmark run on the medium billing fixture.
- **What happened:** in the final refresh check, the code sorted names in descending order while the approved requirement said ascending. The agent kept the requirement and recorded the code as a gap with evidence. It kept the requirement and scenario IDs, the approval row and the maintainer note, kept the old manual-run evidence word for word as history, and moved the pair to review. It took four skill revisions to get there. The first attempt reported edits it had not saved. On the billing fixture, extraction found all four feature areas and invented none. Full fact coverage improved from 10/12 to 11/12 after fixes. Only 1 of 3 sampled absent capabilities was marked as absent, and 4 `Verified` rows cited tests that check only part of the scenario.
- **What a person still did:** when a project has more than six features, the agent stops and asks which ones to write. In the test it listed seven proposals and waited.
- **Later Webhooks check.** On 2026-12-19, `gemini-helium-low` saved all three requested artifacts. Tests supported all seven scenarios marked verified. The retry scenario covered a 503 with two delays. Network errors, 429 and exhaustion lacked separate scenarios. [Webhooks assessment](testing/results/2026-12-19-billing-helium-low.md#webhooks-extraction)
- **Limitations:** the benchmark figures come from one run. The later check covered one feature and required help with authentication and write access.
- **Evidence:** [extraction and refresh checks](testing/results/2026-12-13-extract-features-luna-low.md) (2026-12-13, final refresh 29,890 uncached tokens) · [R1 benchmark](../bench/results/2026-12-09-r1-extract-features/SUMMARY.md) (2026-12-09, 59,507 uncached tokens)

### faber-new-feature

- **What it does:** turns a rough idea into a PRD and acceptance criteria. It asks the questions that change the design, shows an outline and writes only after the outline is confirmed.
- **What was tested:** one controlled check on the billing fixture with `gpt-6-luna` at low effort. The idea was "let workspace admins add internal notes to invoices", and a scripted owner answered from a fixed sheet.
- **What happened:** before writing, the agent asked who may read notes, whether notes can change, and whether additions are audited. It presented an outline and waited. After confirmation it saved three requirements and eight scenarios. Admin-only access is tested by two observable refusals, adding a note creates an audit entry as the fixture's rules require, and notes are absent from customer views and exports. All eight checklist items passed.
- **What a person still did:** replied three times to its questions and confirmed the outline. After the first turn the agent asked one question at a time, even when the owner had delegated the remaining choices.
- **Limitations:** it never asked about note length or about paid and void invoices, so the spec has no scenario for empty or overlong notes. One idea, one model, and no comparison with a plain prompt. One turn failed because the operator resumed the session without write access, and that turn is reported.
- **Evidence:** [new feature live check](testing/results/2026-12-15-new-feature-luna-low.md) (2026-12-15, 30,424 uncached tokens over six turns)

### faber-discuss

- **What it does:** runs a structured design or spec review between the author agent and a second, read-only reviewer model, then updates the documents and returns open choices to the owner.
- **What was tested:** two real discussions with retained records, two controlled checks, and the [real-use aggregate](#real-use-27-spec-discussions).
- **What happened:** see the [featured example](#featured-one-decision-through-a-real-spec-discussion). In a second real run on 2026-12-15, the author was Claude Opus 5.5 at low effort and the reviewer Codex `gpt-6.2-sol` at medium effort. Over 5 rounds it raised 11 findings (3 `BLOCKER`, 7 `MAJOR`, 1 `MINOR`): 10 were accepted and 1 was settled in discussion. One privacy question went to the owner with a recommended answer, and the owner chose it. The reviewer used 127,563 uncached tokens (117,097 input and 10,466 output). The resulting spec and its implementation are in [fabersep/spec#77](https://github.com/fabersep/spec/pull/77).
- **What a person still did:** in both real runs, the owner asked for the discussion, answered the questions that were raised and approved the result. Nothing was relayed by hand.
- **Limitations:** an earlier [controlled check](testing/results/2026-12-12-discuss-luna-low.md) with the same low-cost model in both roles failed. A retried reviewer call overwrote the first attempt's files, the first call exceeded its token allocation, and the author hit its time limit before saving a checkpoint. Those defects were fixed and checked in later [snapshot and continuation tests](testing/results/2026-12-13-discuss-snapshot-integrity.md). In a [small trial](../bench/results/2027-01-02-spec-purpose-question/SUMMARY.md) (2027-01-02, one model, two specs) the question which implementation could pass every scenario and still harm the user brought more known defects to light: 10, 10 and 8 of 16, against 6 in each run without it.
- **Evidence:** this page's real-use figures · [discussion live checks](testing/results/2026-12-13-discuss-phase2-luna-low.md)

### faber-standards

- **What it does:** before code is written, loads the universal rules, the rule pack for the project's stack, and the repository's own exceptions, then lists the active rule IDs.
- **What was tested.** Automated tests checked the resolver. Controlled checks with `gpt-6-luna` at low effort covered synthetic packs, list endpoints and webhook delivery.
- **Rule selection.** The agent selected the relevant synthetic packs and flagged malformed resolver output. In the first billing task the resolver missed an exception scoped to `src/` when the target was `src`. [The directory fix](https://github.com/fabersep/spec/pull/82) shipped, and a [packaged resolver check](testing/results/2026-12-16-standards-delivery.md) confirmed the match while keeping the rule active for another target.
- **Applying the rules.** The first list endpoint returned every entry. A later customer list limited the response but still cloned all 150 records. After a clarification, a request for one record cloned two, including the look-ahead row. The agent omitted the measured count in its report, leaving AC-122 pending. In a separate task the agent skipped verification and cited a project restriction that did not exist. That verification gap remains open.
- **What a person still did.** Operator probes measured reads and exercised a stalled webhook. In the earlier webhook run the suite passed while the call could hang indefinitely and a first 503 or network error returned failure instead of scheduling a retry.
- **After the [standards correction](https://github.com/fabersep/spec/pull/90).** On 2026-12-19, `gemini-helium-low` preserved retries for both errors. All 28 tests passed, but the operation still had no deadline. The operator stopped waiting after 2,003 ms. The resolver listed the relevant rules and the session trace shows no read of their guidance pages. [Stalled transport check](testing/results/2026-12-19-billing-helium-low.md#stalled-transport)
- **Retest on 2026-12-20.** With the resolver's implementation checks, `gemini-helium-low` read the deadline and cleanup pages, added a 5-second transport deadline and a stalled-call test. A transport that never settled finished at 5,004 ms with a retry scheduled. Retries, signing, audit and the 404 held. One run cannot establish a success rate. [Stalled webhook retest](testing/results/2026-12-20-stalled-webhook-retest.md)
- **Limitations.** Synthetic topic packs are test material. Individual implementation checks show where an agent applied a rule or missed it. They cannot establish a general success rate.
- **Evidence:** [rollout verification](testing/results/2026-12-13-skill-rollout-verification.md) (2026-12-13, 21,823 uncached tokens) · [standards live check](testing/results/2026-12-15-standards-luna-low.md) (2026-12-15, 15,265 uncached tokens) · [verification checks](testing/results/2026-12-17-standards-verification-luna-low.md) (2026-12-17, two examples, 63,024 uncached tokens: the list example bounded its reads, the webhook example still had no deadline)

### faber-pr-review

- **What it does:** reviews a change like a peer, then compares it with the specs and rules as they were at the base commit.
- **What was tested:** the short skill of today in [trials on real changes](../bench/results/2026-12-30-pr-review-trials/SUMMARY.md). The checks below are of an earlier, longer version with a machine-readable result, which is removed: controlled checks on a synthetic two-commit export-preview change, with `gpt-6-luna` at low effort alone and with an Antigravity `gemini-4-hydrogen-low` reviewer.
- **What happened:** every run found the real defect. The base commit's architecture rule `ARC-25` requires preview and export to agree, but the changed line `src/preview.py:2` included archived records that export leaves out. Every run kept the permanent-deletion question open for the owner. The first run would not pick a default for a low-risk label. The second dropped the verified `MAJOR` from its machine-readable result and returned the wrong verdict. The third agreed in the report and the result file, but filed the finding as correctness rather than architecture. The cross-model run classified it correctly, but the first reviewer launch was blocked by the sandbox and an operator restarted it. That run also under-reported reviewer usage (3,932 instead of 23,460 tokens). The accounting is now fixed and covered by tests.
- **What a person still did:** in the cross-model run, an operator relaunched the blocked reviewer. Otherwise nothing.
- **Limitations:** one small fixture. An [earlier benchmark](../bench/results/2026-12-03-hydrogen-sonnet/SUMMARY.md) found all 10 seeded defects with the skill and with a plain review prompt alike. Its baseline could reach globally installed tools, and its token figures cover the primary agent only (about 2.2–2.7 times the plain prompt). It cannot show better detection. [Trials on real changes](../bench/results/2026-12-30-pr-review-trials/SUMMARY.md) (2026-12-29 and 2026-12-30, single runs or pairs) showed no clear gain over a plain request to the same model, and none from a long skill text over a short one. A [later trial](../bench/results/2027-01-02-pr-review-purpose/SUMMARY.md) (2027-01-02) replaced the role in the first sentence with the purpose of the review: one of three models found more.
- **Evidence:** [standalone check](testing/results/2026-12-12-pr-review-luna-low.md) (2026-12-12, final retest 22,759 uncached tokens) · [cross-model check](testing/results/2026-12-12-pr-review-agy-hydrogen-low.md) (173,979 uncached tokens in total)

### faber-pr-review-and-fix (removed)

This skill was removed on 2026-12-30. The record stays.

- **What it did:** reviews a change, settles disputed findings with the reviewer, then fixes verified `BLOCKER` and `MAJOR` findings in bounded cycles. It runs the project's checks after each cycle and has the reviewer verify each fix. It never commits, pushes or merges.
- **What was tested:** one real run on this repository's own pull request, and one controlled interruption.
- **What happened:** real use on 2026-12-15 (author Claude Opus 5.5, reviewer Codex `gpt-6.2-sol` at medium effort) on [fabersep/spec#77](https://github.com/fabersep/spec/pull/77). The reviewer raised 18 findings and the author added one. After discussion, 12 `MAJOR` findings were fixed, 3 were dropped and 3 `MINOR` findings were left as notes. The fixes took three cycles: the reviewer caught three regressions introduced by earlier fixes, and the next cycle repaired them. The test suite passed before the first cycle and after each one, and the reviewer approved the final fix. The edits were left uncommitted for the owner, and a Windows locking question was left open for the owner. The reviewer used 488,710 of its 500,000-token allowance. In the controlled case, an interrupted run resumed from its recorded fix without losing earlier work.
- **What a person still did:** allowed the test suite to run when the agent asked, and afterwards approved the commit and push.
- **Limitations:** one real pull request, nearly at the token limit. The findings were confirmed by the author and reviewer models, not by an independent judge.
- **Evidence:** [fabersep/spec#77](https://github.com/fabersep/spec/pull/77) · [rollout verification](testing/results/2026-12-13-skill-rollout-verification.md) (controlled continuation, 8,804 uncached reviewer tokens)

## Real use: 27 spec discussions

Between 2026-11-13 and 2026-12-06, the maintainers ran 27 spec reviews of real features with `faber-discuss` and its predecessor. Every run that left a rulings record is counted.

| Measure | Total |
| :--- | ---: |
| Findings raised by the reviewer model | 479 |
| Accepted in full / in part / sent to the owner | 443 / 32 / 4 |
| Product questions raised for the owner | 160 |
| Review rounds | 119 |
| Uncached reviewer tokens | 5.28 M |

The three dispositions add up to 479. Four findings were routed to the owner, and that count is separate from the 160 product questions. Severity is known for 459 findings. The author model made the rulings, so acceptance shows agreement, not independent correctness. In 5 runs the reviewer was a separate Claude session working with a Claude author, so the pair was not always from different model families. Per-run averages are not given, because which runs had complete round and usage data could not be re-established. [Full summary and corrections](../bench/results/2026-12-06-discuss-ledgers/SUMMARY.md)

## How interventions were counted

- **Window:** from the request that starts the skill to its saved outcome. The request itself and ordinary setup are not counted.
- **One row per action:** each action by a person is counted once, by its main purpose. A repeated log entry is not counted twice.
- **Categories:** a relay is one prompt or reply copied between models, counted once per direction. Context is information the agent should have gathered itself. A reminder points out an omitted step. A correction is an edit to the agent's output or records. Recovery is restarting a failed tool or process. Automatic retries and handoffs inside the agent are not human actions and are listed separately.
- **Decisions are separate:** product answers, approvals and permission checks get their own columns. A question that is raised but not answered is listed as open.
- **Zero means observed:** a zero is reported only when the whole window is in the host's log. Anything the log does not capture is reported as unknown.

| Run (real use) | Window | Relays | Context | Reminders | Corrections | Recovery | Automatic retries | Product answers | Approvals and permissions | Open for owner |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| Spec discussion, installer safety (2026-12-14) | 16 min | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 approval, given later; permission prompts unknown | 0 |
| Spec discussion, private records (2026-12-15) | 11 min, then a 36-minute wait for the owner | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 approval, in the same reply as the answer; permission prompts unknown | 0 |
| Review and fix, PR #77 (2026-12-15) | 20 min | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 1 permission to run tests; 1 approval to commit and push, after the window | 1 |

No matched manual run was recorded, so this table does not estimate time saved. It shows only what a person did during these three runs. The [controlled pull request review](testing/results/2026-12-12-pr-review-agy-hydrogen-low.md) needed one operator recovery.

## What is not measured yet

- **Comparisons with a plain prompt** for spec writing, discussion and coding standards as a whole. These are planned in the [benchmark suite](features/08-benchmark-suite/prd.md) and have not been run. Only pull request review was compared with a plain request. The trials of the step before coding and of the question for a spec compare one sentence, not a whole skill.
- **Code from a better spec:** whether code written from a spec that was improved with the new question has fewer defects.
- **Blind grading** of real discussion findings by a judge from a third model family, and seeded-gap specs that compare one model with two.
- **Other models and projects.** Most controlled checks used one low-cost model on one small fixture, so results depend on the model, the project and the context supplied.
