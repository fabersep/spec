# NODE-07 — Narrow caught values before use

- **Violation:** Error handling assumes every thrown value has a message.

[Task index](README.md)

## Handling a thrown value

A library can throw a string, null or an object. Narrow before using properties and preserve the original cause for internal diagnostics. Follow the public error policy separately.

## Incorrect example

```ts
catch (cause) {
  throw new Error((cause as Error).message)
}
```

## Correct example

```ts
catch (cause) {
  const message = cause instanceof Error ? cause.message : "Import failed"
  throw new Error(message, { cause })
}
```

## How to check

On a runtime supporting error causes, throw an Error and then null. Check both causes and ensure the handler introduces no secondary exception.
