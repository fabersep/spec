# ERR-03 — Set outbound deadlines and decide retry safety

- **Violation:** A call can hang or repeat after a permanent error, unsafe effect or deadline.

[Task index](README.md)

## Deadlines and retry policy

Every outbound call needs an enforced deadline. Inspect the real transport, client or reused helper rather than assuming it times out on its own. When the transport accepts a cancellation signal, wire that signal to the deadline while preserving any caller cancellation. Verify that the transport actually settles when aborted; if it does not guarantee settling at the deadline (or accepts no signal), also bound the caller's wait with a timeout and release owned timers on every exit (see [NODE-06](NODE-06.md) for JavaScript).

Check the project's existing retry and failure contract before deciding how to handle transient versus permanent failures. If a contract defines retry scheduling or specific transient failure states, follow it rather than returning an immediate terminal failure. Where no retry contract applies, start with zero automatic retries: a timeout can leave the outcome unknown because the remote system may have completed the work before its reply was lost. Retry only when the failure is transient, repetition is safe and enough time remains. Stop on cancellation or invalid input.

Check the client library's own retry policy. Let one layer control retries. Follow [API-01](API-01.md) for writes and [API-02](API-02.md) for attempt limits and backoff. Include waits and retries in the overall deadline.

## Incorrect example

The caller awaits an injected transport with no enforced deadline and blindly repeats an unsafe submission after a timeout.

```text
try
    return jobs.submit(job)
catch timeout
    return jobs.submit(job)
```

## Correct example

Enforce a bounded deadline, release its timer on every exit, and follow the operation's retry contract (zero blind retries for an unsafe submission; bounded retry or scheduled retry only when the contract and safety allow it).

```text
try
    return withDeadline(deadline, signal =>
        jobs.submit(job, signal, retries: 0))
catch timeout
    return outcomeUnknown(job.reference, cause: timeout)
```

For an operation whose contract retries transient failures (such as temporary service unavailability or network errors), handle transient failures per that contract within the overall deadline and stop immediately on permanent errors or cancellation.

## How to check

- Inject a transport that never settles and verify the operation completes at its own deadline with no leaked timer.
- Test transient failures against the project's retry contract (retry or scheduled retry only when safe and permitted) and verify that permanent errors, invalid input or cancellation trigger no new attempt.
- For unsafe writes, accept the request and drop the reply; verify one submission and an unknown-outcome result.
