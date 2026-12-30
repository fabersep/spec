# `faber-pr-review-and-fix` — Review, Align, Fix, Verify

Review a pull request, local branch, or working tree with the [`faber-pr-review`](faber-pr-review.md) procedure and, **only when verified `BLOCKER`/`MAJOR` defects exist**, fix them in bounded cycles until they are gone. A clean review costs nothing extra: the skill stops right after it.

- **Invocation:** Runs **only** when you explicitly ask for `faber-pr-review-and-fix` or `/faber-pr-review-and-fix`.
- **Prerequisites:** the same as `faber-pr-review` (Git; Python 3 for the helper scripts; for `cross-model`, a signed-in `claude`, `agy`, or `codex`; for remote PRs, `gh`, `glab`, or `az`).
- **Never** commits, pushes, merges, posts PR comments, or edits for `Existing Debt` or owner questions. Small useful fixes (`WORTH`) are offered once at the end and applied only after your yes. All edits stay uncommitted in your working tree.

---

## How to Use It (Examples: Simple → Detailed)

### Level 1 — Defaults (`standalone`)

> *"Run `faber-pr-review-and-fix` on this branch."*
> *"/faber-pr-review-and-fix"*

The active agent reviews, drops its own false positives on disk, then fixes and re-checks for up to 5 cycles.

### Level 2 — Two models agree first (`cross-model`)

> *"Run `faber-pr-review-and-fix` on this branch, cross-model."*
> *"/faber-pr-review-and-fix engine_mode=cross-model cli=agy model=gemini-4-neon-medium"*

The external reviewer reviews; findings the active agent disputes are debated on the same reviewer conversation before any edit; each fix is verified by the reviewer in the same review worktree. The reviewer can open files there and uses its own account and allowance; see [Trust, privacy and cost](../trust-privacy-cost.md).

### Level 3 — Tighter limits

> *"/faber-pr-review-and-fix engine_mode=cross-model debate_rounds=2 max_fix_cycles=3 budget=200000"*
> *"Run `faber-pr-review-and-fix` with cross-model, two debate rounds, three fix cycles, 200K budget."*

Smoke-testing the skill itself: *"Test `faber-pr-review-and-fix` in cross-model mode with `--test`."* (cheapest models only).

### Continue an interrupted run

> *`/faber-pr-review-and-fix continue <ledger>`*

Give the ledger path from the interrupted run. The skill checks that the target head, working tree, and saved baseline and diffs still match. If the last fix was saved, the skill resumes verification in the same cycle using the saved limits and applicable check approvals. A mismatch requires a new reviewed baseline.

Before fixing a commit target, the skill requires Git to confirm the reviewed commit in your original checkout. For a `working-tree` target it checks the reviewed diff fingerprint before the first edit. This includes new non-ignored files even before staging. Adding, changing, deleting or staging one requires a fresh review. Confirm the dirty checkout and each affected file before editing. Verification compares snapshots so fixes to reviewed new files appear without their original content being counted as a fix.

---

## All Parameters, Allowed Values & Defaults

| Parameter | Default | Allowed Values | Behavior |
| :--- | :--- | :--- | :--- |
| `target` | Current branch vs merge-base | PR `#N`/URL, branch, `base..head`, `working-tree` | Pinned as in `faber-pr-review`. |
| `engine_mode` | `standalone` | `standalone`, `cross-model` | `standalone` has no debate and verifies by re-reading the fix itself. |
| `debate_rounds` | `5` (`cross-model`), `0` (`standalone`) | Integer `>= 0` | Cap on alignment rounds for disputed findings. Still disputed at the cap → owner question. |
| `max_fix_cycles` | `5` | Integer `>= 1` | Cap on fix + verify cycles. |
| `confidence` | `80` | `0–100` | As in `faber-pr-review`. |
| `cli` / `model` | Opposite vendor; `opus` / `gemini-4-neon-medium` | As in `faber-pr-review` | `cross-model` only. |
| `budget` | `500000` | Uncached tokens | **One** budget for review, debate, and verification together. |
| `second_turn` | `off` | `on`, `off` | As in `faber-pr-review`. |
| `ledger` | `~/.faber/reviews/<owner-repository>/YYYY-MM-DD-<target>-fix-<unique>/` | Any path | One `0700` ledger for the whole run. |

---

## How the Loop Works

```mermaid
flowchart TD
    A["Pin commits, one ledger,<br/>own one review worktree"] --> B["Review p1-r1 (output=compact)<br/>-> result.json"]
    B --> C{"verdict"}
    C -->|APPROVE| Z1["Stop: no edits, no extra calls"]
    C -->|NEEDS_DECISION| Z2["Stop: owner questions,<br/>unconfirmed, uncovered"]
    C -->|REQUEST_CHANGES| P{"PR open and local HEAD<br/>at the PR head?"}
    P -->|No| Z5["Stop: explain how to sync"]
    P -->|Yes| D{"Disputed findings<br/>(cross-model)?"}
    D -->|Yes| F["Debate p2-r1..n on the same conversation<br/>ACCEPT / REJECT / PARTIAL / STALEMATE -> OQ-n"]
    D -->|No| E{"Settled BLOCKER/MAJOR left?"}
    F --> E
    E -->|No| Z4["Stop: no snapshot, no edits"]
    E -->|Yes| G["Dirty-tree check, snapshot,<br/>confirm checks once"]
    G --> H["Cycle k: patch, save fix,<br/>checks, verify in phase 3"]
    H --> I{"discuss_log.py cycle"}
    I -->|continue| H
    I -->|clean / zero-progress / cap| Z3["Compact summary,<br/>edits uncommitted"]
    H -->|budget check fails| Z3
    Z1 & Z2 & Z3 & Z4 & Z5 --> X["Remove the review worktree and temp ref"]
```

- **Strict progress.** A cycle counts as progress only when the number of open `BLOCKER`/`MAJOR` findings (regressions and newly failing checks included) goes down. Fixing one and breaking one is zero progress, and the loop stops.
- **Budget rule.** Every reviewer attempt uses the original shared allowance. The ledger reports measured usage and reserves the saved estimate for an interrupted attempt with unknown usage. The next estimate must fit the remaining allowance before launch.
- **Running the change.** During the review the change runs in a throwaway copy as in [`faber-pr-review`](faber-pr-review.md#running-the-change). That never covers your working tree.
- **One owner.** When another run continues the review, the earlier one stops: it can no longer write to the ledger and edits nothing.
- **Checks.** Asked once per run with the exact command; asked again only after a fix edits test, build, or CI configuration. Declining is fine: fixing continues and the summary says `declined`.
- **Reviewer trouble.** Quota or sign-in errors stop cross-model work with the exact error and offer a `standalone` continuation or a clean exit. A timeout or malformed reply gets one retry. If the reviewer opens a new conversation, the skill reports the old and new IDs and re-sends the round there. Each retry has its own attempt tag and preserves the previous artifacts.

---

### Small useful fixes at the end (`WORTH`)

After an approval or a clean fix loop, the skill asks one question that lists the small useful findings. You can take all, some or none. Accepted ones are fixed in one batch, your confirmed checks run once more, and the whole batch is undone if something new breaks. No extra review round runs for them. After a stop on budget, cap, zero progress or an error they are only listed. An interrupted batch is not resumed: the skill names the changed files and leaves them to you.

---

## Outputs & Ledger

```text
~/.faber/reviews/<owner-repository>/YYYY-MM-DD-<target>-fix-<unique>/
├── verified.json       # Verified set the handoff is derived from
├── result.json         # Handoff file; after a fix phase, action=fix with post_fix
├── summary.md          # Secret-masked final report
├── run.json            # Options, phase review-fix, end reason
├── fix-checkpoint.json # Saved stage, baseline, fix diffs and run progress
├── p*-r*-attempt.json  # Attempt reservation and token estimate
├── rounds.jsonl        # Every reviewer round and retry (p1 review, p2 debate, p3 verify)
├── rulings.jsonl       # Debate rulings
├── cycles.jsonl        # Per-cycle open counts and decisions
├── stats.md            # Token and cycle tables
└── p*-r*-prompt.md / -reply.md
```

The final summary shows: initial verdict, stop reason, per-cycle progress, checks before/after, remaining `NOT_ADDRESSED` findings and regressions, debate rulings, every owner question with its recommended default, unconfirmed items, uncovered files, tokens against the budget, the ledger path, and any cleanup leftover. The pull request is never called clean while an owner question or unconfirmed item remains.
