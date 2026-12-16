# CODE-07 — Offer narrow, reliable contracts

- **Violation:** An implementation cannot honor a promised operation.

[Task index](README.md)

## Defining a contract

Clients should be able to use every advertised operation under its documented conditions. Split capabilities when some implementations cannot provide them. A documented domain rejection remains valid behavior.

## Incorrect example

Expose a read-only archive as a writable store whose save always fails as unsupported.

## Correct example

Accept a reader in the report generator and require a writer only for the editor.

## How to check

Exercise the reader contract against the archive and writable store. Verify the editor requires a real writer.
