# DATA-06 — Guard competing writes

- **Violation:** Concurrent operations lose updates or exceed shared limits.

[Task index](README.md)

## Updating shared state

Two valid decisions based on the same old value may violate a shared constraint. Use a conditional write, version check or lock appropriate to the store. Independent immutable inserts need no shared lock.

## Incorrect example

Two requests each read one remaining seat, create a booking and write zero.

## Correct example

Reserve only if a seat remains, atomically with the booking. Return a capacity conflict when the condition fails.

## How to check

Start two distinct reservations with one seat left. Expect one success, one conflict and zero remaining seats.
