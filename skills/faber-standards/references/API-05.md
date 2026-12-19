# API-05 — Validate and translate provider data at entry

- **Violation:** Unchecked provider details spread into business decisions.

[Task index](README.md)

## Reading provider data

Validate the data you depend on and translate provider terms at entry. A small mapping function may be enough. Leave opaque pass-through data untouched where that is the contract.

## Incorrect example

Let every caller infer payment success from a provider's raw status string.

## Correct example

At the integration boundary map recognized statuses to domain results and surface unknown values safely.

## How to check

Supply success, pending, malformed and unfamiliar statuses. Only confirmed success should authorize fulfillment.
