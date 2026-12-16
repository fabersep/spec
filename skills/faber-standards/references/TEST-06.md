# TEST-06 — Choose checks by risk and project gates

- **Violation:** A critical boundary or required flow remains untested.

[Task index](README.md)

## Selecting verification

Follow project gates even when a cheaper check passes. Unit test important decisions. Add integration, UI or end-to-end checks where a critical outcome depends on those boundaries. Consult ARC-61 through ARC-63 and ARC-66 when present. A coverage percentage alone cannot establish behavior.

## Incorrect example

Use a pricing unit test as the only check for a checkout change spanning the UI and payment integration.

## Correct example

Keep pricing boundary tests and exercise the critical checkout journey through confirmation with a controlled payment service.

## How to check

Break the confirmation handoff in a fixture. The journey should fail even when the price remains correct.
