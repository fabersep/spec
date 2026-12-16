# API-01 — Prevent duplicate effects for the same intent

- **Violation:** Concurrent submissions or retries repeat an effect or distinct intents collide.

[Task index](README.md)

## Submitting a change

Disabling a button gives feedback but cannot protect simultaneous requests. Bind a repeatable intent to the authorized caller and payload. Use an atomic claim and a recoverable outcome, or an equivalent project guarantee. A fresh intent may perform the same action again.

## Incorrect example

Check for a previous submission, then create a booking independently when none is found.

## Correct example

Show progress and atomically associate each booking with its submission key. Replay the recorded outcome for matching retries and reject incompatible reuse.

## How to check

Race two requests for one intent and lose one reply. Verify one booking, then repeat with a new intent and verify another booking is allowed.
