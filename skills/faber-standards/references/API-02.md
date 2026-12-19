# API-02 — Bound concurrent calls and retries

- **Violation:** Fan-out is unbounded or retries multiply across layers.

[Task index](README.md)

## Calling a dependency

Retries at several layers multiply load during failure. Limit in-flight work, choose one retry owner and cap attempts, backoff and elapsed time. Some operations require zero retries. See [ERR-03](ERR-03.md).

## Incorrect example

A batch starts all lookups at once and both caller and client retry each failure.

## Correct example

Use the dependency's configured concurrency cap and one retry budget for safe transient lookups. Honor cancellation and the overall deadline.

## How to check

Simulate slow failures. Measure peak in-flight calls and total attempts, including client retries.
