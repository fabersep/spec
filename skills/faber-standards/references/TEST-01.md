# TEST-01 — Unit test decisions and boundaries

- **Violation:** Checks omit meaningful branches, limits or errors.

[Task index](README.md)

## Testing meaningful logic

Choose examples that distinguish branches. Unit test decisions, empty states, errors and both sides of limits. A trivial forwarding function may be covered through its caller.

## Incorrect example

Check a page of size 20 only with ten matches.

## Correct example

Exercise 0, 19, 20 and 21 matches and a failed read. Check both returned items and whether another page exists.

## How to check

Change the comparison at the threshold. The exact-boundary case should catch it.
