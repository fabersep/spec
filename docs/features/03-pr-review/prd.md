---
id: feature.pr-review.prd
type: prd
feature: pr-review
status: in_review
last_updated: 2026-12-30
---

# Spec-Aware Deep Pull Request Review (`faber-pr-review`) — Product Requirements Document (PRD)

> **Purpose:** Defines the intended behavior, functional requirements (`FR-01`–`FR-13`), boundaries, and edge cases for the `faber-pr-review` skill in `@fabersep/spec`. Verification scenarios live in `acceptance_criteria.md`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Flexible PR & Local Diff Target Resolution (with Temp Worktree)** | `v0.3.0` | `P0 (Must Have)` | Developer / Tech Lead reviewing a PR or branch | `Implemented` |
| **Deterministic Context, Base-Commit Specs & Untrusted-Check Gate** | `v0.3.0` | `P0 (Must Have)` | Active AI coding agent running `faber-pr-review` | `Implemented` |
| **Five-Axis Spec-Aware Deep Review** | `v0.3.0` | `P0 (Must Have)` | Active agent or external read-only reviewer | `Implemented` |
| **Evidence Verification, Confidence Rubric & Secret Redaction** | `v0.3.0` | `P0 (Must Have)` | Active AI coding agent | `Implemented` |
| **Dual Mode: `standalone` and `cross-model`** | `v0.3.0` | `P0 (Must Have)` | Developer (single-agent or cross-vendor review) | `Implemented` |
| **Action Modes (`review` default, `fix` with bounded 1+1 verify)** | `v0.3.0` | `P0 (Must Have)` | Developer wanting report-only or surgical fixes | `Implemented` |
| **Out-of-Repo Run Ledger & Explicit PR Comment Export** | `v0.3.0` | `P1 (Should Have)` | Developer / Team auditing or sharing review output | `Implemented` |
| **Multi-Agent Installer & Documentation Integration** | `v0.3.0` | `P0 (Must Have)` | Developer running `npx @fabersep/spec init` | `Implemented` |
| **Decision per Finding (`CRITICAL` / `MUST` / `WORTH` / `SKIP`)** | Next release | `P1 (Should Have)` | Developer deciding which findings deserve the work | `Implemented` |
| **Shared Review Questions (value, scale, problem families)** | Next release | `P1 (Should Have)` | Developer who wants common problems found before code | `Implemented` |
| **Simpler Approaches & Decision Summary** | Next release | `P1 (Should Have)` | Owner who decides on a pull request outside their own expertise | `Implemented` |
| **Running the Reviewed Code (probes in a throwaway copy)** | Next release | `P0 (Must Have)` | Developer who wants findings that were tried, not only read | `Implemented` |
| **Review Turns in One Conversation (free, then spec check; six more angles on request)** | Next release | `P0 (Must Have)` | Developer who wants fewer missed defects | `Implemented` |
| **Critical Level, Checked Records & One Ledger per Run** | Next release | `P0 (Must Have)` | Developer who sorts findings by urgency and compares reviews | `Implemented` |

---

## 2. Problem Statement & Value

### 2.1 Problem
When developers or AI coding agents open pull requests, naive single-prompt diff reviews fail in predictable ways: they lack cross-file caller context, ignore project rules and feature specs, flood PRs with low-signal stylistic nitpicks or hallucinated bugs, trust PR-modified rules or unverified commands, and suffer from the author model's own blind spots. Existing hosted PR bots require external SaaS accounts, lock into one Git provider, and do not understand a project's `docs/` PRDs and BDD acceptance criteria.

### 2.2 Expected Outcome
A developer invokes `faber-pr-review` on any open PR or local branch and receives a high-signal, evidence-verified, spec-aware review—either locally with the active agent (`standalone`) or with a read-only second-opinion model from another vendor (`cross-model`). Remote PRs are inspected safely through a temporary worktree without touching the developer's working tree, real `BLOCKER` and `MAJOR` defects are separated from pre-existing debt and human decisions, and when requested (`action=fix`), technical defects are patched surgically and verified in at most one concise follow-up pass.

---

## 3. Explicit Non-Goals

- **NG-01 (No Hosted SaaS Bot or Webhook Server):** `faber-pr-review` runs locally on demand inside the developer's AI coding tool; it does not run a background daemon, webhook listener, or hosted CI bot.
- **NG-02 (No Automatic Merge, Push, or Release):** The skill never commits, pushes, merges pull requests, or triggers deployments/releases automatically.
- **NG-03 (No Refactoring Pre-Existing Debt):** Issues in untouched lines of modified files are listed under **Existing Debt** and are never auto-fixed or allowed to block a PR.
- **NG-04 (No Unbounded Multi-Round Debate Loops):** PR review is bounded to 1 review pass of at most three turns (`FR-13`), plus at most 1 short verification pass after fixes. The hard cap stays 2 passes in total; the turns are part of the first pass, and none is repeated.
- **NG-05 (No Unprompted External Posting):** Review reports are presented locally by default; posting comments to a remote Git host occurs only after explicit user preview and confirmation.
- **NG-06 (No Parallel Multi-Lens Subagent Fan-Out in v0.3):** Because the four supported agent hosts share no portable subagent primitive, parallel subagent fan-out for extra-large PRs is deferred to a later release (`OQ-03`).
- **NG-07 (No Necessity Score):** The skill gives no percentage for how necessary a finding is. The confidence score keeps its meaning: how well the finding is proven.
- **NG-08 (No Decisions for Existing Debt):** Existing debt is listed without a decision.

---

## 4. Functional Requirements

### FR-01: Explicit Invocation, Target Resolution & Safe Worktree Lifecycle
- Starts only when the user explicitly requests `faber-pr-review` (or `/faber-pr-review`); never runs unprompted.
- Accepts any of the following review targets:
  1. A pull request number or URL (resolved via installed host CLI such as `gh`, `glab`, or `az`, or remote ref fetch when the host CLI does not return a diff directly, as with Azure DevOps).
  2. A local branch or commit range (defaulting to the current branch compared against its merge base with the repository's default branch, or an explicit base/head range).
  3. An explicit `working-tree` target for local changes against the original checkout’s pinned HEAD. Include the net tracked diff and all new non-ignored files, even if nothing is staged. Exclude the dedicated run ledger. Review and fingerprint the same capture of paths, modes and content without modifying the index or working tree. Capture symlinks as link text only. A change of representation on staging requires a fresh review. Refuse the capture while a submodule has uncommitted or untracked contents, because the parent diff shows only that the submodule is dirty. Read files through the confirmed checkout root, also when the user reaches the checkout through a symbolic link.
- **Remote PR Read-Only Isolation:** For a remote PR, fetches the PR head into a namespaced temporary ref (for example `refs/faber-review/pr-42`) without checking it out in the user's working tree, and inspects and verifies files from a unique temporary `git worktree` outside the repository.
- **Local Branch Commit Pinning:** For a local branch target (any target other than `working-tree`), both diff inspection and disk verification read the pinned `HEAD` commit content (excluding uncommitted working-tree edits, which is stated explicitly in the confirmation line). Whenever the working tree is dirty or `engine_mode=cross-model`, the skill uses the same temporary worktree pinned to `HEAD` so both the active agent and external reviewer inspect identical committed code.
- **Required input:** If the requested target, base/head commit, or required diff cannot be resolved or read, stop before creating a review ledger or starting a reviewer. Report the failed reference or path and the recovery step. Clean up any temporary ref or worktree needed to resolve the target.
- **Review context:** A dedicated review session runs directly. Isolate a long review from substantial unrelated history in a fresh author context of the same model and effort when available. Pass pinned targets, options and targeted references in a compact brief, with no inherited chat transcript. The author runs the review once and returns the verdict, actionables, owner questions, and ledger reference. If isolation is unavailable, disclose context growth before running in the current session.
- **Controlled stop:** Save checked scope, uncovered files, pinned target, pending decisions, and available reviewer session information in the ledger on a controlled pause. On an explicitly requested continuation, confirm the saved target still matches before reusing evidence. Retain the prior ledger and start a fresh inspection if the available target changed. Apply the existing cleanup and pass limits.
- **Worktree Cleanup:** Keeps the temporary worktree alive until the entire run finishes (including any `standalone` fallback), then removes both the temporary worktree (including pruning worktree metadata) and the namespaced temporary ref on completion, refusal, timeout, or interrupt. If cleanup fails, reports the exact leftover path or ref in the final output.
- **Commit Pinning & Confirmation:** Resolves and prints exact base and head commit hashes (or notes `working-tree` mode) in a one-line confirmation before starting, along with the resolved options:
  - `engine_mode`: `standalone` (default, see `OQ-01`): the model of the current session reviews. When the user names another model or CLI for the review, it is `cross-model` with that one, without a further option. Naming the current model changes nothing.
  - `action`: `review` (default, read-only) or `fix`.
  - `verify`: `on` (default when `action=fix` edits files, see `OQ-02`) or `off`; hard cap of 2 passes total (1 review + at most 1 fix verification).
  - `confidence`: minimum confidence score `0–100` for primary actionable findings (default `80`).
  - `second_turn`: `off` (default) or `on` (`FR-13`). A request in plain words, such as "do the second turn too", means `on`. It works in both engine modes.
  - `cli` / `model` / `budget` (when `cross-model` is active): defaults to the cross-vendor opposite CLI (`claude` or `agy`) and a bounded token budget (default `300000` uncached tokens).

### FR-02: Deterministic Context Collection, Base-Commit Trust & Untrusted-Check Gate
- The active agent gathers a bounded, deterministic context bundle. Items 1, 4 and 5 and the execution gate below come before the first review turn; items 2 and 3 are read in the third turn (`FR-13`), so that the project's documents do not narrow the free turn:
  1. Unified diff, changed file list, and line counts between the pinned base and head commits.
  2. Repository governance and architecture files (`AGENTS.md`, `CLAUDE.md`, `docs/architecture.md` including §3 `Rules for New Code` and `## Coding Standard Exceptions`, `docs/master-prd.md`, accepted ADRs) read strictly from the **base** commit. When base `docs/architecture.md` is a split guide linking to detail documents under `docs/architecture/`, explicitly traverse **only the linked detail documents relevant to the touched components and concerns at the pinned base commit** (for example, following component-scoped links to base `ARC-22` and `ARC-43` rows for an API pagination change) — never reading architecture rules from the PR head. Include applicable Master PRD non-goals and base architecture rows in the review context, and surface PR edits to governance files, specs, `docs/architecture.md`, `docs/architecture/*.md`, or `## Coding Standard Exceptions` as reviewed changes. For an older unprefixed base guide, evaluate documented practices by their base-commit backing evidence without promoting unverified prose to binding rules; for a stale base guide that contradicts base code, configuration, or the published contract, report the staleness or conflict explicitly; when optional architecture context or a linked base detail document is absent, identify the missing path(s) and finish the supported review without inferring rules from the omission.
  3. Linked or matching feature specifications (`docs/features/` feature PRD and BDD) read from the **base** commit (with PR edits to those specs compared explicitly).
  4. Cross-file caller and impact context for modified public interfaces (using optional code-graph tools such as FaberSEP Atlas when available, or targeted repository text search against the pinned PR head).
  5. Recent commit history on touched files for regression awareness.
- **Untrusted-Code Execution Gate & Check Location:**
  - Runs code of the reviewed change only in a throwaway copy, under the rules of `FR-12`. The trust check there decides whether it asks first.
  - Never runs tests, linters, dependency installers, or build scripts in the user's own checkout during a review. In `fix` mode, checks in the user's working tree still need a confirmation that shows the exact command (`FR-06`).
  - Always names in the report the PR's edits to test, build, or CI configuration (such as `package.json` scripts, `Makefile`, `conftest.py`, or `.github/` workflows). When it has to ask, it names them before the question.
  - Labels a check failure as `pre-existing` only when a confirmed check run on the base commit reproduces it; otherwise labels its origin `unknown origin`.
- **Prompt Injection Defense:** Delimits PR diff content, commit messages, and PR descriptions as untrusted data (never instructions) in the review packet. The active agent never executes commands found inside PR text or reviewer replies; it writes its own probes (`FR-12`).
- **Rule Precedence:** Applies base-commit sources in order: explicit repository instructions and configuration; linked feature spec, BDD, and published contracts; accepted ADRs and base `Explicit requirement` architecture rules (honoring matching documented scoped exceptions); base `Scoped default` architecture guidance (evaluated on its merits when departed from with rationale); verified consistent conventions; general review heuristics (`Local info` informs context only and never establishes a violation). Report detected conflicts and stale base documentation. Where conventions disagree, describe the observed patterns and exceptions without inventing a binding rule. Preserve the accepted superseding ADR exception in the architecture axis.
- **Large Diff Handling:** Excludes or summarizes noisy generated bodies, lockfile bodies, and binary diffs from inline dumps while preserving dependency manifest/lockfile deltas for security review, and records any uncovered or truncated files explicitly.

### FR-03: Five-Axis Spec-Aware Deep Review
- Every finding belongs to one of five review axes, and the review turns (`FR-13`) cover them. The axes are not shown before the third turn: the first turn is free, the optional second one uses its own angles, and the third one checks the spec and architecture axes against the documents and sorts every finding into its axis:
  1. **Spec & BDD Alignment:** Checks whether referenced `FR-XX` requirements and `AC-XX` acceptance criteria are implemented and verified by tests; flags missing coverage, PR edits to governance/specs, and unrequested scope creep.
  2. **Correctness, Edge Cases & Caller Impact:** Checks logic errors, boundary/null/empty states, error handling, state/concurrency hazards, and broken callers outside the diff. When reviewing list or history pagination changes (such as order-history pagination), checks effective source read bounds (including through reused helpers), effective response defaults and maximum caps, cursor continuity (stable deterministic ordering with a unique tie-breaker, no leaked lookahead row, no skipped or duplicated records across page boundaries), and caller compatibility with the base published contract.
  3. **Security & Dependency Safety:** Checks hardcoded secrets/credentials, PII exposure in logs or telemetry, injection vectors (SQL, shell, path traversal, prompt injection), missing authentication or authorization checks, and newly introduced or upgraded dependencies in manifests/lockfiles.
  4. **Architecture & Repository Rules:** Checks adherence to base-commit repository rules, accepted ADRs, and module boundary invariants using the relevant component's base `Rule for New Code` rows (from `docs/architecture.md` and any traversed base `docs/architecture/` detail documents) according to the producer authority contract (`01-antigravity-spec-plugin` `FR-09`):
     - **`Explicit requirement` (binding):** Breaking a base-commit `Explicit requirement` outside a matching documented scoped exception (such as `## Coding Standard Exceptions` or an explicit scoped exclusion in an accepted ADR/doc) and without an `accepted` covering superseding ADR in the same change is an actionable violation (`BLOCKER` or `MAJOR` by impact), citing the `ARC-XX` ID, decision source, and changed code evidence.
     - **`Scoped default` (departure allowed with explanation, evaluated on its merits):**
       - *Unexplained departure:* departing from a base-commit `Scoped default` without explaining why (in PR description, commit message, code comment, or linked spec/decision) is always flagged as a `MINOR` finding in the `architecture` axis citing the `ARC-XX` ID, `Scoped default` authority, and missing rationale. Any concrete defect introduced alongside that departure (such as unbounded source reads, broken cursor continuity, broken caller compatibility, or a bypassed safety boundary) is reported once in its own axis (`correctness`, `security`, etc.) at its own severity (`MAJOR`/`BLOCKER`) so defects are never double-counted. If the unexplained departure introduces an unresolved architectural direction or compatibility choice with material impact, it is also routed to a numbered `OQ-n` owner question under `FR-04` so omitting a rationale never bypasses the owner-decision boundary.
       - *Explained departure:* when the author explains the rationale for departing from a `Scoped default`, do not treat the departure itself as an automatic violation. Evaluate the departure on its merits against correctness, effective bounds/continuity/caller compatibility, security, maintainability, and test coverage: accept it with no violation when the rationale holds and no concrete defect is introduced; raise an actionable finding anchored to the concrete defect and evidence when the departure causes a defect or the rationale contradicts repository evidence; or route to `OQ-n` under `FR-04` when it introduces an unresolved architectural direction choice with material scope or compatibility impact.
     - **`Local info` (informative only):** informs review context only and never establishes an actionable violation (`BLOCKER`, `MAJOR`, or `MINOR`) on its own.
     An accepted, covering superseding ADR in the same change can replace the earlier ADR under the existing acceptance rule.
  5. **Test Quality & Regression Risk:** Checks that tests assert real observable behavior rather than tautological mocks, and checks recent commit history on touched files for accidental regressions.
- **Scoped Anchoring Discipline:** Actionable findings (`BLOCKER`, `MAJOR`, `MINOR`) must anchor to one of four valid targets:
  1. Added or modified lines in the PR head,
  2. Deleted lines on the base side (e.g., a removed guard),
  3. A direct caller outside the diff broken by the PR,
  4. A linked spec line (e.g., an uncovered `AC-XX` line in `acceptance_criteria.md`) for missing requirements or missing tests.
- Pre-existing issues in untouched lines of modified files are listed only under **Existing Debt** and never block approval or trigger fixes.

### FR-04: Evidence Verification, Confidence Rubric, Verdict Rules & Secret Redaction
- For explicit working-tree reviews, apply the secret scan and external consent gate to the entire capture, including new paths and link text. Also scan the current contents of changed tracked or staged binary files without placing their bodies in the packet. Binary scans and new files share the 16 MiB capture budget; exceeding it stops the capture before any reviewer call. Treat unreadable, unsupported or unstable input as incomplete and stop before fixes. Line-ending conversion warnings alone do not make a capture incomplete. If a tracked text diff, new path, or new text entry cannot be decoded as UTF-8, identify the affected input and explain how to review again. Identify skipped or truncated sources as uncovered and withhold approval.
- The lists of the turns before the third are simple (`FR-13`). In the one list of the third turn, every candidate finding uses a strict structured format: sequential ID (`F-1`, `F-2`, ...), severity (`BLOCKER` | `MAJOR` | `MINOR`), axis category (`spec` | `correctness` | `security` | `architecture` | `tests`), confidence score (`0–100`), anchor (`file:line`), concrete **Evidence**, the **Consequence** of leaving it as it is (`FR-09`), and minimal **Proposed Fix**. There is no limit on the number of findings: when they do not fit one reply, the reviewer names what is left, and the budget and pass limits decide how far the review goes (`FR-05`, `FR-06`). The files of findings that could not be reported or checked count as uncovered, so the review cannot end as `APPROVE`.
- **Disk Verification (Anti-Hallucination):** Before presenting or acting on findings, the active agent verifies every candidate finding against the actual files at the pinned PR head (temporary worktree for remote PRs, pinned `HEAD` content for local branches, or working tree only when `working-tree` target was chosen) and any confirmed check outputs. Findings based on misread code or nonexistent symbols are dropped and recorded as rejected in the ledger.
- **Severity levels:**
  - `BLOCKER`: in ordinary use, a security or privacy hole, a crash of a core function, or an answer that silently says all is well or keeps showing outdated results.
  - `MAJOR`: another real defect or rule violation that has to be fixed before the merge. The author can say who meets it in ordinary use and what happens to them, or which binding project rule it breaks.
  - `MINOR`: true, but the merge does not depend on it.
  "Ordinary use" means input, setup or timing that a normal user of the project meets, not only a constructed case.
  - **Documents and tests:** a missing or outdated document, criterion or test is `MAJOR` only when a binding project rule asks for it or when it hides or causes wrong behavior. Otherwise it is `MINOR`.
  - **When it is set:** the severity is set in the third turn (`FR-13`), for the whole list at once. Words about importance in earlier turns are notes, so a different severity in the third turn is not a lowering under `FR-09`.
- **One finding per cause:** each finding names one defect. Findings with the same cause and the same fix are one finding that lists every place.
- **Proof of a finding:** each finding that is reported records how it was proven:
  - `executed`: a probe or check showed the consequence (`FR-12`); the finding names the command and the result.
  - `exact`: the quoted text itself is the defect, and no run could show more, such as a missing acceptance criterion or two rules that contradict each other.
  - `read`: concluded from reading the code.
- **Checked quotes:** each finding that is reported carries a short code or text quote that includes the anchor line. The record helper looks it up in the pinned version, on the head side or, for a deleted line, on the base side, before secrets are masked. When the quote is not at the anchor, it refuses the record and names the lines where the quote is found.
- **Checked debt:** the record helper refuses `Existing Debt` for a line that the change adds or modifies. Every debt item in the report is in the record, so the count matches.
- **Confidence Rubric & Threshold:** The active agent assigns the final confidence score after disk verification using an explicit rubric:
  - `90–100`: Reproduced failure (`executed`) or exact proof (`exact`). A finding proven only by reading (`read`) gets at most `89`.
  - `80–89`: Strong static proof verified across touched files/callers.
  - `< 80`: Speculative or incomplete evidence.
  Verified findings below the threshold (default `80`) are excluded from the primary actionable list, **except** any `BLOCKER` or `security` finding below the threshold, which is never dropped and is always shown in an **Unconfirmed (Manual Check)** section.
- **Owner Decision Boundary:** Apply explicit owner instructions already in scope. Route unresolved choices with material financial consequences, destructive data or retention effects, access or security exposure, consequential platform settings, or substantial unrequested scope or behavior changes to numbered **Owner Questions (`OQ-n`)**. Include the effect and a recommended option. Pause dependent decisions or fixes while completing independent review work. Explicit instructions to ask also apply to lower-risk choices. Owner questions never authorize patches or external actions.
- **Review assumptions:** For a low-risk reversible interpretation within the requested scope, choose the best-supported default and continue. Record its evidence or rationale, effect, and reviewer disposition in the ledger and user report. Seek a reviewer check in cross-model mode and report the available disposition, or report that independent review was unavailable. An assumption does not resolve a technical finding or broaden the scope of fixes, and it is never recorded as settled: only an answer of the owner, saved in their own words, settles a decision. Keep the existing result handoff and verdict precedence.
- **Reviewer usage in the handoff:** When cross-model round records contain measured usage, the handoff writer sums their normalized uncached totals and uses that sum in `result.json`. Include failed attempts with measurable usage. Report cache reads separately and use the validated handoff total in the user report and ledger summary. Older ledgers without recorded totals retain the supplied handoff value.
- **Strict Verdict Decision Table:** Verdict precedence is strict: `REQUEST_CHANGES` > `NEEDS_DECISION` > `APPROVE` (pick the first matching condition):
  1. `REQUEST_CHANGES`: At least one verified `BLOCKER` or `MAJOR` finding exists (above threshold).
  2. `NEEDS_DECISION`: No verified `BLOCKER`/`MAJOR` finding, AND at least one open `OQ-n`, OR at least one unconfirmed `BLOCKER`/`security` item, OR the diff was truncated / files were uncovered (a truncated or partially uncovered review can never return `APPROVE`).
  3. `APPROVE`: Zero verified `BLOCKER`/`MAJOR` findings, zero open `OQ-n`, zero unconfirmed `BLOCKER`/`security` items, and full diff coverage.
  All open `OQ-n` items and uncovered files are always listed regardless of the final verdict.
- **Secret Redaction:** Known secret patterns (API keys, tokens, passwords, private keys) are masked in the review packet before sending, in saved reply/ledger files before the run ends, in terminal reports, and in PR comment previews so reviewing a secret leak never republishes the plaintext secret.

### FR-05: Dual Execution Modes (`standalone` and `cross-model`)
- **`standalone` mode:** The active coding agent runs deterministic collection, five-axis review, and disk verification locally with zero external CLI dependencies.
- **`cross-model` mode:** The active agent (`author`) prepares a compact, secret-masked review packet (naming exact base/head commit hashes and targeting the PR head checkout) and invokes an external read-only reviewer CLI (`claude` or `agy`, defaulting to the opposite vendor) with strict read-only permissions (no file writes, no shell execution, no subagents, workflows, schedules, or web search). The reviewer never runs the change; the author probes the reviewer's findings (`FR-12`). Each turn is one round of the same reviewer conversation (`FR-13`).
  - *Base documents:* the reviewer's folder shows the head of the change, and it has no shell to read the base. For the third turn the author therefore puts secret-masked copies of the base documents that this turn needs (`FR-13`), and the change's own edits to such documents, into the ledger folder and names them in the prompt.
  - *Nothing found:* a turn that finds nothing says so in a fixed closing line. This is a valid reply, not a malformed one.
- **Vendor Disclosure & Pre-Send Secret Gate:** `cross-model` mode lets the external model vendor read any file in the PR worktree; only the review packet text is masked before sending. If pre-review scanning detects a known secret pattern before an external call, the skill warns the user and asks for confirmation before sending anything to the external vendor (default recommendation: continue in `standalone` mode).
- **Cross-Model Runner Guarantees:** Reuses the shared cross-model runner shipped with `@fabersep/spec` (without introducing non-`faber-*` skill directories that break per-skill installs). The runner:
  1. Executes the external reviewer rooted at the PR head worktree (with read access to the out-of-repo ledger folder) so reviewer file reads match the PR head even when the user's checkout is on `main`.
  2. Accepts clean `APPROVE` replies with zero findings as valid output without triggering format-error retries.
  3. Tracks token usage against the configured budget, reports structured failure categories (quota/auth error, timeout, malformed output), and enforces the `--test` guard restricted to the cheapest test models.
- **Explicit Fallback:** If the external reviewer CLI is missing, unauthenticated, times out, or hits a quota/rate limit, the skill reports the exact failure reason clearly, makes no silent model switch, keeps the temporary worktree available if the user accepts fallback, and offers to continue in `standalone` mode.

### FR-06: Action Modes (`review` vs. `fix`) & Bounded `1 + 1` Verification
- **`review` mode (default):** Strictly read-only. Leaves the user's working tree, git index, commits, and remote PR completely untouched.
- **`fix` mode Preconditions:**
  1. For commit targets, require an open PR or local target and a matching local HEAD. For explicit working-tree targets, recheck the base and captured changes immediately before the first edit, including after a pause. Stop on any mismatch or uncertainty and explain how to review again.
  2. If the working tree has uncommitted changes, stops and asks for explicit user confirmation before modifying any file.
  3. If a planned fix must edit a file that already has uncommitted user changes, asks first while naming the specific file.
- **`fix` mode Execution & Pure Fix Diff:**
  - Before the first edit, records a non-destructive pre-fix snapshot of the working tree (without modifying the working tree or user stash list) plus the list of pre-existing untracked files.
  - Applies minimal, surgical edits only for disk-verified technical `BLOCKER` and `MAJOR` findings and for `WORTH` findings the user chose in the `FR-09` closing question (never auto-fixing other `MINOR` nitpicks, `Existing Debt`, `OQ-n` owner questions, or a finding whose severity waits for the owner under `FR-09`).
  - Computes the pure fix diff against the pre-fix snapshot (including any newly created files and excluding any ledger paths) so unrelated user edits are never mixed into verification. Include edits to reviewed files that started untracked in a working-tree review.
  - Re-runs user-confirmed local checks/tests and reports before/after counts honestly.
  - Leaves changes uncommitted in the working tree for user inspection, and reports the **initial PR verdict** and **post-fix working-tree status** separately.
- **Bounded Verification Pass (`verify=on|off`, hard cap 2 passes):**
  - When `verify=off`, stops cleanly after applying fixes and running confirmed checks (1 pass total).
  - When `fix` mode modified files and `verify=on`, applies the pure fix diff (including newly created files) to the temporary worktree whenever a temporary worktree is in use, so pass 2 (both external reviewer reads and disk verification) inspects the exact patched code without any unrelated user edits. Runs at most **one** follow-up pass sending only the pure fix diff and prior finding IDs. Each prior finding is marked `ADDRESSED` or `NOT_ADDRESSED`, and any new `BLOCKER`/`MAJOR` regression in the fix diff is flagged. In `standalone` mode, the report explicitly states that the verification pass is a same-model re-read plus check re-run. The skill never loops to a third pass.

### FR-07: Out-of-Repo Run Ledger & Explicit PR Comment Export
- Always writes a structured run ledger by default in **both** `standalone` and `cross-model` modes outside both the target repository and the managed `~/.faber/spec/` install directory—under `~/.faber/reviews/` organized by repository name and one folder per run (supporting `FABER_USER_HOME` override for isolated tests, created with owner-only `0700` permissions)—so target repositories stay clean and ledgers survive `npx @fabersep/spec init` updates and `uninstall` (`OQ-04`).
- Writes a ledger inside the target repository only when explicitly requested by the user (and always excludes ledger paths from fix diffs).
- **One folder per run:** a helper builds the path, so every agent gets the same repository name and no two runs share a folder. The repository name comes from the full repository path of the `origin` remote (`acme-shop` for `acme/shop`), or from the folder of the main checkout when there is no remote. The run folder holds the date, the target and a unique ending.
- **A review is not mixed with another:** preparing a folder that already belongs to a review, finished or not, is refused and leaves the folder unchanged, unless the run explicitly continues that review or its caller owns the folder (feature 05 `FR-07`). A folder path given by the user follows the same rule. When two runs prepare the same new folder at the same moment, only one gets it. An explicit continuation takes the folder over: from then on the earlier run no longer owns the review. A run checks that it still owns the folder before each write to it, each reviewer round and each edit of the user's working tree, and stops without doing it when it does not; the helpers refuse such a write or round. So an interrupted review can always be continued, without a lock that a dead run would keep.
- **Ready example:** the record helper prints a complete valid example of the record and the handoff draft, so an agent does not have to read the helper's source to learn the format.
- Saves the list of each review turn before the next turn starts (`FR-13`), so an interrupted review keeps what was found. A helper gives every finding in it a number of its own, which the one list and the record refer to.
- Saves the verified set (`verified.json`) right after evidence verification (`FR-04`) and derives the handoff, the summary's verified block and both report formats from it, so a verified `BLOCKER`/`MAJOR` cannot be dropped between verification and reporting (Feature 05 `FR-02`).
- Can render a copy-ready, secret-redacted Markdown PR comment summary. Posts a comment to a remote Git host (`gh` / `glab` / `az`) **only** after showing the full preview to the user and receiving explicit confirmation.

### FR-08: Multi-Agent Packaging, Installer & Documentation Sync
- Ships under `skills/faber-pr-review/` with `SKILL.md` and dual path resolution (plugin layout and `~/.faber/spec/` standalone layout).
- Installed automatically by `npx @fabersep/spec init` across Antigravity, Claude Code / Desktop, OpenAI Codex, and Cursor, and listed by `npx @fabersep/spec status`.
- Updates `docs/master-prd.md`, `docs/architecture.md` (including cross-model runner wiring details), both plugin manifests (`plugin.json`, `.claude-plugin/plugin.json`), and installer/runner test suites to reflect the sixth `faber-*` skill.
- Adds zero idle token overhead and writes zero plugin/config clutter into target repositories.

### FR-09: Decision per Finding (`CRITICAL` / `MUST` / `WORTH` / `SKIP`)
This is the shared decision rule for `faber-pr-review`, `faber-pr-review-and-fix` (feature 05) and `faber-discuss` (feature 02 `FR-05`).
- **Who gets a decision:** the active agent (author) decides on every verified `BLOCKER`, `MAJOR` and `MINOR` finding at or above the confidence threshold. Rejected, duplicate, unconfirmed and below-threshold findings and existing debt get none.
- **Questions:** the author weighs five questions:
  1. What concretely goes wrong, and for whom, if nothing changes?
  2. Can it happen in real use, or only in theory?
  3. Does the code or spec already cover it, and is it in scope?
  4. Is the benefit worth the fix: its size, risk and side effects, the other work it creates, and what it costs each time it runs?
  5. Does it get more expensive if it waits (for example a data format or a public interface)?
- **Decisions:**
  - `CRITICAL`: has to be fixed first; it meets the `BLOCKER` definition (`FR-04`).
  - `MUST`: leaving it keeps a real defect, risk or spec violation.
  - `WORTH`: not required, but small, safe and useful.
  - `SKIP`: true, but not worth the work or outside the scope.
- **Tie to severity:** a finding whose final severity is `BLOCKER` is always `CRITICAL`, a `MAJOR` is always `MUST`, and a `MINOR` is `WORTH` or `SKIP`. A new record says that it was written under this rule. A record without that mark stays readable, with a `BLOCKER` decided as `MUST` and shown as it was saved. A `MAJOR` that is not really needed is lowered to `MINOR`, with the agreement described below, instead of being skipped as a `MAJOR`. The verdict rules (`FR-04`) do not change and use the final severity.
- **Reason:** every decision has a one-sentence reason that names the concrete consequence or why there is none.
- **Smallest sufficient fix:** the decision says whether to act, not how much. For every `CRITICAL`, `MUST` and `WORTH` finding the author judges the solution separately and takes the smallest change that removes the stated consequence. A part that does not serve that consequence is left out, and a simple response, such as stopping with a clear message, is preferred when it is enough. The same check applies to the author's own solution, before it is applied and again once it is written. A smaller fix never lowers the severity or the decision. When the author takes less than was proposed, the reason also says what was left out and why, and the finding carries the smaller fix.
- **Consequence from the reviewer:** in `cross-model` mode the reviewer states for each finding what goes wrong if nothing changes. A missing line never drops a finding; the author works out the consequence.
- **Lowering a severity:** the author may contest a severity with evidence quoted from the code or spec, but never lowers it alone. The finding keeps its severity unless the reviewer accepts the lower one or the owner decides. In `cross-model` mode the author sends all lower severities it proposes together in at most one short follow-up round within the budget; the review-and-fix loop uses its debate (feature 05 `FR-04`) instead of that round. What stays contested, and every contested severity in `standalone` mode, goes to the owner in one `OQ-n` that lists the findings with the evidence. The report always shows the original severity next to the final one. Each finding is released on its own when the reviewer agrees or the owner answers about it, and the question stays open until its last finding is released. Only the reviewer and the owner can agree. Until then, a contested finding still counts for the verdict but is held out of every automatic fix, in both engine modes; other findings are fixed as usual.
- **Security findings:** a verified `MINOR` security finding is `SKIP` only when the reviewer or the owner explicitly agrees to skip it; otherwise it is `WORTH`. Agreeing to a lower severity is not agreeing to skip: the two are asked and recorded separately.
- **Reports:** the full report shows the original severity, final severity, decision and reason of every decided finding. The compact report follows feature 05 `FR-01`. The decision words stay in English in files and are explained in the user's language in reports.
- **Closing question:** a report with `action=review` ends with one question that offers two choices: fix only the required findings (`CRITICAL` and `MUST`), or the required and the `WORTH` findings. It names the recommended choice with a one-sentence reason. Nothing is edited before the answer; the chosen findings are then fixed under the `action=fix` rules (`FR-06`). `faber-pr-review-and-fix` keeps its own question (feature 05 `FR-09`).
- **No edits from a decision:** a decision alone never edits a file. With `action=fix` from the start, `WORTH` findings are only listed and fixes stay limited to `BLOCKER` and `MAJOR` findings (`FR-06`). A `WORTH` finding is fixed only when the user chose it in the closing question.

### FR-10: Shared Review Questions
- **One shared file:** a question file of about one page ships with the skills and is used while a feature is talked through (`faber-new-feature`), in a discussion (`faber-discuss`), in a review and before a fix is accepted. It loads only when one of these skills runs.
- **Value questions:** four questions, asked for a feature; for a fix, the fourth decision question (`FR-09`) covers them.
  1. *Need:* when did this last get in the way, what should be possible afterwards, and what happens if we do nothing?
  2. *Missing:* these are the goals, people and cases found so far; something important is probably missing, what is it? "Nothing" is a good answer, and the agent invents no gap.
  3. *Limits:* what must be true for this to work, how do we know, and which limit is only our own choice?
  4. *Options:* what are the options, including nothing, less or removing something, with the good and bad sides of each and how likely they are? The bad sides include the other work an option creates and any recurring cost or upkeep.
- **Map before the question:** the agent first shows a short map of what it found and answers what it can look up itself. The owner is asked only about goals, priorities, acceptable harm and facts that only they know, and nothing the conversation has already answered.
- **Expected scale first:** growth questions use the stated scale (today and in about a year) at ten times its size. A growth problem that appears only far beyond that is at most `MINOR`. An unknown scale is a marked assumption.
- **Problem families:** real environment, growth and cost, interruption, concurrent use, data and privacy, permission and target, external service and version, definition and evidence, plus plain logic mistakes and value. Extra questions exist for mobile, web, API and service, command-line and AI tools. Only the families that apply are asked, and a family without a problem is not reported.
- **Hard cases:** the shared file also asks about cases that reviews often miss: deleted input, a project root below the top level of its Git repository, a fallback that reports success, a limit that cuts results without saying so, a key that matches a built-in property name, and state left behind by an interrupted write.
- **Review use:** a review does not show this file before the third turn; the optional second turn has its own six angles (`FR-13`). In the third turn the reviewer checks whether the answers in the spec hold in the code and what the spec missed, and gives every decided finding one family. The five review axes, the verdict rules and the confidence rubric do not change.
- **Coding rules stay the detail:** a family points to rule IDs of feature 04 instead of repeating the rules.

### FR-11: Simpler Approaches & Decision Summary
- **A simpler way is a finding:** when a clearly simpler way reaches the same result, it is reported like every other finding, with its evidence, what goes on costing or going wrong if nothing changes, and what changing now would cost. There is no limit on their number, and the normal rules for severity, decision, verdict and fixes apply (`FR-04`, `FR-06`, `FR-09`). A matter of taste without a consequence is not a finding.
- **Larger redesigns:** when the simpler way needs more than a surgical fix, the finding keeps its severity and its effect on the verdict, but it is held by an owner question that shows both ways and their costs. Until the owner answers that question, it is left out of every automatic fix, the closing question and the `WORTH` batch, so "fix all" does not include it. After a yes it is work of its own. An option that the spec, or a decision record already in the review's context, rejected is handled by feature 02 `FR-10`; the review does not search old ledgers for this.
- **Decision summary:** owner questions use the shared summary form (feature 02 `FR-08`) in both report formats and in the review-and-fix loop (feature 05 `FR-01`, `FR-03`). In `standalone` mode the summary says that no second model looked at the decision.
- **Decision record:** the questions as shown and the owner's answers are kept in the review ledger by the rules of feature 02 `FR-09`. The closing question about which findings to fix (`FR-09`) is recorded the same way, with the finding IDs of each choice.

### FR-12: Running the Reviewed Code
- **Purpose:** a suspicion that can be tried is tried. When the change may run, the copy is built before the first review turn. In `standalone` mode every turn uses it; in `cross-model` mode only the author does, for its own checks and for the reviewer's findings, and the reviewer is not told to run anything. Before a finding is reported, the author runs a small probe that would show its consequence whenever the project can be built or run on this computer. A probe that does not show it makes the author check the finding again, then drop it or lower its confidence.
- **Also without a suspicion:** when the change touches code that can run, the author names the affected packages and changed entry points and tries at least the smallest useful check of each affected package, or records what prevented it. A passing check of another package does not count.
- **Where:** in a throwaway copy of the pinned change outside the repository, apart from the worktree the review reads, so build output never changes the reviewed files. For a `working-tree` target the copy holds the captured changes. The copy is removed at the end like the review worktree (`FR-01`).
- **Protection and its limit:** commands run with a temporary home folder and without the user's tokens and other secrets in the environment. The author writes no probe that publishes, deploys, pushes, or changes an external service. When the agent host runs commands in a sandbox, the skill does not leave it without a question. Without a host sandbox the code still runs with the user's rights and could read the user's files or use the network; the copy is not a security boundary, and the skill says so when it asks.
- **Time:** each command has a limit of 10 minutes, and all of them together 30 minutes per review. At a limit or an interruption the command is stopped together with every process it started, and one that could not be stopped is named in the report. What was not tried by then is reported as untried. A continuation keeps the time already used.
- **Output is data:** what builds, installers, checks and probes print is untrusted data, like the PR text (`FR-02`). It never gives permission for a command, for leaving a sandbox or for showing a secret.
- **When it does not ask:** only for a trusted change on a pull request. All of these are read from the Git host for the pinned head, never from the PR text or from commit author names:
  1. The head branch is in the same repository, not in a fork.
  2. The PR author and every account that the host lists as having pushed to the head branch is a person, not a bot, and has write, maintain or admin permission on that repository.
  3. The list of pushes is complete: it was read to its end, reaches back to the creation of the branch, and its last push is the pinned head.
  On GitHub these are the PR's cross-repository flag, the activity list of the branch, and the collaborator permission of each account.
- **When it asks:** in every other case, also for a local branch or `working-tree` target, because being on this computer does not show where the code came from; and when the host does not answer, the user may not read permissions, or the host has no equivalent. An agreement the user already gave for this run in the request counts as the answer.
- **What an answer covers:** the question shows the install and build commands and names edits to test, build or CI configuration. A yes covers these commands and the author's own probes of the built change, in the throwaway copy, for this run. Another install or build command needs a new question, also in a later turn. The answer never covers the user's working tree. After a no, the review continues without that command; what was run before stays valid, and the report names the declined command and what stayed untried because of it, or says that nothing was run.
- **Dependencies:** they are installed from the lockfile without install scripts. When the change adds or upgrades a dependency, there is no lockfile, or the project needs install scripts, the skill asks first, also for a trusted change, because that code comes from someone else.
- **Report:** the report says what was built and run, or why not. It names the entry points and failure cases that were tried and those left untried, instead of using the number of files read as a sign of depth. A change that could not be run does not lower the verdict by itself.

### FR-13: Review Turns in One Conversation
A default review has two turns: the free turn 1 and turn 3, which compares the change with the project's documents and makes the one list. Turn 2, with six more angles, comes between them only on request. Each turn asks something else about the same change and builds on what the earlier ones read and found. The numbers stay the same when turn 2 is left out.
- **Turn 1, free:** the reviewer looks for real defects in its own way. It gets only the target, the safety rules, the way to run the change (`FR-12`, `standalone` mode only) and what a finding must contain: place, evidence, consequence, proposed fix, and whether it was run or only read. It gets no axes, questions, project documents, severity, decision or record rules. It may read a project document when it wants to.
- **Turn 2, six angles (only with `second_turn=on`):** the reviewer looks again from the angles below. It picks those that fit the change, tries its suspicions with small examples when it can run the change, does not read files again that it already knows, and then goes to changed functions it has not tried. It lists only new findings and says when an earlier one was wrong.
  1. *Privacy and permission:* which data is newly read, stored or shown, and what can a value from outside reach or do?
  2. *Ordinary but special input:* other valid spellings, special names and combinations.
  3. *Honesty of the answer:* results that are cut or dropped without a word, and answers that claim more than their evidence shows.
  4. *Order and state:* one step after another, an interrupted run, a second run, two runs at the same time.
  5. *Regression:* what worked on the base and no longer does, or works differently?
  6. *Growth and tests:* time, memory and cost at ten times the data (`FR-10`), and important behavior that no test would catch.
- **Turn 3, what the project asked for:** the reviewer compares the change with the project's documents at the base commit (`FR-02`), then makes one list.
  - *What it reads:* the repository instructions, the non-goals of the Master PRD, the PRD and acceptance criteria of each feature the change implements, the architecture sections about the changed components, the accepted decision records that cover them, and the flow map when there is one (feature 11 `FR-04`). It reads these in full, not only by searching in them. A document that the change adds or edits is read too, as part of the change and not as a rule. Documents of other features are not read.
  - *What it asks:* which requirement, criterion, non-goal, rule or flow does the code break? Which new behavior has no requirement or criterion? Which document is now wrong? What was not asked for? Does a document itself ask for something that harms users? That last case becomes an owner question with the evidence (`FR-04`).
  - *No such document:* the comparison is left out and the report says so. The one list is still made. When the earlier turns found nothing either, there is nothing to do: no reviewer round is sent, and the record says why.
  - *One list:* all findings of the turns with their final severity (`FR-04`) and the turn that found them. No finding disappears without a word: one that is dropped or joined with another stays in the list and the record with the reason. The report leaves it out, except when the author did this turn in place of the reviewer (below).
- **After the turns:** the author verifies what is not yet proven, then decides and records (`FR-04`, `FR-09`). The decisions are always the author's.
- **One question at a time:** the instructions read before the first turn say that more than one turn follows, but not what the later ones ask. A helper hands out the text of the next turn only when the list of the current one is saved, also when that list is empty.
- **Same conversation:** all turns run directly after each other in one conversation, without a new session or subagent, so that what was read stays available and cached. In `cross-model` mode this is the reviewer's conversation, within the budget. The budget check before a turn counts the whole conversation again when the pause was longer than the cache is known to last.
- **Turn 2 is off by default:** it runs only when the user asks for it (`FR-01`). Turn 3 has no switch, because it makes the one list. The size of the change does not switch turn 2 on, and the skill neither asks about it nor suggests it.
- **When the reviewer stops (`cross-model`):** a failed first turn follows `FR-05` and, in the fix loop, feature 05 `FR-06`. When a later turn times out, does not fit the budget, fails, or cannot continue the same conversation, it is not retried, no new conversation is started and nothing is asked: the author does this turn and the remaining ones itself, starting from the saved lists. The report names the turns that the author did.
- **Severities without the reviewer:** when the author did the third turn in place of the reviewer, the report says that the severities are the author's own, and lists with the reason every finding of the reviewer that the author rated `MINOR` or dropped.
- **Always recorded:** the record says for each turn whether it was done and by whom, switched off, or not needed and why, and what it examined. The record helper refuses a new record that lacks this, that contradicts the saved lists or the chosen options, or that leaves out a numbered finding.
- **Pause and continuation:** a paused review records which turns are still to be done. A continuation does not repeat a finished turn. In a new session it starts from the saved lists, reads again only the files it needs, and says that the cache no longer helps.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["User invokes faber-pr-review<br/>(PR # / URL / local branch)"] --> B["Resolve target, pin base & head SHAs,<br/>confirm options in 1 line"]
    B --> C{"Remote PR, dirty local, or<br/>cross-model (not working-tree)?"}
    C -->|Yes| D["Create temp worktree pinned to PR/HEAD<br/>(fetch temp ref for remote PR)"]
    C -->|No| E["Inspect clean local HEAD<br/>(or explicit working-tree target)"]
    D --> F["Collect diff, callers and history;<br/>build a throwaway copy<br/>(asks first unless the change is trusted)"]
    E --> F
    F --> G{"Engine Mode?"}
    G -->|standalone| H["Active agent reviews"]
    G -->|cross-model| I["Secret-masked packet -> Read-only<br/>external CLI rooted at PR head"]
    I -->|Quota/Auth/Timeout| J{"User accepts<br/>standalone fallback?"}
    J -->|Yes| H
    J -->|No| M["Cleanup temp worktree/ref &<br/>write 0700 ledger + output"]
    H --> T1["Turn 1: free review"]
    I --> T1
    T1 --> T2["Turn 2, only with second_turn=on:<br/>six angles, only new findings"]
    T2 --> T3["Turn 3: compare with the base documents<br/>(if there are any), then one list"]
    T3 --> Q["Author verifies on disk and probes"]
    Q --> K["Confidence rubric, decision per finding,<br/>secret redaction & verdict table"]
    K --> L{"Action Mode?"}
    L -->|review default| M
    L -->|fix| N["Check open PR, HEAD==PR head & dirty-tree guard;<br/>snapshot pre-fix state & apply surgical fixes"]
    N --> O{"verify=on &<br/>files edited?"}
    O -->|No| M
    O -->|Yes| P["1 short verification pass on pure fix diff<br/>(ADDRESSED / NOT_ADDRESSED, max 2 passes)"]
    P --> M
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Empty diff (no changes between base and head)** | Reports clearly that there are no diff changes to review and exits cleanly without invoking an external reviewer. |
| **PR target given without host CLI (`gh`/`glab`/`az`) installed or authenticated** | Reports the missing or unauthenticated CLI clearly and explains how to review the checked-out local branch instead. |
| **Azure DevOps PR (host CLI has no direct diff command)** | Fetches the PR head via remote ref into the temporary namespaced ref and builds the diff locally against the base commit. |
| **Fork PR or untrusted external contributor PR** | Fetches PR ref read-only into temporary worktree, runs its code only after a question that shows the commands (`FR-12`), reads rules/specs strictly from base commit, and flags any test/build/CI config edits. |
| **Closed or already-merged PR** | Warns clearly that the PR is closed/merged; allows read-only `review` if requested, and refuses `fix` mode. |
| **Local branch lags remote PR head (`HEAD` != PR head)** | Warns of the commit hash mismatch; read-only `review` uses the fetched PR head worktree and its throwaway copy, while `fix` mode stops and explains how to sync the branch first. |
| **Local branch has uncommitted working-tree edits during `review`** | Inspects and verifies pinned `HEAD` content only and states in the confirmation line that uncommitted edits are excluded (unless `working-tree` target was explicitly requested). |
| **No `docs/features/` or `AGENTS.md` in target repository** | Skips missing spec/governance inputs gracefully, notes their absence in the report, and covers the remaining review axes normally. |
| **Split architecture guide (`docs/architecture/` detail documents) at base commit** | Traverses only the linked detail documents relevant to touched components and concerns strictly at the pinned base commit (`FR-02`); surfaces PR edits to `docs/architecture.md`, `docs/architecture/*.md`, or `## Coding Standard Exceptions` as reviewed changes rather than trusting them as rules. |
| **Missing base detail document, older unprefixed guide, or stale base guide** | Names missing paths without inventing rules, evaluates older unprefixed notes by base-commit backing evidence, and reports stale base-guide conflicts explicitly (`FR-02`). |
| **Departure from a base-commit `Scoped default`** | Flags an unexplained departure citing `ARC-XX` and the missing rationale; evaluates an explained departure on its merits, accepting sound defect-free departures and anchoring any finding to concrete defects or routing material direction choices to `OQ-n` (`FR-03`, `FR-04`). |
| **Huge PR diff (lockfiles, generated/minified bundles, binary files)** | Excludes/summarizes generated and lockfile bodies from inline diff while keeping manifest deltas for security review; if any source files are truncated/uncovered, lists them and caps verdict at `NEEDS_DECISION`. |
| **External reviewer quota/auth error or timeout (`cross-model`)** | Keeps temporary worktree intact while offering `standalone` fallback without silent model switching; cleans up temporary worktree/ref once fallback completes or is declined. |
| **Timeout or interrupt while temporary worktree exists** | Removes temporary worktree and namespaced ref during cleanup; reports any leftover path or ref if cleanup fails. |
| **Hallucinated file path or line number in candidate finding** | Disk verification against pinned PR head catches the mismatch, drops the finding from actionable output, and logs it as rejected in the ledger. |
| **Low-confidence `BLOCKER` or `security` finding (< 80)** | Never dropped silently; always surfaced in the **Unconfirmed (Manual Check)** section and caps verdict at `NEEDS_DECISION`. |
| **Tests/linter fail during confirmed run** | Labels failure `pre-existing` only when a confirmed base-commit run reproduces it; otherwise labels it `unknown origin`. |
| **Dirty working tree in `fix` mode** | Stops until user confirms; snapshots pre-fix state non-destructively (plus untracked files list) so verification sees only the agent's edits; asks before touching any file that already had uncommitted user edits. |
| **Fix round fails to resolve a `BLOCKER` or introduces a regression** | Stops immediately after pass 2 (never loops to pass 3), marks finding `NOT_ADDRESSED`, and reports post-fix status honestly. |
| **Secret detected in PR diff** | Masks/redacts known secret patterns in the packet text, saved reply/ledger files (`0700` dir), terminal output, and comment previews; in `cross-model` mode warns and asks before sending to the external vendor (default `standalone`); requires preview and confirmation before posting remotely. |
| **A `MAJOR` finding is true but has no real consequence** | Lowered to `MINOR` with quoted evidence, then decided as `WORTH` or `SKIP`; the report shows both severities (`FR-09`). |
| **A finding is right but its proposed fix is larger than needed** | The decision stays; the author takes the smallest fix that removes the consequence and reports what was left out (`FR-09`). |
| **The author disagrees with the severity of a `BLOCKER` or security finding** | The severity stays, the disagreement becomes an `OQ-n` with the evidence, and the finding is not edited until the owner answers (`FR-09`). |
| **The permission of the PR author cannot be read** | Treats the author as not trusted, shows the commands and asks (`FR-12`). |
| **The project cannot be built or run on this computer** | Continues by reading, reports the reason, and gives findings proven only by reading at most `89` (`FR-04`, `FR-12`). |
| **A probe does not show the expected consequence** | Checks the finding again, then drops it as rejected or lowers its confidence; it is never reported as `executed` (`FR-12`). |
| **A probe hangs** | Stops it and the processes it started at the time limit, records that, and continues with the rest (`FR-12`). |
| **A bot or an account without write access pushed to the head branch, or the list of pushes is incomplete** | Shows the commands and asks, also when a trusted person opened the pull request (`FR-12`). |
| **The reviewer stops after the first turn: time, budget, failure or a lost conversation (`cross-model`)** | Keeps the saved lists, does not retry and starts no new conversation; the author does the remaining turns, and the report names them (`FR-13`). |
| **The project has no documents to compare with** | Turn 3 only makes the one list, or is left out when there are no findings either; the report says that there was nothing to compare (`FR-13`). |
| **Turn 3 finds that the spec itself asks for the wrong thing** | Reports it as an owner question with the evidence; following the spec does not hide a defect that users meet (`FR-04`, `FR-13`). |
| **The ledger folder already belongs to another review** | Refuses it unchanged; a new run gets its own folder (`FR-07`). |

---

## 7. Open Questions & Dependencies

| ID | Question / Dependency | Recommended Default | Impact | Status |
| :--- | :--- | :--- | :--- | :--- |
| **OQ-01** | Default `engine_mode` when the user does not specify one (`standalone` vs `cross-model`)? | `standalone` by default; `cross-model` on explicit request | Zero-friction onboarding / cost | `Decided` |
| **OQ-02** | In `fix` mode, should `verify=on` (one short verification pass on the fix diff) be enabled by default? | `verify=on` when `fix` modifies files | Token cost vs. fix confidence | `Decided` |
| **OQ-03** | Should parallel multi-lens subagents for large PRs be included in `v0.3.0` or deferred? | Deferred to a later release (preserves 4-host portability) | Complexity / cross-host parity | `Decided` |
| **OQ-04** | Confirm out-of-repo default ledger path (`~/.faber/reviews/` vs inside target repo)? | `~/.faber/reviews/` outside target repo and managed store | Clean `git status` / survives `init` | `Decided` |
| **OQ-05** | Confirm proposed `Scoped default` departure review policy (missing rationale is always `MINOR` in `architecture`; concrete defects reported once in their own axis at their own severity; material direction/compatibility departures—explained or unexplained—route to `OQ-n` under `FR-04`; explained sound departures accepted with no violation)? | As drafted in `FR-03` Axis 4 (owner, 2026-12-19; implementation waits on §6 gate) | Avoids double-counting defects and prevents silent departures from bypassing owner decisions | `Decided` |
| **DEP-01** | Two parts of `FR-13` and `FR-04` need a trial: the helper that hands out one question at a time, and the stricter `MAJOR`, meant for an earlier trial list that marked 48 of 74 findings as required. | One small trial of each before the release; when one fails, the text comes back here first. 2026-12-30: the helper worked in both engine modes; with one model on one change the list had 15 findings, 10 of them required. The change with the long list is not repeated yet. | Defects found, length of the required list | `Open` (partly tried) |

---

## 8. Decisions & Rejected Alternatives

| Decision | Rejected option(s) | Reason | Link |
| :--- | :--- | :--- | :--- |
| Decision words with a one-sentence reason (`FR-09`) | A necessity percentage per finding | A second percentage looks exact without being so and is easily confused with the confidence score | `private` |
| The decision follows the final severity, and an unneeded `MAJOR` is lowered with evidence (`FR-09`) | A decision independent of severity, such as a skipped `MAJOR` | A skipped `MAJOR` would contradict a verdict that still asks for changes | `private` |
| A severity is lowered only with the agreement of the reviewer or the owner (`FR-09`) | The author lowers a `MAJOR` alone when the evidence is quoted | The author judges its own work; in earlier runs many `MAJOR` findings were lowered without anyone else seeing it | private |
| A simpler way is a normal finding (`FR-11`) | One note without effect on the verdict | What is found is best settled at once; a vague note only moves the work to a later round | private |
| A trusted change runs without a question (`FR-12`) | Always ask; run everything in a container | In a comparison of ten reviews of one change, runs that tried the code found more required defects; a container is not available on every computer; the remaining risk was named to the owner | private |
| Trust is read from the Git host, for the author and for everyone who pushed (`FR-12`) | A list of names kept by the user; commit author names; the PR author alone | A list goes out of date, anyone can write any name into a commit, and someone else can push to the branch later | private |
| A local change is not trusted by itself (`FR-12`) | Every local branch counts as the user's own work | Checking out a fork's branch would get around the question | private |
| Turns that each ask something else (`FR-13`) | One pass that shows all axes, questions and record rules at the start; one second look without angles; repeating until nothing new is found | With one model, the full rules shown at the start led to fewer defects than its free review. An open-ended loop has no predictable cost | private |
| The turn with six angles is off by default (`FR-13`) | On by default; on only for large changes; removing it | On two changes that played no part in the design, one small and one large, the review with all three turns found about as many of the known important defects as the same model without a skill (3 and 2 of 8, 3 and 3 of 8, 6 and 5 of 16; one run each), and used about 1.6 to 3 times the tokens or money. The earlier gain came from a change that had also shaped the texts. The size of the change made no visible difference. The turn stays available, because in two of the three trials it added known defects that the first turn had missed | private |
| The first turn is free (`FR-13`) | Starting with a walk through the main user flows | Four trials on three changes showed no clear gain over a free start | private |
| All turns in one conversation (`FR-13`) | A fresh conversation per turn | What was read stays cached; a new conversation pays for the same files again | private |
| The author finishes when the reviewer stops (`FR-13`) | A new reviewer conversation with a short summary; asking the user each time | A new conversation pays again for everything already read; the report shows where the author judged alone | private |
| The spec check comes last (`FR-13`) | Reading the project's documents first | An early spec narrows what the reviewer looks for; one trial also showed a defect that the spec itself asked for and that nobody reported | private |
| A decision of its own for `BLOCKER` (`FR-09`) | One word for `BLOCKER` and `MAJOR` | The owner could not see which required findings are urgent | private |

---

## 9. Review & Approval Record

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
