# SEC-04 — Allow only permitted fields and values

- **Violation:** Unchecked input changes protected fields or exceeds valid bounds.

[Task index](README.md)

## Accepting writable fields

Bulk assignment can turn a profile edit into an unintended privilege change. Select the permitted fields for this operation and validate types, ranges and sizes. A separate administrative contract can allow more fields.

## Incorrect example

Copy every submitted profile field into the stored account.

## Correct example

Accept only a bounded display name for this edit and handle unknown fields according to the contract.

## How to check

Exercise the size boundary and include a role field. The role must stay unchanged.
