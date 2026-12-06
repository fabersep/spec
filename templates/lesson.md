---
id: lesson.<slug>
type: lesson
status: active # active | obsolete
date: YYYY-MM-DD
source: <pull request, commit or issue>
---

# <One-line lesson title>

> **When to write a lesson:** the cause was not obvious, it took real effort to find, and the same trap is likely to catch someone again elsewhere in the project. **Not a lesson:** a routine bug fix whose cause is plain from the diff, a typo, a one-off environment problem, or a rule already in the coding standards, the architecture document or another lesson.
>
> **File:** `docs/lessons/<slug>.md`, one lesson per file. Update an existing lesson on the same topic instead of writing a second one. When a lesson no longer holds, set `status: obsolete` with the reason; do not delete it. Keep it short; delete this guidance block when writing.

---

**Obsolete because:** [only when status is obsolete]

## What happened

The symptom, as someone would first see it.

## Cause

What was really going on.

## Lesson

The rule to follow from now on, written as an instruction ("do X", "never Y when Z").

## Where it applies

Files, modules, tools or situations.
