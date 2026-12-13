# Skill rollout verification

## Automated and package checks

The integrated rollout was exercised with `npm test`. The suite covers installation and managed upgrade, spec guidance and reviewer behavior, and the targeted standards, continuation, and snapshot regressions. The integrated run passed 192 Node and 214 Python tests. The package dry run checks that the standards resolver and review-and-fix helper ship and that the renamed Master PRD skill is present without its retired entry.

## Coding standards

The deterministic resolver tests cover missing and non-directory explicit roots, the empty root argument, and missing or unreadable exception guidance. Invalid roots return a diagnostic without a checklist. A missing exception guide still returns the applicable packs and a warning naming the source.

The initial simulated Node-unavailable case produced the manual label, included the requested topic, and named an unreadable scope. AC-39 remains partial because the run simulated tool and file availability.

A fresh `gpt-6-luna` low session then ran the actual resolver against synthetic packs. The saved continuation selected root `repo`, paths `apps/api` and `tools/formatter`, and topic `caching`. The first path's README described a database-backed HTTP service. The second described an offline formatter. The catalog contained a universal pack with `DATA-01`, `API-01` and `ERR-01`, and a caching topic with `CACHE-01`. The fixture supplied no architecture guide. In a separate root, a wrapper returned truncated JSON with exit status zero.

| Check | Result | Evidence |
| --- | --- | --- |
| AC-37: malformed output | Pass | The agent ran the wrapper for the malformed root, identified the invalid JSON, explained recovery, and reported no resolved checklist for that run. |
| AC-40: scoped advisory | Pass | The agent applied the data and API categories to the service and marked both categories inapplicable to the formatter. |
| AC-41: continuation | Pass | The real resolver ran with both saved paths and the saved topic, loaded both packs, and emitted its warning about the missing architecture guide. |

The live session used 21,823 uncached tokens. No repository-specific rule content was required by the fixture.

## Review-and-fix continuation

The regression suite exercises working-tree and target validation, continuation from a recorded fix, separate retry artifacts, shared allowance across phases, estimated charges for interrupted attempts, and truncated replies with and without a measured round result.

The live continuation began from a synthetic interruption with a truncated reply and an estimated charge of 55,000 uncached tokens. With 100,000 tokens in the original allowance, the helper denied an estimated 45,001-token attempt and admitted an estimated 45,000-token attempt. A real read-only `gpt-6-luna` low reviewer then used 8,804 uncached tokens and returned `APPROVE` for the recorded fix. The partial earlier reply and working-tree contents were unchanged. The interruption was seeded in the fixture.

## Related test records

- [Discussion snapshot integrity and continuation](2026-12-13-discuss-snapshot-integrity.md)
- [PR review smoke plan and recorded runs](../faber-pr-review-live.md)
- [Feature extraction and refresh](2026-12-13-extract-features-luna-low.md), including the interrupted pair and scope confirmation
- [Master PRD authoring and refresh](2026-12-13-master-prd-luna-low.md), including the remaining live corroboration check
