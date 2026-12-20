# TEST-07 — Trace affected behavior to evidence

- **Violation:** A scenario lacks a clear test link or claims more than the checks prove.

[Task index](README.md)

Before editing, read the affected feature requirements and neighboring scenarios at risk. In the implementation PR describe each changed behavior, including background work and any external scheduler or gate `GAP-XX`, with evidence or gaps. Record named tests or a recorded manual run (kept flexibly in the PR description or the project's existing test log, with no mandated repository path). Record a failing run as Failed. Keep incomplete or blocked checks Pending with the reason. Only complete passing evidence can support Verified.

## Make the link useful in both directions

In a project with BDD scenarios, use the feature's [coverage matrix](../../../templates/feature-bdd.md) to point from each affected scenario to named tests or a recorded manual run. For new or changed tests that directly verify scenarios, make the reverse link searchable through the test name, suite or existing metadata. Include the feature identifier when scenario IDs repeat across features. Preserve established naming and test discovery.

When a coding agent adds, renames, splits or retires a scenario or its covering test, update the affected references in the same change. Before review, follow each changed link in both directions. Report orphaned or ambiguous identifiers. Keep the test evidence in the existing matrix so that an index can be rebuilt without a separately maintained registry.

A supporting unit test may exercise only one calculation. It needs no invented scenario. Multiple tests can cover one scenario and a test can cover several if each outcome is actually checked. Projects without BDD can use their existing requirements and descriptive test names.

## Incorrect example

A test titled `reports/AC-03 publishes a populated report` checks only that a total is positive. The scenario requires a published document. Marking it verified would hide a broken publishing step.

## Correct example

```text
test "reports/AC-03 publishes a populated report"
    given a report containing two rows
    when the user publishes the report
    then the published document contains both rows
```

Record the test path and name in the evidence cell. A suite named `reports` can supply the feature context for a test named `AC-03`. Use the project's existing references when equally precise.

## How to check

Start from the scenario and locate the covering test. From the test, identify a single feature and the intended scenario. Compare setup, action and assertions with the scenario and run the relevant check. Record partial evidence as pending. A test label or source comment alone cannot establish coverage.

Use the test's imports and the project's module map to locate the implementation first. Keep feature pointers in production code optional and limited to stable entry points where they help navigation.
