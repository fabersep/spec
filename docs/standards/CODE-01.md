# CODE-01 — Favor small, focused functions with early returns

- **Violation:** A function mixes unrelated jobs or nests deeply where guard clauses and helpers clarify flow.

[Compact rule](../../standards/universal.md#code-01--favor-small-focused-functions-with-early-returns) · [Draft reference index](README.md)

## Guard clauses and early returns

Handle invalid input, missing prerequisites and short terminal cases as soon as the required information is available. Leave the main operation at the outer level. A reader can then follow the normal path without remembering several nested conditions.

## Harder to follow

The reader reaches the simplest outcome after following the entire report workflow.

```text
if report exists
    if report has rows
        totals = summarize(report)
        document = render(report, totals)
        return publish(document)
    else
        return empty
else
    return missing
```

## Easier to follow

```text
if report is missing
    return missing
if report has no rows
    return empty

totals = summarize(report)
document = render(report, totals)
return publish(document)
```

## Where to stop

Keep a short, balanced branch if both alternatives are equally important. Preserve the order of checks and side effects. Keep resource release and transaction cleanup guaranteed on every exit. A loop can skip an item with a guard when the overall operation must continue.

## How to check

Try a missing report, an empty report and one with rows. Only the last publishes a document. Verify the same totals and return outcomes before and after the change.
