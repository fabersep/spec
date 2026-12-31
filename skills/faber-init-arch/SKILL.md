---
name: faber-init-arch
description: Writes or refreshes docs/architecture.md for the current repository from the code, or from an agreed design when there is no code yet. Use when documenting a project's architecture or refreshing a stale guide.
---

# Architecture guide

`docs/architecture.md` tells a developer or agent how the system is built and which rules new code follows. Everything in it rests on evidence.

## 1. Load

- `../../rules/documentation-rules.md` (fallback `~/.faber/spec/rules/documentation-rules.md`)
- The template `architecture.md`: `docs/templates/` of the project first, then `../../templates/`, then `~/.faber/spec/templates/`. It explains its tables; keep the layout of a project template.
- The concern catalog `../../rules/architecture-concerns.md` (fallback `~/.faber/spec/rules/architecture-concerns.md`), also with a project template

When one cannot be read, stop before writing and name the path.

## 2. Look

**Existing code:** use Atlas `map` and `hubs` when available, then check source, configuration, infrastructure files, CI and scripts. First list the runtime components: everything deployed or operated on its own. Shared libraries are module boundaries, not components. For each component find the entry point, how it starts, its stack, its storage, its commands and one flow from end to end.

**No code yet:** write only when the design was talked through and the owner asked for the guide; otherwise go back to the conversation. Show a short outline and **wait for the owner's yes before you write any file**. Agreed parts are `Planned`, undecided parts `GAP-XX`.

## 3. Write one catalog category at a time

Save after each category, and keep the categories still open in a `pending-recheck` item in section 12, so that an interrupted run can go on. Every concern gets one answer per component, or one for all when it is the same:

| Status | Needs |
| :--- | :--- |
| `Implemented` | A repository path |
| `Partial` | The path, and what differs or is not proven |
| `None` | Where you looked |
| `GAP-XX` | Which evidence is missing; also for facts outside the repository, such as branch protection |
| `Planned` | The agreed decision (no code yet) |
| `N/A` | One line why, in the table at the end |

**Rule for New Code.** Start each rule with its authority and name its source:

- `Explicit requirement`: set by configuration, a test, contribution or agent instructions, an accepted ADR or the owner. It stays the rule when some code breaks it; mark the row `Partial`.
- `Scoped default`: every case in the component does it, and you checked. Name the check and an example. A departure needs a reason.
- `Local info`: mixed or seen once. It binds nobody.

Section 3 lists the ten to twenty most useful rules of the first two kinds, each linked to its row. Never make up a rule, and do not repeat general coding standards.

Commands are one row each, exactly as the repository defines them. For generated code, name the source and the command that regenerates it.

Move a component or topic to `docs/architecture/` when it passes about 150 lines or the guide passes about 500. Keep a link and the key facts in the guide, and one home for every row. Write only under `docs/`.

## 4. Refresh

- Edit what changed and keep what people wrote. Never delete a detail document; name those no longer needed.
- With the first larger change, move `verified` or `stale` to `in_review`. Small wording changes keep the status; never go back to `draft`.
- Check `Scoped default` rules again and make one `Local info` when you find a counterexample. Replace `Planned` once code exists.
- **Decisions belong to the owner.** When code contradicts an `Explicit requirement` or an exception, report it in the row and in your summary; do not change the rule to fit the code. A decision from an ADR changes only through an accepted new ADR, any other only when the owner agrees.
- Keep the heading `## Coding Standard Exceptions` and its columns `Rule ID | Scope | Reason`; another skill reads them.

## 5. Check and report

Reopen the saved files. Every catalog ID has an answer with what its status needs, links work, and no template text or placeholder is left. Report the main findings, gaps, contradictions, what you changed and what you did not check. Call the guide complete only when every category was checked.
