# After the Turns: Verify, Decide, Record and Report

Steps 5 to 7 of `faber-pr-review`, read only when `review_turns.py` says that all turns are finished. Paths and options are those of `SKILL.md`.

## Step 5: Disk Verification, Confidence Rubric, Verdict & Redaction

1. **Findings:** the one list of the third turn is your list of candidates.
   - An actionable finding is anchored to an added or modified line in the head, a deleted line on the base side, a broken caller outside the diff, or a line of the linked spec (for example an uncovered `AC-XX`). An issue on an untouched line goes only under **Existing Debt**, never blocks and is never fixed; the record helper refuses debt on a line the change adds or modifies.
   - Give each candidate one problem family from [review-questions.md](review-questions.md) (fallback: `~/.faber/spec/skills/faber-pr-review/review-questions.md`) and check there whether an answer in the spec fails in the code. A clearly simpler way to the same result is a finding too.
   - There is no limit on the number. List the files of findings that could not be reported or checked in `uncovered_files`, so the review cannot end as `APPROVE`.
   - **Disk Verification (Anti-Hallucination):** Verify every candidate finding against the actual files at the pinned review root (temporary worktree, pinned `HEAD`, or working tree only when `working-tree` target was chosen) and confirmed check outputs. Drop any finding based on misread code or nonexistent symbols from actionable output and record it as `rejected` with the reason. Probe what was only read and can be tried. When a probe shows the correct result, reject the finding or lower its confidence.
2. **Final Confidence Rubric:**
   - `90–100`: `executed` (a probe or check showed the consequence) or `exact` (the quoted text itself is the defect and no run could show more, such as a missing acceptance criterion). A finding that was only `read` gets at most `89`.
   - `80–89`: Strong static proof verified across touched files/callers.
   - `< 80`: Speculative or incomplete evidence.
3. **Threshold Filtering (default `80`), then decisions.** **Decide on every verified finding** (`CRITICAL` / `MUST` / `WORTH` / `SKIP`, then the smallest sufficient fix): read and apply [finding-decisions.md](finding-decisions.md) next to this file (fallback: `~/.faber/spec/skills/faber-pr-review/finding-decisions.md`). In `cross-model` mode, send all lower severities you propose together in at most one short follow-up round (the next `p1` tag, same conversation when it is resumable, within `budget`); `faber-pr-review-and-fix` skips this round and uses its own debate; what stays contested goes to the owner in one `OQ-n`.
   - When you made the third turn in place of the reviewer, the severities are your own. The helper then lists every reviewer finding you rated `MINOR` or dropped; keep these lines in every report.
   - Verified non-security `MINOR`/`MAJOR` findings below threshold are excluded from the primary actionable list.
   - Any `BLOCKER` or `security` finding below threshold is **never** dropped — place it in **Unconfirmed (Manual Check)**.
4. **Owner decisions (`OQ-n`) and assumptions:** Use explicit owner decisions already in scope. Ask about unresolved material financial, destructive data or retention, access or security, consequential external settings, or substantial unrequested behavior/scope choices, and when explicitly asked to seek input. Record the effect and recommended option, and present and save each one with [decision-summary.md](decision-summary.md) (fallback: `~/.faber/spec/skills/faber-pr-review/decision-summary.md`); in `standalone` mode say that no second model looked at it. Its section 4 also says how to question a rule of the spec. Pause dependent decisions and fixes while completing independent review work.
   - For a low-risk reversible choice within scope, select one concrete option. Prefer the best-supported existing convention. If options have the same effect and equal support, use the first documented option and explain that tie-break. Report each selected option, rationale and effect in both the user report and the ledger, with the reviewer disposition or “independent review unavailable” on that assumption. Defaults cannot close technical findings, authorize patches or change external state. Save a choice of your own with `decision --assumption`; only the owner's recorded answer settles one (`decision --settled --answer C-n`).
5. **Strict Verdict Precedence** (`REQUEST_CHANGES` > `NEEDS_DECISION` > `APPROVE` — pick first match):
   1. `REQUEST_CHANGES`: At least one verified `BLOCKER` or `MAJOR` finding >= threshold.
   2. `NEEDS_DECISION`: Zero verified `BLOCKER`/`MAJOR` >= threshold, AND (at least one open `OQ-n`, OR at least one unconfirmed `BLOCKER`/`security` item, OR any truncated/uncovered source file).
   3. `APPROVE`: Zero verified `BLOCKER`/`MAJOR` >= threshold, zero open `OQ-n`, zero unconfirmed `BLOCKER`/`security` items, and full diff coverage.
   Always list all open `OQ-n` items and uncovered files regardless of final verdict.
6. **Record the verified set before any report:** print a valid example with `python3 <review_result_path> example --root <repo_root> --base <base_sha> --head <head_sha>` and copy its format (never read the helper's source for it; leave no `EXAMPLE` text). Write `<ledger>/verified.draft.json` and run `python3 <review_result_path> record <ledger> <ledger>/verified.draft.json --root <worktree_path> --root <repo_root> --run <id>`. Fields: `record_version` `1`; `target`, `base_sha`, `head_sha` (`null` for `working-tree`, then `diff_fingerprint` is required); `confidence_threshold`; `candidates` (every candidate kept after deduplication, each with `id`, `severity`, `axis`, `confidence`, `anchor`, `evidence`, `proposed_fix` and `disposition`: `actionable`, `unconfirmed`, `minor`, `debt`, `rejected`, `below-threshold`, or `duplicate` with `duplicate_of`; every `actionable` and `minor` candidate also needs `original_severity`, `decision`, `decision_reason` and `family`, plus `lower_agreed_by` / `skip_agreed_by` (`reviewer` or `owner`) where agreement is required). Every reported candidate also needs `quote` (text that includes the anchor line, as it stands in the file), `side` (`head`, or `base` for a deleted line), `proof` (`executed`, `exact` or `read`), and `probe` for `executed` (command and what it showed). Every candidate needs `sources`, the numbers of its findings in the turn lists (`["T1-2", "T2-1"]`; empty only when you found it while verifying); a `rejected` or `duplicate` one also needs `reason`. Every number of the saved lists must appear in some candidate, or the helper names it and refuses; `owner_questions` (each with `id`, `text`, `recommended_default` and optional `holds`: finding IDs that wait for the answer); `uncovered_files`; `execution` (`ran`: command and result, `untried`: entry points and failure cases, `reason` when nothing was run); `turns` (`"1"`, `"2"`, `"3"`, each `status` `done` with `examined`, or `off` for the second / `not-needed` for the third with `reason`; the helper adds who did it and refuses a state that contradicts the saved turns). When the helper says that a quote is at another line, look at the file again and correct the anchor. Record only disk-verified dispositions, never a raw reviewer suggestion as verified. The helper refuses a disposition that contradicts the rubric above and sets aside any earlier `result.json` in the ledger as `result.superseded-<time>.json`.
7. **Secret Redaction:** Ensure all known secret values are masked in every ledger file (`p*-r*-*`, `turn-*.md`, `turns.json`, `summary.md`, `verified.json`), terminal output, and PR comment preview before the run ends.

---

## Step 6: Action Modes (`review` vs. `fix`) & Bounded `1 + 1` Verification

- **`action=review` (default):** Make zero edits to the working tree, git index, commits, or remote PR. Jump to Step 7.
- **`action=fix`:**
  1. **Preconditions:**
     - Refuse closed or already-merged PRs.
     - For commit targets require local `HEAD` to match the reviewed commit. On mismatch explain how to sync and stop. For `working-tree`, repeat the Step 2 fingerprint command without `--review-input` immediately before the first edit, after all confirmations and any pause. On failure or drift stop without editing and request a fresh review.
     - If the working tree has uncommitted changes, warn and stop until the user explicitly confirms.
  2. **Non-Destructive Pre-Fix Snapshot:** Before the first edit, record a non-destructive snapshot of the working tree (without modifying the working tree or user stash list — e.g., temporary index + `git write-tree`) plus the list of pre-existing untracked files (`git ls-files --others --exclude-standard`).
  3. **Surgical Patching:**
     - Patch **only** disk-verified technical `BLOCKER` and `MAJOR` findings (never `MINOR`, `WORTH`, `Existing Debt`, `OQ-n`, or a finding an open `OQ-n` holds). The only exception: `WORTH` findings the user chose in the Step 7 question.
     - If a fix must edit a file that already has uncommitted user changes, stop and ask for explicit confirmation while naming that specific file.
     - Leave all edits uncommitted in the working tree for user inspection.
  4. **Pure Fix Diff:** Compare the pre-fix and post-fix snapshots only on paths edited by the fix. Include new files and edits to reviewed files that started untracked. Exclude unrelated user edits and the ledger. Use the temporary-index procedure in `faber-pr-review-and-fix` Steps 7–8.
  5. **Re-Run Confirmed Checks:** An agreement or trust for the throwaway copy never covers the user's working tree: show the exact command and ask before the first check there. Then re-run the user-confirmed local checks/tests and report before/after counts honestly.
  6. **Bounded Verification Pass (`verify=on|off`, hard cap 2 passes total):**
     - If `verify=off` or no files were edited, stop cleanly after pass 1.
     - If `verify=on` and files were edited:
       - Whenever a temporary worktree is in use, apply the pure fix diff (including newly created files) to the temporary worktree so pass 2 inspects the exact patched code without unrelated user edits.
       - Run at most **one** follow-up pass (`p2-r1`) sending only the pure fix diff and prior finding IDs. In `cross-model` mode, invoke `discuss_round.py` with the same `--cwd <worktree_path> --add-dir <ledger> --verdicts APPROVE,REQUEST_CHANGES,NEEDS_DECISION --caller pr-review` flags as pass 1, and in the background under the same condition.
       - Mark each prior finding `ADDRESSED` or `NOT_ADDRESSED` and flag any new `BLOCKER`/`MAJOR` regression in the fix diff.
       - In `standalone` mode, explicitly state in the report that pass 2 was a same-model re-read plus check re-run.
       - Terminate immediately after pass 2 even if findings remain `NOT_ADDRESSED` — never start a third pass.
  7. Report **Initial PR Verdict** and **Post-Fix Working-Tree Status** separately.

---

## Step 7: Cleanup, Ledger, Handoff File & Explicit PR Comment Export

1. On a controlled pause, save the pinned target (including a diff fingerprint for `working-tree`), checked scope, uncovered files, pending decisions, pass count and available reviewer session details in the redacted ledger. On explicit continuation, verify the target before reusing evidence; if changed, preserve the ledger and inspect anew. Reuse the author session where supported and any usable reviewer session subject to cache rules. Report an incomplete run honestly; do not emit a completed handoff for unverified work.
2. Clean up any temporary worktree and namespaced temporary ref this run created (never a caller-owned `worktree`), reporting any leftover path or ref if cleanup fails. Write the secret-redacted `<ledger>/summary.md` in the owner-only ledger with findings, debt, assumptions, missing context and rule conflicts, whatever `output` is, then run `python3 <discuss_log_path> protect <ledger>`. **Owner comments:** whenever the owner comments on a finding or a fix, during the run or after the report, first save their own words with `<discuss_log_path> comment <ledger> --text - --about F-n [--family <family>]` (standard input), then act, then run `comment-result <ledger> C-n --changed "<what changed>"`. They stay in the ledger, never in the repository or a PR comment. Finish with `<discuss_log_path> check-records <ledger>` after step 3 and complete or report what it names (inside `faber-pr-review-and-fix` only its Step 9 runs this check).
3. **Handoff file `result.json` (completed reviews, both engines, outputs and actions):** write a draft to `<ledger>/result.draft.json`, then run
   ```bash
   python3 <review_result_path> write <ledger> <ledger>/result.draft.json \
     --root <worktree_path> --root <repo_root> --local-checkout <repo_root> --run <id>
   ```
   The draft carries the run metadata; leave out `actionable_findings`, `unconfirmed_critical`, `minor_count`, `existing_debt_count`, `owner_questions`, `uncovered_files` and `verdict`, which the writer derives from `verified.json`. A supplied value must match the record exactly: a missing or extra finding ID is named and nothing is written. The writer validates schema version `1` and verdict precedence, converts absolute anchors under a supplied root to repository-relative paths, masks secrets, writes `result.json` (`0600`) bound to the record (`verified_record_sha256`), refreshes one generated verified block in `summary.md`, prints that block, and deletes the draft. Copy the verdict, findings, `OQ-n`, unconfirmed items and uncovered files of both report formats from that printed block (with its decision lines), and `uncached_tokens` from the written result.
   On exit `1`, do not report a completed review. If the draft disagrees, fix the draft; if the record itself was wrong, re-verify and run `record` again (which sets the earlier handoff aside), then `write`. `python3 <review_result_path> check <ledger>/result.json [--head <sha>]` re-checks a handoff against its record at any time. Fields (all present, `null` when not applicable):

   | Field | Value |
   | :--- | :--- |
   | `head_matches_local` | Writer-derived from Git in the original checkout. Leave it out of the draft. False for an unknown or different local head or a `working-tree` review. |
   | `last_round_timestamp` | ISO-8601 end time of the last reviewer round, or `null` |
   | `uncached_tokens` | Reviewer cost (`0` in `standalone`). In cross-model mode the writer sums recorded `usage.total_tokens` from `rounds.jsonl` when available. Totals already exclude cache reads. |
   | `verdict` | The Step 5 verdict |
   | `actionable_findings` | Verified `BLOCKER`/`MAJOR` >= threshold only: `id`, `severity`, `axis`, `confidence`, `anchor`, `evidence`, `proposed_fix` |
   | `minor_count` / `existing_debt_count`, optional `decisions` / `skip_count` | Counts of verified `MINOR` findings and existing debt; derived decisions: ID, both severities, decision and reason of each decided finding (full detail for `WORTH`), and the number of `SKIP` findings |
   | `post_fix` | `action=fix` only: per-finding `ADDRESSED`/`NOT_ADDRESSED` and checks before/after; else `null` |
   | `verified_record_sha256` | Set by the writer: hash of the `verified.json` the file was derived from (optional for schema version `1` readers) |
   The `example` command shows the other fields: pins (`head_sha` `null` for `working-tree`), `pr_state` (`open`, `closed`, `merged`, `local`), `action`, `engine_mode`, reviewer CLI, model and conversation (`null` in `standalone`), `checks_status` (`not-run`, `passed`, `failed`, `declined`). The writer adds `ledger_path`, `execution`, `turns` and `author_rated`.
4. Mask every remaining ledger file before the run ends: `python3 <discuss_log_path> redact <ledger>`.
5. Present the report to the user. With `output=compact`, show **only** the verdict first, then verified `BLOCKER`/`MAJOR` findings (ID, severity, axis, confidence, anchor, evidence, minimal fix, decision with reason, proof), one line per `WORTH` finding (ID, anchor, reason), the `SKIP` count, one line per lowered finding (both severities, decision, reason; also when it is `SKIP`), unconfirmed critical items, `OQ-n`, assumptions when present, missing-discussion note, what was run and what stayed untried, the state of the three turns, and, when you made the third turn in place of the reviewer, the lines about your own severities (never leave these out), uncovered files, ledger path and cross-model usage, plus post-fix status when applicable, then the closing question of item 7. Keep other `MINOR` details and debt in the ledger. Explain the decision words in the user's language. With `output=full`, present the structured report:
   - **Initial PR Verdict** (and **Post-Fix Working-Tree Status** when `action=fix`)
   - **Actionable Findings** (`BLOCKER`, `MAJOR`, `MINOR` >= threshold, each with original and final severity, decision and reason)
   - **Unconfirmed (Manual Check)** (low-confidence `BLOCKER`/`security`, if any)
   - **Owner Questions (`OQ-n`)** (numbered, in the shared decision summary form)
   - **Assumptions** (choice, rationale, effect, reviewer disposition)
   - **Missing-Discussion Note** (advisory, if any)
   - **Existing Debt** (untouched lines, non-blocking)
   - **Uncovered / Truncated Files** & **Rule Conflicts** (if any)
   - **What Was Run** (built and tried, or why not; entry points and failure cases left untried; the three turns, and which of them you made in place of the reviewer)
   - **Checks Status** (ran with counts, or `checks skipped` with exact reason)
   - **Ledger Path** (report reviewer, author and main-context usage separately where available; use `unknown` for missing measurements)
6. **Remote PR Comment Export:** Never post a comment unless the user explicitly asks. When asked, display the full secret-redacted Markdown comment preview first and post (`gh` / `glab` / `az`) **only** after explicit user confirmation.
7. **Closing question (`action=review`):** end the report with one question that offers two choices: fix only the required findings (`CRITICAL` and `MUST`), or the required and the `WORTH` findings. Say which one you recommend and why in one sentence. Leave out held findings. Save the question with the finding IDs of each choice, and the answer, as a decision (`decision-summary.md` section 3). Edit nothing before the answer. The answer continues this review under item 1, so check the target again first. Then run Step 6 as `action=fix` for the chosen findings, with all its preconditions and limits; when pass 2 needs a temporary worktree, create it again at the pinned head. Repeat items 2 to 5: list applied `WORTH` findings as `applied` in `post_fix.worth`, and state their pass 2 result in the report.

## Definition of Done

- [ ] Review read from the pinned commit/worktree (or explicit `working-tree`), with governance/specs read from the base commit. Every reported finding was verified on disk and has a decision with a reason; false positives were recorded as `rejected` with the reason; the verified set was saved via `review_result.py record` before any report, and `result.json` was derived from it via `review_result.py write`.
- [ ] Ledger files were secret-redacted, temporary worktree/ref cleanup completed, every throwaway copy was removed, and no unconfirmed commands or remote PR comments were run.
- [ ] Affected packages were built and tried, or the report says why not; every turn was done or its absence is recorded.
- [ ] Final report matches the requested `output` format (`full` or `compact`) and strict verdict precedence (`REQUEST_CHANGES` / `NEEDS_DECISION` / `APPROVE`).
