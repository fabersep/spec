# SEC-06 — Confine effective file access

- **Violation:** A path or link redirects access outside the allowed root.

[Task index](README.md)

## Opening files by user input

A path may look local while a link redirects access. Constrain the actual operation to the authorized directory using platform protections where available. A string prefix check alone is insufficient. Trusted fixed resources may need no caller path at all.

## Incorrect example

Accept an attachment path because its text starts with the expected directory name.

## Correct example

Map the attachment ID to a permitted entry and open it relative to the authorized root with enforced containment, including links.

## How to check

In a temporary fixture, check a normal file, a similarly named sibling and a link outside the root. Only the normal file should be readable.
