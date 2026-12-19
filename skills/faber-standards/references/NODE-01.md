# NODE-01 — Narrow unknown values at TypeScript boundaries

- **Violation:** An unchecked cast or unbounded any hides missing runtime guarantees.

[Task index](README.md)

## Receiving an unknown value

Use unknown until evidence supports a type. Localize and explain unavoidable unsafe assumptions at a trusted adapter. Already validated typed values need no repeated narrowing.

## Incorrect example

```ts
const label = (value as string).trim()
```

## Correct example

```ts
if (typeof value !== "string") throw new TypeError("Expected a label")
const label = value.trim()
```

## How to check

Pass a padded label and a number. Only the label should reach trimming.
