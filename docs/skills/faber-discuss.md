# `faber-discuss` — Cross-Model Design & Spec Review

Run a structured, read-only second-opinion loop with an external reviewer CLI (`claude`, `agy`, or `codex`) before writing code. Your active agent (**author**) briefs the second model (**reviewer**), closes numbered findings (`F-1`, `F-2`, …) round by round against real files on disk, drafts the feature PRD and BDD, has the reviewer verify them in the same conversation, and hands you a concise summary with numbered yes/no owner questions (`OQ-n`).

- **Invocation:** Runs **only** when you explicitly ask for `faber-discuss`, `discuss`, or `/faber-discuss` (never unprompted).
- **Prerequisites:** Python 3 and a signed-in external reviewer CLI (`claude`, `agy`, or `codex`).

---

## How to Use It (Examples: Simple → Detailed)

Arguments can be given in **plain natural language** in any order or as **`key=value` parameters**. Before Round 1, the skill confirms the parsed settings in one short line.

> **Before you start:** a second model reads your proposal, constraints and whole spec documents, and can open project files. Discussion has no round cap unless you set one. See [Trust, privacy and cost](../trust-privacy-cost.md).

### Level 1 — Simplest (Defaults)

Runs both phases (Phase 1 design discussion + Phase 2 PRD & BDD review) with the opposite vendor's default model (`opus` if you are in Antigravity; `gemini-4-neon-medium` if you are in Claude Code) and a shared 500K uncached reviewer token budget. There is no default attempt cap:

- Natural language:
  > *"Run `faber-discuss` on this design."*
  > *"Let's run `faber-discuss` on the new export feature."*
- Slash command:
  > *"/faber-discuss"*

### Level 2 — Choosing Reviewer Model, Rounds & Budget

- Natural language:
  > *"Run `faber-discuss` with claude opus, 3 rounds, 300K."*
  > *"Run `faber-discuss` using agy gemini-4-neon-medium, 4 rounds, 400K budget."*
- Parameter style:
  > *"/faber-discuss cli=claude model=opus rounds=3 budget=300000"*
  > *"/faber-discuss cli=agy model=gemini-4-neon-medium rounds=4 budget=400000 phase1=200000"*

### Level 3 — Running Only One Phase

Run **only** the design discussion (stop before drafting PRD/BDD):

- Natural language:
  > *"Run `faber-discuss` on this architecture, design discussion only."*
- Parameter style:
  > *"/faber-discuss phase=discuss rounds=3 budget=250000 topic=auth-migration"*

Skip Phase 1 and draft/review the spec from an existing `decisions.md`:

- Natural language:
  > *"Run `faber-discuss` phase=spec using the decisions from our last review."*
- Parameter style:
  > *"/faber-discuss phase=spec topic=auth-migration budget=200000"*

### Level 4 — Continuing an Existing Review (`/faber-discuss continue`)

After answering `OQ-n` owner questions or adjusting constraints, resume a previous ledger:

- Natural language:
  > *"Continue `faber-discuss` on `auth-migration`: OQ-1 yes (use OAuth2), OQ-2 no (keep local sessions)."*
- Parameter style:
  > *"/faber-discuss continue rounds=2 budget=100000 phase=last topic=auth-migration note='OQ-1 yes, OQ-2 no'"*

*(An explicit ledger or an unambiguous current-run reference resumes directly. If the target is ambiguous, the skill lists recent ledgers and asks which one to resume.)*

### Level 5 — Custom Ledger Path & Smoke Testing

- Custom ledger folder:
  > *"/faber-discuss cli=claude model=opus topic=billing-v2 ledger=docs/reviews/custom-billing"*
- Testing the skill itself (`--test` allows only the cheapest test models: `haiku`, `gemini-4-hydrogen-low` or `gpt-6-luna`):
  > *"Test `faber-discuss` with `--test` on a small design topic."*

For the current revision, use the [live smoke-check procedure](../testing/faber-discuss-live.md): one disposable CSV-export fixture, an actual critical-question pause and scripted answer, spec generation/review, and an artifact-based checklist. It specifies `gpt-6-luna` at `low` effort, limits and evidence to retain. Reading the skill and answering hypothetical cases does not replace this workflow check.

---

## All Parameters, Allowed Values & Defaults

### Initial Run (`/faber-discuss`)

| Parameter | Default | Allowed Values | Behavior |
| :--- | :--- | :--- | :--- |
| `cli` | Opposite vendor of active agent (`claude` or `agy`) | `claude`, `agy`, `codex` | External reviewer CLI to invoke via `discuss_round.py`. |
| `model` | `opus` (`claude`), `gemini-4-neon-medium` (`agy`) or `gpt-6-sol` (`codex`) | Any model supported by the chosen CLI | With `--test`, strictly restricted to `haiku` (`claude`), `gemini-4-hydrogen-low` (`agy`) or `gpt-6-luna` (`codex`). |
| `rounds` | None | Positive integer | Optional attempt cap per phase, including retries. |
| `budget` | `500000` | Positive integer (uncached tokens) | Reviewer uncached allowance across phases/attempts (`input + output`, including cache writes; cache reads separately). Author usage is reported separately when available. |
| `phase1` | None | Positive integer | Optional Phase 1 token ceiling. This reserves the rest of the allowance for Phase 2. |
| `phase` | `both` | `both`, `discuss`, `spec` | `discuss`: Phase 1 only. `spec`: Phase 2 only (uses prior `decisions.md` or runs directly on an existing spec path handed off from `faber-new-feature`). `both`: Phase 1 then Phase 2. |
| `topic` | Short slug from current subject | Slug string | Used to name the ledger directory. |
| `ledger` | `${FABER_USER_HOME:-~}/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` | Directory path | Out-of-repo default (outside `~/.faber/spec/`); appends `-2`, `-3` on collision; in-repo path only on explicit user request. Created readable only by you; see **Private records** below. |

### Resume Run (`/faber-discuss continue`)

| Parameter | Default | Behavior |
| :--- | :--- | :--- |
| `rounds` | No increment | Explicit additional attempts for a saved cap, or an explicit cap for the continuation segment of an uncapped run. |
| `budget` | No increment | Explicit value adds reviewer allowance to the original cumulative ceiling; omission keeps the remaining allowance. |
| `phase` | `last` | Resumes the last active phase (or specify `discuss` / `spec`). |
| `ledger` / `topic` | Current run if unambiguous | Accepts a ledger path or topic; asks only when the target is ambiguous. |
| `note` | Optional | Your verbatim answers to `OQ-n` or new constraints; resets stalemate counts for touched IDs. |

---

## How the Two-Phase Loop Works

<p align="center">
  <img src="../assets/faber-discuss.svg" alt="faber-discuss cross-model loop: the author agent briefs a strictly read-only external reviewer model on numbered findings F-1 to F-n, drafts the PRD and BDD from closed decisions, and hands you a short summary with numbered owner questions OQ-n." width="920">
</p>

```mermaid
flowchart TD
    A["Parse args, initialize ledger and write brief"] --> A1{"Known critical choice?"}
    A1 -->|Yes| A2["Save checkpoint and ask<br/>Resume with verbatim answer"]
    A1 -->|No| B["Phase 1 first attempt<br/>Structured brief to read-only reviewer"]
    A2 --> B
    B --> C["Reviewer returns F-n findings,<br/>OQ-n questions, VERDICT: CONTINUE | DONE"]
    C --> D["Author verifies each F-n on disk &<br/>records ruling (ACCEPT / REJECT / PARTIAL / OWNER)"]
    D --> D1{"New critical choice?"}
    D1 -->|Yes| D2["Save checkpoint and ask<br/>Resume with verbatim answer"]
    D1 -->|No| E{"VERDICT: DONE &<br/>no open BLOCKER/MAJOR,<br/>or cap/budget hit?"}
    D2 --> E
    E -->|No| F["Phase 1 Round N+1<br/>Send ruling table + owner answers<br/>(2nd REJECT on same F-n -> STALEMATE)"]
    F --> C
    E -->|Yes| G["Write decisions.md"]
    G --> P{"phase=discuss?"}
    P -->|Yes| Z["End: discuss_log.py end + stats,<br/>write summary.md & present key points"]
    P -->|No| I["Phase 2: Draft new (draft) or update existing (in_review)<br/>PRD + BDD; snapshot files before each round"]
    I --> J["Phase 2 Round 1..N (p2-rN)<br/>Reviewer checks traceability, testability,<br/>consistency & boundaries"]
    J --> K{"VERDICT: DONE &<br/>no open BLOCKER/MAJOR,<br/>or cap/budget hit?"}
    K -->|No| L["Patch PRD/BDD, snapshot,<br/>send ruling table + diff -u"]
    L --> J
    K -->|Yes| Z
```

### Key Mechanics

- **Worth doing, not only true:** every valid finding gets a decision (`CRITICAL`, `MUST`, `WORTH` or `SKIP`) with a one-sentence reason, and the smallest fix that solves it. The ruling helper refuses a valid ruling without one. The end report shows the table, including every finding whose severity was lowered. The rule is described in [`faber-pr-review`](faber-pr-review.md#is-it-worth-fixing-must--worth--skip).
- **Shared questions:** the reviewer gets the value questions, the expected scale and the problem families that apply, from the shared [review questions](../../skills/faber-pr-review/review-questions.md).
- **Alternatives:** for each main decision the reviewer gives its own options before it sees the author's, and the two lists are compared.
- **Decision summary and record:** you get each decision in a short plain form ([decision summary](../../skills/faber-pr-review/decision-summary.md)): the result, the effect on you, rejected options, each model's view, the basis and how sure the author is. The text you saw and your answer are kept together in the private ledger (`owner-decisions.jsonl`), so a later problem can be traced to the step that let it through.
- **Rules can be questioned:** the summary names the limits the agent chose itself, and the models may question any rule with evidence. An approved rule still changes only with your approval.
- **Your comments are kept:** what you say about a finding or a spec is saved in your own words in the private ledger, before the agent acts on it, together with what it changed. `discuss_log.py check-records <ledger>` names records a run should have and does not. Nothing of this goes into the repository.
- **Strictly read-only reviewer:** The reviewer can read files from disk, but not write or edit them. `claude` runs in plan mode with `Read`, `Glob` and `Grep` only; `codex` runs in a read-only sandbox; `agy` denies file writes, edits, shell commands, MCP tools and URL access. For `agy`, web search, subagents, workflows, schedules and MCP resources are forbidden only by the prompt, not blocked.
- **Rulings & Stalemate rule:** After every round, the author checks each finding against actual files on disk and logs a ruling (`ACCEPT`, `REJECT`, `PARTIAL`, `OWNER`, `SETTLED`) via `discuss_log.py`. Any finding still `OPEN` after the author's second `REJECT` becomes `STALEMATE` and remains visible in the final outcome; pause for an owner answer only when a critical decision is needed.
- **Risk-based decisions:** Ask about unresolved material financial consequences, data loss/destructive migration, security/permissions, consequential platform settings or substantial scope changes. For low-risk reversible choices within scope, choose a reasoned default, have the reviewer check it and report every choice at the end. Explicit user instructions take precedence; existing owner decisions are reused. Choosing a default never closes an unresolved technical blocker or grants spec approval. New-feature still clarifies scope with the user.
- **Execution context:** A fresh task-only session runs directly. A busy session uses a fresh author subagent of the same model/effort, without inherited chat history. No recursive author delegation; unsupported isolation produces a context-growth warning. `brief.md` has fixed headings for goal, scope, decisions, alternatives, owner constraints, assumptions, files/review scope, settings/limits and resume state.
- **Questions and continuation:** A critical choice known from the brief is checkpointed before the first reviewer call. If review reveals the choice, checkpoint it before another round. Resume the same author and any existing reviewer session where supported. Cache retention is not guaranteed. Direct spec-only runs can continue without Phase 1 decisions. Continue appends rounds and events, preserves old snapshots, and counts any explicit additional allowance cumulatively.
- **Claude reviewer from a sandboxed agent:** When the host's sandbox (for example in Codex) blocks Claude Code's session folder, the runner keeps the conversation in the ledger so later rounds can resume it. No sandbox profile or extra sign-in is needed. If the runner prints `NOT RESUMABLE`, approve running it outside the sandbox.
- **Cache & cost discipline:** Apply the measured seven-minute / 30K cold-cache rule to `agy`. Codex and Claude resume their reviewer conversation after short gaps; longer gaps use the CLI-specific policy. Fresh reviewer conversations receive a compact packet. Report reviewer usage, author usage and main-context growth separately; unavailable measurements are unknown.
- **Retry handling:** Exit code `2` stops the run on quota, auth or missing CLI. Exit code `5` reports the lost reviewer conversation and switches to a cold packet. A recoverable `3`/`4` failure can be retried once with a fresh tag within the attempt and token limits. The runner rejects reused tags before launching the reviewer. Exit code `7` is a budget stop before dispatch; exit code `8` means the ledger, its run record or its usage records need the recovery step it prints, also before dispatch.
- **Unknown reviewer usage:** Every launch passes an estimate, and the runner checks it against the saved allowance and reserves it under a per-ledger lock before the reviewer starts, so two launches cannot spend the same remainder. A call that times out, is interrupted or replies without usage keeps its estimate reserved: unknown usage is never counted as zero. Record the real amount later with `discuss_log.py reconcile <ledger> <tag> --measured N --source "..."`; an older attempt with no estimate stops further launches until you record a reservation or a measured amount. On Codex and agy, a later resumed round of the same conversation and phase that already includes the unknown work releases the reservation instead of counting it twice. Reports show measured usage, reserved estimates and the remaining allowance on separate lines; reserved amounts are estimates, not provider charges, and the allowance is not a spending cap.

---

## Outputs & Ledger Structure

```text
<ledger>/
├── README.md           # Arguments, start time, author/reviewer pair, conversation IDs
├── brief.md            # Standard input header, scope, constraints and limits
├── checkpoint.md       # Saved phase, caps, open IDs and session handles
├── continuations.jsonl # Continuation events and allowance increments (discuss_log.py continue)
├── usage.jsonl         # Reservations or measured amounts recorded later (discuss_log.py reconcile)
├── decisions.md        # Closed decisions, assumptions (A-n), owner questions, stalemates
├── summary.md          # Final English summary
├── stats.md            # Token and round statistics from discuss_log.py
├── p1-r1-prompt.md     # Exact prompt sent to reviewer
├── p1-r1-attempt       # Reserved tag and its estimate, kept if the runner is interrupted
├── p1-r1-reply.md      # Raw reviewer reply
└── snapshots/          # Phase 2 PRD & BDD snapshots before each round
```

### Private records

Records hold prompts, your constraints verbatim, spec snapshots, file excerpts and reviewer replies, so the ledger is private from its first write: `discuss_log.py init` creates the folder readable only by you (`0700`, files `0600`) before any other record, and every helper call removes group and other access from files written later. It refuses, without writing anything, a path that is a link or a file, belongs to another user, sits under a folder other users can change (unless it has the sticky bit, like `/tmp`), or already holds other content. Links, hard links or special files inside a ledger stop the helpers. Continuing an older ledger tightens its permissions without changing its records. `faber-pr-review` ledgers follow the same rules.

Limits: only POSIX permission bits are checked, so access control lists that grant more access are not detected; Windows and some network or synced folders do not enforce these permissions (on Windows the helper continues with a note; elsewhere it stops when owner-only access cannot be confirmed); administrators can still read the files; backup and sync tools keep their own copies; and an in-repo ledger can be committed unless the repository ignores it. To remove a record, delete that run's folder.

In Phase 2 (`spec` / `both`), the skill also writes new `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md` (`status: draft`) — or updates an existing spec (moving a `verified` spec with a behavior change to `in_review`) — and updates `docs/features/README.md`.

---

## Safety Guardrails

- Never approves a spec, commits, pushes, or moves task-tracker items; its only record edit is one discussion row in the feature PRD's Review & Approval Record (`done` only when no blocker or major finding is open, with the owner, or in stalemate; a `phase=discuss` run writes none).
- Never lets the reviewer edit files, and tells it not to launch subagents or workflows (a request only, not a block, for `agy`). Shell execution is denied for `agy`/`claude`; Codex uses its read-only sandbox for reading/searching.
- Always presents a short key-point summary and numbered `OQ-n` questions with recommended defaults in your language so you can approve with a quick yes/no.
