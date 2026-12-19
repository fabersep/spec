# NODE-05 — Keep busy Node.js request paths responsive

- **Violation:** Blocking work stalls unrelated requests on the event loop.

[Task index](README.md)

## Serving concurrent requests

Synchronous I/O and heavy computation stall other callbacks. Choose asynchronous I/O, streaming or workers according to size and cost. A short startup script may reasonably use synchronous I/O. This example reads a bounded file.

## Incorrect example

```js
return readFileSync(file, "utf8")
```

## Correct example

```js
return await readFile(file, "utf8")
```

## How to check

Use the promise-based file API in the second case. Delay one read and check whether a concurrent lightweight request can finish first.
