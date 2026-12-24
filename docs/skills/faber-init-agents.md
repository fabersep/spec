# `faber-init-agents` — Agent Entry File

Creates or refreshes `AGENTS.md` (Project, Map, Gates, Rules, Working here) from the code, `docs/master-prd.md` and `docs/architecture.md`, and makes `CLAUDE.md` import it with one line, `@AGENTS.md`. Codex, Antigravity, Cursor and Copilot read `AGENTS.md` natively; Claude Code reads it through that import.

- **Invocation:** Ask for it by name, for example *"Run `faber-init-agents`."*
- **Prerequisites:** None. With a Master PRD and architecture document it links to them; without them it marks the gaps.

## How to use it

1. Optionally let `init` create the empty files first: `faber-spec init --scaffold-agents` inside the repository creates `AGENTS.md` from the template and `CLAUDE.md` with `@AGENTS.md`, only for files that do not exist. Nothing existing is overwritten, and `init` never does this unless asked.
2. Run `faber-init-agents`. It fills the five sections from evidence, checks every command and path it writes, and writes `GAP:` lines for facts it cannot verify.
3. On a later run it refreshes only the five sections. It keeps text people added and the FaberSEP pins block.

It never edits an existing `CLAUDE.md` without asking, and it does not commit.
