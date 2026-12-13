# Focused Phase 2 saved-snapshot check

The discussion runner launched a fresh Codex reviewer using `gpt-6-luna` at low effort. The reviewer process started directly on the macOS host, outside the author sandbox, with its own read-only sandbox and approvals disabled. The operator supplied the previously saved synthetic Workspace CSV Export PRD and acceptance criteria as immutable Phase 2 snapshots.

The session log shows a shell read of both snapshot files. The reply cited exact phrases and line numbers from FR-01 and AC-01 and found three design and testability issues, including missing field-level filtering coverage. Snapshot checksums matched before and after the run. The access check passed. The synthetic review ended at the test cap with `CONTINUE` and three open findings.

A first launch without an authenticated temporary session exited before reviewer usage. The successful attempt used 18,340 uncached tokens, comprising 17,318 input tokens and 1,022 output tokens. It reported a further 10,880 cache-read tokens.

The operator staged the snapshots and invoked the review runner. This check did not exercise automatic author-to-reviewer dispatch, author snapshot creation, or a resumed Phase 2 conversation.

## Automatic dispatch follow-up

The author triggered the pinned runner through a test-only macOS host relay. The fresh reviewer kept its own read-only sandbox and read both snapshots. Its shell outputs and exact snapshot citations establish file access. The snapshot checksums matched after review. The reviewer returned `CONTINUE` and used 31,658 uncached tokens.

A separate two-phase rerun finished two design rounds and then saved the PRD and acceptance criteria. It reached the author time limit before sending its Phase 2 request. The two-phase rerun used one reviewer conversation, with 13,554 uncached tokens in the first round and 2,532 incremental uncached tokens in the second.

The focused Phase 2 author omitted the discussion row after the capped review. The skill now explicitly requires a row for answered snapshot reviews that stop at a cap, budget stop or owner question. A deterministic contract test covers the instruction. The live check did not exercise this clarification, or a transition from Phase 1 into Phase 2 on one reviewer conversation.
