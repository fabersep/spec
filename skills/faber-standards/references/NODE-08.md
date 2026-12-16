# NODE-08 — Prefer node: imports where supported

- **Violation:** An import fails on a supported runtime or conflicts with a required project convention.

[Task index](README.md)

## Importing built-ins

Prefer the explicit node: prefix where supported. When either spelling works, a project convention can favor bare imports. The pair below assumes a project that explicitly requires prefixed imports. Without that requirement, bare spelling alone is fine.

## Incorrect example

```js
import { join } from "path"
```

## Correct example

```js
import { join } from "node:path"
```

## How to check

Load the module on supported runtimes and check the project convention. Both versions must join the same segments when supported.
