# DATA-07 — Preserve compatibility while changing shared data

- **Violation:** A schema or model change breaks a supported reader or writer, loses existing values or leaves a rollback unable to read new writes.

Proposed addition · [Draft reference index](README.md)

## Expand, migrate, contract

When versions can overlap, prefer a staged change. Check the project's migration process and [API-04](../../standards/universal.md#api-04--preserve-backward-compatibility-on-published-interfaces) for public contracts. Consider jobs, reports, stored events, caches and older clients alongside the main application.

## Incorrect example

Rename a persisted field from `display_name` to `public_name` in one deployment while a supported worker still writes `display_name`. The worker can fail or leave the new field stale.

## Compatible example

1. **Expand.** Add `public_name` while retaining `display_name`. Keep the original authoritative while older writers exist. Use a compatibility mapping or coordinated writes to keep both representations consistent.
2. **Migrate.** Copy existing values without overwriting more recent writes. Verify parity. Move readers and writers in stages, with an explicit source of truth at each stage. Keep the old representation current for as long as rollback requires it.
3. **Contract.** Check deployed versions, infrequent jobs and external consumers. Remove the old field in a later change once no supported reader, writer or rollback needs it. Track the cleanup when the new field is introduced.

For a removal with no replacement, retire the uses first. A private rename in a single coordinated release with no persisted data or independent consumers may need only a direct edit. Keep multiple representations only while compatibility requires them.

## How to check

Write a value using the older version during migration and read it with the new version. Repeat in reverse while rollback is supported. Re-run the migration after an interrupted copy and verify the latest values survive. Code search alone cannot establish which versions are still deployed.
