---
id: lesson.git-diff-ignore-submodules
type: lesson
status: active
date: 2026-12-21
source: PR #96 (commit d068ae0)
---

# Pass `--ignore-submodules=none` to every Git diff that fingerprints a checkout

## What happened

In a checkout configured with `diff.ignoreSubmodules=all`, moving a clean submodule to a different commit left the working-tree capture fingerprint unchanged, so the pre-edit drift check (`review_result.py check --local-checkout`) still passed even though the submodule gitlink had moved.

## Cause

`_dirty_submodule` called `git status --porcelain=v2 -z --ignore-submodules=none`, which only rejected uncommitted or untracked changes inside a submodule. The companion `git diff` calls in `working_tree_capture` (the fingerprint diff and the `--numstat` binary check) omitted `--ignore-submodules=none`, so repository-level `diff.ignoreSubmodules=all` (or `.gitmodules` ignore settings) silently suppressed clean submodule commit moves from the diff output.

## Lesson

When a helper uses both `git status` and `git diff` to capture or fingerprint repository state, pass `--ignore-submodules=none` to every `git diff` call as well as `git status`—never assume a `git status` submodule flag protects subsequent `git diff` commands from `diff.ignoreSubmodules` settings.

## Where it applies

`skills/faber-pr-review/review_result.py` (`working_tree_capture`), `skills/faber-pr-review-and-fix/fix_state.py`, and any Git-based diff or fingerprint helper that checks working-tree drift.
