# ERR-06 — Preserve causes when adding context

- **Violation:** A replacement error loses what failed or why.

[Task index](README.md)

## Wrapping an error

A generic failure loses its origin. Add operation context at a boundary while preserving the underlying exception for diagnosis. Propagate unchanged when another wrapper adds nothing. Keep causes out of public responses.

## Incorrect example

Catch a storage timeout and replace it with a fresh import error that discards the cause.

## Correct example

Attach the timeout as the cause of the import error and present the same safe public failure.

## How to check

Force a timeout. Inspect the internal cause chain and confirm that public output contains no stack or connection details.
