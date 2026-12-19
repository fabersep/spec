# SEC-01 — Keep credentials out of source

- **Violation:** Code or templates contain live secrets.

[Task index](README.md)

## Supplying credentials

A committed credential spreads through clones and history. Use the project's secret delivery mechanism. Explicitly fake test fixtures and public identifiers serve different purposes.

## Incorrect example

Put a working delivery credential in the default configuration shared with every installation.

## Correct example

Declare the setting by name, supply its value at deployment and fail safely if required configuration is absent.

## How to check

Inspect tracked templates and packaged files. Start with the setting missing and verify that the error names only the setting.
