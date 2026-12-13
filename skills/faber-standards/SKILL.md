---
name: faber-standards
description: Load compact universal and stack-specific coding standards (with stable Rule IDs and repo exceptions) before writing or modifying code. Use at the start of implementation tasks or when the user asks for coding standards.
metadata:
  pin-id: standards
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "If the faber-standards skill is available and the repository does not define its own coding standards:"
  pin-rule: "run faber-standards once per task before writing or changing non-trivial code."
---

# faber-standards — On-Demand Coding Standards

Load the universal engineering invariants, matching stack pack(s), requested topic pack(s), and repository-root exceptions before writing or modifying code. Full rulebooks load only on demand (never injected into unrelated chats).

## Step 1: Locate `standards/` (3-Step Lookup)

Resolve the standards directory in this exact order:
1. `../../standards/` relative to the path of this `SKILL.md` file.
2. If not found, follow symlinks on this skill directory and retry `../../standards/` relative to the resolved real path.
3. If still not found, fall back to `~/.faber/spec/standards/`.

If `standards/universal.md` is missing across all three paths:
- **Stop immediately.** Do not invent substitute rules.
- Tell the user to run `npx @fabersep/spec init` to restore the standards files.

## Step 2: Resolve Active Packs & Exceptions

Keep the original repository root, target paths, and requested topic with the task. On continuation, repeat resolution with those same inputs before presenting a checklist.

### Preferred Path (Shell and Node.js Available)
Run the zero-dependency deterministic resolver bundled next to this `SKILL.md`:

```bash
node <path-to-this-skill>/resolve.mjs --root <repo-root> [--topic <slug>] <target-paths...>
```

- Pass the file or directory paths for the current task (or omit paths to resolve at the repository root).
- Pass `--topic <slug>` when the user explicitly requests a topic pack (or when the task clearly touches a shipped topic under `standards/topics/`).
- The resolver outputs JSON with `packs`, `active_ids`, `deprecated_ids`, `exceptions`, `warnings`, and `standards_root`.
- Require a zero exit status and one JSON object with those fields. The first five fields are arrays and `standards_root` is a string. If the resolver fails or the output is malformed, report the root, target paths, requested topic, and diagnostic. Give the exact resolver command for retry after correcting the root or resolver. Stop before presenting a resolved checklist.

### Manual Fallback (Shell or Node.js Unavailable)
When the host has no shell or cannot run Node.js:
1. Read `standards/universal.md` from Step 1.
2. Inspect `standards/stacks/*.md` frontmatter `detect:` alternatives and walk upward from each target path to the repository root, stopping at the **nearest ancestor directory** where at least one stack pack matches (do not add parent packs above the first match).
3. Load each requested topic from `standards/topics/<slug>.md` for the selected targets. Name any unavailable topic or target scope you could not resolve.
4. Read repo-root `docs/architecture.md` and check `## Coding Standard Exceptions` (`Rule ID | Scope | Reason`) against the target paths. If the file is missing or unreadable, identify its path and report that exceptions could not be checked. Continue with the available packs.
5. Label the output checklist **`resolved manually (not verified)`**.

## Step 3: Load Rules, Filter Archetype & Present Checklist

1. Read `standards/universal.md` plus every matched stack pack and loaded topic pack from `standards_root`.
2. **Exclude deprecated rules:** Omit any rule marked `- **Deprecated:** true` from the active checklist.
3. **Honor normative exceptions:** For every matched entry from `docs/architecture.md` (`## Coding Standard Exceptions`), annotate the Rule ID as excepted with its scope and reason and do not enforce it within that scope. Report any resolver `warnings` (such as unknown rule IDs or malformed rows).
4. **Advisory archetype filtering:** If a rule category clearly does not apply to the project archetype (for example, `DATA` in a stateless local CLI with no database, or `API` in a pure local library), mark that category `N/A` with a one-line reason while keeping applicable categories active. With multiple targets, name the applicable paths for each archetype warning or `N/A`.
5. **No stack pack matched:** If only `standards/universal.md` loaded, state clearly that no stack-specific pack matched and proceed with universal rules alone.
6. **Present a concise active checklist:**
   - List each loaded pack with its covered path prefix(es) (for example, `mobile/`, `api/`, or `.`).
   - List active rule IDs grouped by category (plus any `N/A` categories, matched exceptions, and warnings).
   - Keep the active rule IDs in mind while implementing and cite exact rule IDs when explaining trade-offs or fixes.

---

## Definition of Done

- [ ] Loaded the universal and applicable stack/topic packs, checked repository exceptions or reported why the source was unavailable, and stopped if standards resolution failed.
- [ ] Presented the active rule ID checklist with scoped `N/A` reasons, exceptions, warnings, and the manual resolution label when applicable.
