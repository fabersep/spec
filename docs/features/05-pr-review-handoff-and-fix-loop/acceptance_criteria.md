---
id: feature.pr-review-handoff-and-fix-loop.acceptance_criteria
type: acceptance_criteria
feature: pr-review-handoff-and-fix-loop
status: in_review
last_updated: 2026-12-21
---

# PR Review Handoff & Iterative Fix Loop (`faber-pr-review-and-fix`) — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for `faber-pr-review` compact output, the `result.json` handoff file, and the `faber-pr-review-and-fix` orchestration skill using atomic **GIVEN / WHEN / THEN** scenarios.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `AC-01` | `FR-01` | Happy Path | Compact output shows only verdict, verified `BLOCKER`/`MAJOR` findings, and ledger path | `Pending` |
| `AC-02` | `FR-01` | Happy Path | Full output stays the default | `Pending` |
| `AC-03` | `FR-02` | Happy Path | Every review writes a handoff file with the versioned field set | `Pending` |
| `AC-04` | `FR-02` | Boundary | Handoff file lists only `BLOCKER`/`MAJOR` findings and counts the rest | `Pending` |
| `AC-05` | `FR-02` | Boundary | Handoff file anchors are repository-relative | `Pending` |
| `AC-06` | `FR-02` | Error Handling | Secrets are masked in the handoff file | `Pending` |
| `AC-07` | `FR-03` | Happy Path | Clean `APPROVE` exits with zero edits and zero extra calls | `Pending` |
| `AC-08` | `FR-03` | Boundary | `NEEDS_DECISION` exits without edits and lists owner questions | `Pending` |
| `AC-09` | `FR-03` | Boundary | Owner questions alongside `REQUEST_CHANGES` are reported, never edited | `Pending` |
| `AC-10` | `FR-04` | Happy Path | A disputed finding is debated on the same reviewer conversation | `Pending` |
| `AC-11` | `FR-04` | Boundary | No debate when every finding is agreed | `Pending` |
| `AC-12` | `FR-04` | Boundary | No debate in `standalone` mode | `Pending` |
| `AC-31` | `FR-04` | Boundary | A finding still disputed at the debate cap becomes an owner question | `Pending` |
| `AC-13` | `FR-04` | Boundary | Second rejection turns a finding into an owner question | `Pending` |
| `AC-14` | `FR-04` | Boundary | No edits when debate leaves nothing to fix | `Pending` |
| `AC-15` | `FR-05` | Happy Path | Loop stops after the cycle that closes all findings | `Pending` |
| `AC-16` | `FR-05` | Boundary | Loop stops on a cycle with no progress | `Pending` |
| `AC-17` | `FR-05` | Boundary | A regression is targeted next when the cycle still made progress | `Pending` |
| `AC-18` | `FR-05` | Boundary | Loop stops at the cycle cap | `Pending` |
| `AC-19` | `FR-05` | Boundary | Loop stops before a round that would exceed the budget | `Pending` |
| `AC-20` | `FR-05` | Error Handling | Fix phase refused on a merged PR | `Pending` |
| `AC-21` | `FR-05` | Error Handling | Fix phase refused when local checkout lags the PR head | `Pending` |
| `AC-22` | `FR-05` | Error Handling | Dirty working tree needs confirmation and the stash is untouched | `Pending` |
| `AC-23` | `FR-05` | Boundary | Checks are confirmed once and again only after a build/test/CI edit | `Pending` |
| `AC-32` | `FR-05` | Boundary | A newly failing check prevents a clean stop | `Pending` |
| `AC-33` | `FR-05` | Boundary | Declined checks still allow fixing | `Pending` |
| `AC-24` | `FR-06` | Error Handling | Reviewer quota failure stops cross-model work without a silent switch | `Pending` |
| `AC-25` | `FR-06` | Error Handling | Reviewer opening a new conversation is reported and recorded | `Pending` |
| `AC-26` | `FR-06` | Error Handling | Secret in the diff pauses before any external call | `Pending` |
| `AC-34` | `FR-06` | Error Handling | A malformed reviewer reply is retried once | `Pending` |
| `AC-27` | `FR-07` | Happy Path | Verification sees the fix in the same review worktree | `Pending` |
| `AC-28` | `FR-07` | Boundary | Review worktree is removed on every exit path | `Pending` |
| `AC-29` | `FR-07` | Boundary | Budget counts the review pass, debate, and verification together | `Pending` |
| `AC-30` | `FR-08` | Happy Path | New skill installs and is listed across supported tools | `Pending` |
| `AC-35` | `FR-05` | Boundary | Resume verifies a previously saved fix | `Verified` (`test_fix_state.py: AC-35`) |
| `AC-36` | `FR-05` | Error Handling | Changed working state blocks continuation | `Verified` (`test_fix_state.py: AC-36`) |
| `AC-37` | `FR-06` | Error Handling | Retry preserves the failed attempt | `Verified` (`test_fix_state.py: AC-37`) |
| `AC-38` | `FR-07` | Boundary | Retry uses the original remaining allowance | `Verified` (`test_fix_state.py: AC-38`) |
| `AC-39` | `FR-06` | Boundary | Unmeasured interrupted attempt retains its estimated charge | `Verified` (`test_fix_state.py: AC-39`, including truncated replies) |
| `AC-40` | `FR-02` | Error Handling | A handoff that omits a verified finding or adds an unknown one is refused | `Verified` (`test_pr_review_handoff.py: AC40`) |
| `AC-41` | `FR-02` | Boundary | The verified record follows the rubric and the controls keep verdict precedence | `Verified` (`test_pr_review_handoff.py: AC41`) |
| `AC-42` | `FR-01`, `FR-02` | Happy Path | Summary, both report formats and JSON share one verified set in both engines | `Verified` (`test_pr_review_handoff.py: AC42`) |
| `AC-43` | `FR-02`, `FR-05` | Boundary | A fix run keeps the initial verdict and only known finding IDs | `Verified` (`test_pr_review_handoff.py: AC43`) |
| `AC-44` | `FR-02`, `FR-03` | Error Handling | A stale, edited, unbound or unfinished handoff is not trusted | `Verified` (`test_pr_review_handoff.py: AC44`) |
| `AC-45` | `FR-02` | Error Handling | The verified record is private, masked and repository-relative | `Verified` (`test_pr_review_handoff.py: AC45`) |
| `AC-46` | `FR-02` | Boundary | A confirmed original HEAD overrides a negative draft | `Pending` |
| `AC-47` | `FR-05` | Error Handling | An unverified or changed commit target stops before edits | `Pending` |
| `AC-48` | `FR-02` | Boundary | Working-tree reviews have no commit match | `Pending` |
| `AC-49` | `FR-02` | Boundary | A review worktree cannot establish a match | `Pending` |
| `AC-50` | `FR-02` | Boundary | Unknown HEAD fails closed | `Pending` |
| `AC-51` | `FR-02` | Boundary | A contradictory working-tree record is rejected | `Pending` |
| `AC-52` | `FR-05` | Boundary | Matching changes pass the checkout check | `Pending` — `test_AC48_AC52_AC53_AC54_working_tree_target_checks_diff_and_base`, `test_feature03_AC71_line_ending_warning_allows_capture_and_AC52_pre_edit_check` |
| `AC-53` | `FR-05` | Boundary | Tracked drift stops fixes | `Pending` — `test_AC48_AC52_AC53_AC54_working_tree_target_checks_diff_and_base`, `test_AC53_moved_clean_submodule_stops_edits_even_when_ignored` |
| `AC-54` | `FR-05` | Boundary | Moving the base stops fixes | `Pending` |
| `AC-55` | `FR-05` | Boundary | New path drift stops fixes | `Pending` |
| `AC-56` | `FR-05` | Boundary | Untracked content drift stops fixes | `Pending` |
| `AC-57` | `FR-05` | Boundary | Staging changes the review input | `Pending` |
| `AC-58` | `FR-05` | Boundary | A fix to a reviewed new file is visible | `Pending` |
| `AC-59` | `FR-05` | Boundary | Unknown input prevents editing | `Pending` — `test_AC59_unsupported_input_fails_closed`, `test_feature03_AC72_unsupported_encoding_reports_recovery_and_AC59_blocks_edits` |
| `AC-60` | `FR-05` | Boundary | A strict line-ending setting does not stop the snapshot | `Pending` — `test_AC60_snapshot_tolerates_strict_line_ending_setting` |

---

## 2. BDD Authoring Rules

1. **Behavior Over Implementation:** Describe observable user, CLI, file, or agent outcomes — never internal variable or function names.
2. **Atomic Scenarios:** Each scenario verifies **one** concrete outcome.
3. **Observable Assertions:** Every `THEN` clause states a concrete, verifiable result.

---

## 3. Detailed BDD Scenarios

### Group A: Compact Output & Handoff File (`FR-01`, `FR-02`)

#### Scenario AC-01: Compact output omits non-actionable noise
- **GIVEN:** A pull request review finds one verified `MAJOR` defect, two `MINOR` suggestions, and three pre-existing debt items.
- **WHEN:** The user runs `faber-pr-review` with `output=compact`.
- **THEN:** The terminal report shows the verdict `REQUEST_CHANGES`, the one `MAJOR` finding, and the ledger path, and shows neither the `MINOR` suggestions nor the debt items.

#### Scenario AC-02: Full output remains the default
- **GIVEN:** A user runs `faber-pr-review` without an `output` option.
- **WHEN:** The review completes.
- **THEN:** The terminal report has the same eight sections as in `v0.3.0`.

#### Scenario AC-03: Every review writes a versioned handoff file
- **GIVEN:** A pull request with one verified `MAJOR` defect.
- **WHEN:** `faber-pr-review` completes in `standalone` mode with `output=full`.
- **THEN:** The ledger directory, readable only by the user, contains a `result.json` whose schema version is `1` and which holds every field listed in the PRD's handoff contract.

#### Scenario AC-04: Handoff file carries only blocking findings
- **GIVEN:** A review with one verified `MAJOR` finding, two `MINOR` findings, and three debt items.
- **WHEN:** The user opens `result.json`.
- **THEN:** The actionable findings list holds exactly the one `MAJOR` finding, the minor count is `2`, and the debt count is `3`.

#### Scenario AC-05: Handoff anchors are repository-relative
- **GIVEN:** A remote pull request reviewed from a temporary worktree.
- **WHEN:** The user opens `result.json`.
- **THEN:** Every finding anchor is a path relative to the repository root and none contains the temporary worktree path.

#### Scenario AC-06: Secrets are masked in the handoff file
- **GIVEN:** A pull request diff that contains a hardcoded API token next to a verified defect.
- **WHEN:** `faber-pr-review` writes `result.json`.
- **THEN:** The file contains the masked token and never the plaintext token.

---

#### Scenario AC-40: An omitted or invented finding cannot produce a trusted handoff
- **GIVEN:** the verified record holds `F-1` (verified `MAJOR`, confidence 92, threshold 80) and an independent `OQ-1`.
- **WHEN:** the author writes a self-consistent draft with no findings, `OQ-1` and `NEEDS_DECISION`, or a draft that adds an `F-9` the record does not hold.
- **THEN:** the writer exits `1` naming `missing F-1` or the unknown `F-9` and the verdict mismatch, no `result.json` is written, and a metadata-only draft yields `REQUEST_CHANGES` with both `F-1` and `OQ-1`.

#### Scenario AC-41: The record follows the rubric and the verdict table
- **GIVEN:** candidates with dispositions `actionable`, `unconfirmed`, `minor`, `debt`, `rejected`, `below-threshold` and `duplicate`.
- **WHEN:** a verified `MAJOR` at or above the threshold is recorded as anything but `actionable` (or rejected, debt, duplicate), a low-confidence `BLOCKER`/`security` item as anything but `unconfirmed`, or a `duplicate` points to a rejected candidate, another duplicate, or one reported less strongly than the duplicate itself would be.
- **THEN:** the record is refused; major-only, question-only, unconfirmed, uncovered, minor-only and clean records yield `REQUEST_CHANGES`, `NEEDS_DECISION`, `NEEDS_DECISION`, `NEEDS_DECISION`, `APPROVE` and `APPROVE`, with minor and debt counts taken from the record.

#### Scenario AC-42: One verified set feeds every presentation
- **GIVEN:** a recorded set and an author-written `summary.md`, in `standalone` or `cross-model` mode.
- **WHEN:** the handoff is written.
- **THEN:** `summary.md` keeps the author's text and gains exactly one generated verified block (with each finding's evidence and minimal fix), the writer prints the same block for the full and compact reports, and `check` reports the same verdict and counts.

#### Scenario AC-43: Post-fix status stays separate from the initial verdict
- **GIVEN:** a completed review with `F-1`.
- **WHEN:** the fix loop rewrites the handoff with `post_fix`.
- **THEN:** the verdict stays the initial one, a changed verdict or a `post_fix` entry for an ID that is not an actionable finding is refused, and the summary shows post-fix status apart from the verdict.

#### Scenario AC-44: A stale or unfinished handoff is not trusted
- **GIVEN:** a ledger with a written handoff.
- **WHEN:** a new run records a new set and stops before writing, the record is edited after writing, the result lacks the record binding, the record is missing, a continuation expects a different head, or a write is refused (for example a `post_fix.findings` that is not a map of `ADDRESSED`/`NOT_ADDRESSED`); and, separately, the end-of-run ledger redaction runs over a record whose evidence splits a secret-like value across lines.
- **THEN:** the earlier result is kept as `result.superseded-<time>.json`, and `check` (or the writer) exits `1` with the reason and the recovery step (write again from the record, or review again); a refused write publishes no `result.json`; the ledger redaction leaves `verified.json` and `result.json` unchanged, so `check` still accepts the handoff.

#### Scenario AC-45: The verified record keeps the ledger guarantees
- **GIVEN:** a candidate whose evidence quotes a secret and whose anchor is under the temporary worktree.
- **WHEN:** the record is saved with `--root <worktree>`.
- **THEN:** `verified.json` is `0600` in a `0700` ledger, the secret is masked, the anchor is repository-relative, and the unmasked draft inside the ledger is deleted.

#### Scenario AC-46: A confirmed original HEAD overrides a negative draft
- **GIVEN:** a dirty checkout at the reviewed commit.
- **WHEN:** the draft claims a mismatch.
- **THEN:** the handoff records a match.

### Group B: Orchestration Entry & Alignment (`FR-03`, `FR-04`)

#### Scenario AC-07: Fast-path exit on clean `APPROVE`
- **GIVEN:** A branch with no verified `BLOCKER`/`MAJOR` findings, no owner questions, and full diff coverage.
- **WHEN:** The user runs `faber-pr-review-and-fix`.
- **THEN:** The skill reports that no actionable issues were found, the working tree is unchanged, and the ledger shows exactly one review round.

#### Scenario AC-08: Safe stop on `NEEDS_DECISION`
- **GIVEN:** A review whose verdict is `NEEDS_DECISION` with owner questions `OQ-1` and `OQ-2` and no verified `BLOCKER`/`MAJOR` defect.
- **WHEN:** The user runs `faber-pr-review-and-fix`.
- **THEN:** The working tree is unchanged and the output lists `OQ-1` and `OQ-2` with their recommended defaults.

#### Scenario AC-09: Owner questions survive a `REQUEST_CHANGES` run
- **GIVEN:** A review with verdict `REQUEST_CHANGES`, one verified `MAJOR` defect, and one owner question `OQ-1`.
- **WHEN:** `faber-pr-review-and-fix` finishes its fix loop with the defect fixed.
- **THEN:** The final summary lists `OQ-1` as open and does not report the pull request as clean.

#### Scenario AC-10: A disputed finding is debated on the same reviewer conversation
- **GIVEN:** A `cross-model` run whose review reports two `MAJOR` findings, and the active agent shows on disk that one of them is a false positive.
- **WHEN:** The alignment step runs within the warm-cache window.
- **THEN:** The ledger shows a debate round sent to the same reviewer conversation as the review, carrying only the disputed finding and its disk evidence, and the settled ruling is recorded.

#### Scenario AC-11: No debate when every finding is agreed
- **GIVEN:** A `cross-model` run where the active agent confirms every verified `BLOCKER`/`MAJOR` finding on disk.
- **WHEN:** The skill moves from review to fixing.
- **THEN:** The ledger shows no debate round and the first fix cycle starts.

#### Scenario AC-12: No debate in `standalone` mode
- **GIVEN:** A `standalone` run whose review reports one verified `MAJOR` finding.
- **WHEN:** The skill moves from review to fixing.
- **THEN:** No external reviewer is called and the first fix cycle targets that finding.

#### Scenario AC-31: A finding still disputed at the debate cap becomes an owner question
- **GIVEN:** A `cross-model` run with `debate_rounds=1` where the reviewer still holds a disputed `MAJOR` finding open after that round.
- **WHEN:** The debate round ends.
- **THEN:** The finding appears in the owner question list and no file is edited for it.

#### Scenario AC-13: Second rejection becomes an owner question
- **GIVEN:** A disputed `MAJOR` finding that the reviewer still holds open after the active agent's second rejection.
- **WHEN:** The second rejection is recorded.
- **THEN:** The finding is marked `STALEMATE`, appears in the owner question list, and no file is edited for it.

#### Scenario AC-14: No edits when debate leaves nothing to fix
- **GIVEN:** A run where debate settles every `BLOCKER`/`MAJOR` finding as rejected or stalemate.
- **WHEN:** Debate ends.
- **THEN:** The skill stops, no pre-fix snapshot is taken, the working tree is unchanged, and the rulings are reported.

---

### Group C: Fix Loop (`FR-05`)

#### Scenario AC-15: Loop stops after the cycle that closes all findings
- **GIVEN:** A run with one settled `MAJOR` defect and the default cycle cap of `5`.
- **WHEN:** Cycle 1 patches the defect, the confirmed checks pass, and verification marks the finding addressed with no regression.
- **THEN:** No second cycle starts, the edits stay uncommitted, and the summary's stop reason is "clean".

#### Scenario AC-16: Loop stops on a cycle with no progress
- **GIVEN:** A run with two open `MAJOR` findings where cycle 1 addresses one finding and introduces one new `MAJOR` regression.
- **WHEN:** Verification of cycle 1 completes.
- **THEN:** No second cycle starts, the summary's stop reason is "zero progress", and the regression is listed as open.

#### Scenario AC-17: A regression is targeted next when the cycle made progress
- **GIVEN:** A run with three open `MAJOR` findings where cycle 1 addresses two and introduces one new `MAJOR` regression.
- **WHEN:** Verification of cycle 1 completes.
- **THEN:** Cycle 2 starts and its patch targets the remaining finding and the regression.

#### Scenario AC-18: Loop stops at the cycle cap
- **GIVEN:** A run with `max_fix_cycles=2` where each cycle addresses one of four open findings.
- **WHEN:** Verification of cycle 2 completes.
- **THEN:** No third cycle starts, the summary's stop reason is "cap", and the two unaddressed findings are listed.

#### Scenario AC-19: Loop stops before a round that would exceed the budget
- **GIVEN:** A run whose spent uncached tokens plus the uncached tokens of its most recent reviewer round exceed the budget.
- **WHEN:** The skill prepares that round.
- **THEN:** The round is not sent, the summary's stop reason is "budget", and the open findings are listed.

#### Scenario AC-20: Fix phase refused on a merged PR
- **GIVEN:** A remote pull request that is already merged.
- **WHEN:** The user runs `faber-pr-review-and-fix`.
- **THEN:** The review completes and writes `result.json`, no file is edited, and the output says the pull request is merged.

#### Scenario AC-21: Fix phase refused when the local checkout lags
- **GIVEN:** An open pull request whose head commit differs from the user's local `HEAD`.
- **WHEN:** The skill reaches the fix phase.
- **THEN:** No file is edited and the output explains how to check out the pull request head.

#### Scenario AC-22: Dirty working tree needs confirmation
- **GIVEN:** A local branch with uncommitted user edits.
- **WHEN:** The skill reaches the fix phase.
- **THEN:** The skill waits for explicit confirmation before editing, and the user's git stash list is the same before and after the run.

#### Scenario AC-23: Checks are confirmed once per run
- **GIVEN:** A run with three fix cycles where only cycle 2 edits a build configuration file.
- **WHEN:** The skill re-runs the local checks in each cycle.
- **THEN:** The user is asked to confirm the check command before cycle 1 and again before the checks of cycle 2, and not before cycle 3.

#### Scenario AC-32: A newly failing check prevents a clean stop
- **GIVEN:** A run where the confirmed tests pass before fix cycle 1 and one test fails after it, while verification marks every finding addressed.
- **WHEN:** Verification of cycle 1 completes.
- **THEN:** The summary does not report the stop reason "clean" and lists the failing test as an open regression.

#### Scenario AC-33: Declined checks still allow fixing
- **GIVEN:** A run with one settled `MAJOR` defect where the user declines to run local checks.
- **WHEN:** The fix phase runs.
- **THEN:** Cycle 1 patches the defect, and the summary and `result.json` show the checks as declined.

---

#### Scenario AC-35: Resume verifies a previously saved fix

- **GIVEN:** a valid ledger records a fix diff awaiting verification and the target and working tree match
- **WHEN:** the caller explicitly continues the ledger
- **THEN:** the run verifies the saved fix without reapplying it.

#### Scenario AC-36: Changed working state blocks continuation

- **GIVEN:** the target head or working tree differs from the last recorded state
- **WHEN:** the caller explicitly continues the ledger
- **THEN:** the run reports the mismatch before another edit or reviewer call.

#### Scenario AC-47: An unverified or changed commit target stops before edits
- **GIVEN:** a completed review of a commit with actionable findings.
- **WHEN:** the handoff could not confirm a match in the original checkout, or a fresh check before fixing can no longer confirm that match.
- **THEN:** the fix phase makes no edits and reports how to recover.

#### Scenario AC-48: Working-tree reviews have no commit match
- **GIVEN:** an explicit working-tree review.
- **WHEN:** the handoff is written.
- **THEN:** the match flag is false.

### Group D: Reviewer Failures, Worktree & Budget (`FR-06`, `FR-07`)

#### Scenario AC-24: Reviewer quota failure stops cross-model work
- **GIVEN:** A `cross-model` run whose external reviewer reports a quota error during a debate round.
- **WHEN:** The skill receives the error.
- **THEN:** The output names the error, no other model is called, any uncommitted edits remain, and the user is offered a `standalone` continuation or a clean exit.

#### Scenario AC-25: Reviewer opening a new conversation is reported
- **GIVEN:** A `cross-model` run where the reviewer answers a verification round in a new conversation instead of the requested one.
- **WHEN:** The round completes.
- **THEN:** The output shows the old and the new conversation ID, the same round is sent again with a compact summary in the new conversation, and the ledger records the new ID.

#### Scenario AC-34: A malformed reviewer reply is retried once
- **GIVEN:** A `cross-model` run whose reviewer answers a debate round with neither findings nor a verdict.
- **WHEN:** The skill reads the reply.
- **THEN:** The skill sends the round once more with a format reminder, and the ledger shows two attempts for that round.

#### Scenario AC-26: Secret in the diff pauses before any external call
- **GIVEN:** A `cross-model` run on a pull request diff that contains a hardcoded API token.
- **WHEN:** The skill prepares the first reviewer round.
- **THEN:** No external reviewer is called until the user confirms the secret warning.

#### Scenario AC-27: Verification sees the fix in the same review worktree
- **GIVEN:** A `cross-model` run on a remote pull request in fix cycle 2.
- **WHEN:** The verification round is sent.
- **THEN:** The reviewer works in the same review worktree as the review round, and that worktree contains the fixes of cycles 1 and 2 and no other user edits.

#### Scenario AC-28: Review worktree is removed on every exit path
- **GIVEN:** A run on a remote pull request that the user interrupts during fix cycle 1.
- **WHEN:** The skill stops.
- **THEN:** The temporary review worktree and its temporary ref no longer exist, or the output names the exact leftover.

#### Scenario AC-29: Budget counts all phases together
- **GIVEN:** A run with `budget=100000` whose review round spent 60000 uncached tokens and one debate round spent 30000.
- **WHEN:** The skill prepares the first verification round.
- **THEN:** The round is not sent and the summary reports 90000 tokens spent against the 100000 budget.


#### Scenario AC-37: Retry preserves the failed attempt

- **GIVEN:** a saved reviewer attempt times out or returns an unusable reply
- **WHEN:** the run retries the same review or verification step
- **THEN:** the retry uses a new tag and the original artifacts remain intact.

#### Scenario AC-38: Retry uses the original remaining allowance

- **GIVEN:** a previous reviewer attempt already consumed part of the budget
- **WHEN:** the run evaluates a retry
- **THEN:** the launch decision counts the previous attempt against the saved allowance.

#### Scenario AC-39: Unmeasured interrupted attempt retains its estimated charge

- **GIVEN:** an interrupted attempt has no measured usage but has a saved estimate
- **WHEN:** the run evaluates a retry
- **THEN:** the remaining allowance check reserves that estimate and reports usage as unknown.

---

### Group E: Packaging (`FR-08`)

#### Scenario AC-30: Multi-agent installation and status reporting
- **GIVEN:** A developer machine with the supported AI coding tools installed.
- **WHEN:** The developer runs `faber-spec init --yes` and then `faber-spec status`.
- **THEN:** `faber-pr-review-and-fix` is installed next to the other `faber-*` skills, is listed by `faber-spec status`, and adds no always-on global rule.

### Explicit working-tree reviews and checkout checks

#### Scenario AC-49: A review worktree cannot establish a match
- **GIVEN:** only the temporary worktree is at the reviewed commit.
- **WHEN:** a rewrite claims a match.
- **THEN:** the flag is false.

#### Scenario AC-50: Unknown HEAD fails closed
- **GIVEN:** no readable original checkout.
- **WHEN:** the handoff is written.
- **THEN:** the flag is false.

#### Scenario AC-51: A contradictory working-tree record is rejected
- **GIVEN:** a working-tree record with a commit as its head.
- **WHEN:** it is saved or loaded.
- **THEN:** validation rejects the record even with a fingerprint.

#### Scenario AC-52: Matching changes pass the checkout check
- **GIVEN:** a working-tree handoff and unchanged input.
- **WHEN:** the pre-edit check runs.
- **THEN:** the checkout check succeeds.

#### Scenario AC-53: Tracked drift stops fixes
- **GIVEN:** a working-tree handoff.
- **WHEN:** tracked content changes.
- **THEN:** the pre-edit check refuses the edit.

#### Scenario AC-54: Moving the base stops fixes
- **GIVEN:** a working-tree handoff.
- **WHEN:** HEAD moves to a new commit with identical files.
- **THEN:** the check requires a new review.

#### Scenario AC-55: New path drift stops fixes
- **GIVEN:** a working-tree handoff.
- **WHEN:** a non-ignored file is added or removed.
- **THEN:** the original capture no longer passes the check.

#### Scenario AC-56: Untracked content drift stops fixes
- **GIVEN:** a reviewed new file.
- **WHEN:** its contents or executable bit changes.
- **THEN:** the check refuses the edit.

#### Scenario AC-57: Staging changes the review input
- **GIVEN:** a reviewed untracked file.
- **WHEN:** it becomes a staged addition.
- **THEN:** the check requires a new review.

#### Scenario AC-58: A fix to a reviewed new file is visible
- **GIVEN:** a reviewed untracked file and an unrelated scratch file.
- **WHEN:** a confirmed fix edits the reviewed file.
- **THEN:** verification shows only the fix relative to the original contents.

#### Scenario AC-59: Unknown input prevents editing
- **GIVEN:** a reviewed working tree.
- **WHEN:** a path cannot be captured safely.
- **THEN:** the pre-edit check stops with recovery guidance.

#### Scenario AC-60: A strict line-ending setting does not stop the snapshot
- **GIVEN:** Git configured to reject irreversible line-ending conversion and a new file with LF line endings.
- **WHEN:** the pre-fix snapshot copies the working tree into a temporary index.
- **THEN:** the snapshot tree includes the file, and the real index and Git configuration stay unchanged.
