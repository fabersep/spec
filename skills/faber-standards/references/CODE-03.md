# CODE-03 — Share decisions that change together

- **Violation:** Policy copies diverge or unrelated cases are coupled to save lines.

[Task index](README.md)

## Choosing what to share

A repeated business decision can need one owner immediately. Three similar cases are a prompt to reconsider duplication. Similar syntax alone does not mean two policies should evolve together.

## Incorrect example

Combine refund eligibility and trial eligibility because both currently use seven days.

## Correct example

Keep independent policies separate and share the refund decision across its screen and worker.

## How to check

Change only the refund window. Both refund callers should agree while trial behavior remains intact.
