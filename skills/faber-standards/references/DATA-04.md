# DATA-04 — Keep dependent writes consistent

- **Violation:** Partial completion leaves invalid state without rollback or recovery.

[Task index](README.md)

## Writing related records

A failure between dependent changes can leave a half-finished operation. Use a transaction when the store supports it. Across independent services, define resumable work or compensation. Recovery may take time and must tolerate repeat delivery.

## Incorrect example

Reserve a seat, then create a booking independently. If booking fails, leave the seat unavailable.

## Correct example

Within one store, reserve the seat and create the booking in a single transaction. Roll both back on failure.

## How to check

Fail after reservation. Verify the seat is available and the booking absent. For separate services, interrupt recovery and confirm a retry restores consistency.
