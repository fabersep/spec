---
id: lesson.list-what-is-harmless
type: lesson
status: active
date: 2026-12-24
source: PR #107
---

# When a check decides that something can be ignored, list what is harmless, not what is dangerous

## What happened

The bench outside-access check ignores a watched path that a command only writes as text, unless the same command may use that text. Runs that really read the operator home could still count as valid: `NODE_ENV=test node a.mjs`, `timeout 10 node a.mjs`, `npm test` and `pytest a.py` after the write were all missed. Two earlier rounds of fixes had each closed some cases and left others open.

## Cause

The check held a list of known runners (`node`, `bash`, `python` and others) and treated every other command as safe. Such a list is never complete, and a missing entry fails silently: a bad run looks like a good one.

## Lesson

When a check may skip or ignore something, list the few cases known to be harmless and treat everything else as suspect. A missing entry then causes a visible false alarm, not a silent miss. If fixes keep adding entries to a list of dangerous cases, turn the list around.

## Where it applies

`bench/context_bench.py` (`without_text_literals`, `HARMLESS_COMMAND_RE`), and any check that decides from a command, path or tool name whether something is safe to skip.
