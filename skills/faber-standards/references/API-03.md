# API-03 — Follow project request and response conventions

- **Violation:** Equivalent operations disagree on formats or failure meanings.

[Task index](README.md)

## Extending an interface

Consistent conventions let existing clients interpret success, missing values and errors. Follow the local request, date, pagination and response conventions. Preserve deliberately versioned differences.

## Incorrect example

A new list uses an unrelated date format and reports invalid input as an empty success.

## Correct example

Use the adjacent endpoint's date format, pagination fields and validation error mapping.

## How to check

Run the same valid, empty and invalid queries through both endpoints and compare contract shapes.
