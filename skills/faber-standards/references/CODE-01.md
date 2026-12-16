# CODE-01 — Keep functions focused and the main path clear

- **Violation:** Unrelated work or avoidable nesting obscures the decision.

[Task index](README.md)

## Guard clauses and early returns

Handle invalid input, missing prerequisites and short terminal cases as soon as the required information is available. Leave the main operation at the outer level. A reader can then follow the normal path without remembering several nested conditions.

## Incorrect example

Both versions already hold a lock for the requested report ID. The reader reaches the simplest outcome after following the entire report workflow.

```text
try
    if report exists
        if report has rows
            totals = summarize(report)
            document = render(report, totals)
            return publish(document)
        else
            return empty
    else
        return missing
finally
    release(reportLock)
```

## Correct example

```text
try
    if report is missing
        return missing
    if report has no rows
        return empty

    totals = summarize(report)
    document = render(report, totals)
    return publish(document)
finally
    release(reportLock)
```

## Where to stop

Keep a short, balanced branch if both alternatives are equally important. Preserve the order of checks and side effects. Keep resource release and transaction cleanup guaranteed on every exit. A loop can skip an item with a guard when the overall operation must continue.

## How to check

Try a missing report, an empty report and one with rows. Only the last publishes a document. Every path releases the lock exactly once, even if rendering fails. Verify the same totals and return outcomes before and after the change.
