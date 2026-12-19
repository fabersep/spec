# DATA-03 — Bound list reads and responses by default

- **Violation:** An ordinary list lacks a default or maximum. Full results require explicit intent.

[Task index](README.md)

## Why we use this rule

A screen that shows 20 entries should still work when the history grows from 50 entries to five million. Fetching every record and trimming the result in memory protects the screen, but leaves the expensive read in place.

We care about how much work a request can trigger. Navigation belongs to the product. A table may show page numbers and a total. A feed may offer a cursor. A dashboard may need only the latest five events.

## LIMIT + 1 pagination

For previous and next navigation, prefer one extra row over a separate count. [DATA-02](DATA-02.md) explains when a total is worth computing. A simple top-five list needs only five rows. A source that already supplies reliable continuation information needs no extra row.

### Incorrect example

This history screen needs only previous and next navigation. Reading the entire history to find out whether more rows exist makes the cost grow with the account.

```text
allEvents = history.readAll(account)
items = take(drop(allEvents, offset), pageSize)
return { items, hasNextPage: length(allEvents) > offset + pageSize,
         hasPreviousPage: pageNo > 1 }
```

### Correct example

The screen accepts a one-based page number. Validate supplied page numbers and sizes as positive integers within the supported range. Here the default is 20 and the response cap is 100. Use a unique tie-breaker for equal timestamps.

```text
pageNo = requestedPage ?? 1
pageSize = min(requestedSize ?? 20, 100)
offset = (pageNo - 1) * pageSize
rows = history.read(account, orderBy: [time DESC, id DESC],
                    offset: offset, limit: pageSize + 1)
return {
    items: take(rows, pageSize),
    hasNextPage: length(rows) > pageSize,
    hasPreviousPage: pageNo > 1
}
```

The extra row answers one question and is never returned in the page. It stays available as the first row of the next page. Advance by the response size. For a cursor, use stable deterministic ordering with a unique tie-breaker, resume immediately after the last returned row with no skipped or duplicated items across page boundaries, and terminate cleanly on the final page with no next cursor or next-page indicator once no further matching records exist. Preserve caller compatibility with the published contract (field names, parameter meanings, and error semantics). The previous-page flag above assumes a valid page. Follow the project's empty or out-of-range behavior for arbitrary jumps.

Respect source limits as well as response limits. If a store cannot return the extra row, use its continuation mechanism or a bounded existence check. An explicit full export can stream authorized matches in batches.

## How to check

- With a page size of 20, check 19, 20 and 21 matches. Only 21 enables Next. Run without a total-count query.
- With 40 matches and tied timestamps, page two starts at record 21 and ends at 40. Only Previous is enabled there.
- With 150 matches, request 500. Read at most 101 rows when the source allows it and return 100. An explicit full export delivers all 150 exactly once.
