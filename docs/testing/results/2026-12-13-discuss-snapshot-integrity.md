# Phase 2 snapshot integrity and continuation

The fix was tested against rollout revision `c0c5f33` with the snapshot integrity patch applied. The Phase 2 author saves a read-only PRD, BDD and integrity record. The runner verifies the pair before dispatch and after the response. The author checks it again before recording scope. An invalid response remains available for audit and its measured token usage counts against the allowance. Its verdict and findings are excluded from review evidence.

## Automated and local results

- The PR-head suite passed 182 Node and 207 Python tests with `npm test`.
- A normal copy over a saved snapshot failed with a permission error. A forced edit followed by restoring the original bytes still failed verification.
- The regression suite covers exclusive creation, exact bytes, preservation across rounds, rejection before reviewer launch, and invalidation of a reply if its snapshot changes during review.
- The combined rollout rehearsal, including the later standards and review-and-fix changes, passed 192 Node and 214 Python tests. The npm package dry run included the affected helpers.

## Live fixture results

A fresh Codex author and read-only reviewer used `gpt-6-luna` at low effort on a synthetic TSV importer. Phase 1 paused at a fixture decision before any spec writes. A fresh author resumed the saved checkpoint after the fixture operator answered. The earlier author session was ephemeral. The reviewer kept the same conversation, and the continuation added zero budget and zero attempts.

The author saved the PRD, BDD and index, sealed the snapshots and dispatched Phase 2 through the test-only host relay. The reviewer used 9,268 uncached tokens for Phase 1 and 7,105 incremental tokens for Phase 2, for 16,373 total. The reviewer cited both saved files. Hashes, modification times and permissions matched at dispatch and author exit. The author updated the working documents and recorded a capped discussion row that excluded the changed requirement and scenarios from its scope.

The fixture used one attempt per phase and ended at that cap with open findings. This verifies the protected review path, including continuation and scope recording. An initial relay invocation used the wrong fixture ledger path and stopped before calling the reviewer. [Earlier staged and automatic-dispatch probes](2026-12-13-discuss-phase2-luna-low.md).
