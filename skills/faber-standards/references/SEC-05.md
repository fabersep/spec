# SEC-05 — Exclude sensitive data from diagnostics

- **Violation:** Logs, traces or reports reveal secrets or private data.

[Task index](README.md)

## Logging sensitive operations

Automatic request capture can expose more than explicit log calls. Prefer a safe list of diagnostic attributes, including a correlation identifier. Keep required restricted audit data in its designated channel.

## Incorrect example

Report an entire rejected request, including its credentials and contact details.

## Correct example

Record the operation, safe error category and correlation ID. Configure automatic capture to exclude the payload too.

## How to check

Use synthetic sensitive markers. Search logs, traces and error reports for them and verify the failure can still be correlated.
