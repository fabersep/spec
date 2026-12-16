# NODE-02 — Preserve compiler safeguards and prefer strict checks

- **Violation:** A type error is hidden by weakening project checks.

[Task index](README.md)

## Addressing compiler errors

Prefer strict checking in new projects. Preserve existing safeguards when repairing code. Plan a legacy migration separately from a focused fix. Here a missing nickname should display the account name.

## Incorrect example

```ts
// Disable strictNullChecks project-wide to compile this line
const label = user.nickname.trim()
```

## Correct example

```ts
// Keep strictNullChecks enabled
const label = (user.nickname ?? user.name).trim()
```

## How to check

Run the project type check and render a user without a nickname. Verify the fallback and unchanged compiler settings.
