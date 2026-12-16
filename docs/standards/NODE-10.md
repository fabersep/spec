# NODE-10 — Handle `null` and `undefined` explicitly rather than relying on truthy coercion

- **Violation:** Checks like `if (value)` unintentionally treat `0`, `""`, or `false` as missing instead of checking `value == null` or using `??`.

[Compact rule](../../standards/stacks/node-typescript.md#node-10--handle-null-and-undefined-explicitly-rather-than-relying-on-truthy-coercion) · [Draft JavaScript pack](packs/stacks/javascript.md) · [Draft reference index](README.md)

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
