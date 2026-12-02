<h1><img src="docs/assets/logo.svg" alt="" width="28" height="28" align="absmiddle"> FaberSEP Spec</h1>

[![CI](https://github.com/fabersep/spec/actions/workflows/test.yml/badge.svg)](https://github.com/fabersep/spec/actions/workflows/test.yml)
[![npm](https://img.shields.io/npm/v/@fabersep/spec.svg)](https://www.npmjs.com/package/@fabersep/spec)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

**Stop letting AI assistants guess what you meant. FaberSEP Spec brings cross-model design review, clear one-page specs, and spec-aware deep PR reviews to the AI coding tools you already use.**

<p align="center">
  <img src="docs/assets/spec-workflow.svg" alt="FaberSEP Spec workflow: 1. Start from an idea or task, 2. Run faber-discuss for a cross-model design and spec review, 3. Approve the short summary and build against the checklist, 4. Run faber-pr-review for a 5-axis spec-aware PR review before merging." width="920">
</p>

---

## Cross-model design & spec review (`faber-discuss`)

Before writing code for a big or risky change, let a second AI model challenge your assistant's plan. Your active agent (for example Claude Code) briefs a strictly **read-only** external reviewer (for example Gemini via `agy`, or vice versa), closes numbered findings (`F-1`, `F-2`, …) against real files on disk, drafts the PRD and BDD, and hands you a short summary with numbered yes/no questions (`OQ-n`).

<p align="center">
  <img src="docs/assets/faber-discuss.svg" alt="faber-discuss cross-model loop: Author agent briefs a strictly read-only external reviewer model on numbered findings F-1 to F-n, drafts PRD and BDD from closed decisions, and hands you a short summary with numbered owner questions OQ-n." width="920">
</p>

**Try it in your AI tool:**

> *"Run `faber-discuss` on this design."*

Customize rounds, model, or budget in plain language: *"Run `faber-discuss` with claude opus, 3 rounds, 300K."* Needs Python 3 and the reviewer CLI (`agy` or `claude`) signed in. See the full [faber-discuss reference](docs/skills/faber-discuss.md) for all options, examples, and loop details.

---

## Spec-aware deep PR review (`faber-pr-review`)

Review any pull request, local branch, or working tree across five axes — **Spec & BDD alignment, Correctness & callers, Security & dependencies, Architecture & repo rules, and Test quality**. Governance files and specs are always read from the **base commit** so a PR cannot relax its own rules, and every finding is verified on disk before it is reported.

<p align="center">
  <img src="docs/assets/faber-pr-review.svg" alt="faber-pr-review five-axis review: reads base-commit rules and linked specs as the trust boundary, isolates the PR diff in a temp worktree with secret redaction, runs in standalone or cross-model mode, verifies findings on disk, and optionally applies surgical fixes with a 1+1 verification cap." width="920">
</p>

**Try it in your AI tool:**

> *"Run `faber-pr-review` on PR #42."* *(default: `standalone`, strictly read-only)*

Want a second model or surgical patches for verified `BLOCKER`/`MAJOR` findings?

> *"Run `faber-pr-review` on this branch, `cross-model`, `action=fix`."* *(patches in your working tree + 1 verification pass; never auto-commits or merges)*

Only want what needs action? Add `output=compact`. Every review also leaves a machine-readable `result.json` in its ledger for other tools.

Want it to keep going until the problems are fixed? `faber-pr-review-and-fix` reviews first, stops right away when the PR is clean, and otherwise fixes and re-checks in a few bounded rounds (with the second model agreeing on what is really wrong first):

> *"Run `faber-pr-review-and-fix` on this branch, `cross-model`."* *(edits stay uncommitted in your working tree; never commits, pushes, or merges)*

See the full [faber-pr-review reference](docs/skills/faber-pr-review.md) and [faber-pr-review-and-fix reference](docs/skills/faber-pr-review-and-fix.md) for every parameter, default value, and prompt example.

---

## Get started (about 2 minutes)

You need **Node.js 20 or newer**. To check, run `node -v` in a terminal.

**1. Install it once**

```bash
npm install -g @fabersep/spec
```

This gives you one short command, `faber-spec`, that you can run from any folder. Check it with `faber-spec --version`.

**2. Connect your AI tools**

```bash
faber-spec init
```

It detects the AI tools on your machine and shows them pre-ticked — press `Enter`. It backs up anything it would replace, and you can preview without writing via `faber-spec init --preview`.

**3. Check that everything is wired**

```bash
faber-spec status
```

Your tools should say `installed`. Start a **new chat** in your AI tool and try `faber-discuss`, `faber-pr-review`, or `faber-new-feature`.

---

## All 8 skills at a glance

Click any skill for its full reference (examples from simple to advanced, parameters, defaults, and workflow):

| Skill | When to use | Example prompt |
| :--- | :--- | :--- |
| **[`faber-discuss`](docs/skills/faber-discuss.md)** | Second-opinion design & spec review with another AI model | *"Run `faber-discuss` on this design."* |
| **[`faber-pr-review`](docs/skills/faber-pr-review.md)** | Deep 5-axis PR or branch review (`standalone` or `cross-model`) | *"Run `faber-pr-review` on PR #42."* |
| **[`faber-pr-review-and-fix`](docs/skills/faber-pr-review-and-fix.md)** | Review a PR or branch and fix verified defects in bounded rounds | *"Run `faber-pr-review-and-fix` on this branch."* |
| **[`faber-standards`](docs/skills/faber-standards.md)** | Load universal + matching stack coding standards before coding | *"Run `faber-standards` before implementing this feature."* |
| **[`faber-new-feature`](docs/skills/faber-new-feature.md)** | Quick 1-page PRD + BDD checklist before building a feature | *"Run `faber-new-feature` for: users can export their data."* |
| **[`faber-init-arch`](docs/skills/faber-init-arch.md)** | Document (or refresh) how an existing codebase is built | *"Run `faber-init-arch`."* → `docs/architecture.md` |
| **[`faber-init-prd`](docs/skills/faber-init-prd.md)** | Capture product vision, users, journeys, non-goals and gaps | *"Run `faber-init-prd`."* → `docs/master-prd.md` |
| **[`faber-extract-features`](docs/skills/faber-extract-features.md)** | Generate one short spec per feature in an existing repo | *"Run `faber-extract-features`."* → `docs/features/` |

---

## Why teams use it

- **Works across your AI tools.** Claude Code, Antigravity, OpenAI Codex, and Cursor — switch tools anytime and the same `docs/` specs apply.
- **Zero idle token cost.** Skills load only when you call them, keeping everyday chats fast and cheap.
- **Evidence first.** Every skill reads real files on disk before writing; anything unconfirmed becomes an explicit open question instead of a guess.
- **Clean repositories.** Installed once globally (`~/.faber/spec/`); nothing enters your repo except the `docs/` files you ask for (PR review ledgers live outside your repo in `~/.faber/reviews/`).
- **Free and open source** (Apache-2.0). No account, no server, zero runtime dependencies.

---

## Updating

```bash
npm install -g @fabersep/spec@latest
faber-spec init --yes
faber-spec status
```

Re-running `faber-spec init --yes` refreshes the installed skills, rules, and pins in your connected AI tools while leaving your project `docs/` folders untouched. Start a new chat for the updated skills to take effect.

---

## Common questions

**Do I need to know how to write specs?**
No. The assistant asks 3–5 plain questions, writes `prd.md` and `acceptance_criteria.md`, and gives you a short summary to approve with yes or no.

**How do I update or remove it?**
Update with `npm install -g @fabersep/spec@latest && faber-spec init --yes`. Remove from your tools with `faber-spec uninstall` (your `docs/` folders stay untouched) and `npm uninstall -g @fabersep/spec`.

**Can I run it without installing globally?**
Yes — `npx @fabersep/spec init` works for one-off runs. See [Commands and flags](docs/guide.md#commands-and-flags).

**Something went wrong.**
Run `faber-spec status` first. Then check [Troubleshooting](docs/guide.md#troubleshooting) or [open an issue](https://github.com/fabersep/spec/issues).

---

## On-demand coding standards (`faber-standards`)

Load a compact, stack-aware engineering checklist right before you start coding — **zero idle tokens** in everyday chats. `faber-standards` loads 40 universal invariants (`DATA-*`, `ERR-*`, `SEC-*`, `ARCH-*`, `CODE-*`, `API-*`, `TEST-*`), automatically detects matching stack pack(s) from your repo manifests (including per-directory resolution in monorepos), and honors any scoped exceptions recorded under `## Coding Standard Exceptions` in your repo's `docs/architecture.md`.

**Try it in your AI tool:**

> *"Run `faber-standards` before implementing this feature."*

Working in a monorepo or want an optional topic pack? Pass paths or a topic in plain language: *"Run `faber-standards` for `api/src/`."* See the full [faber-standards reference](docs/skills/faber-standards.md) for all examples, packs, and the exception table format.

---

## Pins: rules that hold in every session (optional)

Some rules matter even when no skill is running: "build from an approved spec", "load the coding standards first", "write release-friendly commit titles". Turn on just those, and your AI tool sees them in every chat; each one says where it applies, so it stays quiet in other repositories. All pins start **off**.

```bash
faber-spec pins            # see each skill, its pin text and the size it adds
faber-spec pins on all     # or pick: faber-spec pins on docs release
```

Details: [Pins in the user guide](docs/guide.md#pins-always-on-rules).

---

## Going further

- **[Per-skill reference docs](docs/skills/README.md):** full invocation examples (simple to advanced), parameters, defaults, and workflow diagrams for all 7 skills.
- **[User guide and reference](docs/guide.md):** what gets installed where, every command and flag, and deep dives into `faber-discuss`, `faber-pr-review`, and `faber-standards`.
- **[How this project is specified](docs/features/README.md):** FaberSEP Spec is documented with its own standard ([Master PRD](docs/master-prd.md), [architecture](docs/architecture.md)).
- **[Contributing](CONTRIBUTING.md)** and **[Changelog](CHANGELOG.md)**.

Works well with **[FaberSEP Memory](https://github.com/fabersep/memory)** (shared approved rules across AI tools) and **[FaberSEP Atlas](https://github.com/fabersep/atlas)** (a code map that lets skills read far fewer files). Each works on its own.

FaberSEP Spec is part of [FaberSEP](https://github.com/fabersep), open-source tools that help AI coding assistants work with more discipline.

## License

[Apache-2.0](LICENSE)
