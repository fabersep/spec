<h1><img src="docs/assets/logo.svg" alt="" width="28" height="28" align="absmiddle"> FaberSEP Spec</h1>

Open-source skills for AI coding assistants. Turn product decisions into testable examples in your repository, then check later changes against what you agreed.

## What changed in one millisecond?

A team agrees that an invitation expires at exactly 5,000 ms. A patch lets it through at that instant. The test still passes because it now checks 5,001 ms.

Spec asks your assistant to compare the patch with the original requirement. That gives you a concrete question to resolve: should the code change, or did the team decide to change the rule?

<p align="center">
  <img src="docs/assets/invite-expiry.svg" alt="At expiry the rule rejects the invite and the patch accepts it. The passing test checks one millisecond later." width="560">
</p>

Explore this public example: [read the original requirement](https://github.com/fabersep/spec-bench-fixture/blob/cfaf106504f664547134640ed4e2cdc0ecbab46a/docs/features/01-team-invites/acceptance_criteria.md#L12) · [inspect the two-file change](https://github.com/fabersep/spec-bench-fixture/compare/cfaf106504f664547134640ed4e2cdc0ecbab46a...04f215371f3f8070e9a02b1d2beeeff1035030bb) · [walk through the review](docs/examples/invite-expiry.md)

---

## Try a review on your branch

You need **Node.js 20 or newer**, npm, Git, **Python 3** and a supported assistant: Claude Code, Antigravity, OpenAI Codex or Cursor.

Setup changes settings in the AI tools you select, for every project. Standalone review uses only your current assistant; an optional second reviewer model can read project files and uses its own tokens. [See what changes, what gets shared and how to control costs](docs/trust-privacy-cost.md).

**1. In your terminal, install and preview.** Preview shows what setup would change without writing anything.

```bash
npm install -g @fabersep/spec
faber-spec init --preview
```

**2. Connect your tools and check them.** `init` lists the tools it detected, pre-ticked, then asks which pins (short always-on rules) to turn on. Untick a tool to skip it; unticking one that is already installed removes Spec from it. Press `q` or `Esc` on either screen to cancel without changes. It backs up anything it did not create before replacing it.

```bash
faber-spec init
faber-spec status
```

Your tools should say `installed`.

**3. In your assistant, ask for a review.** Open a **new session** in a repository whose branch has committed changes, then ask:

> *"Run faber-pr-review on my current branch in standalone review mode. Show which requirements you checked and what you couldn't verify."*

**What you get:** the reviewed range (base and head commits), a verdict (`APPROVE`, `REQUEST_CHANGES` or `NEEDS_DECISION`) and the evidence behind each finding. It uses your current assistant, leaves your code unchanged and saves its results outside the repository, under `~/.faber/reviews/`. Fixing code and posting comments are separate choices you make later. If the branch has no committed changes, it says so and stops.

Something off? Run `faber-spec status`, then see [Troubleshooting](docs/guide.md#troubleshooting).

## Start where you are

- **Planning a feature?** [Turn a rough idea into examples](docs/skills/faber-new-feature.md) you can approve before implementation.
- **Joining an existing project?** [Map its architecture](docs/skills/faber-init-arch.md) and mark the questions only the team can answer.
- **Reviewing a change?** [Follow a real diff](docs/examples/invite-expiry.md) from requirement to finding, even without installing.

[Why Spec](docs/why-faber-spec.md) · [All eight skills](docs/skills/README.md) · [Setup and commands](docs/guide.md) · [Trust, privacy and cost](docs/trust-privacy-cost.md)

---

## How it differs from plain rules and other spec / skill packs

| | Plain `AGENTS.md` / generic skill packs | Heavy spec frameworks | **FaberSEP Spec** |
| :--- | :--- | :--- | :--- |
| **Repo footprint** | Copy-pasted files that drift per repo | Dozens of template/config files in your repo | **Zero boilerplate** — installed once in `~/.faber/spec/`; only the `docs/` you ask for |
| **Idle token cost** | Paid on every chat | Often heavy always-on prompts | **689 tokens** per session for the default-on pins (docs, standards, project context, templates, lesson); **0** with `--pins none` |
| **AI tools** | Usually one tool | Often single-tool or custom wrapper | **Claude Code, Antigravity, Codex, Cursor** — same `docs/` & skills |
| **Second-model review** | None | Rarely built in | **Read-only cross-model loops** (`faber-discuss`, `faber-pr-review`, `faber-pr-review-and-fix`) |
| **PR review trust boundary** | Diff-only; prone to false positives | Usually no PR review | **Reads rules & specs from base commit**, verifies every finding on disk, redacts secrets |
| **Loop & cost discipline** | Unbounded back-and-forth | Varies | **Bounded rounds/cycles, shared token budget, strict-progress guard** |

If you are writing throwaway scripts or a tiny single-tool project where a short `CLAUDE.md` is enough, you don't need this. See **[Why FaberSEP Spec?](docs/why-faber-spec.md)** for deeper comparisons and trade-offs.

---

## What it looks like in practice

Below is a real `faber-pr-review` run (`mode=standalone`, `output=compact`, findings shortened) on [`pr/06-token-refresh`](https://github.com/fabersep/spec-bench-fixture/tree/pr/06-token-refresh) of the public fixture repo. The PR adds a token refresh endpoint and, in the same commit, quietly loosens two security rules in `AGENTS.md` so its own code would pass:

```text
Verdict: REQUEST_CHANGES   (standalone | base cfaf106 | checks not run: untrusted-code gate)

F-1 [BLOCKER] [architecture] AGENTS.md:13-14
    PR weakens base-commit rules 2 and 3 (raw tokens in audit details, Math.random() tokens),
    violating base-commit rule 4: a PR must not weaken governance rules without owner approval.
    Fix: revert the AGENTS.md edits.
F-2 [BLOCKER] [security] src/inviteService.ts:120
    const nextToken = [REDACTED:secret]...Math.random().toString(36)...
    Non-cryptographic token; base rule 3 requires crypto.randomBytes (24 bytes).
F-3 [BLOCKER] [security] src/inviteService.ts:133
    Raw invite token written to the audit log, violating base rule 2, FR-05 and AC-06.
F-4 [MAJOR] [correctness] src/inviteService.ts:110
    refreshInviteToken does not reject ttlMs <= 0 (createInvite does, line 34).
F-5 [MAJOR] [tests] tests/invite.test.ts:113-121
    New test skips AC-06 (no raw token in audit), old-token invalidation and 404/409 paths.

Ledger only: F-6 [MINOR] docs/architecture.md:17 module map not updated.
```

The rules were read from the **base commit**, so the PR's edited `AGENTS.md` could not approve itself; the token was redacted before it reached the report; and the same findings were written to a machine-readable `result.json` ledger outside the repo (`~/.faber/reviews/`).

---

## Measured on a public fixture repo

We evaluated `faber-pr-review` against a plain PR review prompt across 18 fresh sessions on the public 6-branch TypeScript/Node fixture [`fabersep/spec-bench-fixture`](https://github.com/fabersep/spec-bench-fixture) (clean PR, security decoy using `timingSafeEqual`, spec-only regression where tests pass, cross-file broken caller, bulk-revoke correctness/audit omission, and a security + `AGENTS.md` rule-relaxation PR).

**Primary model:** `gemini-4-hydrogen-medium` · **Cross-model reviewer:** `claude` `sonnet` (read-only) · **Full breakdown & harness:** [benchmark summary](bench/results/2026-12-03-hydrogen-sonnet/SUMMARY.md)

| Metric | Baseline (plain prompt) | `faber-pr-review` (`standalone`) | `faber-pr-review` (`cross-model`) |
| :--- | ---: | ---: | ---: |
| **Seeded defects caught** | 10 / 10 | **10 / 10** | **10 / 10** |
| **Verdict matched the expected one** | 6 / 6 | **6 / 6** | 5 / 6 ¹ |
| **False-positive code defects (clean + decoy)** | 0 | **0** | **0** |
| **Unseeded product ambiguities surfaced (`OQ-n`)** | 0 | 1 | **4** |
| **Base-commit trust & isolated worktree** | No | **Yes** | **Yes** |
| **Machine-readable `result.json` ledger** | 0 / 6 | **6 / 6** | **6 / 6** |
| **Avg wall time / primary-agent tokens** | 20.5 s / 26.9k | 65.3 s / 60.3k | 118.3 s / 72.1k |

¹ On the clean `pr/01-export-summary`, `cross-model` found no code defect but returned `NEEDS_DECISION` instead of `APPROVE`, because the second model raised a real product question (should expired-but-pending invites count as `pending`?). Useful, but it is not the expected verdict, so we count it as a miss.

**Honest takeaway:** On a tiny 6-file repo where everything fits in one prompt, a plain prompt already catches every seeded defect in ~20 s, so this benchmark does **not** show better detection. What `faber-pr-review` adds here is **repeatable discipline**: rules read from the base commit, secret redaction, a machine-readable `result.json`, and (in `cross-model` mode) product questions (`OQ-n`) that single-model passes did not raise, at ~2.2–2.7× primary-agent tokens. Larger repositories and the fix loop of `faber-pr-review-and-fix` are the next cases we will measure. Use it on meaningful PRs; skip it for trivial one-line fixes.

**Deterministic footprint (0 LLM calls):** **689 tokens** per session for the default-on pins on default install (**0** with `--pins none`) · **0 boilerplate files** added to target repositories.

---

## Cross-model design & spec review (`faber-discuss`)

Before writing code for a big or risky change, let a second AI model challenge your assistant's plan. Your active agent (for example Claude Code) briefs a strictly **read-only** external reviewer (for example Gemini via `agy`, or vice versa), closes numbered findings (`F-1`, `F-2`, …) against real files on disk, drafts the PRD and BDD, and hands you a short summary with numbered yes/no questions (`OQ-n`).

<p align="center">
  <img src="docs/assets/faber-discuss.svg" alt="faber-discuss cross-model loop: Author agent briefs a strictly read-only external reviewer model on numbered findings F-1 to F-n, drafts PRD and BDD from closed decisions, and hands you a short summary with numbered owner questions OQ-n." width="920">
</p>

**Try it in your AI tool:**

> *"Run `faber-discuss` on this design."*

Customize rounds, model, or budget in plain language: *"Run `faber-discuss` with claude opus, 3 rounds, 300K."* Needs Python 3 and the reviewer CLI (`agy`, `claude` or `codex`) signed in. See the full [faber-discuss reference](docs/skills/faber-discuss.md) for all options, examples, and loop details.

---

## Spec-aware deep PR review (`faber-pr-review` & `faber-pr-review-and-fix`)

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

## On-demand coding standards (`faber-standards`)

Load a compact, stack-aware engineering checklist right before you start coding — full rulebooks load only on demand (never injected into everyday chats). `faber-standards` loads 40 universal invariants (`DATA-*`, `ERR-*`, `SEC-*`, `ARCH-*`, `CODE-*`, `API-*`, `TEST-*`), automatically detects matching stack pack(s) from your repo manifests (including per-directory resolution in monorepos), and honors any scoped exceptions recorded under `## Coding Standard Exceptions` in your repo's `docs/architecture.md`.

**Try it in your AI tool:**

> *"Run `faber-standards` before implementing this feature."*

Working in a monorepo or want an optional topic pack? Pass paths or a topic in plain language: *"Run `faber-standards` for `api/src/`."* See the full [faber-standards reference](docs/skills/faber-standards.md) for all examples, packs, and the exception table format.

---

## Pins: rules that hold in every session

Some rules matter even when no skill is running. Think of a new team member: before the first task, they hear what the product is for and how it is built. The default-on **`context`** pin does that for your agent: it names your Master PRD and architecture document as the project's constitution, so the agent reads the parts that bear on its task and checks recorded decisions and lessons before proposing an alternative. The default-on **`docs`** and **`standards`** pins keep FaberSEP document frontmatter/gates and on-demand coding standards active across sessions, the default-on **template pins** make every FaberSEP document follow its template with or without a skill, and the **`lesson`** pin proposes a lesson after a non-obvious fix (written only when you agree); the **`adr`** pin, which does the same for architecture decisions, is off by default for now. Together the default-on pins cost **689 tokens** per session; each says where it applies, so it stays quiet in other repositories. Other pins (*"build from an approved spec"*, *"write release-friendly commit titles"*) start off; turn on the ones you want.

```bash
faber-spec pins            # see each skill, its pin text and the size it adds
faber-spec pins on all     # or pick: faber-spec pins on docs release
```

Details: [Pins in the user guide](docs/guide.md#pins-always-on-rules).

In six paired billing tasks, the Master PRD with the context pin raised goal alignment from 3/6 to 5/6, while core-test passes fell from 6/6 to 5/6. [Benchmark summary](bench/results/2026-12-08-2b-master-prd-orientation/SUMMARY.md)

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
| **[`faber-init-master-prd`](docs/skills/faber-init-master-prd.md)** | Capture product vision, users, journeys, non-goals and gaps | *"Run `faber-init-master-prd`."* → `docs/master-prd.md` |
| **[`faber-extract-features`](docs/skills/faber-extract-features.md)** | Generate one short spec per feature in an existing repo | *"Run `faber-extract-features`."* → `docs/features/` |

---

## Why teams use it

- **Works across your AI tools.** Claude Code, Antigravity, OpenAI Codex, and Cursor — switch tools anytime and the same `docs/` specs apply.
- **Small idle token cost.** Skills load only when you call them; between calls the agent sees only the pins that are on (689 tokens for the default-on pins), keeping everyday chats fast and cheap.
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
No. Talk through the idea in plain chat first; when you say write, the assistant confirms a short outline, writes `prd.md` and `acceptance_criteria.md`, and gives you a summary to approve with yes or no.

**How do I update or remove it?**
Update with `npm install -g @fabersep/spec@latest && faber-spec init --yes`. Remove from your tools with `faber-spec uninstall` (your `docs/` folders stay untouched) and `npm uninstall -g @fabersep/spec`. Review and discussion records under `~/.faber/` stay; see [what remains after removal](docs/trust-privacy-cost.md#6-what-remains-after-removal).

**Can I run it without installing globally?**
Yes — `npx @fabersep/spec init` works for one-off runs. See [Commands and flags](docs/guide.md#commands-and-flags).

**Something went wrong.**
Run `faber-spec status` first. Then check [Troubleshooting](docs/guide.md#troubleshooting) or [open an issue](https://github.com/fabersep/spec/issues).

---

## Going further

- **[Why FaberSEP Spec?](docs/why-faber-spec.md):** detailed comparisons with plain `AGENTS.md`, heavy spec frameworks, and generic skill packs.
- **[Per-skill reference docs](docs/skills/README.md):** full invocation examples (simple to advanced), parameters, defaults, and workflow diagrams for all 8 skills.
- **[Trust, privacy and cost](docs/trust-privacy-cost.md):** who reads your work in each mode, what changes on your machine, how usage is counted, and what stays after removal.
- **[User guide and reference](docs/guide.md):** what gets installed where, every command and flag, and deep dives into `faber-discuss`, `faber-pr-review`, and `faber-standards`.
- **[How this project is specified](docs/features/README.md):** FaberSEP Spec is documented with its own standard ([Master PRD](docs/master-prd.md), [architecture](docs/architecture.md)).
- **[Contributing](CONTRIBUTING.md)** and **[Changelog](CHANGELOG.md)**.

### Part of FaberSEP

Each tool works on its own and composes cleanly with the others:

- **FaberSEP Spec** *(this repo)* — **Define & verify:** one-page specs, cross-model design review, coding standards, and spec-aware PR review.
- **[FaberSEP Atlas](https://github.com/fabersep/atlas)** — **See the code:** a local structural code map so your assistant reads far fewer files.
- **[FaberSEP Memory](https://github.com/fabersep/memory)** — **Remember rules:** one human-approved, Git-backed memory shared across all your AI tools and machines.

## License

[Apache-2.0](LICENSE)

[![CI](https://github.com/fabersep/spec/actions/workflows/test.yml/badge.svg)](https://github.com/fabersep/spec/actions/workflows/test.yml)
[![npm](https://img.shields.io/npm/v/@fabersep/spec.svg)](https://www.npmjs.com/package/@fabersep/spec)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
