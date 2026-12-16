# ERR-04 — Never expose raw stack traces or internal details to end users

- **Violation:** External responses or UI views leak stack traces, query fragments, file paths, or raw internal errors.

[Compact rule](../../standards/universal.md#err-04--never-expose-raw-stack-traces-or-internal-details-to-end-users) · [Draft reference index](README.md)

## Proposed wording

> Explain user-visible failures safely and give the next step when available.
>
> **Violation:** A failure is hidden from an affected user, exposes internal details, misstates the outcome or suggests an unsafe action.

## When to show a message

Show a message when the requested action failed, its outcome is uncertain, or the user might rely on missing or outdated results. State what happened, what is known about the result and what the user can safely do. Use the project's language and interaction patterns.

- Place a validation message next to the affected field. Explain how to correct the input. Preserve entered values where safe so the user can correct the problem without starting over.
- If a refresh fails and old results remain visible, label them with the last successful update when known.
- If an automatic retry succeeds without affecting the user, skip the error message. A deliberate cancellation generally needs only a status change.
- Keep internal diagnostics in [ERR-07](ERR-07.md). Use the project's public error contract for API callers. Include a safe support reference only if it helps someone investigate.

## Incorrect example

A submission times out after the server may have accepted it.

```text
show("Submission failed. Submit again. " + error.message)
```

The message exposes a raw error and may cause duplicate submissions.

## Correct example

This application lets users check the submission history.

```text
show("We couldn't confirm your submission. Check your history before submitting again.")
offer("View history")
```

## How to check

Submit a form with one invalid field. Verify that the field shows a correction and the other safe values remain available.

Accept the submission and drop its reply. Verify that the message conveys uncertainty, offers a working history link and contains no raw error. Check that viewing history sends no new submission. With a successful automatic recovery, verify that the user sees the final result without a failure message.
