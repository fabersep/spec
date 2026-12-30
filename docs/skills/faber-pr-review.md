# `faber-pr-review` — Spec-Aware Deep Pull Request Review

Run an evidence-verified review of a pull request, local branch, commit range, or uncommitted working tree — either locally inside your active AI tool (`standalone`, default) or with a strictly read-only external reviewer CLI (`cross-model`).

- **Invocation:** Runs **only** when you explicitly ask for `faber-pr-review` or `/faber-pr-review` (never unprompted).
- **Prerequisites:**
  - `standalone` mode: Git and Python 3 (the review saves its `result.json` and masks secrets with bundled Python scripts); no external CLI or extra account.
  - `cross-model` mode: Python 3 and a signed-in external reviewer CLI (`claude`, `agy`, or `codex`).
  - Remote PR targets (`#42` or URL): the matching Git host CLI (`gh`, `glab`, or `az`) installed and authenticated.

---

## How to Use It (Examples: Simple → Detailed)

You can pass options in **plain natural language** or as **explicit `key=value` parameters** — both work and can be mixed. Before starting, the skill prints a one-line confirmation of the resolved base/head commits and options.

### Level 1 — Simplest (Defaults)

Reviews your current local branch against its merge-base with the default branch (`standalone`, read-only `review`, confidence `80`):

- Natural language:
  > *"Run `faber-pr-review` on this branch."*
- Slash command:
  > *"/faber-pr-review"*

Review a remote pull request by number or URL (fetched into a temporary worktree without touching your working tree):

- Natural language:
  > *"Run `faber-pr-review` on PR #42."*
  > *"Run `faber-pr-review` on https://github.com/org/repo/pull/42."*
- Parameter style:
  > *"/faber-pr-review target=#42"*

Review uncommitted local edits before committing:

- Natural language:
  > *"Run `faber-pr-review` on my working tree changes."*
- Parameter style:
  > *"/faber-pr-review target=working-tree"*

  Only this explicit target includes local edits and new non-ignored files, even before `git add`. PR and branch reviews stay pinned to commits. The working-tree capture excludes the dedicated review ledger and reads symbolic links as link text. It stops while a submodule has uncommitted or untracked contents. Secret detection pauses external review for consent and also scans changed binary files, whose contents stay out of the review input. A reviewer with checkout access can still read local files.

Review an explicit commit range:

- Natural language:
  > *"Run `faber-pr-review` on `main..HEAD`."*
- Parameter style:
  > *"/faber-pr-review target=abc1234..def5678"*

### Level 2 — Cross-Model Review (Second Opinion)

Send a secret-masked review packet to a read-only reviewer CLI from the opposite vendor (if you are in Claude Code, it defaults to `agy` / `gemini-4-neon-medium`; if you are in Antigravity, it defaults to `claude` / `opus`; `codex` / `gpt-6-sol` is also supported when requested). The reviewer can still open files in the review worktree, and masking does not change those files; see [Trust, privacy and cost](../trust-privacy-cost.md) before choosing it:

- Natural language:
  > *"Run `faber-pr-review` on PR #42 using cross-model."*
  > *"Run `faber-pr-review` on this branch with cross-model using claude opus."*
- Parameter style:
  > *"/faber-pr-review target=#42 engine_mode=cross-model"*
  > *"/faber-pr-review target=#42 engine_mode=cross-model cli=claude model=opus budget=250000"*
  > *"/faber-pr-review engine_mode=cross-model cli=agy model=gemini-4-neon-medium budget=300000"*

### Level 3 — Review + Surgical Fix (`action=fix`)

Review the branch, apply minimal patches for disk-verified technical `BLOCKER` and `MAJOR` findings in your working tree (leaving `MINOR`, `Existing Debt`, `OQ-n` and findings that wait for your answer untouched), and run 1 short verification pass on the fix diff:

- Natural language:
  > *"Run `faber-pr-review` on this branch and fix verified blocker and major issues."*
  > *"Run `faber-pr-review` on this branch, cross-model, fix mode."*
- Parameter style:
  > *"/faber-pr-review action=fix"*
  > *"/faber-pr-review engine_mode=cross-model action=fix verify=on"*

Apply fixes **without** a second verification pass (single pass only):

- Natural language:
  > *"Run `faber-pr-review` on this branch in fix mode without verification pass."*
- Parameter style:
  > *"/faber-pr-review action=fix verify=off"*

### Level 4 — Fine-Tuned & Advanced Combinations

Lower or raise the confidence threshold (`0–100`) and write the ledger to a custom path:

- Parameter style:
  > *"/faber-pr-review target=#42 engine_mode=cross-model cli=claude model=opus budget=200000 confidence=90 ledger=./tmp-review"*
- Natural language:
  > *"Run `faber-pr-review` on PR #42 in cross-model mode with claude opus, 200K token budget, minimum confidence 90, and save the ledger to `./tmp-review`."*

Full combination (cross-model + surgical fix + verify + strict confidence):

- Parameter style:
  > *"/faber-pr-review target=feat/auth-refactor engine_mode=cross-model cli=agy model=gemini-4-neon-medium budget=300000 action=fix verify=on confidence=85"*

Print only what needs action (verdict, verified `BLOCKER`/`MAJOR`, unconfirmed items, owner questions, uncovered files, ledger path):

- Natural language:
  > *"Run `faber-pr-review` on PR #42, compact output."*
- Parameter style:
  > *"/faber-pr-review target=#42 output=compact"*

Want the review to keep fixing until the verified defects are gone? Use [`faber-pr-review-and-fix`](faber-pr-review-and-fix.md); `faber-pr-review` itself always stops after `1 + 1` passes.

Export a secret-redacted PR comment after a review finishes (never posted without your preview + confirmation):

- Natural language:
  > *"Format the review as a PR comment preview and post it to PR #42 after I confirm."*

Smoke-testing the skill itself with the cheapest test models (`--test` guard):

- Natural language:
  > *"Test `faber-pr-review` in cross-model mode with `--test`."* *(restricts `agy` to `gemini-4-hydrogen-low`, `claude` to `haiku`, and `codex` to `gpt-6-luna`)*

---

## All Parameters, Allowed Values & Defaults

| Parameter | Default | Allowed Values | Behavior |
| :--- | :--- | :--- | :--- |
| `target` | Current local branch vs merge-base with default branch | PR `#N` or URL, local branch, commit range (`base..head`), or `working-tree` | Pins exact `base` and `head` SHAs. Local branches always inspect committed `HEAD` (excluding dirty edits) unless `working-tree` is explicitly requested. |
| `engine_mode` | `standalone` | `standalone`, `cross-model` | `standalone`: active agent only, zero external CLI calls. `cross-model`: invokes read-only external CLI via `discuss_round.py`. |
| `action` | `review` | `review`, `fix` | `review`: read-only; the report ends by asking whether to fix the required findings (`CRITICAL` and `MUST`) or the required and the `WORTH` findings, and edits nothing before your answer. `fix`: patches only disk-verified technical `BLOCKER`/`MAJOR` findings in the working tree (refuses closed/merged PRs or lagging `HEAD`). |
| `verify` | `on` (when `action=fix` edits files) | `on`, `off` | `on`: runs 1 short verification pass on the pure fix diff (hard cap: 2 passes total). `off`: stops after applying fixes and running confirmed checks. |
| `output` | `full` | `full`, `compact` | `full`: the nine-section report. `compact`: only the verdict, verified `BLOCKER`/`MAJOR` findings, unconfirmed `BLOCKER`/`security` items, `OQ-n`, the Missing-Discussion Note (if any), uncovered files, the ledger path (plus tokens in `cross-model`), and the post-fix status in `fix` mode, plus one line per `WORTH` finding, the `SKIP` count, every lowered finding, what was run and left untried, and which review turns were done and by whom. Other `MINOR` details, `Existing Debt`, and prose stay in `summary.md`. |
| `second_turn` | `off` | `on`, `off` | `on` adds a turn that looks at the change from six more angles. You can also just say "do the second turn too". It costs more and can find defects that the first turn missed. |
| `confidence` | `80` | Integer `0–100` | Minimum post-verification confidence score for the primary actionable list. Low-confidence `BLOCKER` or `security` findings are **never** dropped — they move to **Unconfirmed (Manual Check)**. |
| `cli` | Opposite vendor of active agent (`claude` or `agy`) | `claude`, `agy`, `codex` | Used only when `engine_mode=cross-model` (`codex` when named or when a `gpt-6-*` model is chosen). |
| `model` | `opus` (`claude`), `gemini-4-neon-medium` (`agy`) or `gpt-6-sol` (`codex`) | Any model accepted by the chosen CLI | Used only when `engine_mode=cross-model`. With `--test`, only `haiku` / `gemini-4-hydrogen-low` / `gpt-6-luna` are allowed. |
| `budget` | `300000` | Positive integer (uncached tokens) | Used only when `engine_mode=cross-model`. Tracks uncached token usage against the cap. |
| `ledger` | `~/.faber/reviews/<owner-repository>/YYYY-MM-DD-<target>-<unique>/` | Any filesystem path | Out-of-repo (`0700` permissions) by default, respecting `FABER_USER_HOME`. In-repo path is used only when explicitly requested. The ledger is prepared owner-only before the first record; an unrelated non-empty folder, or the folder of another review, is refused unchanged unless you ask to continue that review. |
| `worktree` | none | Path of an existing worktree at the pinned head | For callers such as `faber-pr-review-and-fix`: review there and leave its cleanup to the caller. |

---

## How the Loop Works (Step-by-Step)

<p align="center">
  <img src="../assets/faber-pr-review.svg" alt="faber-pr-review: reads base-commit rules and linked specs as the trust boundary, isolates the PR diff in a temporary worktree with secret masking, runs in standalone or cross-model mode, verifies findings on disk, and optionally applies surgical fixes with a 1+1 verification cap." width="920">
</p>

`faber-pr-review` is intentionally bounded to **at most 2 passes (`1 + 1`)** — it does **not** run multi-round debate loops like `faber-discuss`.

```mermaid
flowchart TD
    A["1. Parse options & pin base/head SHAs<br/>(print 1-line confirmation)"] --> B{"Empty diff?"}
    B -->|Yes| Z["Exit cleanly (nothing to review)"]
    B -->|No| C{"Remote PR, dirty local,<br/>or cross-model?"}
    C -->|Yes| D["Create temp git worktree<br/>pinned to PR ref or HEAD"]
    C -->|No| E["Inspect clean local HEAD<br/>(or explicit working-tree)"]
    D --> F["2. Collect diff, callers and history, scan for secrets,<br/>build a throwaway copy (asks first unless trusted)"]
    E --> F
    F --> G{"engine_mode?"}
    G -->|standalone| H["3. Pass 1: Active agent"]
    G -->|cross-model| I["3. Pass 1 (p1-r1 to p1-r3): Secret-masked packet<br/>-> Read-only external CLI at worktree"]
    I -->|CLI / quota / timeout| J{"Accept standalone<br/>fallback?"}
    J -->|Yes| H
    J -->|No| M["6. Cleanup worktree/ref,<br/>write 0700 ledger & report"]
    H --> T1["Turn 1: free review"]
    I --> T1
    T1 --> T2["Turn 2, only when you ask for it:<br/>six more angles, only new findings"]
    T2 --> T3["Turn 3: does it fit the project's documents?<br/>Then one list"]
    T3 --> Q["4. Disk verification and probes"]
    Q --> K["Confidence Rubric, Secret Redaction<br/>& Verdict"]
    K --> L{"action?"}
    L -->|review default| M
    L -->|fix| N["5a. Preconditions + non-destructive snapshot<br/>+ surgical patch for BLOCKER/MAJOR only"]
    N --> O{"verify=on &<br/>files edited?"}
    O -->|No| M
    O -->|Yes| P["5b. Pass 2 (p2-r1): Short verification<br/>on pure fix diff (ADDRESSED / NOT_ADDRESSED)<br/>HARD STOP — never pass 3"]
    P --> M
```

### Detailed Lifecycle

1. **Target Resolution & Isolation:**
   - Remote PRs are fetched into a namespaced ref (`refs/faber-review/pr-<id>-<uniq>`) and checked out into a unique temporary `git worktree` outside the repo.
   - Local branches with dirty working trees or `cross-model` mode also use a temporary worktree pinned to `HEAD` so both agents read identical committed code.
   - An unreadable target, commit or required diff stops before a ledger or reviewer call. Long reviews in busy conversations use a fresh author with a compact brief where supported.
2. **Base-Commit Trust Boundary & Untrusted Input:**
   - Governance files (`AGENTS.md`, `CLAUDE.md`, `docs/architecture.md`, `docs/master-prd.md`) and linked feature specs (`docs/features/<NN>-<slug>/`) are always read from the **base commit** (`git show <base>:<path>`) so a PR cannot silently relax its own rules. Any PR edits to governance/specs are flagged explicitly.
   - Apply explicit base repository rules first, followed by base specs and accepted ADRs, evidenced architecture guidance, consistent conventions, then general heuristics. The ledger identifies optional sources that were absent and any conflicts found.
   - Diff content, PR titles, and commit messages are wrapped as untrusted data (prompt-injection defense).
   - A pre-review secret scan masks known secret patterns before sending packets or writing ledger files. In `cross-model` mode, if a secret is detected, the skill warns that the external vendor can read worktree files and pauses for confirmation (recommending `standalone`).
3. **Pass 1 — One Conversation, One Question at a Time:**
   A review that asks everything at once finds less. So a helper (`review_turns.py`) hands out one question at a time, and only when the list of the turn before is saved. The turns follow each other in one conversation, so what was read stays in the cache:
   1. **Free review.** Your agent (or the external reviewer) looks for real defects in its own way.
   2. **Six more angles, only when you ask for it** (`second_turn=on`). Privacy and permission, ordinary but special input, honesty of the answer, order and state, regression, growth and tests. Only new findings.
   3. **Does it fit the project?** It reads the repository instructions, the specs of the feature, the related architecture and decisions, and the flow map if there is one, all from the base commit. Then it makes one list of all findings and gives each an axis (`spec`, `correctness`, `security`, `architecture`, `tests`) and a severity. A project without such documents only gets the list.

   Every finding has a number, and a record that loses one is refused. In `cross-model` mode, when the reviewer stops after the first turn (time, budget, a lost conversation), your agent finishes the remaining turns; the report says so and lists what your agent alone rated as minor, dropped or set aside as existing debt. A clearly simpler way to the same result is a finding too; one that needs a redesign becomes a question for you and is never part of "fix all".
4. **Disk Verification, Confidence Rubric & Strict Verdict:**
   - Every candidate finding is verified against real files at the pinned review root. Hallucinated paths or misread symbols are recorded as rejected, with the reason.
   - **Your agent runs the change** in a throwaway copy with an empty home folder and without your tokens, and tries its suspicions there. See [Running the change](#running-the-change).
   - **Confidence rubric:** `90–100` (reproduced failure or exact proof; a finding that was only read gets at most `89`), `80–89` (strong static proof across files/callers), `< 80` (speculative/incomplete).
   - **Scoped anchoring:** Actionable findings must anchor to an added/modified PR line, a deleted base line, a broken caller outside the diff, or an uncovered linked spec line. Pre-existing issues on untouched lines go only under **Existing Debt** and never block the PR. The record helper checks that every quote is at its line and that no added line is called existing debt.
   - **Owner decisions and assumptions:** Reuse explicit owner decisions. Route unresolved consequential choices to numbered `OQ-n` with their effects and recommended options. Report supported low-risk defaults, their reasons and effects, and whether the other model checked them.
   - **Strict Verdict Precedence** (first match wins):
     1. `REQUEST_CHANGES` — ≥ 1 verified `BLOCKER` or `MAJOR` ≥ `confidence`.
     2. `NEEDS_DECISION` — 0 verified `BLOCKER`/`MAJOR` ≥ `confidence`, AND (≥ 1 open `OQ-n`, OR ≥ 1 unconfirmed `BLOCKER`/`security`, OR any truncated/uncovered source file).
     3. `APPROVE` — 0 verified `BLOCKER`/`MAJOR`, 0 open `OQ-n`, 0 unconfirmed `BLOCKER`/`security`, and full diff coverage.
5. **Optional `action=fix` & Pass 2 (`p2-r1`):**
   - Verifies the PR is open, local `HEAD` matches the PR head, and stops for confirmation if the working tree has uncommitted changes (or if a fix would touch a dirty file).
   - Records a non-destructive pre-fix snapshot (never touches your git stash), patches only verified technical `BLOCKER`/`MAJOR` findings, and computes the **pure fix diff** (excluding unrelated edits and ledger paths).
   - Re-runs user-confirmed checks and reports before/after counts.
   - If `verify=on` and files were edited, applies the pure fix diff to the temp worktree and runs **at most 1** short verification pass (`p2-r1`), marking each prior finding `ADDRESSED` or `NOT_ADDRESSED` and flagging any new `BLOCKER`/`MAJOR` regression. Stops immediately after pass 2.
6. **Guaranteed Cleanup & Ledger:**
   - Removes the temporary worktree and temporary git ref on completion, refusal, timeout, or interrupt.
   - A controlled pause records the pinned target, checked scope and pending decisions. An explicit continuation verifies the target before reusing the evidence.

---

## Running the change

Reading alone misses defects and sometimes reports false ones, so your agent builds the change and tries it.

- **Without a question** only when GitHub confirms all of this: the branch is in the same repository, the author and everyone who pushed to it is a person with write permission, and the list of pushes is complete and ends at the reviewed commit. A new or upgraded dependency, a missing lockfile or a needed install script still leads to a question.
- **With a question** in every other case: forks, bots, other Git hosts, local branches and `working-tree`. You see the exact commands. You can also agree in your request, for example *"review my branch, you may run it"*.
- **What it can reach:** the command gets an empty home folder and no tokens, and it is stopped with everything it started after 10 minutes (30 minutes per review). This is **not a sandbox**: the code still runs with your rights and could read your files or use the network.
- A yes never covers your own working tree. Checks there are asked for separately.

---

## Outputs & Ledger Location

By default, every run (both `standalone` and `cross-model`) writes a `0700`-permission ledger outside your repository and outside `~/.faber/spec/`. It is prepared before the first record (`discuss_log.py prepare --kind pr-review`), which also leaves a small `.faber-ledger.json` marker; the same privacy rules and limits as `faber-discuss` records apply:

```text
~/.faber/reviews/<owner-repository>/YYYY-MM-DD-<target>-<unique>/
├── summary.md          # Secret-redacted final report (always full detail)
├── verified.json       # Verified set saved before any report: target pins and every candidate's disposition (0600)
├── result.json         # Secret-redacted machine-readable handoff derived from verified.json (schema version 1, 0600)
├── result.superseded-<time>.json  # An earlier handoff set aside when a new review records its verified set
├── probes.jsonl        # What was run: command, time, result
├── probes/             # Masked output of each command
├── turns.json          # Which review turns are done, by whom, and the number of every finding
├── turn-<n>.md         # The list of each review turn
├── p1-r<n>-prompt.md   # (cross-model) Secret-masked text of each turn
├── p1-r<n>-reply.md    # (cross-model) Secret-redacted reviewer reply
├── p2-r1-prompt.md     # (cross-model + fix + verify) Pure fix diff packet
└── p2-r1-reply.md      # (cross-model + fix + verify) Pass 2 verification reply
```

### Is it worth fixing? (`CRITICAL` / `MUST` / `WORTH` / `SKIP`)

The confidence score says how well a finding is proven, not whether it matters. So your agent also decides on every verified finding, with a one-sentence reason:

| Decision | Meaning |
| :--- | :--- |
| `CRITICAL` | Fix it first: in ordinary use a security or privacy hole, a crash of a core function, or an answer that silently says all is well. Every final `BLOCKER`. |
| `MUST` | Leaving it keeps a real defect, risk or spec violation. Every final `MAJOR`. |
| `WORTH` | Not required, but small, safe and useful. A `MINOR`. |
| `SKIP` | True, but not worth the work or out of scope. A `MINOR`. |

- A `MAJOR` that is not really needed is lowered to `MINOR` only with evidence from the code or spec **and** the agreement of the reviewer or you. The report shows both severities. Without a second reviewer, contested severities reach you as one question.
- Each finding also gets a problem family (for example `growth-cost` or `environment`) from the shared [review questions](../../skills/faber-pr-review/review-questions.md), and each fix is checked for its own value and running cost before it is accepted.
- Your agent cannot lower a `BLOCKER` or a security finding alone. The disagreement becomes an owner question, and the finding is not fixed until you answer.
- For `CRITICAL`, `MUST` and `WORTH` your agent takes the smallest fix that removes the problem and says what it left out of a larger proposal.

### `result.json` handoff

Right after disk verification, before any report, the review saves the verified set in `verified.json` (`review_result.py record`): the pinned target and every candidate finding with its disposition (`actionable`, `unconfirmed`, `minor`, `debt`, `rejected`, `below-threshold`, `duplicate`), the owner questions and the uncovered files. A disposition that contradicts the confidence rubric is refused.

Every completed run then writes `result.json` next to `summary.md`, through `skills/faber-pr-review/review_result.py write`. The findings, counts, owner questions, uncovered files and verdict are derived from `verified.json`; a draft that drops a verified finding or adds an unknown one is refused, naming the IDs, and no handoff is written. The writer also rewrites temporary worktree paths as repository-relative `path:line` anchors, masks secrets, binds the file to the record (`verified_record_sha256`), and adds one generated verified block to `summary.md` that both report formats copy. `schema_version` is `1`; adding an optional field keeps the version, and removing, renaming, or changing the meaning of one raises it. Readers reject a newer version (`review_result.py check` exits `3`).

| Field | Meaning |
| :--- | :--- |
| `schema_version` | `1` |
| `target`, `base_sha`, `head_sha` | What was reviewed (`head_sha` is `null` for `working-tree`) |
| `pr_state`, `head_matches_local` | `open`/`closed`/`merged`/`local`, and whether Git confirmed that your original checkout was at the reviewed commit when the handoff was written. A different or unavailable local head and a `working-tree` review all yield `false`. |
| `action`, `engine_mode` | `review`/`fix`, `standalone`/`cross-model` |
| `reviewer_cli`, `reviewer_model`, `reviewer_conversation_id`, `last_round_timestamp` | The external reviewer and its conversation, so a later tool can resume it while the prompt cache is warm (`null` in `standalone`) |
| `uncached_tokens` | Tokens this run spent |
| `verdict` | `APPROVE`, `REQUEST_CHANGES`, or `NEEDS_DECISION` |
| `actionable_findings` | Verified `BLOCKER`/`MAJOR` only: `id`, `severity`, `axis`, `confidence`, `anchor`, `evidence`, `proposed_fix` |
| `minor_count`, `existing_debt_count` | Counts of verified `MINOR` findings and of existing debt |
| `decisions`, `skip_count` | Optional: both severities, decision and reason of each decided finding (full detail for `WORTH`), and the number of `SKIP` findings |
| `unconfirmed_critical`, `owner_questions`, `uncovered_files` | Items that need a person |
| `checks_status` | `not-run`, `passed`, `failed`, or `declined` |
| `post_fix` | `fix` runs: per-finding `ADDRESSED`/`NOT_ADDRESSED`, checks before/after, and the outcome of each `WORTH` finding |
| `ledger_path` | The ledger directory |
| `verified_record_sha256` | Hash of the `verified.json` the file was derived from (optional field for older readers) |

```bash
helper=~/.faber/spec/skills/faber-pr-review/review_result.py
python3 "$helper" working-tree-fingerprint "$repo_root" "$base_sha" --ledger "$ledger" --review-input
python3 "$helper" write "$ledger" "$draft" --local-checkout "$repo_root"
python3 "$helper" check "$ledger/result.json" --head "$head_sha" --local-checkout "$repo_root"
```

Use the first command only for an explicit `working-tree` target. Its JSON contains the masked tracked diff, new files, a secret indicator and the fingerprint to record with a null head. Omit `--review-input` to print only the fingerprint. If capture fails (including unsupported paths, a dirty submodule, or more than 16 MiB of new files and changed binary files), resolve the reported input problem and review again.

Pass the absolute original checkout root on every write. A plain `check` validates the record binding and optional expected head. Add `--local-checkout` before editing. For commits supply `--head` and require both the recorded and current match. For working-tree fixes omit `--head` and require the original base and capture to match. Exit `1` means the record is invalid, incomplete or stale, or the checkout could not be confirmed. Stop, sync if needed and review again. A missing handoff can be regenerated from a valid current record.

In a `fix` run, `verdict` stays the initial PR verdict and `post_fix` carries the working-tree status.

**Limit:** the check proves that the handoff and reports match what was verified. It cannot reveal a defect the review never found or never recorded.

The final terminal report (`output=full`) includes: **Initial PR Verdict** (plus **Post-Fix Working-Tree Status** in `fix` mode), **Actionable Findings**, **Unconfirmed (Manual Check)**, **Owner Questions (`OQ-n`)**, **Missing-Discussion Note** (if any), **Existing Debt**, **Uncovered/Truncated Files & Rule Conflicts**, **Checks Status**, and **Ledger Path** (plus model/token stats in `cross-model` mode).

---

## Safety Guardrails

- Never commits, pushes, merges PRs, or triggers releases/deployments.
- Never runs tests, linters, installers, or build scripts automatically — always shows the exact command (flagging any PR edits to CI/build/test config) and waits for confirmation.
- Never posts remote PR comments without an explicit user request, full secret-redacted preview, and confirmation.
- Never switches models silently on `cross-model` failure (quota/auth/timeout); reports the exact failure and offers `standalone` fallback while keeping the temp worktree intact.
