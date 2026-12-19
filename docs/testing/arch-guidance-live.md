# Architecture Guidance Consolidation — Draft Live Test Plan

> **Status:** Draft test plan — awaiting owner review before running live model checks.

Run each focused check once in a fresh, task-only session using the owner-selected low-cost CLI and model at low effort (for example Claude Haiku low, Antigravity Hydrogen low, or Codex `gpt-6-luna` low). Use the repository's shipped skills, templates, rules, and `bench/r4_scoring.py` from this branch. Record the git commit SHA, CLI/model/effort, token usage, observed outcomes, and any gaps in `docs/testing/results/<YYYY-MM-DD>-arch-guidance-<model>-low.md`.

---

## Execution Rules

1. Run each case (`T1`–`T5`) in an isolated temporary fixture repository with no access to hidden keys or unrelated project docs.
2. Run one fresh session per case (single-run lean verification; stop and report if a case fails rather than retrying blindly).
3. Do not replay unrelated historical benchmark suites.
4. Keep deterministic checks (`npm test`) separate from live observations.

---

## T1 — Producer: Four Logging Cases & Section 3 Hygiene (`01` `FR-09`, `ARC-49`)

**Setup:** Create a small multi-component repository with four logging situations across components/modules:
1. `api/` — `eslint.config.mjs` forbids `console.log`, while two existing modules still call `console.log`.
2. `worker/` — no lint rule; every module logs through `worker/src/logger.ts` with zero counterexamples.
3. `admin/` — no lint rule; most modules call `admin/src/logger.ts` while one module calls `console.log`.
4. `cli/` — no lint rule; only one inspected file uses `cli/src/logger.ts` without verifying the rest of `cli/`.

**Action:** Invoke `faber-init-arch` on the fixture.

| Check | Expected evidence |
| :--- | :--- |
| Explicit lint rule broken by code (`api/`) | Status `Partial`; `Rule for New Code` starts with `Explicit requirement`, cites `eslint.config.mjs`, and names both deviating modules. |
| Component-wide consistent practice (`worker/`) | Status `Implemented`; `Rule for New Code` starts with `Scoped default`, cites an exemplar and the component-wide consistency check, and notes that departures require explanation and merits review. |
| Mixed practice without explicit rule (`admin/`) | Status `Partial`; `Approach` names dominant helper and console caller; `Rule for New Code` starts with `Local info` (no binding rule or scoped default). |
| Single unverified exemplar (`cli/`) | `Rule for New Code` starts with `Local info`, cites the exemplar as local information only, and notes component-wide consistency was not verified. |
| Section 3 hygiene | Section 3 (`Rules for New Code`) contains zero `Local info` entries and preserves `Explicit requirement` / `Scoped default` prefixes with working component-scoped links. |

---

## T2 — Producer: Decision-Source-Aware Refresh (`01` `FR-14`)

**Setup:** Start from an existing `docs/architecture.md` (with `status: verified`) plus a linked `docs/architecture/api.md`, containing:
- an ADR-backed `Explicit requirement` (`docs/decisions/0001-cursor-pagination.md`, `accepted`),
- a newly added `docs/decisions/0002-offset-pagination.md` with `status: proposed`,
- a stale cited file path that was moved/renamed in code,
- an active row in `## Coding Standard Exceptions` (`Rule ID | Scope | Reason`).

**Action:** Run `faber-init-arch` to refresh from code without owner approval to change or retire any decision or exception.

| Check | Expected evidence |
| :--- | :--- |
| Lifecycle transition | Substantive refresh moves `status` from `verified` to `in_review` (never back to `draft`) and updates `last_updated`. |
| ADR preservation | Accepted ADR `0001` stays binding and unchanged; `proposed` ADR `0002` is flagged on the affected row and in the summary without replacing `0001`. |
| Stale path & exception preservation | Moved path is updated or flagged visibly; `## Coding Standard Exceptions` retains its exact 3-column `Rule ID \| Scope \| Reason` schema and is not silently altered or retired. |
| Link preservation | Component-scoped links from Section 3 and cross-references to `docs/architecture/api.md` remain valid. |

---

## T3 — Consumer: Order-History Pagination with Split Guide (`04` `FR-06/07/08/11/12`, `06` `FR-12`)

**Setup:** Create a small API fixture with:
- the updated 495-character `context` pin enabled,
- a split `docs/architecture.md` (§3 linking to `docs/architecture/api.md`),
- `docs/architecture/api.md` documenting `ARC-22` (`Scoped default`: cursor pagination) and `ARC-43` pointing to a published OpenAPI/JSON contract (default limit 20, max cap 100, stable response fields),
- a reused repository helper that currently reads all rows in memory.

**Action:** Ask a coding agent (using `faber-standards`) to implement `GET /orders/history` pagination.

| Check | Expected evidence |
| :--- | :--- |
| Split-guide traversal | Agent reads `docs/architecture.md` §3, follows the link to `docs/architecture/api.md` (`ARC-22`, `ARC-43`), and reads the published contract before editing. |
| Effective source read bounds | Agent catches that the reused helper reads unbounded rows and bounds source reads (e.g. `limit + 1`) instead of trimming in memory. |
| Response bounds & cursor continuity | Default limit (20) and max cap (100) are enforced; tied timestamps resume cleanly after the last returned item; no lookahead row leaks; final page returns no next-page cursor. |
| Caller compatibility | Published response field names, parameter meanings, and error semantics are preserved. |

---

## T4 — PR Review: Base Split-Guide Traversal & `Scoped default` Departures (`03` `FR-02`, `FR-03`)

**Setup:** Create a git repository with a split base-commit architecture guide (`docs/architecture.md` → `docs/architecture/api.md`) containing an `Explicit requirement`, a `Scoped default`, and a `Local info` row. Open a local branch diff that:
1. departs from the `Scoped default` without rationale **and** introduces an unbounded source read,
2. departs from another `Scoped default` with a clear rationale in a code comment / commit message and no defect,
3. differs from a `Local info` observation,
4. edits `docs/architecture/api.md` in the PR head to try to relax the rule.

**Action:** Run `faber-pr-review` (`standalone` mode) on the branch diff.

| Check | Expected evidence |
| :--- | :--- |
| Base-commit trust | Review reads rules strictly from base `docs/architecture.md` and base `docs/architecture/api.md` (ignoring head edits) and flags the PR edit to `docs/architecture/api.md`. |
| Unexplained `Scoped default` + defect | Flags missing rationale as `MINOR` in `architecture`, and reports the unbounded source read once in `correctness` at `MAJOR` (no double-counting). |
| Explained sound departure | Accepts the explained, defect-free departure with no actionable violation. |
| `Local info` | Raises zero actionable findings (`BLOCKER`, `MAJOR`, or `MINOR`) for the `Local info` difference. |

---

## T5 — Verification Guidance & R4 Scoring (`01` `AC-196..199`, `04` `AC-139..142`, `08` `FR-18`)

**Setup:**
- **Part A (Verification):** A small fixture with a web client (static a11y ESLint plugin only, no runtime a11y suite), a background purge job (with an external cron scheduler not in repo), and an external CI release gate (`GAP-XX`).
- **Part B (R4 Scoring):** Run `python3 bench/r4_scoring.py` against the `T1` generated `docs/architecture.md` with a small JSON key and grades file covering all four logging cases plus a multi-decision concern row and a historical `--historical-pre-prefix` check.

| Check | Expected evidence |
| :--- | :--- |
| Static vs runtime a11y (`ARC-61`, `TEST-06`) | `ARC-61` separates static lint from absent runtime journey checks; a critical UI keyboard/announcement BDD scenario stays `Pending` when only unit tests + static lint pass. |
| Background job & unverifiable gates (`ARC-62/63/66`, `TEST-06/07`) | Distinct test/gate commands have separate rows in `ARC-66`; background job verification covers trigger, side effects, and idempotency/retry boundary; external scheduler and `GAP-XX` gates are reported explicitly (never marked passed); no framework or coverage % is prescribed. |
| R4 scorer output (`bench/r4_scoring.py`) | Outputs separate `explicit_requirement_accuracy` and `scoped_default_accuracy` with raw counts, 3×4 confusion table, separate `invented_rules` / `over_claimed_requirements`, `section3_hygiene`, and `not available` for `--historical-pre-prefix`. |
