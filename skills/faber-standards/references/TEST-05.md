# TEST-05 — Preserve assertion strength

- **Violation:** A failing check is weakened or skipped without justification.

[Task index](README.md)

## Updating a failing test

A failing assertion can expose a defect. Investigate before changing expectations. An approved requirement change or a tracked quarantine needs an explicit reason and visible remaining risk.

## Incorrect example

Replace an exact total assertion with a nonempty check to get a passing run.

## Correct example

Correct the calculation and retain the exact total. If the contract changed, record why the new total is correct.

## How to check

Introduce a one-unit discrepancy and ensure the revised check still detects it.
