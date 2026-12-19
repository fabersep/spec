# CODE-04 — Name behavior honestly

- **Violation:** A name hides an effect or misstates the result.

[Task index](README.md)

## Naming an operation

Callers rely on names when deciding whether a call is safe to repeat. Use the local vocabulary and expose important effects. Preserve public names through the project's migration process.

## Incorrect example

Call a function that sends a new invitation findMember.

## Correct example

Name the operation inviteMember and keep the lookup separately available to read-only callers.

## How to check

Check every migrated call site. Opening the member list must send no invitation.
