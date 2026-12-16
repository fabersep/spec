# ARCH-06 — Respect module boundaries

- **Violation:** Dependencies form cycles or point from core to callers.

[Task index](README.md)

## Connecting modules

Cycles make it difficult to test or replace a component in isolation. Follow the project's dependency direction. Small modules may share a local contract without introducing another package.

## Incorrect example

The pricing module calls a screen helper for rounding while the screen imports pricing.

## Correct example

Give pricing ownership of the rounding decision. The screen displays the returned amount.

## How to check

Check the import graph and run the pricing calculation without loading the screen.
