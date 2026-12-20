# TEST-06 — Choose checks by risk and project gates

- **Violation:** A critical boundary or required flow remains untested.

[Task index](README.md)

## Selecting verification

Follow project gates even when a cheaper check passes. Unit test important decisions. Add integration checks when a change crosses real internal boundaries (such as persistence, migrations, auth middleware, or a background job's trigger, persistence/external side effects, and idempotency or retry boundary), and add UI or end-to-end checks for multi-step critical user journeys and runtime accessibility behavior (keyboard navigation, focus order, accessible error announcements). Static accessibility lint alone does not verify a runtime UI accessibility scenario. Consult `ARC-61` through `ARC-63` and `ARC-66` when present, using the repository's existing tools or recorded manual evidence without prescribing a test framework or universal coverage percentage. When a required gate in `ARC-63` is `GAP-XX` or cannot run in the current environment (missing secrets, unavailable browser/device runtime, or external CI), run the strongest verifiable local checks, never report the unverifiable gate as passed, keep affected BDD scenarios `Pending` with the blocker unless a complete recorded manual run covers every `THEN`, and report the unverifiable gate explicitly in the PR. A coverage percentage alone cannot establish behavior.

## Incorrect example

Use a pricing unit test as the only check for a checkout change spanning the UI and payment integration.

## Correct example

Keep pricing boundary tests and exercise the critical checkout journey through confirmation with a controlled payment service.

## How to check

Break the confirmation handoff in a fixture. The journey should fail even when the price remains correct.
