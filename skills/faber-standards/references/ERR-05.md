# ERR-05 — Validate prerequisites at the boundary

- **Violation:** Invalid input reaches a side effect before rejection.

[Task index](README.md)

## Checking prerequisites

Reject invalid requests at the first boundary that knows the relevant facts. A constraint that can change concurrently also needs enforcement at commit. Do not duplicate identical checks in every layer.

## Incorrect example

Publish an event before discovering that its end precedes its start.

## Correct example

Check both dates and their ordering before publishing. Return the project's validation error on invalid input.

## How to check

Submit a reversed interval and a valid interval. Only the valid interval reaches subscribers.
