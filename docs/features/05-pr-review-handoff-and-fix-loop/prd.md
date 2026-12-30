---
id: feature.pr-review-handoff-and-fix-loop.prd
type: prd
feature: pr-review-handoff-and-fix-loop
status: deprecated
last_updated: 2026-12-30
---

# PR Review Handoff & Iterative Fix Loop (`faber-pr-review-and-fix`) — Product Requirements Document (PRD)

> **Retired on 2026-12-30.** The `faber-pr-review-and-fix` skill, the `result.json` handoff and compact output are removed. Every requirement and scenario below is `Deprecated` and kept as history. A review ends with the question what to fix; see [feature 03](../03-pr-review/prd.md).

> **Purpose:** Defines the intended behavior, functional requirements (`FR-01`–`FR-09`), boundaries, and edge cases for adding a compact output mode and machine-readable handoff file to `faber-pr-review`, plus a dedicated orchestration skill (`faber-pr-review-and-fix`) that chains review, optional cross-model finding alignment, and bounded iterative fixing (**WHAT** and **WHY**). Verification scenarios live in `acceptance_criteria.md`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **`faber-pr-review` Compact Output Mode (`output=compact`)** | `v0.4.0` | `P0 (Must Have)` | Developer / Orchestration skill needing only actionable defects | `Planned` |
| **Machine-Readable Handoff File (`result.json`)** | `v0.4.0` | `P0 (Must Have)` | Downstream skills or local scripts reading review results | `Planned` |
| **Orchestration Skill (`faber-pr-review-and-fix`) with Fast-Path Exit** | `v0.4.0` | `P0 (Must Have)` | Developer wanting end-to-end review + fix only when issues exist | `Planned` |
| **Bounded Cross-Model Alignment Before Fixing (`debate_rounds`)** | `v0.4.0` | `P1 (Should Have)` | Developer using two models to settle disputed PR findings before editing | `Planned` |
| **Bounded Iterative Surgical Fix & Verify Cycles (`max_fix_cycles`)** | `v0.4.0` | `P0 (Must Have)` | Developer resolving multiple `BLOCKER`/`MAJOR` defects cleanly | `Planned` |
| **Shared Worktree, Ledger & Runner Extensions** | `v0.4.0` | `P0 (Must Have)` | The orchestration skill and the shared `faber-discuss` runner/logger | `Planned` |
| **Multi-Agent Packaging & Per-Skill Reference Docs** | `v0.4.0` | `P0 (Must Have)` | Developer running `faber-spec init` across supported AI tools | `Planned` |
| **Finding Decisions in Report & Handoff, One-Question `WORTH` Batch** | Next release | `P1 (Should Have)` | Developer wanting small useful fixes without extra review rounds | `Implemented` |

---

## 2. Problem Statement & Value

### 2.1 Problem
`faber-pr-review` is intentionally bounded to a single review pass (plus at most one short verification pass in `fix` mode) and always prints a full eight-section Markdown report including non-blocking `Existing Debt` and verbose prose. When a developer wants a two-model workflow where a reviewer inspects a PR, both models briefly align on disputed findings (as in `faber-discuss`), and the primary coding agent iterates until verified `BLOCKER`/`MAJOR` issues are resolved — or wants a downstream tool to consume only the actionable defects without noise — two gaps exist:
1. `faber-pr-review` has no compact/actionable-only output setting and no structured handoff file for another tool to consume cleanly.
2. There is no separate orchestration skill that chains a review into a bounded align-and-fix loop while exiting immediately with zero extra cost when the PR is already clean.

### 2.2 Expected Outcome
`faber-pr-review` remains fast, deterministic, and unchanged in its core `1+1` guarantee, while gaining an optional `output=compact` mode and a secret-redacted `result.json` handoff file in its ledger directory. A new sibling skill, `faber-pr-review-and-fix`, performs the same review steps, stops immediately when the verdict is `APPROVE`, escalates owner questions when the verdict is `NEEDS_DECISION`, and runs a strictly bounded alignment + surgical fix + verification loop only when verified `BLOCKER` or `MAJOR` issues require code changes.

---

## 3. Explicit Non-Goals

- **NG-01 (No Change to `faber-pr-review` Core `1+1` Cap):** `faber-pr-review` itself never runs multi-round debate loops or more than 2 passes (its turns are part of the first pass, feature 03 `FR-13`); its existing `action=fix` mode stays backwards-compatible. Multi-round alignment and iterative fix cycles live exclusively in `faber-pr-review-and-fix`.
- **NG-02 (No Automatic Commit, Push, Merge, or Release):** Neither skill ever commits, pushes, merges pull requests, or triggers deployments automatically.
- **NG-03 (No Auto-Fixing `MINOR`, `Existing Debt`, or `OQ-n`):** Only settled, disk-verified technical `BLOCKER` and `MAJOR` findings trigger code edits. The exceptions are `WORTH` findings the user explicitly chose: in the batch of `faber-pr-review-and-fix` (`FR-09`) or in the closing question of `faber-pr-review` (feature 03 `FR-09`).
- **NG-04 (No Unbounded Token Burn or Infinite Loops):** Although round defaults are generous (`5` for debate and `5` for fix cycles, user-configurable) because warm prompt caches make follow-up rounds cheap, every run enforces one shared uncached token `budget` (default `500000`) covering the review pass, debate, and verification, automatic `STALEMATE` escalation after a second `REJECT` on the same finding, and an automatic zero-progress stop.
- **NG-05 (No Unconfirmed Execution of Untrusted Tests or Scripts):** Test, lint and build commands in the user's working tree always require explicit user confirmation. During the review, code runs only in a throwaway copy, and without a question only for a trusted change (feature 03 `FR-12`).
- **NG-06 (No Skill-Calls-Skill Dependency):** The orchestration skill does not rely on a host feature for one skill to invoke another; it performs the review steps itself so it behaves the same in every supported AI tool.

---

## 4. Functional Requirements

### FR-01: Compact Output Mode in `faber-pr-review` (`output=full|compact`)
- `faber-pr-review` accepts an optional `output` setting with values `full` (default, existing behavior) and `compact`.
- When `output=compact` is selected, the terminal report includes **only**:
  1. Final verdict (`APPROVE` | `REQUEST_CHANGES` | `NEEDS_DECISION`),
  2. Verified actionable `BLOCKER` and `MAJOR` findings (ID, severity, axis, confidence, anchor, evidence, minimal proposed fix),
  3. Unconfirmed `BLOCKER`/`security` items (if any),
  4. Numbered owner questions (`OQ-n`, if any), in the shared summary form (feature 02 `FR-08`),
  5. Uncovered/truncated source files warning (if any),
  6. Ledger path (and token/model summary in `cross-model` mode),
  7. Post-fix working-tree status, reported separately from the PR verdict (when `action=fix`),
  8. One line per `WORTH` finding (ID, anchor, reason) and the number of `SKIP` findings (if any),
  9. One line per finding whose severity was lowered (ID, original and final severity, decision, reason), including lowered `SKIP` findings,
  10. The closing question of a `faber-pr-review` run with `action=review` (feature 03 `FR-09`).
  11. What was built and run or why not, the entry points and failure cases left untried, and which of the review turns were done (feature 03 `FR-12`, `FR-13`), in a few lines.
  12. When the author did the third turn in place of the reviewer: that the severities are the author's own, and one line with the reason for every finding of the reviewer that the author rated `MINOR` or dropped (feature 03 `FR-13`).
- Each finding in item 2 also shows its decision, reason and proof (feature 03 `FR-09`, `FR-04`).
- Item 12 is never left out: it is also part of every exit report and final summary of `faber-pr-review-and-fix`, including after `APPROVE` and when nothing is left to fix.
- `output=compact` omits `Existing Debt`, the details of `MINOR` findings beyond items 8, 9 and 12, and verbose narrative prose from the terminal report while still recording the full details in the ledger directory.

### FR-02: Secret-Redacted Machine-Readable Handoff File (`result.json`)
- Every `faber-pr-review` run (both engine modes, both output modes, both `review` and `fix` actions) writes a secret-redacted `result.json` inside its `0700`-permission ledger directory alongside `summary.md`.
- **Versioning:** `schema_version` is an integer starting at `1`. Adding optional fields keeps the version; removing, renaming, or changing the meaning of a field increments it. Consumers reject a higher version than they understand.
- **Fields** (all present; `null` when not applicable):

| Field | Type | Meaning |
| :--- | :--- | :--- |
| `schema_version` | integer | Contract version (`1`). |
| `target` | string | PR identifier, branch, or `working-tree`. |
| `base_sha` / `head_sha` | string \| null | Pinned commits (`null` for `working-tree` head). |
| `pr_state` | `open` \| `closed` \| `merged` \| `local` | State of the reviewed target. |
| `head_matches_local` | boolean | Whether Git confirmed at write time that the original user checkout's `HEAD` equals the pinned reviewed commit. |
| `action` | `review` \| `fix` | Action of the run that wrote the file. |
| `engine_mode` | `standalone` \| `cross-model` | Review engine, chosen as in feature 03 `FR-01`. |
| `reviewer_cli` / `reviewer_model` | string \| null | External reviewer (`cross-model` only). |
| `reviewer_conversation_id` | string \| null | Reviewer session to resume (`cross-model` only). |
| `last_round_timestamp` | ISO-8601 string \| null | End time of the last reviewer round, for warm-cache decisions. |
| `uncached_tokens` | integer | Uncached tokens spent by this run. |
| `verdict` | `APPROVE` \| `REQUEST_CHANGES` \| `NEEDS_DECISION` | PR verdict per the `faber-pr-review` verdict table. |
| `actionable_findings` | array | Verified `BLOCKER` and `MAJOR` findings only, each with `id`, `severity`, `axis`, `confidence`, `anchor` (repository-relative `path:line`, never a temporary worktree path), `evidence`, `proposed_fix`. |
| `minor_count` / `existing_debt_count` | integer | Counts of findings recorded only in the ledger. |
| `unconfirmed_critical` | array | Low-confidence `BLOCKER` or `security` items. |
| `owner_questions` | array | `OQ-n` items with plain-language text and recommended default. |
| `uncovered_files` | array | Truncated or uncovered repository-relative source paths. |
| `checks_status` | string | `not-run`, `passed`, `failed`, or `declined`. |
| `post_fix` | object \| null | For `action=fix`: per-finding `ADDRESSED`/`NOT_ADDRESSED`, checks before/after. |
| `ledger_path` | string | Ledger directory. |

- All known secret patterns are masked in `result.json` before the run finishes, matching the redaction guarantee of `summary.md`.
- **Optional field (schema version 1):** `verified_record_sha256` (string) binds the file to the verified record it was derived from. Readers of version 1 that do not know it keep working; this writer always sets it and `check` requires it.
- **Optional decision fields (schema version 1):** the handoff may carry one separate top-level list of decisions, with the ID, original severity, final severity, decision and reason of every decided finding, plus the full finding details for each `WORTH` finding, and the number of `SKIP` findings. The entries of `actionable_findings` and all other existing fields keep exactly their present shape, because existing readers compare them field by field. `minor_count` still counts all verified `MINOR` findings. Readers that do not know these fields keep working.
- **Decisions in the verified record:** the record keeps the original severity, final severity, decision and reason of each decided finding, and the handoff derives its decision fields from it. It also keeps the problem family of each decided finding (feature 03 `FR-10`) and the skill version used (feature 02 `FR-06`); both stay in the record and are not part of the handoff, so existing readers see no change. A new record is refused, naming the finding, when a decision, reason or family is missing, when the decision contradicts the final severity, when the quote, proof or existing-debt rules of feature 03 `FR-04` are broken, or when a severity was lowered without the agreement of the reviewer or the owner (feature 03 `FR-09`). A record saved before decisions existed stays readable, and its decisions are shown as not recorded. A record that has decisions but is older than `CRITICAL` is shown as it was saved (feature 03 `FR-09`).
- **Verified record (`<ledger>/verified.json`):** right after disk verification and before any report, the review saves the verified set with `review_result.py record`: the pinned `target`, `base_sha`, `head_sha` (or a `diff_fingerprint` for `working-tree`), the confidence threshold, every candidate with its `disposition` (`actionable`, `unconfirmed`, `minor`, `debt`, `rejected`, `below-threshold`, `duplicate`), the `OQ-n` items and the uncovered files. The record is refused when a disposition contradicts the confidence rubric (for example a verified `MAJOR` at or above the threshold recorded as `minor`), or when a `duplicate` points to a rejected candidate, another duplicate, or one reported less strongly than the duplicate itself would be. Raw reviewer suggestions are never recorded as verified. The record is `0600`, masked and repository-relative like `result.json`, and both files are saved already masked the way the end-of-run ledger redaction masks raw text, so that redaction leaves them unchanged.
- **Derived, never retyped:** `actionable_findings`, `unconfirmed_critical`, `minor_count`, `existing_debt_count`, `owner_questions`, `uncovered_files` and `verdict` come from the record. Any of them a draft supplies must match exactly; a missing or extra finding ID is named and nothing is written. The writer adds one generated verified block (with each finding's evidence and minimal fix) to `summary.md` and prints it, so the full and compact reports copy the same set. `result.json` is written last, so a refused write leaves no new handoff.
- **No stale stand-in:** saving a new record keeps any earlier `result.json` as `result.superseded-<time>.json`. `check` re-reads the record next to the handoff and refuses a missing handoff, a missing or changed record, a result without the binding, or (with `--head`) a different reviewed head, and names the recovery step.
- **Limit:** agreement with the record cannot reveal a defect that was never found or never recorded at verification.
- **Target consistency:** When saving or loading a verified record, require an explicit null head, pinned base and fingerprint of the Feature 03 capture for `working-tree`. Commit targets require a head. A checkpoint may store the local HEAD separately. A fix check must match the requested target kind.
- **Local head at write time:** for every initial handoff and post-fix rewrite, derive `head_matches_local` from Git in the explicitly identified original user checkout. A temporary review worktree and the command's current directory are never fallback sources. A missing or unreadable checkout, unresolved `HEAD`, different commit, or review without a head commit produces `false`. A contradictory draft value has no effect. Uncommitted changes do not affect commit equality.

### FR-03: Orchestration Skill (`faber-pr-review-and-fix`) — Invocation, Review Pass & Fast-Path Exit
- Starts only when the user explicitly asks for `faber-pr-review-and-fix` or `/faber-pr-review-and-fix` (never unprompted).
- Prints a one-line confirmation of resolved target, pinned commits, and options (`engine_mode`, `debate_rounds`, `max_fix_cycles`, `confidence`, `cli`/`model`/`budget`) before starting.
- Performs the `faber-pr-review` review steps itself (same agent, read-only, `output=compact`) by following that skill's procedure, including the probes and the review turns in one conversation, without the second turn unless `second_turn=on` (feature 03 `FR-12`, `FR-13`), writing into the orchestrator's single ledger directory and producing `result.json` there (`NG-06`); the review pass counts against the orchestrator's `budget`.
- Reads the handoff with `review_result.py check <ledger>/result.json --head <pinned head>` (no `--head` for a `working-tree` target) before branching; an invalid, stale or unfinished handoff stops the run with the reason and no fix phase. A continuation saved at stage `review` resumes the review and runs this check once the handoff is written.
- Branches deterministically on `verdict`:
  - **`APPROVE`:** Confirms concisely that no actionable issues were found and makes zero additional model calls. Without `WORTH` findings it exits immediately with zero edits; with them it makes the offer in `FR-09`, and only an accepted batch edits files.
  - **`NEEDS_DECISION`:** Exits without editing code and presents only the numbered `OQ-n` owner questions, unconfirmed `BLOCKER`/`security` items, uncovered files, the decision lines of `FR-01` (items 8 and 9), and what was run and by whom (items 11 and 12).
  - **`REQUEST_CHANGES`:** Proceeds to `FR-04` and `FR-05` using only the verified `BLOCKER` and `MAJOR` findings. Any `OQ-n`, unconfirmed critical items, and uncovered files in the same result are never edited and are always carried into the final report.

### FR-04: Warm-Cache Cross-Model Alignment Before Fixing (`debate_rounds`)
- Applies only when `engine_mode=cross-model`, `verdict` is `REQUEST_CHANGES`, and `debate_rounds > 0` (default `5` in `cross-model`, `0` in `standalone`; user-configurable; bounded by the remaining shared `budget`).
- Reuses the shared `faber-discuss` runner, ruling logger, and ruling/stalemate protocol, resuming the reviewer conversation from `result.json` in the same orchestrator-owned review worktree (`FR-07`) while within the 7-minute warm prompt-cache window; it switches to a compact cold packet (settled and open finding IDs plus needed excerpts) only when the cache has expired and prior input exceeded 30K tokens.
- If the active agent agrees with every verified `BLOCKER`/`MAJOR` finding after checking files on disk, debate is skipped (`0` rounds).
- If the active agent disputes any finding, it sends only the disputed finding IDs, rulings, and disk evidence for up to `debate_rounds` rounds. Debate replies end with `CONTINUE` or `DONE`.
- Each disputed finding is settled as `ACCEPT` (will be fixed), `REJECT` (agreed false positive, dropped and logged), `PARTIAL` (adjusted minimal fix), or `OWNER` / `STALEMATE` (any finding still open after the author's second `REJECT` becomes `STALEMATE`, moves to `OQ-n`, and is never auto-fixed).
- **Agreed lower severity:** when the author shows that a finding is true but only `MINOR` and the reviewer agrees, the finding is settled as `PARTIAL`, leaves the fix list and gets `WORTH` or `SKIP` (a security finding gets `SKIP` only with separate, explicit agreement to skip it). This is the only way to lower a `BLOCKER` or security finding without the owner. The initial verdict does not change.
- **Final decisions after debate:** the verified record and the initial handoff stay as they were written. The final severity, decision and reason of each finding changed by debate or by an owner answer are saved separately in the ledger, with the owner questions they close. The fix list, the `WORTH` offer, the final summary and every continuation use the latest saved decision, and otherwise the one in the verified record.
- Any disputed finding still unresolved when `debate_rounds` is reached, when `debate_rounds=0`, or when the `budget` runs out becomes `OQ-n` and is never auto-fixed. If the `budget` runs out during debate, the skill stops before the fix loop.
- In `standalone` mode there is no second model: the active agent's disk verification (as in `faber-pr-review`) drops false positives, and every remaining verified `BLOCKER`/`MAJOR` finding goes to the fix loop without debate, except a finding whose severity waits for the owner as an `OQ-n` (feature 03 `FR-09`), which is not edited in this run.
- If no settled `BLOCKER`/`MAJOR` finding remains after debate, the skill skips the fix loop without a snapshot or edits and reports the outcome plus any `OQ-n`; `WORTH` findings are then offered when `FR-09` allows it.
- **Severity disputes:** a contested severity is settled in this debate, never in a separate extra round. With no debate rounds it goes to the owner.

### FR-05: Budget- & Progress-Bounded Iterative Surgical Fix Loop (`max_fix_cycles`)
- Enforces the same pre-fix safety gates as `faber-pr-review`: refuses closed/merged PRs, stops for explicit confirmation on a dirty working tree (and before touching any file with pre-existing uncommitted edits), and takes a non-destructive pre-fix snapshot that never alters the user's git stash. A strict line-ending setting does not stop the snapshot, and the repository's Git configuration stays unchanged. For commit targets, the orchestrated fix requires a positive handoff flag and a fresh check that the original checkout is still at the reviewed commit before edits. For an explicit working-tree target, recheck the pinned base and fingerprint before the first edit. Include fixes to reviewed files that began untracked in both cycle and cumulative diffs against the pre-fix snapshot. Exclude unrelated changes and the ledger. If the applicable check fails or cannot be completed, stop without editing and explain how to recover. The working-tree pre-edit check uses the same capture rules and diagnostics as the review. Continuations with recorded edits use the saved baseline and fix-diff checks below.
- Local checks are confirmed once per run with the exact command shown; confirmation is asked again only if a fix edits test, build, or CI configuration. If the user declines, `checks_status` is `declined` and fixing continues without checks.
- Check results are part of each verification: a check that passes before the fix and fails after it counts as an open regression.
- In each fix cycle `k` (default `max_fix_cycles=5`, user-configurable, sharing the run's `budget`):
  1. Applies minimal surgical edits in the user's working tree strictly for the open settled technical `BLOCKER`/`MAJOR` findings (original findings plus regressions found in earlier cycles).
  2. Re-runs the confirmed local checks and records before/after results.
  3. Verifies the fix: in `cross-model` mode the orchestrator syncs its review worktree (`FR-07`), resumes the same reviewer conversation, and sends only cycle `k`'s incremental fix diff with the open finding IDs (the cumulative fix diff after a cold restart); verify replies end with `APPROVE`, `REQUEST_CHANGES`, or `NEEDS_DECISION`. In `standalone` mode the active agent re-reads the fix diff itself.
  4. Marks each open finding `ADDRESSED` or `NOT_ADDRESSED` and records any new `BLOCKER`/`MAJOR` regression as a new open finding.
- **Progress** in a cycle means the number of open settled `BLOCKER`/`MAJOR` findings (original plus regressions) is strictly lower than before the cycle.
- Stops immediately when **any** stop condition is met:
  1. **Clean:** zero open `BLOCKER`/`MAJOR` findings remain and no newly failing check exists, OR
  2. **Zero progress:** a cycle makes no progress (including a cycle that fixes one finding and introduces one regression), OR
  3. **Cap:** `max_fix_cycles` is reached, OR
  4. **Budget:** the pre-round budget check (`FR-07`) fails.
- A verification that raises a new `OQ-n` or unconfirmed critical item adds it to the final report; the summary then never reports the pull request as clean, whatever the stop reason.
- Reports remaining `NOT_ADDRESSED` items and regressions honestly, leaves all edits uncommitted in the working tree, and outputs a compact final summary (initial verdict, stop reason, per-cycle progress, checks before/after, remaining open items, `OQ-n`, unconfirmed items, uncovered files, token totals, and ledger path).

- An explicit continuation accepts the original ledger. Check that the target, pinned head, original pre-fix baseline, last recorded fix diff and current working tree still match the saved state before any reviewer call or edit. Keep the original budget, caps, cycle progress and valid check approvals. Recreate an owned review worktree when needed. For a verified recorded edit awaiting review, resume at verification without reapplying the edit.
- Before yielding, record the current stage, target and head, baseline and recorded diff references, cycle and attempt progress, open finding IDs, check approval and results, reviewer session and remaining limits. If interruption or external edits leave an ambiguous state, report the mismatch and preserve the working tree. Require a new reviewed baseline before further changes. Preserve the existing cleanup rules for owned review worktrees.
- **Later findings and comments:** in both engine modes a regression found by a verification gets a recorded decision and family by the shared rule (feature 03 `FR-09`) before it is fixed. At the end of the run, and not after its first review, the completeness check (feature 02 `FR-06`) runs, so a comment made during the fixes or the `WORTH` question also has a result.

### FR-06: Reviewer Failure & Secret Handling
- These rules cover the first turn of the review and every debate and verification round. When a later turn of the review fails, feature 03 `FR-13` applies: no retry, no new conversation, and the author finishes the review.
- Before the first external reviewer call in `cross-model` mode, the skill scans the outgoing packet for secrets; if any is found it masks it and waits for explicit user confirmation before sending.
- When the external reviewer fails on quota or authentication, the skill stops the cross-model part immediately, reports the exact failure, keeps any uncommitted edits, and offers a `standalone` continuation or a clean exit; it never switches model silently.
- When a reviewer round times out or returns no findings and no verdict, the skill retries once with an explicit format reminder and a new unused attempt tag. A second failure is handled as above. Preserve the prior attempt artifacts. Record measured usage from every attempt against the shared budget. If usage is unavailable after an interrupted launch, disclose it and use the saved estimate when checking whether a retry fits. If no usable estimate exists, stop before another call.
- When the reviewer opens a new conversation instead of resuming the requested one, the skill tells the user (old and new ID, history lost), discards that reply, sends the compact cold packet under a new unused attempt tag in the new conversation, and records the new conversation ID in the ledger.

### FR-07: Shared Worktree, Ledger & Runner Extensions
- **Worktree ownership:** for PR and branch targets, `faber-pr-review-and-fix` creates and owns one temporary review worktree at the pinned PR head for the whole run. `faber-pr-review` accepts an optional caller-owned worktree and, when given one, skips its own worktree cleanup. Before each verification, the orchestrator resets its worktree to the pinned head and applies the cumulative fix diff (files created by the fix included, pre-existing untracked files excluded). The orchestrator removes the worktree and any temporary ref on every exit path (finish, refusal, error, interrupt) and reports leftovers if cleanup fails. For a `working-tree` target there is no review worktree and verification reads the working tree in place.
- **One ledger:** review, debate, and verification rounds share one `0700` ledger directory (default under `${FABER_USER_HOME:-~}/.faber/reviews/`, one folder per run, owned by one run at a time as in feature 03 `FR-07`, also for fix edits, debate and verification rounds and checkpoints), so token accounting and cache-gap detection see every round. Round tags are `p1-r<n>` (the review and its turns), `p2-r<n>` (debate), `p3-r<n>` (fix verification).
- **Budget accounting:** before every reviewer round, the skill adds the uncached tokens spent so far across all phases to the uncached tokens of the most recent reviewer round (for the first debate or verification round, the review round); if the sum exceeds `budget`, the round is not sent and the run stops with reason `budget`. The second and third turn of the review are the exception: when one does not fit, the author finishes the review and its handoff (feature 03 `FR-13`), and the check applies again to the next debate or verification round. After a pause longer than the cache is known to last, the check counts the whole conversation again.
- **Runner/logger extensions:** the shared logger accepts a run phase for this skill and a `zero-progress` end reason; every saved prompt, reply, ruling log, and generated transcript is secret-redacted before the run ends.

- Keep reviewer attempt numbering separate from the fix cycle number. Reserve each tag before launch so interruption cannot reuse an earlier tag or overwrite its prompt, reply or usage record. A retry does not start a new fix cycle.

### FR-08: Multi-Agent Packaging, Installer & Documentation Sync
- Ships under `skills/faber-pr-review-and-fix/` with `SKILL.md` and dual path resolution (`../..` and `~/.faber/spec/` fallback).
- Installs automatically via `faber-spec init` across Antigravity, Claude Code / Desktop, OpenAI Codex, and Cursor, and is listed by `faber-spec status`.
- Updates both plugin manifests (`plugin.json`, `.claude-plugin/plugin.json`), `docs/skills/faber-pr-review.md`, a new `docs/skills/faber-pr-review-and-fix.md`, `README.md`, `docs/guide.md`, `docs/master-prd.md`, `docs/architecture.md`, `docs/features/README.md`, and automated test suites (`npm test`, Node and Python).
- Adds zero idle token overhead when not invoked.

### FR-09: One-Question `WORTH` Batch
- **When:** `faber-pr-review-and-fix` offers the `WORTH` findings once, at the end of a run that returned `APPROVE`, had no settled `BLOCKER`/`MAJOR` finding left to fix after debate, or ended its fix loop as clean. A stop on budget, error, cap, zero progress or interruption is checked first and always wins, also when it leaves no settled finding to fix; then, and when fixing is refused (for example a closed pull request), the findings are only listed.
- **Question:** one question lists every `WORTH` finding with its reason. The user can accept all, name some, or decline. Without an explicit yes nothing is edited.
- **Edits:** accepted findings are fixed together in one batch, under the same safety gates and local-check confirmation as `FR-05`, with a snapshot taken right before the batch.
- **Baseline:** the check results from right before the batch decide what counts as a new failure. Results of the fix loop are reused only when the files have not changed since; otherwise, as after an `APPROVE`, the confirmed checks run once before the first edit.
- **Check:** the author re-reads the batch diff and re-runs the confirmed checks once. No reviewer call and no further fix cycle starts for the batch.
- **Undo:** if a check that passed before the batch fails after it, or the re-read finds a new defect, the whole batch is undone and earlier fixes and user edits stay. If the batch cannot be undone cleanly, the skill stops, keeps the files as they are and names them.
- **Interruption:** an interrupted offer or batch is not resumed. An explicit continuation starts no batch edit, check or undo; it compares the files with the snapshot from before the batch, names those that changed, leaves them as they are and ends the run. The user decides what to keep. This replaces the `FR-05` continuation rules for this step only.
- **Decision record:** the owner questions and the `WORTH` question as shown, and the answers, are kept by the rules of feature 02 `FR-09`. The recorded question of an interrupted offer is closed when the run is continued, and an answer that comes later is recorded but starts no edit.
- **Report:** the summary lists each `WORTH` finding as applied, undone, declined or not offered, and says that the reviewer did not check the batch. When checks were declined or none exist, it says the batch was not tested. The initial verdict does not change.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["User invokes faber-pr-review-and-fix<br/>(target, engine_mode, debate_rounds, max_fix_cycles)"] --> W["Pin commits, open one shared ledger,<br/>create owned review worktree (PR/branch targets)"]
    W --> B["Review pass p1 (faber-pr-review steps, output=compact)<br/>-> ledger/result.json"]
    B --> C{"verdict"}
    C -->|APPROVE| Z1["No fix loop, zero extra calls"]
    C -->|NEEDS_DECISION| Z2["Stop without editing:<br/>OQ-n / unconfirmed / uncovered"]
    C -->|REQUEST_CHANGES| D{"cross-model & debate_rounds > 0<br/>& any disputed BLOCKER/MAJOR?"}
    D -->|No| E{"Settled BLOCKER/MAJOR left?"}
    D -->|Yes| F["Debate p2-r1..n on the same conversation<br/>(ACCEPT / REJECT / PARTIAL / STALEMATE->OQ-n)"]
    F --> E
    E -->|No| Z4["No fix loop: report rulings and OQ-n"]
    E -->|Yes| G["Pre-fix safety gates, confirm checks once,<br/>non-destructive snapshot"]
    G --> H["Fix cycle k: surgical patch + checks,<br/>sync worktree, verify p3-r k"]
    H --> I{"Open BLOCKER/MAJOR = 0?"}
    I -->|Yes| Z3["Stop: compact summary,<br/>edits uncommitted"]
    I -->|No| J{"Progress made &<br/>k < max_fix_cycles &<br/>budget left?"}
    J -->|Yes| H
    J -->|No| Z3
    Z1 & Z3 & Z4 --> Q{"WORTH findings left & FR-09<br/>allows the offer?"}
    Q -->|"Yes, user accepts"| WB["One batch: snapshot, edit, re-read,<br/>checks once; undo on a new failure"]
    Q -->|"No or declined"| X
    WB --> X
    Z2 --> X["Remove owned worktree and temp ref (PR/branch targets)"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Review returns `APPROVE`** | Gives a short confirmation; no debate and no extra model calls. Stops without edits when there is no `WORTH` finding; otherwise offers them in one question (`FR-09`). |
| **Review returns `NEEDS_DECISION`** | Never edits code; presents only `OQ-n`, unconfirmed critical items, uncovered files, and the decision lines of `FR-01`. |
| **`REQUEST_CHANGES` with open `OQ-n` too** | Fixes only settled technical `BLOCKER`/`MAJOR` findings; lists every `OQ-n` in the final report and never claims a clean result while they remain. |
| **All findings agreed without dispute** | Zero debate rounds; proceeds straight to fixing. |
| **Debate leaves no settled `BLOCKER`/`MAJOR`** | Skips the fix loop without snapshot or edits and reports the rulings; `WORTH` findings are offered when `FR-09` allows it. |
| **Disputed finding still open after the second `REJECT`** | Marked `STALEMATE`, moved to `OQ-n`, never patched. |
| **Reviewer quota/auth failure** | Reports the exact failure, keeps uncommitted edits, offers `standalone` continuation or clean exit; no silent model switch. |
| **Reviewer opens a new conversation instead of resuming** | Tells the user (old/new ID), discards the reply, re-sends the round as a compact cold packet, records the new ID. |
| **Reviewer round times out or replies without findings or verdict** | Retries once with a format reminder; a second failure is handled like a quota failure. |
| **Debate cap or budget reached with a finding still disputed** | The finding becomes `OQ-n` and is not fixed; budget exhaustion stops the run before the fix loop. |
| **User declines local checks** | Records `declined` and continues fixing without checks. |
| **A check that passed before the fix fails after it** | Counted as an open regression; the run cannot stop as clean. |
| **Prompt cache expired between rounds** | Sends a compact cold packet when prior input exceeded 30K tokens; otherwise resumes the conversation. |
| **Local `HEAD` lags the PR head, or PR is closed/merged** | Review still completes read-only and writes `result.json`; the fix phase is refused with an explanation of how to sync. |
| **Secret detected in the PR diff** | Masked in every ledger file and `result.json`; in `cross-model` mode the pre-send secret warning pauses for confirmation before any external call. |
| **A cycle fixes one finding and introduces one regression** | No net progress: the loop stops and reports the regression. |
| **A cycle fixes two findings and introduces one regression** | Progress made: the regression is targeted in the next cycle if cap and budget allow. |
| **A fix edits test, build, or CI configuration** | Asks for check confirmation again before re-running checks. |
| **Worktree cleanup fails** | Reports the exact leftover path or ref in the final output. |
| **Handoff draft omits a verified finding or adds an unknown one** | The writer refuses it, naming the IDs; no `result.json` is written and the review is not reported as complete. |
| **A new run in the same ledger stops before writing its handoff** | The earlier result is kept as `result.superseded-<time>.json`; `check` refuses the missing handoff and names the recovery step. |
| **The user declines or does not answer the `WORTH` offer** | Nothing is edited; the findings stay listed in the summary. |
| **A check passes before the `WORTH` batch and fails after it** | The whole batch is undone; earlier fixes and user edits stay, and the summary names the failed check. |
| **The run stops on zero progress, cap, budget or an error, in debate or in the fix loop** | `WORTH` findings are listed but not offered. |
| **The run is interrupted during the `WORTH` offer or batch** | The batch is not resumed; a continuation names the files changed since the snapshot, leaves them as they are and ends (`FR-09`). |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Recommended Default | Impact | Status |
| :--- | :--- | :--- | :--- | :--- |
| **OQ-01** | Default `debate_rounds` and `budget`? | `debate_rounds=5`, shared `budget=500000` uncached tokens covering review, debate, and verification | Warm-cache efficiency & thorough alignment | `Decided` |
| **OQ-02** | Default `max_fix_cycles` and loop-safety guard? | `max_fix_cycles=5` plus the strict-decrease zero-progress guard and shared `budget` | Convergence without spinning | `Decided` |
| **OQ-03** | Keep `faber-pr-review`'s existing `action=fix` (`1+1`)? | Yes, backwards-compatible; the new skill owns iterative cycles | Backwards compatibility | `Decided` |
| **OQ-04** | Confirm local checks once per run or every cycle? | Once per run; again only if a fix edits test, build, or CI configuration | UX vs. safety of running untrusted code | `Default applied — owner to confirm` |
| **OQ-05** | On `REQUEST_CHANGES` with open `OQ-n`, fix first or pause? | Fix settled technical findings, never touch `OQ-n`, list them at the end | Speed vs. owner control | `Default applied — owner to confirm` |

---

## 8. Review & Approval Record

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-13 | waiver | `FR-05` continuation, `FR-06` retry and usage handling, `FR-07` attempt numbering, `AC-35`–`AC-39` | Codex | none | Owner directed direct implementation of the approved draft | private |
| 2026-12-13 | approval | items of the 2026-12-13 waiver row | Codex | none | Approved by the owner | private |
| 2026-12-15 | waiver | `FR-02` verified record, derived handoff fields and stale-result checks; `FR-03` handoff check before branching; `AC-40`–`AC-45` | Claude | none | Owner chose direct implementation without a separate discussion | private |
| 2026-12-15 | approval | items of the 2026-12-15 waiver row | Claude | none | Approved by the owner | private |
| 2026-12-20 | waiver | `FR-02` local head at write time, `FR-05` pre-fix target checks, `AC-46`–`AC-48` | Codex | none | Owner waived a separate discussion after local Git reproduction confirmed the defect in both directions | private |
| 2026-12-20 | approval | items of the 2026-12-20 waiver row | Codex | none | Approved by the owner | private |
| 2026-12-20 | waiver | `FR-02`, `FR-05` target consistency and working-tree fixes, `AC-46`, `AC-48`–`AC-59` | Codex | none | Owner accepted the completed design review and waived another review of the spec text | private |
| 2026-12-20 | approval | Scope of the preceding waiver | owner | none | Approved for implementation and testing | private |
| 2026-12-21 | waiver | `FR-05` pre-fix snapshot under a strict line-ending setting, `AC-60` | Claude | none | Owner accepted the verified review finding and waived a separate spec discussion | private |
| 2026-12-21 | approval | Scope of the preceding waiver | owner | none | Approved for implementation and testing | private |
| 2026-12-22 | discussion | `NG-03`, `FR-01`–`FR-04` (finding decisions), `FR-09`, §5, §6 (approval, needs-decision, debate and `WORTH` rows); `AC-01`, `AC-07`, `AC-14`, `AC-61`–`AC-90` | Claude Opus 5.6 | codex gpt-6.3-astra (medium) | done | private |
| 2026-12-22 | waiver | `FR-09` (interruption), §6 (interrupted `WORTH` offer or batch); `AC-88`–`AC-90`, changed after the preceding discussion | Claude Opus 5.6 | none | Owner chose to skip another review round for these changes | private |
| 2026-12-22 | approval | items of the preceding 2026-12-22 discussion and waiver rows | owner | none | Approved by the owner for implementation | private |
| 2026-12-24 | discussion | `FR-02` (decisions in the verified record), `FR-04` (severity disputes), `FR-05` (later findings and comments); `AC-91`–`AC-98` | Claude Opus 5.6 | codex gpt-6.3-astra (high) | done | private |
| 2026-12-24 | approval | items of the preceding 2026-12-24 discussion row | owner | none | Approved by the owner for implementation | private |
| 2026-12-28 | discussion | `FR-01` (items 4 and 11), `FR-03` (`NEEDS_DECISION`), `FR-09` (decision record); `AC-99`, `AC-100` | Claude Opus 5.6 | codex gpt-6.3-astra (high) | done | private |
| 2026-12-28 | discussion | `FR-01` (items 4 and 11), `FR-03` (`NEEDS_DECISION`), `FR-09` (decision record); `AC-99`, `AC-100` | Claude Opus 5.6 | codex gpt-6.3-astra (high) | done | private |
| 2026-12-28 | discussion | `FR-01` (item 11 removed), `FR-03` (`NEEDS_DECISION`) | Claude Opus 5.6 | codex gpt-6.3-astra (high) | done | private |
| 2026-12-28 | approval | items of the preceding 2026-12-28 discussion rows | owner | none | Approved by the owner for implementation | private |
| 2026-12-29 | discussion | `NG-01`, `NG-05`, `FR-01` (item 11, proof), `FR-02` (older records, refused records), `FR-03` (probes, second look, `NEEDS_DECISION`), `FR-07` (ledger ownership, round tags); `AC-101`–`AC-104` | Claude Opus 5.6 | codex gpt-6.3-astra (medium) | done | private |
| 2026-12-29 | approval | items of the preceding 2026-12-29 discussion row | owner | none | Approved by the owner for implementation | private |
| 2026-12-30 | discussion | `NG-01`, `FR-01` (items 11, 12), `FR-03` (three turns, `NEEDS_DECISION`), `FR-06` (later turns), `FR-07` (budget, round tags), §5; `AC-101`, `AC-102`, `AC-105`, `AC-106`; without the later edits to `FR-01` (item 12 in every exit report), `AC-07` and `AC-107` | Claude Opus 5.6 | agy gemini-4-neon-high | budget | private |
| 2026-12-30 | waiver | items of the preceding 2026-12-30 discussion row, and the later edits to `FR-01` (item 12 in every exit report), `AC-07` and `AC-107` | Claude Opus 5.6 | none | Owner accepted the text without a last check after the discussion ended on its budget | private |
| 2026-12-30 | approval | items of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
| 2026-12-30 | waiver | `NG-01`, `FR-01` (item 11), `FR-02` (`engine_mode`), `FR-03` (review turns); `AC-101`, `AC-102` | Claude Opus 5.6 | none | Owner accepted the text without a discussion with a second model | private |
| 2026-12-30 | approval | items of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
| 2026-12-30 | waiver | Whole spec retired | Claude Opus 5.6 | none | Owner decided to remove the skill without a discussion with a second model | private |
| 2026-12-30 | approval | item of the preceding waiver row | owner | none | Approved by the owner for implementation | private |
