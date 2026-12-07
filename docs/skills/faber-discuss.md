# `faber-discuss` — Cross-Model Design & Spec Review

Run a structured, read-only second-opinion loop with an external reviewer CLI (`claude`, `agy`, or `codex`) before writing code. Your active agent (**author**) briefs the second model (**reviewer**), closes numbered findings (`F-1`, `F-2`, …) round by round against real files on disk, drafts the feature PRD and BDD, has the reviewer verify them in the same conversation, and hands you a concise summary with numbered yes/no owner questions (`OQ-n`).

- **Invocation:** Runs **only** when you explicitly ask for `faber-discuss`, `discuss`, or `/faber-discuss` (never unprompted).
- **Prerequisites:** Python 3 and a signed-in external reviewer CLI (`claude`, `agy`, or `codex`).

---

## How to Use It (Examples: Simple → Detailed)

Arguments can be given in **plain natural language** in any order or as **`key=value` parameters**. Before Round 1, the skill confirms the parsed settings in one short line.

### Level 1 — Simplest (Defaults)

Runs both phases (Phase 1 design discussion + Phase 2 PRD & BDD review) with the opposite vendor's default model (`opus` if you are in Antigravity; `gemini-4-neon-medium` if you are in Claude Code), up to 5 rounds per phase and a 500K uncached token budget:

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

*(If you run `continue` in a fresh chat without naming `topic`, the skill lists recent ledger folders and asks which one to resume — it never resumes silently.)*

### Level 5 — Custom Ledger Path & Smoke Testing

- Custom ledger folder:
  > *"/faber-discuss cli=claude model=opus topic=billing-v2 ledger=docs/reviews/custom-billing"*
- Testing the skill itself (`--test` allows only the cheapest test models: `haiku`, `gemini-4-hydrogen-low` or `gpt-6-luna`):
  > *"Test `faber-discuss` with `--test` on a small design topic."*

---

## All Parameters, Allowed Values & Defaults

### Initial Run (`/faber-discuss`)

| Parameter | Default | Allowed Values | Behavior |
| :--- | :--- | :--- | :--- |
| `cli` | Opposite vendor of active agent (`claude` or `agy`) | `claude`, `agy`, `codex` | External reviewer CLI to invoke via `discuss_round.py`. |
| `model` | `opus` (`claude`), `gemini-4-neon-medium` (`agy`) or `gpt-6-sol` (`codex`) | Any model supported by the chosen CLI | With `--test`, strictly restricted to `haiku` (`claude`), `gemini-4-hydrogen-low` (`agy`) or `gpt-6-luna` (`codex`). |
| `rounds` | `5` | Positive integer | Hard round cap **per phase**. |
| `budget` | `500000` | Positive integer (uncached tokens) | Total uncached token budget (`input + output`, including cache writes; cache reads logged separately). |
| `phase1` | Half of `budget` | Positive integer | Uncached token cap for Phase 1; remainder goes to Phase 2. |
| `phase` | `both` | `both`, `discuss`, `spec` | `discuss`: Phase 1 only. `spec`: Phase 2 only (uses prior `decisions.md` or runs directly on an existing spec path handed off from `faber-new-feature`). `both`: Phase 1 then Phase 2. |
| `topic` | Short slug from current subject | Slug string | Used to name the ledger directory. |
| `ledger` | `${FABER_USER_HOME:-~}/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` | Directory path | Out-of-repo default (outside `~/.faber/spec/`); appends `-2`, `-3` on collision; in-repo path only on explicit user request. |

### Resume Run (`/faber-discuss continue`)

| Parameter | Default | Behavior |
| :--- | :--- | :--- |
| `rounds` | `2` | Additional rounds allowed in the continuation. |
| `budget` | `100000` | Additional uncached token budget. |
| `phase` | `last` | Resumes the last active phase (or specify `discuss` / `spec`). |
| `topic` | Prompted if omitted | Matches an existing ledger directory. |
| `note` | Optional | Your verbatim answers to `OQ-n` or new constraints; resets stalemate counts for touched IDs. |

---

## How the Two-Phase Loop Works

```mermaid
flowchart TD
    A["Parse args & confirm in 1 line<br/>Init ledger + discuss_log.py"] --> B["Phase 1 Round 1 (p1-r1)<br/>Structured brief -> Read-only reviewer"]
    B --> C["Reviewer returns F-n findings,<br/>OQ-n questions, VERDICT: CONTINUE | DONE"]
    C --> D["Author verifies each F-n on disk &<br/>records ruling (ACCEPT / REJECT / PARTIAL / OWNER)"]
    D --> E{"VERDICT: DONE &<br/>no open BLOCKER/MAJOR,<br/>or cap/budget hit?"}
    E -->|No| F["Phase 1 Round N+1<br/>Send ruling table + owner answers<br/>(2nd REJECT on same F-n -> STALEMATE)"]
    F --> C
    E -->|Yes| G["Write decisions.md"]
    G --> H{"Any BLOCKER in<br/>OWNER or STALEMATE,<br/>or phase=discuss?"}
    H -->|Yes| Z["End: discuss_log.py end + stats,<br/>write summary.md & present key points"]
    H -->|No| I["Phase 2: Draft new (draft) or update existing (in_review)<br/>PRD + BDD; snapshot files before each round"]
    I --> J["Phase 2 Round 1..N (p2-rN)<br/>Reviewer checks traceability, testability,<br/>consistency & boundaries"]
    J --> K{"VERDICT: DONE &<br/>no open BLOCKER/MAJOR,<br/>or cap/budget hit?"}
    K -->|No| L["Patch PRD/BDD, snapshot,<br/>send ruling table + diff -u"]
    L --> J
    K -->|Yes| Z
```

### Key Mechanics

- **Strictly read-only reviewer:** The reviewer can read files from disk, but writing/editing files, subagents, workflows, schedules, and web search are denied (`agy` permission deny list; `claude` plan mode with `Read`, `Glob`, `Grep` only; `codex` read-only sandbox).
- **Rulings & Stalemate rule:** After every round, the author checks each finding against actual files on disk and logs a ruling (`ACCEPT`, `REJECT`, `PARTIAL`, `OWNER`, `SETTLED`) via `discuss_log.py`. Any finding still `OPEN` after the author's second `REJECT` becomes `STALEMATE` and is escalated to the owner.
- **Owner-decision boundary:** Money/billing, store/console actions, user-visible product changes, scope, and data deletion always go to `## Owner questions` (`OQ-n`) — neither model decides them. If a `BLOCKER` sits in `OWNER` or `STALEMATE` at the end of Phase 1, the skill stops before Phase 2 so you can decide first and rerun with `phase=spec`.
- **Cache & cost discipline:** If >7 minutes elapse between rounds and previous input exceeded 30K tokens (cold cache), the skill opens a fresh reviewer conversation with a compact packet built from `decisions.md` + open IDs instead of paying to re-send stale history.
- **Resilient error handling:** Exit code `2` (quota/auth) stops immediately; `5` (reviewer failed to resume `--conversation`) warns you and switches to a cold-packet conversation; `3`/`4` (timeout/malformed output) retries once before handing open items to you.

---

## Outputs & Ledger Structure

```text
<ledger>/
├── README.md           # Arguments, start time, author/reviewer pair, conversation IDs
├── decisions.md        # Closed decision table, owner questions (OQ-n), stalemates
├── summary.md          # Final English summary
├── stats.md            # Token and round statistics from discuss_log.py
├── p1-r1-prompt.md     # Exact prompt sent to reviewer
├── p1-r1-reply.md      # Raw reviewer reply
└── snapshots/          # Phase 2 PRD & BDD snapshots before each round
```

In Phase 2 (`spec` / `both`), the skill also writes new `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md` (`status: draft`) — or updates an existing spec (moving a `verified` spec with a behavior change to `in_review`) — and updates `docs/features/README.md`.

---

## Safety Guardrails

- Never approves a spec, commits, pushes, or moves task-tracker items; its only record edit is one discussion row in the feature PRD's Review & Approval Record (`done` only when no blocker or major finding is open, with the owner, or in stalemate; a `phase=discuss` run writes none).
- Never lets the reviewer edit files, execute shell commands, or launch subagents/workflows.
- Always presents a short key-point summary and numbered `OQ-n` questions with recommended defaults in your language so you can approve with a quick yes/no.
