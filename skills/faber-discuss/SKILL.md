---
name: faber-discuss
description: Cross-model second-opinion design and spec review loop, started only when the user explicitly requests it ("faber-discuss", "discuss", /faber-discuss). The active agent (author) briefs an external read-only reviewer CLI (reviewer), loops on numbered findings until they close, drafts the PRD and BDD using FaberSEP templates and rules, has them reviewed in the same reviewer conversation, and finishes with a key-point summary and owner questions.
---

# faber-discuss — Cross-Model Design & Spec Review

Run a structured, read-only second-opinion loop with an external reviewer CLI (`agy`, `claude` or `codex`) before writing code.

**Hard guardrails:**
- Start **only** when the user explicitly asks to run `faber-discuss` / `discuss` (never on your own initiative).
- Respond to the user in the user's language; write every ledger file, brief, prompt, and spec in English (quoting the user's own constraints verbatim with an English gloss).
- Never let the reviewer edit files, run shell commands, or launch subagents/workflows.
- Never approve a spec, commit, push, or move task-tracker items inside this skill. The only record edit is the one discussion row of Step 6; never write an approval or waiver row.
- **Testing the skill itself:** always pass `--test` to `discuss_round.py` so only the cheapest test model is used (`gemini-4-hydrogen-low` for `agy`, `haiku` for `claude`, `gpt-6-luna` for `codex`).

---

## Step 1: Load Governance Rules and Templates

Locate the plugin root relative to this `SKILL.md` (`../..`, or `~/.faber/spec/` when installed as a standalone skill in Codex/Cursor), and keep these paths ready for Phase 2 (`spec`):
1. `../../rules/documentation-rules.md` (fallback: `~/.faber/spec/rules/documentation-rules.md`)
2. Feature PRD template: check repo-local `docs/templates/feature-prd.md` first; if absent, use `../../templates/feature-prd.md` (fallback: `~/.faber/spec/templates/feature-prd.md`)
3. Feature BDD template: check repo-local `docs/templates/feature-bdd.md` first; if absent, use `../../templates/feature-bdd.md` (fallback: `~/.faber/spec/templates/feature-bdd.md`)

The helper scripts `discuss_round.py` and `discuss_log.py` live directly alongside this `SKILL.md` (and at `~/.faber/spec/skills/faber-discuss/`).

Check the active repository's entry file (`AGENTS.md` or `CLAUDE.md`) and `docs/` layout so generated specs follow project conventions.

---

## Step 2: Parse Arguments and Defaults

The user may give arguments in any order or as natural language (for example: `"claude opus, 3 rounds, 300K, phase=discuss"` or `"neon medium, 4 tur"`). If the chosen reviewer is the author's own model, recommend a different model once (ideally another vendor), then follow the user's choice; with a single tool installed, a stronger model of that tool or the same model in a fresh conversation is accepted (`rules/documentation-rules.md` §6). Before Round 1, confirm in one short line what you understood (`reviewer cli/model, rounds, budget, phase1 cap, phase, topic`); ask only if a value is unclear.

| Argument | Default | Rule |
| :--- | :--- | :--- |
| `cli` | Cross-vendor opposite of `author` (`claude` if author is Antigravity; `agy` if author is Claude) | Supported: `agy`, `claude`, `codex` (only when the user names it or a `gpt-6-*` model) |
| `model` | `opus` (if `cli=claude`) / `gemini-4-neon-medium` (if `cli=agy`) / `gpt-6-sol`, effort `medium` (if `cli=codex`) | With `--test`: cheapest only (`haiku` / `gemini-4-hydrogen-low` / `gpt-6-luna`) |
| `rounds` | `5` per phase | Hard cap per phase |
| `budget` | `500000` uncached tokens total | `input + output` (including cache write); cache reads logged separately |
| `phase1` | Half of `budget` | Remaining budget goes to Phase 2 |
| `phase` | `both` | `discuss` stops after Phase 1; `spec` skips Phase 1 (uses an earlier `decisions.md` **or** runs directly on an existing spec path handed off from `faber-new-feature`) |
| `topic` | Short slug from current subject | Used for the ledger directory name |
| `ledger` | `${FABER_USER_HOME:-~}/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` | Out-of-repo (outside `~/.faber/spec/` so it survives `init`/`uninstall`); append `-2`, `-3` on collision; in-repo path only on explicit user request |

Create `<ledger>/README.md` first (arguments, start time, author and reviewer pair).

Initialize the run record before Round 1:
```bash
python3 <plugin_dir>/skills/faber-discuss/discuss_log.py init <ledger> \
  --topic <topic> --scenario <topic> \
  --author-model <author-model> --author-effort <effort> \
  --reviewer-cli <cli> --reviewer-model <model> \
  --budget <N> --rounds <N> --phase <phase> --repo <repo-path>
```

---

## Step 3: Running Each Round

1. Write the exact prompt to `<ledger>/p<phase>-r<n>-prompt.md`.
2. Execute `discuss_round.py` from the repository root (allow up to 600s command timeout):
   ```bash
   python3 <plugin_dir>/skills/faber-discuss/discuss_round.py <ledger> p<phase>-r<n> \
     --cli <cli> --model <model> [--conversation <id>] [--add-dir <path>] [--timeout 540] [--test]
   ```
3. Handle exit codes:
   - `0`: Read `<ledger>/p<phase>-r<n>-reply.md` in full. Check token totals against the phase budget and round cap.
   - `2` (quota/auth error): Stop immediately and jump to Step 6 (**End**).
   - `5` (reviewer failed to resume `--conversation` and opened a new ID): Inform the user immediately (old ID vs new ID, history lost), switch to the **Cold / New Conversation** packet built from `decisions.md` + open items, and record the new ID in `<ledger>/README.md`.
   - `3` or `4` (timeout or missing findings/`VERDICT`): Retry once (for `4`, remind the reviewer of the exact answer format). A second failure ends the run and hands open items to the user.

### Cache and Cost Discipline
- Rule findings quickly using targeted reads (`grep` or line ranges). On `agy`, the measured warm window was about 7 minutes. Aim to send the next round within that window.
- On `agy`, if more than 7 minutes passed and the previous round's input exceeded 30K tokens, start a fresh conversation (omit `--conversation`). With Codex and Claude, resume the same conversation after a short gap and use that CLI's cache behavior to estimate the cost of longer gaps.
- A fresh conversation gets a compact packet with the role, decision table, open IDs, and the excerpts needed for those open IDs.
- Estimate each round's cost before sending it (warm: prompt + reply; cold resume: last input; fresh packet: system overhead + packet) and skip the round if it would exceed remaining budget.
- Codex and Antigravity report cumulative usage on resume. The ledger subtracts the previous counters for the same session. [Codex token accounting](https://github.com/openai/symphony/blob/main/elixir/docs/token_accounting.md) · [Antigravity resume measurements](https://github.com/Enderfga/claw-orchestrator/blob/main/skills/references/multi-engine.md#google-antigravity-engine-agy)
- Claude's result `usage` is per invocation. In a local test of Claude Code 2.1.339 with a mocked API, the fresh and resumed calls each reported 20 input and 5 output tokens in `usage`. Its session-wide `modelUsage` rose to 40 input and 10 output tokens on resume.

---

## Step 4: Phase 1 — Design Discussion (`discuss`)

**Round 1 prompt (`p1-r1-prompt.md`) structure (do NOT paste raw chat transcript):**
1. **Role:** `"You are the second reviewer in a design discussion. Find what is wrong, missing, or unclear; do not agree to be polite. Read files from disk; do not edit files, run commands, or use subagents, workflows, schedules, or web search."`
2. **Goal:** What we are designing and why (a few sentences).
3. **Decided so far:** Numbered list.
4. **Ruled out:** Option, who ruled it out, why.
5. **Owner constraints:** User's exact words verbatim (plus English gloss if not English).
6. **Open points:** Unresolved questions or trade-offs.
7. **Files worth reading:** Specific absolute paths and relevant line ranges (never "read the whole repo").
8. **Owner-decision boundary:** Money/billing, store/console, user-visible product changes, scope, and data deletion belong to the project owner — list them under `## Owner questions` (`OQ-n`), never decide them.
9. **Answer format:**
   - Findings as `F-n [BLOCKER|MAJOR|MINOR] [OPEN|CLOSED]` with **Claim**, **Evidence** (quote or `path:line`), and **Proposed change** (at most 12 per round).
   - Separate `## Owner questions` (`OQ-n`) section.
   - Final line: `VERDICT: CONTINUE | DONE` (limit ~800 words).

**Author Rulings & Round N > 1:**
- Verify each finding against the actual files on disk before ruling.
- Record every ruling via `discuss_log.py rule <ledger> <round-tag> F-n --ruling ACCEPT|REJECT|PARTIAL|OWNER|SETTLED --reason valid|wrong-claim|out-of-scope|already-covered|owner-decides --note "<one line>"`. (Use `--by owner` when the user rules directly.)
- Round `N > 1` prompt opens with the ruling table (`ID | ruling | reason or change`) plus any verbatim owner answers, then instructs: `"Reply only on rulings you contest and on new BLOCKER or MAJOR items. Mark accepted IDs CLOSED. Do not reopen OWNER items. New MINOR items only in round 1 of a phase. Before outputting DONE with no findings, confirm you checked edge cases, failure modes, the project entry file (AGENTS.md / CLAUDE.md), and owner constraints."`

**Phase 1 Stop Rules:**
- Stop when `VERDICT: DONE` and zero `BLOCKER`/`MAJOR` findings remain `OPEN`, or at the round cap / Phase 1 budget.
- **Stalemate:** Any finding still `OPEN` after the author's second `REJECT` becomes `STALEMATE` and moves to the owner list.
- Write `<ledger>/decisions.md` (decision table of closed IDs, owner questions, stalemates).
- **Phase 2 outline-gate exemption (`OWNER` items):** An **`OWNER` item** is any finding routed to `OWNER` or `STALEMATE` in `decisions.md` that requires an owner decision.
  - If **any** `OWNER` item remains after Phase 1, stop here, jump to **End**, present the outline and owner questions, and write spec files only after the owner answers and says yes (via `phase=spec` or `continue`).
  - If **zero** `OWNER` items remain after Phase 1, Phase 2 is explicitly exempt from `faber-new-feature`'s outline confirmation pause (keeping the reviewer's prompt cache warm, with `decisions.md` acting as the confirmed outline) and proceeds directly to Step 5.

---

## Step 5: Phase 2 — Spec Review (`spec`)

1. **Scope & spec preparation:**
   - **Direct `phase=spec` handoff (no `decisions.md`):** `phase=spec` accepts an existing spec path directly without requiring `decisions.md`. Determine scope deterministically per `rules/documentation-rules.md` §6: a spec counts as **new** when it has no `approval` rows in its Review & Approval Record and is absent on the base branch (`whole spec`); a **change to an existing spec** identifies changed items from the diff against the base branch or from the `faber-new-feature` handoff list (scope: changed items and what they touch); when unsure, fall back to `whole spec`.
   - **From Phase 1 (`both` or `spec` with `decisions.md`):** For a **new** feature, write `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md` (`status: draft`) and give the reviewer both files in full (scope `whole spec`). For a change to an **existing** spec, edit only the changed items, keep the Review & Approval Record and the status lifecycle (a `verified` spec with a behavior change moves to `in_review`), and scope the review to the changed items and what they touch. Follow `../../rules/documentation-rules.md` and the template lookup order from Step 1 (`docs/templates/` first, then `../../templates/`, then `~/.faber/spec/templates/`), plus any target-repo spec rules. Update `docs/features/README.md`.
2. Before each Phase 2 round, snapshot both files to `<ledger>/snapshots/p2-r<n>-prd.md` and `<ledger>/snapshots/p2-r<n>-acceptance_criteria.md`. The snapshots are what the reviewer reads in that round; never edit them afterwards.
3. **Round 1 prompt** (continuing the same `--conversation` when warm): give exact paths to this round's PRD and BDD snapshots, the governance rules, and `<ledger>/decisions.md` (when present); instruct `"Read the files from disk, not from your memory of the discussion"`; check:
   - (a) **Traceability:** every Phase 1 decision is in the PRD, every `FR-XX` maps to `AC-XX` scenarios.
   - (b) **Testability:** atomic, observable `GIVEN / WHEN / THEN` with zero code identifiers or placeholders.
   - (c) **Consistency:** PRD, BDD, and project rules agree.
   - (d) **Boundaries:** non-goals and failure modes are explicit.
   Continue finding numbering (`F-n`).
4. **Rounds 2+:** send the ruling table, this round's snapshot paths, and the unified diff from the previous round's snapshots (`snapshots/p2-r<n-1>-*`) to the current pair. On resume, tell the reviewer to read the diff first, then re-read only the changed line ranges in the current snapshots. When starting fresh, include the excerpts the reviewer needs to evaluate the open findings.
5. **Decisions section:** when you finalize the spec, add a row to the PRD's **Decisions & Rejected Alternatives** section for each finding whose outcome rejected a concrete alternative that someone is likely to propose again, with the ledger as the link (`private` when the ledger is outside the repository). Findings that only fixed wording, added a missing case or clarified scope are not decisions. Follow the section's guidance in the template; do it before the final round so the reviewer reads it.
6. Apply the same stop rules against remaining budget.

---

## Step 6: End of Run

1. Close the log and generate stats/transcript:
   ```bash
   python3 <plugin_dir>/skills/faber-discuss/discuss_log.py end <ledger> --reason done|cap|budget|error|stalemate|zero-progress
   python3 <plugin_dir>/skills/faber-discuss/discuss_log.py stats <ledger>
   ```
2. **Record the discussion row** (only when the run reviewed spec text, `phase=spec` or `both`; a `phase=discuss` run writes no row). Append one row to the feature PRD's **Review & Approval Record** (add the section from the template if it is missing): date, `discussion`, scope (IDs, an ID-less item by section and first words, or `whole spec`), author model, reviewer model, outcome, ledger reference (a publishable path, or `private` when the ledger is outside the repository or the repository is public).
   - Outcome: `done` only when the run ended `done` with no `BLOCKER`/`MAJOR` left `OPEN`, `OWNER` or `STALEMATE`; a `BLOCKER`/`MAJOR` left with the owner or in stalemate gives `stalemate`; `cap`, `budget` and `error` map to themselves; `zero-progress` gives `stopped`.
   - Before appending a `done` row, compare the current scoped PRD and acceptance criteria text with the snapshot pair of the final round the reviewer answered. Every item that differs is not covered: leave it out of the row's scope (for example `whole spec except AC-04`), name it in the report, and say that it needs a new review or the owner's waiver before approval.
   - If the row cannot be written, say so in the report: the gate stays closed for the change.
3. Write `<ledger>/summary.md` (English).
4. Present to the user (in the user's language):
   - A short key-point summary of the design and spec for a simple `yes` / `no` approval.
   - Numbered owner questions (`OQ-n`) with recommended defaults.
   - Open `MINOR` items.
   - The stats table from `discuss_log.py stats`, the latest `conversation_id`, and how the run ended.
   - The recorded row and the next step: the owner's approval row (after `done`), or a new discussion or the owner's waiver (after any other outcome).

---

## Step 7: Continue (`/faber-discuss continue`)

Syntax: `continue [rounds=2] [budget=100K] [phase=last] [topic] [note]`
- In a new session without `topic`, list recent ledger folders and ask which one to resume — never resume silently.
- Read `<ledger>/decisions.md` and the latest `conversation_id`.
- Quote the user's note verbatim, state which `OQ` or decision it updates, and reset stalemate counts for touched IDs. For spec review, use the Phase 2 round 2+ snapshot instructions.
- Follow **Cache and Cost Discipline** for the selected CLI and finish with Step 6 (**End**).

---

## Definition of Done

- [ ] Ledger (`README.md`, `run.json`, round prompts/replies, `decisions.md` when Phase 1 completed, `summary.md`) is complete and closed via `discuss_log.py end` and `stats`.
- [ ] Every finding was verified on disk before ruling; no files were edited by the reviewer, and no spec was approved, committed, pushed, or moved in a task tracker.
- [ ] For `phase=spec` or `both`, one `discussion` row was appended to the feature PRD's **Review & Approval Record** (or an unwriteable row was reported), and uncovered snapshot diffs were excluded from scope.
- [ ] User summary includes key design/spec points, numbered `OQ-n` with defaults, open `MINOR` items, stats table, `conversation_id`, and next step.
