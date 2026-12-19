# CODE-05 — Keep steps at a readable level of detail

- **Violation:** Low-level mechanics obscure the main sequence.

[Task index](README.md)

## Reading a sequence of steps

Mixed levels of detail hide business order. Extract a detail when that clarifies the sequence. Keep a short obvious expression inline if a helper would add indirection.

## Incorrect example

Interrupt a report workflow with a long block that escapes and joins individual cells.

## Correct example

Keep the sequence as collect, encode and deliver. Put cell escaping inside the encoding step.

## How to check

Compare output for commas, quotes and empty cells. Verify delivery still follows successful encoding.
