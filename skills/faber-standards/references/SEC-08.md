# SEC-08 — Limit abuse per operation

- **Violation:** Requests can exhaust attempts, paid quotas or concurrent capacity.

[Task index](README.md)

## Handling costly or sensitive requests

Choose limits from project risks. Account-aware limits matter for sign-in, code verification and reset attempts. Paid jobs may need per-tenant quotas and concurrency limits. Avoid indiscriminate limits that block unrelated callers.

## Incorrect example

Limit concurrent reports only within each browser tab.

## Correct example

Enforce the tenant's configured slots at the service boundary, release on every exit and report when work must wait.

## How to check

Start more reports than the quota across clients. Verify peak usage, cancellation cleanup and availability for a different tenant.
