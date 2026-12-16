# API-06 — Keep contracts and clients in sync

- **Violation:** Documentation or generated clients disagree with the authoritative contract.

[Task index](README.md)

## Publishing a contract change

Identify the project's authoritative schema, code or specification. Update documentation, examples and affected generated clients together. Avoid a parallel contract when the project generates these from one source.

## Incorrect example

Add a response field in the handler and edit a generated client manually.

## Correct example

Update the source contract and example, then regenerate the client with the project command.

## How to check

Regenerate from a clean checkout and compare artifacts. Read a real response with the updated client.
