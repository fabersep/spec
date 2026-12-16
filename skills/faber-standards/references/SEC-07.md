# SEC-07 — Return only authorized fields

- **Violation:** A response exposes internal or restricted values.

[Task index](README.md)

## Serializing a response

Permission to read a record does not imply permission to see every field. Select fields for the caller and operation, including nested values. Keep internal calculation inputs private even when the service needs them.

## Incorrect example

Return the entire invoice model, including the internal pricing notes used to compute a discount.

## Correct example

Construct the permitted response from invoice number, amount and discount for this caller.

## How to check

Add a private field to the model. Verify the public shape stays unchanged, including nested items.
