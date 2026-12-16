# SEC-03 — Authorize each protected operation

- **Violation:** The trusted boundary skips action, resource or tenant checks.

[Task index](README.md)

## Accessing protected resources

Being signed in establishes identity. Each protected action also needs permission for the specific object and tenant. Public resources may have a different policy. Enforce it at the trusted boundary.

## Incorrect example

Allow any signed-in member to edit a document by its identifier.

## Correct example

Resolve the document within the active tenant and require edit permission before saving.

## How to check

Check a permitted editor, a read-only member and a member of another tenant. Only the editor changes the document.
