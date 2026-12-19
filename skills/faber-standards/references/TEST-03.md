# TEST-03 — Isolate tests for repeatable results

- **Violation:** Order, clocks or shared state change the verdict.

[Task index](README.md)

## Isolating a check

Tests sharing mutable state can conceal order dependence. Control clocks, randomness and owned resources. Keep live integration checks separately identifiable.

## Incorrect example

Read the current date and reuse an export folder shared by other tests.

## Correct example

Supply a fixed date and a fresh temporary folder for each export, with cleanup on every exit.

## How to check

Run in isolation and in reverse order. Verify identical contents and no leftover files.
