# ARCH-02 — Keep handlers thin

- **Violation:** Transport or UI code owns policy other callers need.

[Task index](README.md)

## Adding an entry point

Sharing policy across handlers avoids drift between callers. Let a handler translate input, call the relevant operation and map the response. A small direct mapping needs no extra service layer.

## Incorrect example

Repeat discount eligibility in both the import handler and checkout screen.

## Correct example

Use one eligibility calculation from both paths. Keep transport validation and display formatting local.

## How to check

Run equivalent customer data through both paths and verify the same decision with their original response formats.
