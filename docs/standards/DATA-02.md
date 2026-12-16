# DATA-02 — Push filtering, sorting, and aggregation to the data store

- **Violation:** Code loads a full table or collection into memory to filter, sort, count, or sum in application code.

[Compact rule](../../standards/universal.md#data-02--push-filtering-sorting-and-aggregation-to-the-data-store) · [Draft reference index](README.md)

## Why we use this rule

A history screen may show twenty results from years of activity. Apply permissions, filters and ordering at the source before selecting a page. When a total is required, aggregate over the same authorized matches there. A small, bounded collection already in memory can be processed locally.

## Prefer LIMIT + 1 pagination when totals are optional

A Next button needs to know whether another match exists. A separate count may examine every match. Prefer fetching one extra row if the source does not already signal whether more results exist. A page number alone does not require a total. Calculate totals when the request or product contract needs them, for example to show “Page 2 of 17”.

### Incorrect example

The caller asks for the first page of published events and a Next button.

```text
events = history.readAll(account)
matches = sort(filter(events, published), [time DESC, id DESC])
return { items: take(matches, pageSize), hasNextPage: length(matches) > pageSize }
```

### Correct example

Use the validated, capped page size. The store applies the filter and stable ordering before the limit.

```text
rows = history.read(account, filter: published, orderBy: [time DESC, id DESC],
                    limit: pageSize + 1)
return { items: take(rows, pageSize), hasNextPage: length(rows) > pageSize }
```

See [DATA-03](DATA-03.md#limit--1-pagination) for page boundaries, cursors and source limits.

## How to check

Mix 20 published events with 80 drafts. At a page size of 20, Next is disabled. Publish one more event and Next becomes available. Verify that both reads filter at the source, request at most 21 rows and issue no count. If the screen requests an exact total, it should now show 21.
