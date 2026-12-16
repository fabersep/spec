# ERR-03 — Set outbound deadlines and decide retry safety

- **Violation:** A call can hang or repeat after a permanent error, unsafe effect or deadline.

[Task index](README.md)

## When to retry

A timeout can leave the outcome unknown. A remote system may have completed the work before its response was lost. Start with zero retries. Consider another attempt only if the failure is transient, the operation is safe to repeat and enough time remains. Stop on cancellation or invalid input.

Check the client library's own retry policy. Let one layer control retries. Follow [API-01](API-01.md) for writes and [API-02](API-02.md) for attempt limits and backoff. Include waits and retries in the overall deadline.

## Incorrect example

A job submission service accepts a client reference for status lookup but allows duplicate submissions.

```text
try
    return jobs.submit(job, deadline)
catch timeout
    return jobs.submit(job, deadline)
```

## Correct example

Disable automatic resubmission. Preserve the reference so the caller can check the original outcome.

```text
try
    return jobs.submit(job, deadline, retries: 0)
catch timeout
    return outcomeUnknown(job.reference, cause: timeout)
```

A read-only status lookup can use bounded retries for temporary failures within its own deadline.

## How to check

Accept the job and drop the reply. Verify one submission, an unknown outcome and a subsequent lookup that finds the original job. A rejected input or cancellation must trigger no new attempt.
