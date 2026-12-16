# ERR-07 — Log each operational failure once where it is handled

- **Violation:** A failed operation leaves no diagnostic record or multiple layers report the same failure independently.

Proposed addition for review · [Draft reference index](README.md)

## Why we use this rule

A single failed import can generate three reports when the client, service and worker each log the same error. This inflates incident counts. Silently marking the job failed loses the information needed to investigate it.

## Who records the failure

Use the project's logging mechanism. Lower layers preserve the cause and add context. The layer that handles the outcome records one structured event, including the operation, safe error category, correlation ID and attempt count where available. Account for automatic reporting by the framework. Keep secrets and sensitive personal data out of the record.

Record recovered attempts as retry telemetry. Expected validation rejections follow the project's input and audit policy. Preserve required audit events independently.

## Incorrect example

```text
client: log(error), rethrow
service: log(error), rethrow
worker: log(error), markFailed(job)
```

## Correct example

```text
client: propagate failure
service: add operation context and preserve cause
worker: markFailed(job)
        logger.error("import.failed", correlationId, safeCategory, attempts)
```

## Project architecture

Follow the project's [architecture guidance](../../templates/architecture.md) for logging and error reporting. Tool selection, monitoring thresholds and alert routing belong to the project. See [ERR-04](ERR-04.md) for user-facing messages.

## How to check

Simulate three failed attempts for one import. Expect one terminal failure event with the correct correlation ID and attempt count, without the input payload. Repeat with a successful third attempt and verify that retry telemetry remains visible without a terminal error.
