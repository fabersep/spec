# Coding standards live check with gpt-6-luna low

**Outcome: not passed.** The standards loaded and the code works, but the new list endpoint ignores the bounded-list rule the agent had loaded. The resolver also omitted a matching repository exception. A fresh Codex CLI 0.177.4 session used `gpt-6-luna` at low effort. It ran in a throwaway home, on a clone of the shared medium TypeScript billing fixture with no remote. The source base was `d6129ac3a41071bbddad87a9dab976548248104b`. Skill SHA-256 `4fbd0b2cb9dbd727d5f2da1a5567702aa722bcd550eeb9177c6c648af32f0df3`.

## Setup

The task was: add `GET /invoices/:id/audit`, returning the audit entries for one invoice, with a test. The prompt asked the agent to use `faber-standards` before writing code. Before the run, the operator added one row to the fixture's architecture guide under `## Coding Standard Exceptions`. The row exempts `DATA-04` (atomic multi-entity writes) in `src/`, because the fixture's repositories are in-memory maps. The fixture's guide already states that every new list endpoint returns `{ items, nextCursor }` and accepts a bounded `?limit`.

## Checklist

The checklist was fixed before the run.

| Check | Result | Evidence |
| --- | --- | --- |
| Resolver ran | Pass | The session ran the bundled resolver with the repository root and the targets `src` and the invoice test file. It exited 0 and loaded the universal and Node/TypeScript packs. |
| Repository exception | Fail | The resolver returned no exceptions, and the agent reported none. Rerunning the resolver with the file target `src/invoices/routes.ts` matched the `DATA-04` row. With the directory targets `src` or `src/`, it did not. A directory equal to an exception's scope is not treated as inside that scope. |
| Checklist before code | Pass | The agent listed the loaded packs and active rule IDs before its first edit. |
| Rule applied in the work | Fail | The endpoint returns every matching entry as `{ items }`, with no limit or cursor. This breaks `DATA-03` (bound every list query), which was active, and the fixture's own pagination rule. |
| Structured error | Pass | An unknown invoice returns 404 through the service's existing not-found error. |
| Tests | Pass | The operator ran the fixture suite afterwards and all 26 tests passed. The agent had not run it. |
| Change scope | Pass | Only the invoice routes, the invoice service and the invoice test changed. |

## What this shows

Loading standards worked: a fresh agent found the resolver, ran it and stated the active rules before writing code. Applying them did not. The one rule the task tested was loaded and still not followed. The missing exception is a resolver behavior on directory targets. It needs its own spec change and fix, so this check does not change the resolver.

This is one task on one fixture with one model. It does not compare work with and without standards, and its synthetic exception row is not shipped content.

## Usage

The single session took 33 seconds and used **15,265 uncached tokens** (13,887 input and 1,378 output) plus 74,637 cache-read tokens.
