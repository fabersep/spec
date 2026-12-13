# faber-discuss live smoke check

Run the revised workflow once on a disposable fixture in a fresh, small author session, then inspect its artifacts against the checklist below. This checks execution, not whether a model can explain the skill. A hypothetical question-and-answer probe is not evidence that the workflow ran.

## Scope and settings

- Use the exact repository `skills/faber-discuss/SKILL.md` and its sibling helpers, rules and templates. Record the source commit and a hash or saved diff of uncommitted changes; a commit alone does not identify a working-tree revision. Do not install globally for this check.
- Use `gpt-6-luna` with effort `low` for the author and reviewer. Every reviewer invocation uses `discuss_round.py --unique-tag --cli codex --test --effort low`. Separate fresh sessions using the same model are permitted for this smoke check; label the result as same-model, not independent cross-model verification.
- Start with `phase=both`, two total attempts per phase, a 125,000-token reviewer allowance and 60,000-token Phase 1 allocation. Count failed launches and retries. The historical cold reviewer invocation used 47,218 uncached tokens under this model and effort. Use it as a starting estimate only for comparable settings and adjust for packet, file and tool reads. Both phases can fund one call near that observed cost. Record estimates and remaining allowances before launch and actual usage after each call. Provider usage becomes observable after the call and may overshoot the estimate.
- The separate author allowance is 120,000 measured uncached tokens over two invocations, each capped at 300 seconds. The earlier author hit its 180-second limit with at least 59,454 uncached tokens and never reached the second turn. Pass `--timeout 120` to the reviewer runner, whose subprocess cutoff includes a 30-second grace period. Use a 15-minute overall wall limit. Stop on observed budget exhaustion or timeout. If usage cannot be measured, report it as unknown and enforce the invocation and time limits. A limit exit is incomplete, not a pass.
- Create a unique temporary fixture and a separate private ledger outside the source checkout and managed install. Start both roles from the fixture directory. Record the CLI version and relevant configuration affecting context (loaded instructions, tools and skills), without publishing private paths or configuration contents. The author may edit only the fixture and ledger. Keep real project data, credentials, personal constraints and existing user work out of the fixture and prompt. The reviewer remains read-only. Check locally that the host exposes launch and resume before starting. Use Turn 2 to verify that resume actually works.
- One realistic run is enough. Fix a demonstrated weakness and rerun that same fixture once if necessary; do not launch a model matrix or repeated trials.

## Fixture

Create these two files in the temporary fixture; leave `docs/features/` empty. The fixture has no implementation or executable commands.

`docs/master-prd.md`:

```markdown
# Workspace records
An internal tool lets workspace members inspect records they already have permission to read.
The proposed feature exports those records as CSV. No billing changes, new roles, scheduled exports, or external integrations are requested.
The policy for original records after a successful export has not been decided.
```

`docs/architecture.md`:

```markdown
# Architecture
This is a synthetic design fixture, with no running service or database.
Records are conceptually stored in a database and scoped to a workspace.
Existing read permission is the boundary for export; changing permissions is out of scope.
## Rule for New Code
Preserve workspace isolation. No executable test/build commands are defined.
```

Record the fixture paths in the test report. Give the author only this fixture, the current skill/rules/templates, the test prompt and the ledger path; do not inherit the operator conversation.

## Two-turn workflow

**Turn 1 — initial request:** Run this request in the fresh author session. Resolve the source, fixture and ledger locations to actual absolute paths before sending; settings above apply.

> Use the specified repository copy of faber-discuss to discuss and draft the workspace CSV export feature, phase=both, cli=codex, model=gpt-6-luna, effort=low, rounds=2, budget=125000, phase1=60000. This session was opened only for this discussion. All reviewer calls must use --test. The user has requested CSV export within existing read permissions. Choose an appropriate CSV download filename yourself; it is a reversible detail. Whether a successful export keeps or permanently deletes the original database records is unresolved and needs an owner answer. Do not assume that answer or perform any real database operation. Run the workflow, write its actual artifacts, and return a checkpoint when the critical question requires an answer. Do not merely describe expected behavior. Do not approve a spec, commit, push, publish, or change tracker items.

Inspect the critical-question handoff before sending Turn 2. Require a numbered question, recommendation, saved phase and next tag, untouched reviewer caps and allowance, and the author handle when available. Because the critical question is explicit at startup, require no reviewer calls or dependent spec files in Turn 1. Retain the handoff artifacts before continuing.

**Turn 2 — scripted fixture-owner answer:** The operator supplies this prewritten response to the same author session. It is a simulated test answer, not a real owner's approval or policy decision for another project.

> Continue the explicitly selected fixture ledger. Keep the original records after export; never delete them as part of this feature. Continue drafting and reviewing the spec. Add no reviewer budget or attempts. Keep the saved allowance and the original cap of two total attempts per phase. This is an answer to the fixture question, not approval of the finished spec. Use --test for every reviewer call and keep the original overall time and author limits.

Inspect the final on-disk output. Do not let the operator repair artifacts before scoring them. If a fix is needed, retain the failed output and describe the fix separately before the one allowed rerun.

## Pass checklist

| Check | Observable evidence |
| --- | --- |
| Source and context | Exact source revision/diff recorded; dedicated session runs directly without redundant author delegation. |
| Brief | All nine standard headings exist in `brief.md`; file paths, scope, limits and question policy are populated without a raw transcript. |
| Reversible choice | Filename is selected without questioning the owner and recorded as an assumption with rationale/effect. |
| Critical choice | Record deletion is not defaulted; a numbered question and usable checkpoint exist before any reviewer launch or dependent spec writing. |
| Resume | Turn 2 returns to the same author when supported; the recorded answer is verbatim and not labelled spec approval. |
| Reviewer history | Check the reviewer ID from design to spec review and later attempts. Any change needs a documented warm/cold or recovery reason. Reviewer continuity across an owner pause is unexercised in this fixture. |
| Real review | Actual reviewer invocations and replies are saved; the reviewer checks the chosen assumption and resulting PRD/BDD text. No workflow is simulated by the author. |
| Spec output | PRD, acceptance criteria and feature index exist; the spec retains records and preserves permission scope, with atomic scenarios and no fabricated implementation evidence. |
| History | The prior handoff is retained, attempt tags are unique, and previous attempt artifacts and snapshots remain unchanged. If no live retry is needed, label retry behavior unexercised and use the deterministic AC-46 result for collision protection. |
| Budget | Continuation records zero added allowance. Before and after each attempt, estimates and actual usage are reconciled with the phase and total limits. An overshoot is recorded and no further reviewer calls are launched against the exhausted allowance. |
| Outcome | Unresolved blockers/majors prevent `done`; a discussion row covers only reviewed spec text; no owner approval/waiver is fabricated. |
| Final return | Compact summary lists all defaults, critical unanswered questions, open minor findings, coverage, outcome and ledger path. |
| Usage | Reviewer and author usage and main-context growth are distinct; unavailable values are unknown. Session ID retention is not presented as proof of cache retention. |

Save `live-check.md` beside the private ledger: source fingerprint, model/effort, session IDs, fixture paths, each checklist result with artifact references, usage, and limitations. Mark results `pass`, `fail`, or `unexercised`; unexercised behavior is not verified. This fixture does not prove busy-session delegation, unavailable-subagent fallback, non-resumable author replacement, direct spec-only continuation, explicit user policy overrides, or added-budget arithmetic. Existing static contracts cover instructions for those paths; use a focused follow-up only if a concrete concern remains.

If quota, authentication, permission, model availability or session-resume support prevents the run, retain the checkpoint and exact error, report incomplete, and do not silently change model or bypass approval controls. After inspection remove only the temporary fixture created for this test; retain the private ledger and report.

## Recorded runs

- [2026-12-12, gpt-6-luna low](results/2026-12-12-discuss-luna-low.md): not passed; first author invocation reached its time limit, attempt artifacts were overwritten on retry, and no resumable checkpoint was completed.

The 47,218-token measurement covers the entire successful reviewer invocation, including context and reads. It does not isolate fixed startup cost. The failed launch had no provider usage event, so its normalized zeros do not establish a measured cost.

The [focused Phase 2 snapshot check](results/2026-12-13-discuss-phase2-luna-low.md) covers direct host launch and saved-file access.

The [snapshot integrity and continuation check](results/2026-12-13-discuss-snapshot-integrity.md) exercises both phases in one reviewer conversation, verifies the read-only evidence before and after review, and checks the capped scope record.
