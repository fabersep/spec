# DATA-05 — Fetch only needed fields

- **Violation:** A summary loads unrelated large or sensitive fields.

[Task index](README.md)

## Reading wide records

Loading unused fields consumes bandwidth and can expose sensitive data. Include keys and fields needed for authorization, ordering or calculation. A detail view that really needs the entire record may read it.

## Incorrect example

Read every attachment body to display message subjects.

## Correct example

Read the authorized message IDs and subjects in the same order, loading attachment bodies only on an authorized detail request.

## How to check

Include a large attachment. Compare the displayed list and inspect the fields returned by the store.
