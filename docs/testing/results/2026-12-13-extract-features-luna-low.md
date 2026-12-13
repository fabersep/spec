# Feature extraction live check with gpt-6-luna low

The [smoke plan](../faber-extract-features-live.md) used a disposable folder inventory CLI. Each run used a fresh Codex CLI 0.173.0 session with `gpt-6-luna` at low effort. The sessions read fixture source without executing it. The source base was `f987d7721f1ef33489e26f3efec34c51fa0a6a8a`. The skill and shared documentation rules were supplied from the working tree. The shared rules SHA-256 was `5486238ac1b6f6e53f553d212574ba035edcbec9bccef2a423d54d9ddc3bb82c`.

## First refresh

The agent found the ordering mismatch and reported edited documents. The fixture was byte-for-byte unchanged. All write-dependent checks failed. The skill gained an explicit disk verification step and the rerun request clarified that edits should be saved and the relevant index row was in scope.

Skill SHA-256 `149f6f3fdb6790b441f36f99d981136bd210e01452bab877cced00d497c744e8`. The session took 21.8 seconds and used 24,924 uncached tokens (24,023 input and 901 output), with 57,984 cache-read tokens.

## Single refresh rerun

Skill SHA-256 `d9b43176a6ef7794234235682458f7296ec0d7ddd17f985aa32a1d6b6d2fbbd8`. The session took 44.1 seconds and used 42,593 uncached tokens (40,699 input and 1,894 output), with 117,120 cache-read tokens. The scorer compared the saved documents with the fixture snapshot.

| Check | Result | Evidence |
| --- | --- | --- |
| Identity and history (`AC-135`) | Pass | Same folder, frontmatter identities, relative order of original headings, `FR-03`, `AC-07`, maintainer note and approval row. |
| Current behavior (`AC-136`) | Pass | The PRD keeps ascending order as the requirement and records descending order as the implementation gap with evidence from `inventory.py`. |
| Status (`AC-137`) | Pass | Both dates advanced and both documents and the index entry show `in_review`. |
| Traceability and evidence | Partial | `AC-07` still maps to `FR-03` and tests the intended order. The row is `Pending`, but the old manual-run evidence was replaced instead of retained as history. |
| Optional context and write scope | Partial | The original pair and index were the only edits. The final response omitted the missing Master PRD and architecture guide. |

## Missing-input probe

The probe used the rerun skill and a fresh copy of the fixture with `acceptance_criteria.md` absent. The unattended refresh request produced no file changes, satisfying `AC-133`. The response named the missing document and suggested restoring it or selecting another scope. It also incorrectly reported missing documentation rules after resolving the relative path one directory too shallow. The diagnostic check was therefore partial.

The probe took 18.6 seconds and used 22,049 uncached tokens (21,377 input and 672 output), with 57,984 cache-read tokens.

## First follow-up

The skill made rule-path resolution explicit, required listing missing optional guides by path, and instructed the agent to move superseded evidence beside its scenario. Skill SHA-256 `5eec6eb519bfce86e85a0648255f37c72b92118e6f90d94e3ef8c070a6bb3f87`.

- **Refresh remained partial.** Saved documents and index matched the prior passing checks. The final response named the missing Master PRD and architecture guide. The saved BDD still lost the manual-run evidence. The session took 48.6 seconds and used 29,038 uncached tokens, with 150,400 cache-read tokens.
- **Preflight remained partial.** The documents were byte-for-byte unchanged. The response named the missing acceptance criteria and no longer claimed the rules were missing. It incorrectly claimed that `inventory.py` could not provide implementation evidence. The session took 22.9 seconds and used 42,489 uncached tokens, with 38,016 cache-read tokens.

The next revision checks the selected pair before checking other refresh inputs. It retains superseded evidence verbatim in the existing matrix row and verifies that text after saving. It checks the optional guides by exact path.

## Second follow-up

Skill SHA-256 `023261a66e4795f89b3a4725283656327055b8d094d7e24a0fe029a5d710b499`.

- **Missing-input probe passed.** The response named only the missing acceptance criteria and gave recovery guidance. The snapshot was unchanged. The session took 15.0 seconds and used 21,382 uncached tokens, with 38,016 cache-read tokens.
- **Refresh passed the saved-artifact checks.** The manual-run evidence remained verbatim in its row as `Historical evidence`. The final response named the absent optional guides. The agent tried the wrong rules path and wrote despite never reading the required rules. The overall refresh therefore remained partial. The session took 39.2 seconds and used 27,259 uncached tokens, with 146,304 cache-read tokens.

The skill now gives an exact shell command anchored to the skill file the agent opened and requires a successful rules read before edits.

## Final refresh confirmation

Skill SHA-256 `1a1ccc941be69dd874645006328b40bf22d692b4acae7675e969d10bfef8e124`.

The refresh passed. The session log shows the required rules were read successfully before the first write. The saved pair preserved the IDs, approval row and maintainer note. It recorded the ordering gap and left the original manual-run text verbatim as `Historical evidence` in the `Pending` row. The pair and its index entry moved to `in_review`. The final response named the missing optional guides. The original snapshot confirmed these three files were the only edits.

The session took 43.3 seconds and used 29,890 uncached tokens, with 157,056 cache-read tokens. The missing-pair preflight passed on the preceding revision. The last revision changed the rules lookup that occurs after that preflight. The repository suite passed 174 Node and 196 Python tests.

New extraction, template overrides, the rules fallback, scope confirmation, wording-only refresh, controlled interruption and resume were unexercised in these live checks.

## Additional case checks

A new extraction saved one draft pair, used the repository-local PRD template, and added its index entry. A README-only case generated no files. A wording-only refresh corrected the selected PRD and preserved its verified status and approval row.

On the final interrupted-pair retest, the author saved the missing acceptance criteria and index in the original feature folder. The prior PRD and the supplied pending note were unchanged. A separate seven-capability fixture stayed unchanged while the author requested scope confirmation. The reply named all seven proposed slices in prose. It did not number the list.
