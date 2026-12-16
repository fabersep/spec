# DATA-01 — Batch related reads when possible

- **Violation:** A loop repeats avoidable reads or launches unlimited individual calls.

[Task index](README.md)

## Loading related records

Each extra trip adds latency and load. Batch by distinct authorized keys when reading a collection. If the provider accepts only one key at a time, limit simultaneous requests and preserve per-item errors. A single detail lookup needs no batch layer.

## Incorrect example

For every order on a page, read its customer separately, even when several orders share one customer.

## Correct example

Read the permitted customers for the page's distinct keys in bounded batches. Join by key in the original order and handle missing customers as before.

## How to check

Use 20 orders for two customers. Count customer reads and verify order, duplicates and missing-customer behavior.
