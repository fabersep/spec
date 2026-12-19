# API-04 — Preserve published behavior or plan migration

- **Violation:** A public interface breaks consumers without a transition.

[Task index](README.md)

## Changing a public surface

Consumers rely on meaning as well as shape. Check CLI flags, events, files and API responses. Coordinate an authorized breaking change with a migration window. Private changes with no consumers can be simpler.

## Incorrect example

Change a published duration from seconds to milliseconds under the same field name.

## Correct example

Keep the existing field in seconds and introduce a documented millisecond field where additions are compatible. Retire old use only after migration.

## How to check

Run an old consumer and a new consumer on the same duration. Both must compute the same instant.
