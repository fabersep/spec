# NODE-10 — Preserve meaningful falsy values

- **Violation:** A default replaces a valid zero, empty string or false.

[Task index](README.md)

## Why we use this rule

A retry setting has three meaningful states. Missing means use the default, zero means do not retry, and a positive number sets the retry budget. Treating zero as missing can repeat an operation that the caller explicitly wanted to run once.

## Incorrect example

The caller has already validated the input as a non-negative integer or a missing value. The fallback still replaces zero with three.

```ts
function retryLimit(value: number | null | undefined): number {
  return value || 3
}
```

## Correct example

Here the contract assigns the same default to both `null` and `undefined`. The nullish coalescing operator preserves zero.

```ts
function retryLimit(value: number | null | undefined): number {
  return value ?? 3
}
```

If `null` means “disable” and only `undefined` means “use the default”, handle those cases separately. Choose the check from the meaning of the input.

## How to check

| Input | Expected retry limit |
| --- | ---: |
| `undefined` | 3 |
| `null` | 3 |
| `0` | 0 |
| `2` | 2 |

With a limit of zero, a failed initial attempt must make no further calls.
