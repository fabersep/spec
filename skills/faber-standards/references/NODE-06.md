# NODE-06 — Propagate cancellation and release owned resources

- **Violation:** Work survives cancellation or leaks a timer, stream or listener on exit.

[Task index](README.md)

## Cancelling work

Pass the caller's signal to operations that support cancellation. Release owned timers, listeners and streams on success, failure and cancellation. Avoid closing a resource owned by the caller.

## Incorrect example

```js
const timer = setInterval(update, 1000)
const data = await load()
clearInterval(timer)
return data
```

## Correct example

```js
const timer = setInterval(update, 1000)
try {
  return await load({ signal })
} finally {
  clearInterval(timer)
}
```

## How to check

Finish, reject and abort the load separately. Check signal delivery and that no timer remains after each exit.
