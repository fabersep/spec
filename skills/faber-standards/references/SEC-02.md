# SEC-02 — Separate data from instructions by context

- **Violation:** Input can change query, command or markup structure.

[Task index](README.md)

## Using input in a query or output

The destination determines how data must be represented. Bind query values, allowlist structural choices, pass command arguments separately and encode output for its rendering context. Plain text needs no markup interpretation.

## Incorrect example

Build a name filter by inserting the supplied name into query text.

## Correct example

Keep the query structure fixed and bind the full name as a value. Render matches as text.

## How to check

Search for a legitimate name containing an apostrophe and markup characters. Expect an exact match and literal display.
