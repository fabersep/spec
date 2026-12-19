# CODE-06 — Prefer composition when it reduces coupling

- **Violation:** Inheritance forces unrelated behavior onto a consumer.

[Task index](README.md)

## Reusing behavior

Inheritance can bring unwanted lifecycle or policy into a caller. Delegate only the behavior needed when the two vary independently. A small hierarchy with genuine substitutability may be simpler.

## Incorrect example

Make a local preview inherit from a publisher just to obtain formatting, then override delivery to do nothing.

## Correct example

Give preview and publisher the same formatter. Only the publisher owns delivery.

## How to check

Compare formatted content and confirm that preview cannot trigger delivery.
