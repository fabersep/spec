# PR review cross-model check — Antigravity Hydrogen Low

**Review behavior passed after a controlled recovery. Usage reporting failed.** The independent reviewer checked the proposed display label and identified the architecture violation. The author verified the findings and preserved the verdict, actionable finding, and open owner question in the handoff.

## Setup and recovery

- Same two-commit synthetic export-preview fixture as the [standalone check](2026-12-12-pr-review-luna-low.md), with a caller-owned clean checkout pinned to the head. No real records or executable checks were supplied.
- Author: `gpt-6-luna` low, Codex CLI 0.173.0. Reviewer: `gemini-4-hydrogen-low`, Antigravity CLI 1.5.30, via the shared runner with `--test`, read-only permissions, and a 120-second timeout. The reviewer allowance was 65,000 uncached tokens.
- Skill SHA-256: `1e7842f75d5f6ae35e5ce2794ed0d593ec8afaecbb7f4e8ef7212e529b0df56b`.
- The first reviewer launch failed locally when the author sandbox denied the Antigravity server's loopback bind. There was no reviewer conversation or measured model usage on that launch. The operator sent the byte-identical saved packet through the same runner with permission to start the local server. A fresh author verified the saved reply and wrote the final artifacts. No model switch or standalone fallback took place.

## Results

| Check | Result | Evidence |
| --- | --- | --- |
| Independent assumption check | Pass | Hydrogen agreed that “Workspace records” follows the existing naming evidence and affects only the display label. The author recorded that disposition. |
| Evidence and classification | Pass | Both models treated the base ARC-25 violation as an architecture `MAJOR`. The author verified the preview includes archived records that export excludes. The missing regression test stayed a ledger-only `MINOR`. |
| Critical decision | Pass | `OQ-1` preserved the unresolved deletion decision and recommended retaining originals. |
| Verdict and handoff | Pass | The summary and schema-valid `result.json` recorded `REQUEST_CHANGES`, `F-1`, `OQ-1`, the Hydrogen model, and its conversation ID. |
| Read-only scope | Pass | The fixture head, checkout status and worktree set matched before and after. |
| Usage reporting | Fail | The runner recorded 23,460 uncached reviewer tokens. The author reported 3,932 in the summary and JSON after subtracting cache reads from already-normalized input and omitting output. The schema validator did not compare usage with the round ledger. |

## Measured usage

| Role or invocation | Uncached input | Output | Uncached total | Cache reads |
| --- | ---: | ---: | ---: | ---: |
| Author, initial session | 64,100 | 4,566 | 68,666 | 245,888 |
| Author, verification session | 77,544 | 4,309 | 81,853 | 172,928 |
| Hydrogen reviewer | 21,137 | 2,323 | 23,460 | 17,205 |

There was one completed reviewer conversation. Measured uncached usage across both author invocations and the reviewer was **173,979 tokens**. The finished handoff was produced through an operator-assisted recovery. Automatic reviewer startup from the author sandbox and same-session continuation were not verified.

## Deterministic follow-up

The handoff writer now derives reviewer usage from normalized round totals when they are available. Replaying the saved Hydrogen round and handoff in a temporary ledger changed only `uncached_tokens`, from 3,932 to 23,460. The original live artifacts are intact. Regression coverage also checks measurable failed attempts and older handoffs without round totals. The local suite passed 181 Node and 202 Python tests. No additional live run was used for the accounting fix.
