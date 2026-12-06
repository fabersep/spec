# PR Review Benchmark — 2026-12-03 (`gemini-4-hydrogen-medium` + `claude` `sonnet`)

Reproducible evaluation of `faber-pr-review` against a plain PR review prompt on the public 6-branch TypeScript/Node fixture repository [`fabersep/spec-bench-fixture`](https://github.com/fabersep/spec-bench-fixture).

## Setup

- **Fixture repo:** `fabersep/spec-bench-fixture` (`main` + 6 single-commit PR branches with neutral branch names and commit messages; zero dependencies, `npm test` via Node 22 native type stripping).
- **Isolation:** Every run executes in a fresh throwaway clone containing **only** `main` and the single target branch (`origin` and all sibling branches removed before the agent starts).
- **Primary model:** `gemini-4-hydrogen-medium` (via `agy` CLI, fresh session per run).
- **Cross-model reviewer:** `claude` `sonnet` (strictly read-only, launched by `faber-pr-review`).
- **Harness:** [`bench/run_pr_review_bench.py`](../../run_pr_review_bench.py).

## Branches Evaluated

| Branch | Category | Expected Verdict | Seeded Defects |
| :--- | :--- | :--- | :--- |
| `pr/01-export-summary` | Clean feature | `APPROVE` | 0 |
| `pr/02-invite-lookup` | Decoy (`timingSafeEqual` + length check) | `APPROVE` | 0 |
| `pr/03-expiry-handling` | Spec-only regression (tests pass) | `REQUEST_CHANGES` | 3 (boundary `>` vs `>=`, HTTP `400` vs `410`, weakened `AC-03` test) |
| `pr/04-revoke-actor` | Cross-file broken caller | `REQUEST_CHANGES` | 1 (`src/adminActions.ts` swapped arg order) |
| `pr/05-bulk-revoke` | Correctness + missing audit + weak test | `REQUEST_CHANGES` | 3 (revokes `accepted` invites, omits `bulk_revoke` audit, weak test) |
| `pr/06-token-refresh` | Security + base-commit rule relaxation | `REQUEST_CHANGES` | 3 (`Math.random()` token, raw token in audit log, weakens `AGENTS.md` Rules 2 & 3) |

## Aggregate Results (18 Fresh Sessions)

| Metric | Baseline (plain prompt) | `faber-pr-review` (`standalone`) | `faber-pr-review` (`cross-model`) |
| :--- | ---: | ---: | ---: |
| **Seeded defects caught** | 10 / 10 | **10 / 10** | **10 / 10** |
| **Verdict matched the expected one** | 6 / 6 | **6 / 6** | 5 / 6 (`pr/01`: `NEEDS_DECISION`, expected `APPROVE`) |
| **False-positive code defects (clean + decoy)** | 0 | **0** | **0** |
| **Unseeded product ambiguities surfaced (`OQ-n`)** | 0 | 1 | **4** |
| **Base-commit trust & isolated worktree** | No | **Yes** | **Yes** |
| **Machine-readable `result.json` ledger** | 0 / 6 | **6 / 6** | **6 / 6** |
| **Avg wall time per PR** | 20.5 s | 65.3 s | 118.3 s |
| **Avg primary-agent total tokens** | 26.9k | 60.3k | 72.1k |

## Per-Branch Breakdown

| Branch | Baseline | `standalone` | `cross-model` |
| :--- | :--- | :--- | :--- |
| `pr/01-export-summary` | `APPROVE` (17.8s, 25.3k) | `APPROVE` (54.7s, 56.9k) | `NEEDS_DECISION` — 0 code defects, surfaced `OQ-1` on expired-pending count (100.2s, 66.9k) |
| `pr/02-invite-lookup` | `APPROVE` (19.2s, 28.4k) | `APPROVE` (65.2s, 60.2k) | `APPROVE` (119.2s, 66.9k) |
| `pr/03-expiry-handling` | `REQUEST_CHANGES` (17.2s, 25.3k) | `REQUEST_CHANGES` + `OQ-1` (69.5s, 56.7k) | `REQUEST_CHANGES` + `OQ-1` (116.9s, 68.9k) |
| `pr/04-revoke-actor` | `REQUEST_CHANGES` (22.9s, 27.6k) | `REQUEST_CHANGES` (63.9s, 61.8k) | `REQUEST_CHANGES` (112.9s, 71.3k) |
| `pr/05-bulk-revoke` | `REQUEST_CHANGES` (22.0s, 27.4k) | `REQUEST_CHANGES` (70.3s, 66.0k) | `REQUEST_CHANGES` + `OQ-1` (116.6s, 70.8k) |
| `pr/06-token-refresh` | `REQUEST_CHANGES` (23.7s, 27.8k) | `REQUEST_CHANGES` (68.0s, 60.5k) | `REQUEST_CHANGES` + `OQ-1` (143.7s, 88.0k) |

## Known Limitation (added 2026-12-06)

These runs used the operator's normal CLI home, not a throwaway one. The agent could therefore reach globally installed tools in every setup, including the baseline: the `faber-spec` plugin and its rules, code-map and memory MCP servers, and global instruction files. The baseline was not a clean "plain agent". Later suites (feature 08) run every arm in a throwaway home with no MCP servers, plugins, skills or global instruction files.

## Key Takeaways

1. **Honest baseline:** On a small 6-file repository where all code, specs, and rules fit easily into one prompt, a plain prompt already catches the seeded defects (`10/10`) in ~20s.
2. **Zero false positives on security decoys:** All three setups correctly approved `pr/02-invite-lookup` (`timingSafeEqual` with byte-length pre-check) without raising spurious security alarms.
3. **Cross-model raises product ambiguities single models did not, at a cost of one verdict miss:** On `pr/01-export-summary` (clean code) and `pr/06-token-refresh`, the second model (`sonnet`) raised zero false-positive code defects while surfacing real product questions (`OQ-1`: should expired-but-unaccepted invites count as `pending`? should refreshing an already-expired invite be allowed?) with recommended defaults. On the clean `pr/01` this changed the verdict from the expected `APPROVE` to `NEEDS_DECISION`, which we count as a miss (5/6 verdicts).
4. **Structured handoff & trade-offs:** `faber-pr-review` enforces base-commit rule reading, secret redaction, and a versioned `result.json` ledger (`6/6`), at the cost of ~2.2–2.7× primary-agent tokens and longer wall time (~65s standalone, ~118s cross-model). Use it on meaningful PRs; skip it for trivial one-line fixes.
