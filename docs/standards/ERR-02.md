# ERR-02 — Never mask failures with fabricated fallback data

- **Violation:** On a failed read or dependency error, code returns invented defaults (like an empty list) as if valid.

[Compact rule](../../standards/universal.md#err-02--never-mask-failures-with-fabricated-fallback-data) · [Draft reference index](README.md)

## Why we use this rule

An empty directory tells a contact synchronizer to remove every local contact. An unavailable directory tells it to keep the last successful copy and try again later. Collapsing both outcomes into an empty list can turn a temporary outage into data loss.

## Incorrect example

The caller cannot tell whether the directory was empty or the read failed.

```text
try
    return directory.readContacts()
catch failure
    return []
```

## Correct example

Represent the two outcomes separately. Let the caller decide whether to retry, show an error or display a clearly marked older copy.

```text
try
    return success(directory.readContacts())
catch failure
    return unavailable(cause: failure)
```

A successful read may still contain zero contacts. Keep the cause available for internal diagnostics and show the user a safe message.

## How to check

Start with three local contacts. Simulate a timeout and confirm that all three remain and the sync reports failure. Repeat with a successful empty response. Only that response may clear the local copy.
