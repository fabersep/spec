# TEST-02 — Assert observable behavior

- **Violation:** A test passes when the real outcome is broken.

[Task index](README.md)

## Choosing assertions

An observable result protects behavior through refactors. Replace an external dependency when necessary but keep the decision under test real. An interaction is meaningful when the interaction itself is the contract.

## Incorrect example

Stub the report generator to return a document and assert the stub was called.

## Correct example

Run the generator against fixed rows and inspect the published document through a recording destination.

## How to check

Remove one row from the output. The check should fail even when delivery still runs.
