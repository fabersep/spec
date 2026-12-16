# SEC-09 — Enforce trusted values and workflow state

- **Violation:** The server trusts submitted totals or allows a forbidden transition.

[Task index](README.md)

## Advancing a business workflow

A client can display a total or available action but the service must verify trusted facts at execution time. Recheck current state atomically when competitors can change it. Purely local display preferences need no server transition.

## Incorrect example

Accept an order total and fulfillment state from the submitted form.

## Correct example

Calculate the total from authorized prices and allow fulfillment only after the required payment state.

## How to check

Submit a stale price and an unapproved transition. Confirm the authoritative price wins and no premature fulfillment occurs.
