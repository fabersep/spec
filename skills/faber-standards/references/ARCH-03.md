# ARCH-03 — Make business mutations explicit

- **Violation:** A read unexpectedly changes business state.

[Task index](README.md)

## Reading business state

Callers often repeat reads. Hidden business effects make repetition risky. Metrics and technical caches are fine when they preserve business meaning. Writes can return useful results without separate command classes.

## Incorrect example

Loading a draft for preview also publishes it.

## Correct example

Keep preview read-only and expose publication as an explicit action that returns the published record.

## How to check

Preview twice and inspect status and notifications. Publish once and verify the resulting state.
