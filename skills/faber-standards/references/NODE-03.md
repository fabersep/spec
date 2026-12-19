# NODE-03 — Validate external payloads at runtime

- **Violation:** An interface or assertion alone is used as proof of input shape.

[Task index](README.md)

## Parsing external data

Type declarations disappear at runtime. Check required fields at the boundary before relying on them. Reuse existing schema validation where it already supplies that guarantee.

## Incorrect example

```ts
const payload = JSON.parse(text) as { count: number }
return payload.count
```

## Correct example

```ts
const payload: unknown = JSON.parse(text)
if (!payload || typeof payload !== "object" || !("count" in payload)
    || typeof payload.count !== "number" || !Number.isFinite(payload.count)) {
  throw new TypeError("Invalid count")
}
return payload.count
```

## How to check

Feed a number field, a string field, missing data and malformed JSON. Only the numeric payload succeeds.
