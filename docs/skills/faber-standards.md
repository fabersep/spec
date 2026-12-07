# `faber-standards` — On-Demand Coding Standards

Load a compact, stack-aware engineering checklist with stable Rule IDs right before writing or modifying code — full rulebooks load only on demand (never injected into chats that do not invoke it).

- **Invocation:** Call at the start of an implementation task or whenever you want to verify coding standards for specific paths.
- **Prerequisites:** Node.js 20+ for the bundled zero-dependency resolver (`resolve.mjs`). In no-shell environments, the skill falls back to manual resolution and labels the output `resolved manually (not verified)`.

---

## How to Use It (Examples: Simple → Detailed)

### Level 1 — Simplest (Repository Root)

Loads the 40 universal invariants (`standards/universal.md`), auto-detects matching stack pack(s) at the repository root, and applies any repository exceptions from `docs/architecture.md`:

- Natural language:
  > *"Run `faber-standards` before implementing this feature."*
  > *"Load coding standards for this repo."*
- Slash command:
  > *"/faber-standards"*

### Level 2 — Specific Files or Directories (Monorepos)

Walks upward from each target path to the nearest ancestor directory whose manifest matches a stack pack (so `api/` and `mobile/` in a monorepo each load only their own stack rules):

- Natural language:
  > *"Run `faber-standards` for `api/src/`."*
  > *"Run `faber-standards` on `packages/web/src/auth.ts` and `packages/cli/src/`."*
- Parameter / path style:
  > *"/faber-standards api/src/ packages/shared/src/"*

### Level 3 — Including an Optional Topic Pack

Load a cross-cutting topic pack (when shipped under `standards/topics/`) alongside universal and stack rules:

- Natural language:
  > *"Run `faber-standards` for `api/src/` with topic `payments`."*
- Parameter style:
  > *"/faber-standards --topic payments api/src/"*

### Direct Resolver CLI (Under the Hood)

The skill runs this zero-dependency script bundled next to `SKILL.md`:

```bash
node ~/.faber/spec/skills/faber-standards/resolve.mjs --root <repo-root> [--topic <slug>] <target-paths...>
```

It prints structured JSON containing `packs`, `active_ids`, `deprecated_ids`, `exceptions`, `warnings`, and `standards_root`.

---

## Options & Packs

| Input | Default | Behavior |
| :--- | :--- | :--- |
| `<target-paths...>` | Repository root (`.`) | One or more file/directory paths; stack detection walks upward from each path to the nearest matching manifest. |
| `--topic <slug>` | None | Optional cross-cutting topic pack from `standards/topics/<slug>.md`. |

### Shipped Standards

- **`standards/universal.md`** — 40 compact, stack-agnostic invariants (`<= 8 KB`) across seven domains: `DATA`, `ERR`, `SEC`, `ARCH`, `CODE`, `API`, `TEST`.
- **`standards/stacks/node-typescript.md`** — Node.js / TypeScript stack rules (detected from `package.json`, `tsconfig.json`, etc.).
- **`standards/topics/`** — optional topic packs loaded only when requested.

---

## How Resolution Works

1. **Locate `standards/`:** Checks `../../standards/` relative to `SKILL.md`, then resolves symlinks, then falls back to `~/.faber/spec/standards/`. If `standards/universal.md` is missing, stops immediately and tells you to run `npx @fabersep/spec init` (never invents substitute rules).
2. **Resolve packs & exceptions:** Runs `resolve.mjs` (or manual fallback in no-shell environments).
3. **Filter & present checklist:**
   - Excludes rules marked `Deprecated: true`.
   - Applies normative project exceptions from `docs/architecture.md` and surfaces any resolver warnings (unknown Rule IDs or malformed rows).
   - Marks inapplicable archetype categories `N/A` with a one-line reason (for example, `DATA` in a stateless local CLI).
   - Prints a concise active checklist grouped by category and covered path prefixes.

---

## Defining Project-Level Exceptions

Add a `## Coding Standard Exceptions` table to your repository-root `docs/architecture.md`:

```markdown
## Coding Standard Exceptions

| Rule ID | Scope | Reason |
| :--- | :--- | :--- |
| `DATA-03` | `scripts/**` | One-off migration scripts iterate full tables intentionally. |
| `API-02` | `src/internal/**` | Internal-only helper endpoints, not public API. |
```

- `Scope` uses gitignore-style globs relative to the repository root (`**` crosses directories, `*` matches within one path segment).
- Unknown Rule IDs or malformed rows produce explicit warnings and are ignored without breaking resolution.
