# ERR-01 — Handle failures deliberately

- **Violation:** An error disappears without recovery, propagation or a justified ignore.

[Task index](README.md)

## Handling a failure

Silent failure makes incomplete work look successful. Recover, propagate or report it. Ignoring an expected condition is reasonable when the goal already holds and the reason is explicit.

## Incorrect example

Catch every failure deleting a temporary file and report successful cleanup.

## Correct example

Treat a missing file as already removed. Propagate permission failures with cleanup context.

## How to check

Remove an absent file, then simulate a permission failure. Only the first operation should report success.
