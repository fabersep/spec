---
trigger: manual
id: faber.release-rules
type: release_rules
status: verified
# x-release-please-start-version
version: 0.12.0
# x-release-please-end
description: How to write commits and pull requests in a repository that releases automatically with release-please, so versions and changelogs come out right.
metadata:
  pin-id: release
  pin-condition: "In a repository with release-please-config.json:"
  pin-rule: "pull request titles and commit subjects follow Conventional Commits (feat:, fix:, docs:, chore: ...); never edit the package version or CHANGELOG.md by hand."
---

# FaberSEP Release Rules

> **Purpose:** Rules for agents and developers working in a repository whose releases are automated by [release-please](https://github.com/googleapis/release-please) (the repository has a `release-please-config.json`). The version number and the changelog are computed from commit messages, so the messages are the release notes.

---

## 1. When These Rules Apply

- The repository root has `release-please-config.json` (and usually `.release-please-manifest.json`).
- In any other repository, follow that repository's own conventions instead.

## 2. Commit Subjects and Pull Request Titles

1. **Conventional Commits:** every commit subject that lands on the default branch, and every pull request title (it becomes the squash-merge subject), starts with a type: `<type>(<optional scope>)!: <summary>`.
2. **Types and their effect on the next release:**

| Type | Use for | Release effect |
| :--- | :--- | :--- |
| `feat` | A new capability users can see | Minor bump (patch bump before `1.0.0` when `bump-patch-for-minor-pre-major` is set) |
| `fix` | A bug fix users can see | Patch bump |
| `perf` | A performance improvement | Patch bump |
| `docs`, `chore`, `refactor`, `test`, `ci`, `build`, `style` | Everything else | No release by itself |

3. **Breaking changes:** add `!` after the type (`feat!:`) or a `BREAKING CHANGE:` footer; this is a major bump (minor before `1.0.0` when `bump-minor-pre-major` is set).
4. **Summary:** imperative, lower case after the colon, no trailing period, written for users reading the changelog.
5. **One change per commit or pull request:** a pull request that mixes a feature and an unrelated fix is split, so each lands with its own type.

## 3. Versions and Changelog

1. Never edit the package version (`package.json`, `pyproject.toml`, `pubspec.yaml`, plugin manifests or any file listed under `extra-files` in `release-please-config.json`) by hand.
2. Never edit `CHANGELOG.md` by hand. release-please writes it in its release pull request.
3. Never edit `.release-please-manifest.json` by hand.
4. A release happens when the owner merges release-please's `chore(main): release x.y.z` pull request. Agents do not merge it unless the owner asks.

## 4. Fixing a Mistake

- A wrong type already merged: do not rewrite history on the default branch. Add the right note in the next commit's body, or ask the owner to edit the release pull request's changelog before merging it.
