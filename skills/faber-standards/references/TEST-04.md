# TEST-04 — Protect fixes with regression checks

- **Violation:** A fix lacks a repeatable check for the original defect.

[Task index](README.md)

## Repairing a defect

Preserve the exact setup and trigger that exposed the bug. Prefer automation. When automation is impractical, record repeatable steps and both observed results.

## Incorrect example

Fix a lost last item and rerun only the ordinary first-page test.

## Correct example

Add a two-page case that follows the cursor and checks all returned IDs in order.

## How to check

Confirm the original implementation loses the last item and the fix returns it once.
