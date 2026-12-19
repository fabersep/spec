# ARCH-05 — Keep test bypasses out of business rules

- **Violation:** A test flag skips production decisions.

[Task index](README.md)

## Testing external effects

A test-only branch skips the behavior the test should exercise. Replace external collaborators at the boundary. A documented preview mode is a real product path with explicit guarantees.

## Incorrect example

Skip eligibility checks and delivery whenever a test flag is set.

## Correct example

Run the same eligibility logic with a recording delivery adapter in tests. In product preview, apply eligibility and suppress delivery as promised.

## How to check

Exercise eligible and rejected cases through the recording adapter. Preview must leave the delivery count unchanged.
