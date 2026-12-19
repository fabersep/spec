# NODE-04 — Supervise every promise

- **Violation:** Discarded asynchronous work can fail without a handler.

[Task index](README.md)

## Starting asynchronous work

Await or return work required for success. For intentional background work, give completion and rejection to a supervisor. Discarding a promise alone cannot handle rejection.

## Incorrect example

```js
saveDraft(draft)
return "saved"
```

## Correct example

```js
await saveDraft(draft)
return "saved"
```

## How to check

Reject the save and confirm the caller sees failure. Delay success and check that acknowledgement waits.
