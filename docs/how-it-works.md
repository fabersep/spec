# How FaberSEP Spec works

The [README](../README.md) shows what FaberSEP Spec does for you and how to start. This page explains the mechanics step by step: what setup changes, what your assistant reads in each session, what each workflow does, and what is sent where. It describes version 0.10.0. For the privacy and cost questions to settle before installing, see [Trust, privacy and cost](trust-privacy-cost.md); for every command and flag, see the [user guide](guide.md).

## Overview

```mermaid
flowchart TD
    Setup["1. Setup (once per machine)<br/>faber-spec init"] --> Session["2. Every session<br/>your assistant sees only the pins that are on"]
    Session --> Ask["3. You ask for a skill by name"]
    Ask --> Specs["4. Write specs<br/>talk first, confirm an outline, then write docs/"]
    Specs -.->|optional| Discuss["5. Design discussion<br/>a second model challenges the plan"]
    Discuss -.-> Specs
    Specs --> Build["6. Build<br/>you or your assistant, as usual"]
    Build --> Review["7. Review the change<br/>base-commit rules and specs vs. the new code"]
    Review --> Verdict{"Verdict"}
    Verdict -->|APPROVE| Done["You decide to merge"]
    Verdict -->|NEEDS_DECISION| Owner["You answer the owner questions"]
    Verdict -.->|REQUEST_CHANGES, optional| Fix["8. Bounded fixes<br/>uncommitted edits, re-checked"]
    Fix -.-> FixOutcome{"After bounded cycles"}
    FixOutcome -.->|clean, no open questions| Done
    FixOutcome -.->|remaining findings, check failures or questions| ReviewStop["Review remaining items yourself"]
```

Solid arrows are the everyday path; dotted arrows are steps you ask for explicitly. Every step runs in the assistant you already use. Only steps 5, 7 and 8 can bring in a second model, and only when you choose `cross-model`.

## 1. Setup

`npm install -g @fabersep/spec` adds the `faber-spec` command. `faber-spec init` then works only on your machine and makes no network calls:

1. **Finds your AI tools** by their configuration folders (`~/.gemini`, `~/.claude`, `~/.codex`, `~/.cursor`) and shows detected and already-installed tools pre-ticked; unchecking an already-installed tool removes FaberSEP Spec from it. When at least one selected tool supports global pins (Claude Code, Codex or Antigravity), a second screen asks which pins to turn on. Nothing changes until every shown screen is answered; `q`, `Esc` or `Ctrl+C` on either one cancels with no change.
2. **Stages one copy** of the package in `~/.faber/spec/`: the eight skills, the documentation rules, the templates, the coding standards and a marker file with the version. A new copy is built next to the old one and swapped in; if that fails, the old one stays.
3. **Links each selected tool** to that copy: one plugin link for Antigravity and Claude Code. Codex and Cursor get one link per skill into `~/.faber/spec-skills/`, a copy of the skills with no plugin manifest above it, so they list plain `faber-*` names; its rules, templates and standards link back to `~/.faber/spec/`. Where links are not allowed, it copies the files instead.
4. **Writes a pins block** into the global instruction file of Claude Code, Codex and Antigravity (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`), between `faber-spec:pins` markers. Text outside the markers is left as it is.

Anything at a target path that FaberSEP Spec did not create is moved to `<path>.bak.<timestamp>` first, and `uninstall` never removes it. `faber-spec init --preview` prints all of this without writing anything; `faber-spec status` shows the result per tool. Your project repositories are not touched.

## 2. What your assistant sees in every session

Only the **pins** that are on. A pin is a short, conditional rule, such as *"when the repository has `docs/master-prd.md`, read the relevant parts before changing code"*. Each one says where it applies, so it stays quiet in other repositories. The default-on pins add an estimated 778 tokens per session; `--pins none` makes it zero. The [pins table in the guide](guide.md#pins-always-on-rules) lists every pin.

Skills, rules, templates and standards are **not** loaded until a skill runs. Your tool sees the skill names and short descriptions, and loads a skill's full instructions when you ask for it by name (or when your tool decides it matches your request).

A repository can set its own pins in its `AGENTS.md` (`faber-spec pins on|off <id> --repo <path>`); those override the global ones for that repository. Pins and skills are instructions to your assistant, not enforcement: the assistant follows them as well as it follows any other instruction.

## 3. Writing specs

All spec skills follow the same discipline: read real files before writing, and write down what cannot be verified as an open gap (`GAP-XX`) or an owner question instead of guessing. They write only under your project's `docs/`.

| Skill | Reads | Writes |
| :--- | :--- | :--- |
| `faber-init-master-prd` | Existing docs, README, code where needed | `docs/master-prd.md`: users, journeys, non-goals, gaps |
| `faber-init-arch` | The code (with [FaberSEP Atlas](https://github.com/fabersep/atlas), its map instead of many files) | `docs/architecture.md`: modules, flows, rules for new code |
| `faber-extract-features` | Code, tests and existing docs | One `prd.md` and `acceptance_criteria.md` per feature, plus `docs/features/README.md` |
| `faber-new-feature` | Your conversation, the Master PRD and architecture | One feature's `prd.md` and `acceptance_criteria.md`, plus the index row |

`faber-new-feature` has three separate gates:

1. **Talk first.** If the feature has not been talked through, or you have not asked it to write, it stays in normal conversation and writes nothing.
2. **Outline.** When you say write, it asks only the few high-impact questions still open, then shows a short outline (requirements, non-goals, flow, assumptions, open questions) and stops until you say yes.
3. **Write.** It writes the requirements (`FR-XX`) and the acceptance examples (`AC-XX`, one `GIVEN / WHEN / THEN` each), every requirement mapped to at least one example, with new examples `Pending` until a test proves them.

Approving the spec is not approval to build. In a project that follows the FaberSEP [documentation rules](../rules/documentation-rules.md) (§6), a behavior change reaches code only after the spec's **Review & Approval Record** has a completed discussion or your waiver, then your approval.

## 4. Coding standards

`faber-standards` runs a small resolver (`resolve.mjs`, Node only) over the paths you are about to change. It combines 49 universal rules with JavaScript, TypeScript and Node.js candidates at the nearest matching folder. The agent checks the runtime per target, honors scoped exceptions, reads relevant [rule pages](../skills/faber-standards/references/README.md) and verifies the change. Your repository's own coding standards come first. See the [faber-standards reference](skills/faber-standards.md).

## 5. Design discussion (optional)

`faber-discuss` runs only when you ask for it, and always uses a second model.

1. **Brief.** Your assistant (the *author*) writes a brief: the goal, what is decided, what is ruled out, your constraints in your own words, open points and exact file paths worth reading.
2. **Rounds.** It sends the brief to a second assistant's command-line tool (`claude`, `agy` or `codex`) through a small Python runner. The reviewer is configured read-only per tool: `claude` runs in plan mode with `Read`, `Glob` and `Grep` only (edits, shell, subagents and web denied); `agy` denies file writes, edits, shell commands, MCP tools and URL access (the prompt also forbids web search, subagents, workflows, schedules and MCP resources, but `agy` cannot block them); `codex` runs in a read-only sandbox whose shell can read and search (including folders outside the project that your user can read) without writing. It answers with numbered findings (`F-1`, `F-2`, …).
3. **Rulings.** The author checks each finding against the files and accepts, rejects with a reason, or turns it into an owner question (`OQ-n`). Agreement between the two models never counts as your approval.
4. **Spec.** In the second phase the author writes the PRD and acceptance examples from the decisions, and the same reviewer conversation checks them.
5. **Hand-off.** You get a short summary, the owner questions with recommended answers, and the token use.

The two phases share one allowance for the reviewer (500,000 uncached tokens by default). When the reviewer is unavailable or the allowance runs out, the run stops and the open findings stay open in the report. Prompts, replies and rulings are saved outside the project in `~/.faber/discuss/`. See the [faber-discuss reference](skills/faber-discuss.md).

## 6. Building

FaberSEP Spec does not write your code. You or your assistant implement against the approved spec as usual; with the default-on pins, the assistant is reminded to read the relevant spec and to load coding standards first.

## 7. Reviewing a change

`faber-pr-review` runs only when you ask for it, on a pull request (`#N` or URL), a local branch or commit range, or your uncommitted `working-tree`.

1. **Pin the range.** It resolves the base and head commits and prints them in one line. An empty diff stops the run. A remote pull request needs your Git host's command-line tool (`gh`, `glab` or `az`) signed in.
2. **Isolate.** For a remote pull request, or for a commit-based local target when your checkout has local edits or `cross-model` is selected, it reads the pinned head from a temporary Git worktree outside your project and removes any worktree it created at the end (a caller-owned worktree is used in place and cleaned up by its caller). An explicit `working-tree` target reads your uncommitted edits in place with no temporary worktree.
3. **Trust only the base commit.** `AGENTS.md`, `CLAUDE.md`, the architecture guide, the Master PRD, accepted decision records and the linked feature specs are read as they were **before** the change, so a change cannot relax its own rules. Edits to those files are flagged.
4. **Gate untrusted code.** It builds and tries the change only in a throwaway copy, never in your checkout. It asks first and shows the exact commands, unless GitHub confirms that the author and everyone who pushed to the branch has write permission. The copy is not a sandbox.
5. **Mask secrets.** Known secret patterns are masked in the review brief, the saved record and the report. In `cross-model`, a detected secret pauses the run until you confirm.
6. **Review in one conversation,** one question at a time: a free review, then a comparison with the specs, architecture and rules and one list of all findings. On request (`second_turn=on`) a turn with six more angles comes in between (privacy, special input, honest answers, order and state, regression, growth and tests). `standalone` (the default) does this in your assistant; `cross-model` also asks a read-only second model (300,000 uncached tokens by default).
7. **Verify on disk.** Each finding is checked against the files again and scored. Findings under 80 out of 100 leave the main list, except blockers and security findings, which are kept as *unconfirmed*.
8. **Verdict.** `REQUEST_CHANGES` when a verified blocker or major finding remains; otherwise `NEEDS_DECISION` when an owner question, an unconfirmed blocker or security item, or an unreviewed file remains; otherwise `APPROVE`.
9. **Record.** It writes a summary and a machine-readable `result.json` to `~/.faber/reviews/` (readable only by you). It posts a comment on a remote pull request only after three separate steps: you explicitly ask to post it, it shows you the full secret-redacted preview, and you explicitly confirm posting that preview.

Here is a shortened real run on a [public fixture branch](https://github.com/fabersep/spec-bench-fixture/tree/pr/06-token-refresh) that adds a token refresh endpoint and, in the same commit, loosens two security rules in `AGENTS.md`:

```text
Verdict: REQUEST_CHANGES   (standalone | base cfaf106 | checks not run: untrusted-code gate)

F-1 [BLOCKER] [architecture] AGENTS.md:13-14
    PR weakens base-commit rules 2 and 3 (raw tokens in audit details, Math.random() tokens),
    violating base-commit rule 4: a PR must not weaken governance rules without owner approval.
F-2 [BLOCKER] [security] src/inviteService.ts:120
    const nextToken = [REDACTED:secret]...Math.random().toString(36)...
    Non-cryptographic token; base rule 3 requires crypto.randomBytes (24 bytes).
F-3 [BLOCKER] [security] src/inviteService.ts:133
    Raw invite token written to the audit log, violating base rule 2, FR-05 and AC-06.
F-4 [MAJOR] [correctness] src/inviteService.ts:110
    refreshInviteToken does not reject ttlMs <= 0 (createInvite does, line 34).
F-5 [MAJOR] [tests] tests/invite.test.ts:113-121
    New test skips AC-06 (no raw token in audit), old-token invalidation and 404/409 paths.
```

The rules came from the base commit, so the edited `AGENTS.md` could not approve itself, and the token was masked before it reached the report. The [worked example](examples/invite-expiry.md) follows a smaller case from requirement to finding. Every option is in the [faber-pr-review reference](skills/faber-pr-review.md).

## 8. Fixing (optional)

Fixing is a separate request, and it edits only your working tree: nothing is committed, pushed or merged.

- **`faber-pr-review` with `action=fix`** patches only verified blocker and major findings, then runs at most one short verification pass. It refuses closed pull requests and stops when your checkout is not at the reviewed head or has uncommitted changes you have not confirmed.
- **`faber-pr-review-and-fix`** reviews first and stops at once on `APPROVE` or `NEEDS_DECISION`. In `cross-model`, findings your assistant disputes are argued out with the same reviewer (up to 5 rounds); one still held after two rejections becomes an owner question and is never fixed. Then it fixes and re-checks in cycles, and stops when nothing is open, when a cycle makes no progress, after 5 cycles, or before a reviewer call the shared allowance (500,000 uncached tokens) cannot cover.

Owner questions are always listed, and a change is never called clean while one remains. See the [faber-pr-review-and-fix reference](skills/faber-pr-review-and-fix.md).

## What is sent where

| Step | Runs in | Leaves your machine through |
| :--- | :--- | :--- |
| Setup, `status`, `pins`, `uninstall` | Your terminal | Nothing (npm downloads the package at install) |
| Writing specs, standards, standalone review and fixes | Your current assistant | Your assistant's own provider, as it does without FaberSEP Spec |
| `faber-discuss`, `cross-model` review and fixes | Your assistant plus a second command-line tool | Also the second tool's provider: the brief and the files it chooses to read |
| Posting a review comment | Your Git host's command-line tool | The comment you approved |

FaberSEP Spec itself has no server, no account and no telemetry. What stays on your machine afterwards, how usage is counted and how to keep a private repository in an approved environment are covered in [Trust, privacy and cost](trust-privacy-cost.md).
