# CODE-02 — Limit edits to the task

- **Violation:** A change includes unrelated cleanup, dead code or speculative features.

[Task index](README.md)

## Scoping a change

A focused diff makes regressions easier to isolate. Include related tests, documentation and necessary cleanup. Keep opportunistic rewrites separate unless requested.

## Incorrect example

Fix a date label while renaming unrelated modules and introducing unused format choices.

## Correct example

Correct the label with the existing formatter and update its regression check.

## How to check

Inspect the diff by file and compare adjacent labels before and after.
