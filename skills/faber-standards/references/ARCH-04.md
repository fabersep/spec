# ARCH-04 — Centralize and validate configuration

- **Violation:** Callers disagree on defaults or use invalid settings.

[Task index](README.md)

## Reading configuration

A single validated boundary prevents inconsistent defaults. Validate required values before their first use. Dynamic settings may be revalidated on refresh. The project chooses how to distribute them.

## Incorrect example

Two workers read the same missing timeout and silently choose different values.

## Correct example

Resolve one validated timeout with the project default and supply it to both workers.

## How to check

Check missing, valid and invalid values. Confirm both workers agree and invalid settings fail before a request.
