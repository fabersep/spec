# NODE-09 — Separate trusted commands and validated arguments

- **Violation:** Dynamic text reaches a shell or can become an unintended option.

[Task index](README.md)

## Invoking a child process

Prefer a direct library API. Otherwise use a trusted executable, validated arguments and no shell. Check the tool's option syntax too. Here the program supports an end-of-options marker and the selected file is already authorized.

## Incorrect example

```js
exec(`report ${file}`, done)
```

## Correct example

```js
execFile(trustedReportPath, ["--", file], done)
```

## How to check

Use a recording fixture with spaces and a leading dash in a permitted filename. Verify it receives one file argument after the separator.
