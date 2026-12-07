---
name: faber-pr-review-and-fix
description: Review a pull request or branch and fix it until its verified BLOCKER/MAJOR defects are gone, started only when the user explicitly requests it ("faber-pr-review-and-fix", /faber-pr-review-and-fix). Runs the faber-pr-review steps itself (output=compact, result.json handoff), stops at once on APPROVE or NEEDS_DECISION, settles disputed findings with the cross-model reviewer on the same warm conversation (debate_rounds, STALEMATE to owner questions), then applies bounded surgical fix and verify cycles (max_fix_cycles, strict-progress guard, one shared uncached-token budget). Never commits, pushes, or merges.
---

# faber-pr-review-and-fix — Review, Align, Fix, Verify

Review a change with the `faber-pr-review` procedure and, only when verified `BLOCKER`/`MAJOR` defects exist, fix them in bounded cycles until they are gone. A clean review costs nothing extra.

**Hard guardrails:**
- Start **only** when the user explicitly asks for `faber-pr-review-and-fix` / `/faber-pr-review-and-fix` (never unprompted).
- Never commit, push, merge pull requests, post PR comments, or trigger deployments/releases. All edits stay uncommitted in the user's working tree.
- Edit code only for settled, disk-verified technical `BLOCKER`/`MAJOR` findings. Never edit for `MINOR`, `Existing Debt`, `OQ-n`, `STALEMATE`, or unconfirmed items.
- Never run tests, linters, installers, or build scripts without showing the exact command and receiving explicit confirmation.
- Never alter the user's git stash, index, or branches; never switch the reviewer model silently.
- Do not invoke the `faber-pr-review` skill through the host: perform its steps yourself (same agent, one ledger, one budget), so the run behaves the same in every AI tool.
- Respond in the user's language; write ledger files, prompts, and packets in English.
- **Testing the skill itself (`cross-model`):** always pass `--test` to `discuss_round.py` (cheapest models only).

---

## Step 1: Locate Paths

Resolve relative to this `SKILL.md` (`../..`), falling back to `~/.faber/spec/` for standalone per-skill installs (Codex, Cursor):
1. Review procedure: `../faber-pr-review/SKILL.md` (fallback: `~/.faber/spec/skills/faber-pr-review/SKILL.md`). Read it before Step 4.
2. Handoff writer: `../faber-pr-review/review_result.py` (fallback: `~/.faber/spec/skills/faber-pr-review/review_result.py`)
3. Reviewer runner: `../faber-discuss/discuss_round.py` (fallback: `~/.faber/spec/skills/faber-discuss/discuss_round.py`)
4. Logger, budget, cycle and secret tools: `../faber-discuss/discuss_log.py` (fallback: `~/.faber/spec/skills/faber-discuss/discuss_log.py`)

---

## Step 2: Options and One-Line Confirmation

| Option | Default | Rule |
| :--- | :--- | :--- |
| `target` | Current local branch vs merge-base with default branch | PR number/URL, local branch or commit range, or `working-tree` |
| `engine_mode` | `standalone` | `standalone` (no external CLI) or `cross-model` (read-only external reviewer) |
| `debate_rounds` | `5` in `cross-model`, `0` in `standalone` | Cap on alignment rounds for disputed findings |
| `max_fix_cycles` | `5` | Cap on fix + verify cycles |
| `confidence` | `80` | As in `faber-pr-review` |
| `cli` / `model` | Opposite vendor CLI (`codex` when the user names it); `opus` / `gemini-4-neon-medium` / `gpt-6-sol` | `cross-model` only; `--test` restricts to cheapest models |
| `budget` | `500000` uncached tokens | One budget for review, debate, and verification together |
| `ledger` | `${FABER_USER_HOME:-~}/.faber/reviews/<repo-slug>/YYYY-MM-DD-<target-slug>-fix/` | One `0700` directory for the whole run |

Arguments may come in any order or as natural language. Before starting, print **one line**: resolved target, base/head SHAs (or `working-tree (no head commit hash)`), and every option above.

---

## Step 3: Set Up the Run (Pin, Ledger, Owned Worktree)

1. Resolve and pin `base` and `head` exactly as `faber-pr-review` Step 2 does (host CLI checks, PR state, namespaced temporary ref `refs/faber-review/pr-<id>-<uniq>`, empty-diff exit).
2. Create the ledger (`mkdir -p` then `chmod 700`) and open the run record:
   ```bash
   python3 <discuss_log_path> init <ledger> --topic <target-slug> --scenario pr-review-and-fix \
     --author-model <your-model> --reviewer-cli <cli|-> --reviewer-model <model|none> \
     --budget <budget> --rounds <debate_rounds> --phase review-fix --repo <repo_root>
   ```
3. **Owned review worktree (PR and branch targets):** create one temporary worktree outside the repository at the pinned head (`git worktree add --detach <tmp-dir> <pinned-ref>`) and keep it for the whole run: review, debate, and every verification use it. For a `working-tree` target there is no worktree; every read uses the working tree in place.
4. **Cleanup on every exit path** (finish, refusal, error, budget stop, user interrupt): `git worktree remove --force <tmp-dir>`, `git worktree prune`, `git update-ref -d <temporary-ref>`. If any of these fails, name the exact leftover path or ref in the final output. Never remove a worktree or ref this run did not create.

---

## Step 4: Review Pass (`p1-r1`)

Follow `faber-pr-review` Steps 3 to 5 and Step 7 items 2 to 4 yourself, with `action=review`, `output=compact`, `worktree=<owned worktree>`, `ledger=<this ledger>`, and the options from Step 2. In particular:
- Base-commit trust boundary, untrusted-data delimiters, five axes, disk verification, confidence rubric, strict verdict precedence: unchanged.
- **Secret pause (`cross-model`):** scan the outgoing packet; if a secret is found, mask it and wait for explicit confirmation before **any** external call (recommend `standalone`).
- The reviewer round is tag `p1-r1` in this ledger and counts against `budget`.
- Write `result.json` with `review_result.py write ... --root <worktree> --root <repo_root>`, then read it back with `python3 <review_result_path> check <ledger>/result.json`. Exit `3` (newer schema) or `1` (invalid) stops the run with that message.

Every later step reads the findings, verdict, `reviewer_conversation_id`, and `last_round_timestamp` from `result.json`, not from memory.

---

## Step 5: Branch on the Verdict

- **`APPROVE`:** say that no actionable issues were found, make no edits and no further model calls, then go to Step 9 (end reason `done`). The ledger has exactly one review round.
- **`NEEDS_DECISION`:** make no edits; present only the numbered `OQ-n` (plain language, recommended default), the unconfirmed `BLOCKER`/`security` items, and the uncovered files; go to Step 9 (`done`).
- **`REQUEST_CHANGES`:** first check the fix preconditions, because a refused fix phase makes alignment pointless:
  - PR closed or merged → no edits; say the PR is closed/merged; go to Step 9 (`done`).
  - `head_matches_local` is false → no edits; explain how to check out or sync the PR head (`gh pr checkout <n>`, `git pull`); go to Step 9 (`done`).
  - Otherwise continue with the verified `BLOCKER`/`MAJOR` findings only. Carry every `OQ-n`, unconfirmed item, and uncovered file into the final report untouched.

---

## Step 6: Align on Disputed Findings (`debate_rounds`)

1. Re-check each actionable finding on disk (targeted reads). Mark it **agreed** or **disputed** with your disk evidence.
2. **No debate** when every finding is agreed, when `engine_mode=standalone` (log dropped false positives in `<ledger>/rejected.md` and fix the rest), or when `debate_rounds=0` (disputed findings become `OQ-n`).
3. **Debate (`cross-model`)**, rounds `p2-r1` .. `p2-r<debate_rounds>`:
   - Before each round: `python3 <discuss_log_path> budget <ledger> --budget <budget>`; exit `1` means do not send it — disputed findings become `OQ-n` and the run stops before the fix loop (Step 9, `budget`).
   - **Warm or cold:** resume `reviewer_conversation_id` (`--conversation <id>`) when less than 7 minutes passed since `last_round_timestamp` (or the last round) or the prior input was at most 30K tokens. Otherwise send a compact cold packet (role, settled and open IDs, needed excerpts only) in a new conversation.
   - Prompt: only the disputed IDs, your ruling (`REJECT` / `PARTIAL` with the adjusted minimal fix) and the disk evidence (`path:line` quotes). Ask the reviewer to reply per ID with `WITHDRAW` (agrees it is not a defect), `AGREE` (accepts your adjusted fix), `HOLD` (still a defect, with new evidence), or `OWNER` (needs the owner), and to end with `VERDICT: CONTINUE | DONE`.
   - Run: `python3 <runner_path> <ledger> p2-r<n> --cli <cli> --model <model> [--conversation <id>] --cwd <worktree> --add-dir <ledger> [--test]` (default verdicts `CONTINUE,DONE`).
   - Record every ruling: `python3 <discuss_log_path> rule <ledger> p2-r<n> F-n --ruling ACCEPT|REJECT|PARTIAL|OWNER|STALEMATE --reason <reason> --note "<one line>"`.
4. **Settlement:** `ACCEPT` (you agreed after the reviewer's `HOLD`) → will be fixed; `REJECT` with the reviewer's `WITHDRAW` → dropped and logged; `PARTIAL` with `AGREE` → fixed with the adjusted minimal fix; `OWNER` → `OQ-n`. A finding the reviewer still holds after your **second** `REJECT` becomes `STALEMATE` → `OQ-n`, never fixed. Any finding still disputed at the round cap or when the budget runs out → `OQ-n`, never fixed.
5. If no settled `BLOCKER`/`MAJOR` remains, stop **before** any snapshot or edit and report the rulings (Step 9, `done`, or `stalemate` when only stalemates remain).

### Reviewer failures (every reviewer round, `p2` and `p3`)

| Runner exit | Action |
| :--- | :--- |
| `0` | Read `<ledger>/<tag>-reply.md` in full. |
| `2` quota / auth / missing CLI | Stop all cross-model work at once. Name the exact error, call no other model, keep every uncommitted edit, and offer a `standalone` continuation or a clean exit. |
| `3` timeout, `4` no findings and no verdict | Send the same round once more with the same tag and a short format reminder (the ledger then shows two attempts for that tag). A second failure is handled like exit `2`. |
| `5` new conversation | Tell the user the old and new conversation IDs and that history was lost; discard that reply; send the same round again as a compact cold packet in the new conversation; use and record the new ID for every later round. |

---

## Step 7: Fix Gates (before the first edit)

1. **Dirty tree:** if the working tree has uncommitted changes, stop and wait for explicit confirmation. Before editing any file that already has uncommitted user edits, ask again naming that file.
2. **Snapshot (non-destructive):** record the pre-fix state without touching the stash, index, or working tree:
   ```bash
   tmp_index=$(mktemp) && cp "$(git rev-parse --git-path index)" "$tmp_index"
   GIT_INDEX_FILE="$tmp_index" git add -A && GIT_INDEX_FILE="$tmp_index" git write-tree > <ledger>/snapshot-tree
   git ls-files --others --exclude-standard > <ledger>/pre-existing-untracked.txt; rm -f "$tmp_index"
   ```
3. **Checks, confirmed once per run:** show the exact command (including any install step) and ask once. If confirmed, run it now as the baseline and record results. If declined, set `checks_status` to `declined` and keep fixing without checks. Ask again only before running checks after a cycle whose fix edited test, build, or CI configuration (for example `package.json` scripts, `Makefile`, `conftest.py`, `.github/`).

---

## Step 8: Fix and Verify Cycles (`max_fix_cycles`)

For cycle `k = 1, 2, ...`, with `open_before` = open settled `BLOCKER`/`MAJOR` findings (original plus regressions) plus checks that newly fail:
1. **Patch:** minimal surgical edits in the user's working tree for the open settled findings and regressions only.
2. **Checks:** if the fix touched test/build/CI configuration, re-confirm first; then re-run the confirmed checks. A check that passed at baseline and fails now is an open regression.
3. **Diffs:** cumulative fix diff = working tree vs `snapshot-tree`, including files the fix created and excluding pre-existing untracked files and the ledger; cycle diff = what changed in this cycle.
4. **Verify:**
   - `cross-model`: run the `budget` check (exit `1` → stop with reason `budget`). Sync the owned worktree: `git -C <worktree> reset --hard <pinned-head> && git -C <worktree> clean -fd && git -C <worktree> apply --binary <ledger>/fix-cumulative.diff` (working-tree targets read in place). Send `p3-r<k>` with `[--conversation <id>]` (same warm conversation with only the cycle diff and open finding IDs, or a new conversation with the cumulative diff and open finding IDs after a cold restart), `--verdicts APPROVE,REQUEST_CHANGES,NEEDS_DECISION`, same `--cwd <worktree> --add-dir <ledger>`. Failures: table in Step 6.
   - `standalone`: re-read the cycle diff and the touched callers yourself, and say in the summary that verification was a same-model re-read plus checks.
5. **Mark** each open finding `ADDRESSED` or `NOT_ADDRESSED` (disk-verify reviewer claims); add any new verified `BLOCKER`/`MAJOR` regression as a new open finding. A new `OQ-n` or unconfirmed critical item goes to the final report and is never fixed.
6. **Decide:**
   ```bash
   python3 <discuss_log_path> cycle <ledger> <k> --open-before <n> --open-after <open findings> \
     --new-failing-checks <n> --open-owner <open OQ-n + unconfirmed> --max-cycles <max_fix_cycles>
   ```
   `continue` → next cycle. `clean` (no open finding, no newly failing check), `zero-progress` (open count did not strictly drop, e.g. one fixed and one regression added), or `cap` → stop. A `clean` decision with `pr clean: no` means owner questions or unconfirmed items remain: never call the pull request clean.

---

## Step 9: End of Run

1. If the fix phase ran, rewrite `result.json` through `review_result.py write` with `action: "fix"`, the final `checks_status`, total `uncached_tokens`, the latest `reviewer_conversation_id` / `last_round_timestamp`, and `post_fix`: `{stop_reason, cycles, findings: {F-n: ADDRESSED|NOT_ADDRESSED}, regressions, checks_before, checks_after}`. The `verdict` stays the initial PR verdict.
2. Write the secret-redacted `<ledger>/summary.md`, then close the record and mask every file in the ledger:
   ```bash
   python3 <discuss_log_path> end <ledger> --reason done|cap|budget|error|stalemate|zero-progress
   python3 <discuss_log_path> stats <ledger>
   python3 <discuss_log_path> redact <ledger>
   ```
3. Clean up the owned worktree and temporary ref (Step 3.4).
4. Present a **compact final summary**: initial verdict; stop reason (`approve`, `needs decision`, `refused: <why>`, `nothing to fix`, `clean`, `zero progress`, `cap`, `budget`, `error`); per-cycle progress (open before → after); checks before/after or `declined`; remaining `NOT_ADDRESSED` findings and regressions; debate rulings; every `OQ-n` with its recommended default; unconfirmed items; uncovered files; token totals against `budget`; ledger path; any cleanup leftover. State plainly that all edits are uncommitted and nothing was pushed.

---

## Definition of Done

- [ ] Pre-fix state was snapshotted non-destructively (when edits were made) and `checks_status` was recorded per Step 7.
- [ ] Only settled `BLOCKER`/`MAJOR` findings and regressions were patched in the working tree; no `MINOR`, `Existing Debt`, or `OQ-n` items were edited.
- [ ] `result.json` was updated via `review_result.py write` (when the fix phase ran), the ledger was closed and redacted, and temporary worktree/ref cleanup completed.
- [ ] No commits, pushes, merges, or remote PR comments were made; the final status report includes any remaining `OQ-n`, unconfirmed items, or uncovered files.
