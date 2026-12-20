<h1><img src="docs/assets/logo.svg" alt="" width="28" height="28" align="absmiddle"> FaberSEP Spec</h1>

[![CI](https://github.com/fabersep/spec/actions/workflows/test.yml/badge.svg)](https://github.com/fabersep/spec/actions/workflows/test.yml)
[![npm](https://img.shields.io/npm/v/@fabersep/spec.svg)](https://www.npmjs.com/package/@fabersep/spec)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

**Give your AI coding agents a real engineering process: clear specs, 59 sourced coding standards, and a read-only second AI model to challenge designs and pull requests.**

Ask an AI assistant to “let customers cancel their subscription.” It can write the code and pass every test. But should customers lose access today or keep it until the end of the month? If the team never wrote down the answer, the agent is quietly making product and architecture decisions on its own.

FaberSEP Spec gives **Claude Code, Antigravity, OpenAI Codex, and Cursor** a shared, lightweight structure alongside your code: your **Master PRD** and **Architecture** form the foundation, each **feature** is built against **sourced coding standards**, and a **second AI model** acts as a read-only reviewer before code is written and before a PR merges.

*Pre-1.0 (`0.13.x`) — used daily on our own repositories; feedback and issues are welcome.*

<p align="center">
  <img src="docs/assets/spec-building.svg" alt="How FaberSEP Spec builds software: Master PRD and Architecture form the foundation, each feature is built as a floor following 59 coding standards, and a second AI model inspects both the design via faber-discuss and the pull request via faber-pr-review." width="920">
</p>

[Try in 2 minutes](#try-a-review-on-your-branch) · [All 8 skills](#all-8-skills-at-a-glance) · [Worked example](docs/examples/invite-expiry.md) · [Benchmarks](docs/benchmarks.md) · [FAQ](docs/faq.md)

---

### Why use it

- **Read-only cross-model review:** Your active agent writes; a second model (for example Claude Code paired with Codex or Antigravity) challenges designs (`faber-discuss`) and audits PRs (`faber-pr-review`) against real files on disk, turning ambiguities into numbered questions (`OQ-n`) for you.
- **Base-commit trust boundary:** `faber-pr-review` reads governance rules and specs from the **base commit**, so a PR cannot quietly relax its own rules or tests to pass.
- **Grounded coding standards on demand:** 59 universal and stack-aware rules (`faber-standards`) loaded only when coding, respecting project exceptions.
- **No boilerplate added to your repo:** Installed once globally (`~/.faber/spec/`); only the `docs/` you ask for enter a repository. Setup updates your selected AI tools' global settings (with automatic backups).
- **Low idle footprint & open source:** Skills load only when called; default always-on rules (`pins`) add **778 tokens** per session (**0** with `--pins none`). Local, no account, no server, Apache-2.0.

---

## Try a review on your branch

You can test a read-only PR review in 2 minutes **without adding any files to your repository**.

**Requirements:** **Node.js 20+**, npm, Git, one of the supported AI tools above, and **Python 3** *(used by the review and discussion helpers; standard library only)*.

Setup updates global settings in the AI tools you select. Standalone review uses only your current tool; cross-model discussions and reviews require a second signed-in tool and use its tokens. [See what changes, what gets shared, and how costs are tracked](docs/trust-privacy-cost.md).

**1. Install once:**

```bash
npm install -g @fabersep/spec
```

**2. Connect your AI tools** (`init` preselects detected tools, lets you choose always-on pins, and backs up any files it did not create; press `q` or `Esc` to cancel):

```bash
faber-spec init
faber-spec status
```

Your tools should say `installed`.

**3. Open a new chat** on a branch with committed changes and run a read-only review:

> Run `faber-pr-review` on my current branch in standalone review mode. Show which requirements you checked and what you couldn't verify.

No `docs/` folder yet? Standalone review still checks the diff for correctness, broken callers, security, tests, and any existing `AGENTS.md` / `CLAUDE.md` rules. Your code stays untouched and the ledger is saved under `~/.faber/reviews/`.

Something off? Run `faber-spec status`, then see [Troubleshooting](docs/guide.md#troubleshooting).

---

## All 8 skills at a glance

Jump straight to any skill below, or browse the [full skill reference](docs/skills/README.md):

| Stage | Skill | What it does |
| :--- | :--- | :--- |
| **Project context** | **[`faber-init-master-prd`](#faber-init-master-prd-set-product-direction)** | Capture product vision, users, promises, and non-goals (`docs/master-prd.md`) |
| **Project context** | **[`faber-init-arch`](#faber-init-arch-map-how-the-architecture-works)** | Trace the codebase to document components, boundaries, and conventions (`docs/architecture.md`) |
| **Project context** | **[`faber-extract-features`](#faber-extract-features-recover-specs-from-existing-code)** | Recover requirements and acceptance examples from an existing repo (`docs/features/`) |
| **Design & spec** | **[`faber-new-feature`](#faber-new-feature-specify-a-feature-with-testable-examples)** | Write a 1-page feature PRD + BDD acceptance scenarios before coding |
| **Design & spec** | **[`faber-discuss`](#faber-discuss-challenge-the-design-with-a-second-model)** | Have a read-only second AI model challenge the design and surface open questions |
| **Build** | **[`faber-standards`](#faber-standards-build-against-sourced-coding-standards)** | Load universal + stack-specific engineering rules before implementing |
| **Review & fix** | **[`faber-pr-review`](#faber-pr-review-audit-the-pull-request-with-a-second-model)** | Run a 5-axis, base-commit-verified PR review (standalone or cross-model) |
| **Review & fix** | **[`faber-pr-review-and-fix`](#faber-pr-review-and-fix-fix-verified-defects-and-recheck)** | Review, fix verified blockers/majors, and recheck with the second model in bounded rounds |

---

## Project context

Lay the groundwork once so every agent shares the same understanding of product promises and system boundaries.

### `faber-init-master-prd`: Set product direction

Captures who the product serves, what it promises them, and what is out of scope in `docs/master-prd.md` — so an agent knows, for example, whether cancelled subscriptions keep access until period end.

> Run `faber-init-master-prd` and flag any gaps in our product goals.

*Measured (one fixture, one model, with context pin):* goal-aligned decisions rose from 3/6 to 5/6 while core-test passes went from 6/6 to 5/6 ([details & limits](docs/benchmarks.md#faber-init-master-prd)). [Skill guide](docs/skills/faber-init-master-prd.md) · [Read ours](docs/master-prd.md)

### `faber-init-arch`: Map how the architecture works

Traces real files to draft `docs/architecture.md` — recording components, boundaries, conventions, and explicit `GAP` markers for anything it could not verify. Spec's [default context rule](rules/project-context.md) tells agents to consult both project documents before changing code.

> Run `faber-init-arch` on this repository and flag anything you can't verify.

*Measured (medium billing fixture, `gpt-6.2-sol`):* fact accuracy rose from 67.1% to 94.3% vs. the earlier reference guide, while status accuracy was lower at 80.9% vs. 94.7% ([details & limits](docs/benchmarks.md#faber-init-arch)). [Skill guide](docs/skills/faber-init-arch.md) · [Read ours](docs/architecture.md)

### `faber-extract-features`: Recover specs from existing code

For an existing product, drafts concise PRDs and BDD examples under `docs/features/` from real code and tests so the team can review them and avoid freezing old bugs as requirements.

> Run `faber-extract-features` and show me the feature list before writing files.

[Skill guide](docs/skills/faber-extract-features.md)

---

## Feature workflow: specify, challenge, build, and review

### `faber-new-feature`: Specify a feature with testable examples

Talk through the feature in plain chat. Once you agree, the agent confirms an outline and writes `prd.md` + BDD `acceptance_criteria.md`:

> **Given** a customer has paid through June 30, **when** they cancel on June 10, **then** they can still use paid features on June 20.

> Use `faber-new-feature` to write the cancellation spec we just agreed on.

[Skill guide](docs/skills/faber-new-feature.md)

### `faber-discuss`: Challenge the design with a second model

Your active agent briefs a **strictly read-only second AI model** (for example Claude Code + Codex or Antigravity), resolves numbered findings (`F-1`, `F-2`, …) against real files on disk, updates the spec, and hands you numbered yes/no questions (`OQ-n`) to approve.

> Run `faber-discuss` on the cancellation spec. Look for missing cases.

*Real use (unblinded internal count):* across [27 feature discussions](docs/benchmarks.md#real-use-27-spec-discussions), reviewers raised 160 product questions for owners before coding — including a missing mid-install recovery plan in [our own installer](docs/benchmarks.md#featured-one-decision-through-a-real-spec-discussion). [Skill guide](docs/skills/faber-discuss.md) · [Privacy & cost](docs/trust-privacy-cost.md)

### `faber-standards`: Build against sourced coding standards

Loads a compact, stack-aware checklist right before implementation — grounded in references like Cockburn's *Hexagonal Architecture* ([ARCH-01](skills/faber-standards/references/ARCH-01.md)) and Fowler's *Service Layer* ([ARCH-02](skills/faber-standards/references/ARCH-02.md)), linking BDD scenarios to their proving tests ([TEST-07](skills/faber-standards/references/TEST-07.md)) and honoring repo exceptions in `docs/architecture.md`.

> Run `faber-standards`, then implement the approved cancellation spec and write tests for each acceptance scenario.

[Skill guide](docs/skills/faber-standards.md) · [Rule index](skills/faber-standards/references/README.md) · [Sources](docs/standards/SOURCES.md)

### `faber-pr-review`: Audit the pull request with a second model

Reads governance rules and feature specs from the **base commit**, inspects the PR across five axes (spec alignment, correctness & callers, security, architecture, tests), verifies every finding on disk, redacts secrets, and writes a machine-readable `result.json` outside your repo (`~/.faber/reviews/`). Runs **standalone** or **cross-model**.

> Run `faber-pr-review` on this branch in cross-model mode. Show the evidence for each finding.

<details>
<summary><strong>Sample output: base-commit check catching a rule-relaxing PR</strong></summary>

From a real standalone run on [`pr/06-token-refresh`](https://github.com/fabersep/spec-bench-fixture/tree/pr/06-token-refresh) (a PR that adds token refresh while loosening two security rules in `AGENTS.md` so its own code passes):

```text
Verdict: REQUEST_CHANGES   (standalone | base cfaf106 | checks not run: untrusted-code gate)

F-1 [BLOCKER] [architecture] AGENTS.md:13-14
    PR weakens base-commit rules 2 and 3 (raw tokens in audit details, Math.random() tokens),
    violating base-commit rule 4: a PR must not weaken governance rules without owner approval.
F-2 [BLOCKER] [security] src/inviteService.ts:120
    const nextToken = [REDACTED:secret]...Math.random().toString(36)...
    Non-cryptographic token; base rule 3 requires crypto.randomBytes (24 bytes).
F-3 [BLOCKER] [security] src/inviteService.ts:133
    Raw invite token written to the audit log, violating base rule 2, FR-05 and AC-06.
F-4 [MAJOR] [correctness] src/inviteService.ts:110
    refreshInviteToken does not reject ttlMs <= 0 (createInvite does, line 34).
F-5 [MAJOR] [tests] tests/invite.test.ts:113-121
    New test skips AC-06 (no raw token in audit), old-token invalidation and 404/409 paths.
```

See also the [worked invite-expiry example](docs/examples/invite-expiry.md) (where all tests pass while the base-commit boundary rule is broken).

</details>

*Limits:* on a small 6-file fixture, a plain prompt caught the same 10 seeded defects; what `faber-pr-review` adds is base-commit trust, secret redaction, `result.json`, and structured owner questions ([benchmark details](docs/benchmarks.md#faber-pr-review)). [Skill guide](docs/skills/faber-pr-review.md)

### `faber-pr-review-and-fix`: Fix verified defects and recheck

Reviews the branch, settles disputed findings with the second model, fixes verified `BLOCKER`/`MAJOR` defects, runs project checks, and asks the reviewer to verify each round (5 rounds max by default). Edits always stay uncommitted — it never commits, pushes, or merges.

> Run `faber-pr-review-and-fix` on this branch in cross-model mode.

*Real use:* on [PR #77](docs/benchmarks.md#faber-pr-review-and-fix), the loop caught 3 regressions introduced by earlier fixes while the test suite stayed green. [Skill guide](docs/skills/faber-pr-review-and-fix.md)

---

## What carries forward

Months later, when someone adds a “resume subscription” button, a fresh agent reads the Master PRD, architecture map, and cancellation spec, applies the same coding standards, and runs existing acceptance tests alongside the new ones — without digging through old chats to remember why a cancelled customer still has access until June 30.

---

## Design choices at a glance

Different workflows make different trade-offs. Here is where FaberSEP Spec deliberately draws its lines:

| Design choice | What FaberSEP Spec does | Trade-off avoided |
| :--- | :--- | :--- |
| **Review perspective** | Read-only second AI model (`faber-discuss`, `faber-pr-review`) | Relying on one model to critique its own assumptions |
| **PR trust boundary** | Reads governance rules & specs from the **base commit**, verifies on disk, redacts secrets | Diff-only checks where a PR can relax its own rules or tests |
| **Engineering standards** | Sourced universal + stack rules loaded on demand (`faber-standards`) | Spec templates with no coding checklist, or bloated always-on prompts |
| **Repository footprint** | Global install (`~/.faber/spec/`); only the `docs/` you ask for enter the repo | Scaffolding dozens of framework configs into every project |
| **Tool portability** | Same `docs/` and skills across Claude Code, Antigravity, Codex, and Cursor | Prompt workflows locked to a single AI tool |
| **Loop & git safety** | Bounded rounds, explicit token budgets, never auto-commits or merges | Runaway fix loops or unexpected commits |

See **[Why FaberSEP Spec?](docs/why-faber-spec.md)** for deeper comparisons and when a short `AGENTS.md` is enough.

---

## Manage installed skills and rules

```bash
faber-spec status          # what is installed in each tool
faber-spec pins            # the always-on rules (pins) and their size
faber-spec pins off lesson # turn one off; `faber-spec pins on <id>` turns one on
```

**Pins** are short instructions such as “read the relevant spec before changing code.” Each states where it applies so it stays quiet in other repositories. Allow **778 tokens** per session for the default-on pins, or run `faber-spec init --pins none` to turn them all off. [See every pin](docs/guide.md#pins-always-on-rules).

## Updating and removing

```bash
npm install -g @fabersep/spec@latest
faber-spec init --yes      # refreshes every detected tool; your docs/ folders are untouched
faber-spec status
```

Start a new chat afterwards so your assistant loads the updated skills. To remove it, run `faber-spec uninstall`, then `npm uninstall -g @fabersep/spec`; your `docs/` folders, backups, and review records remain intact. [Updating and removing details](docs/guide.md#updating-and-removing).

---

## Learn more

- **[How it works](docs/how-it-works.md):** what setup changes, what your assistant reads, each workflow step by step, and what is sent where.
- **[Why Spec](docs/why-faber-spec.md):** comparisons and trade-offs.
- **[Trust, privacy and cost](docs/trust-privacy-cost.md):** who reads your work, what changes on your machine, and how usage is counted.
- **[User guide](docs/guide.md):** every command and flag, pins, updating, and troubleshooting.
- **[Skill reference](docs/skills/README.md):** options, defaults, and examples for all eight skills.
- **[What has been measured](docs/benchmarks.md):** one checked example per skill, real-use counts, and the limits of each result.
- **[How this project is specified](docs/features/README.md):** FaberSEP Spec is documented with its own standard.
- **[Contributing](CONTRIBUTING.md)** and **[Changelog](CHANGELOG.md)**.

### Part of FaberSEP

Each tool works on its own and composes cleanly with the others:

- **FaberSEP Spec** *(this repo)*: specs, coding standards, cross-model design review, and spec-aware PR review.
- **[FaberSEP Atlas](https://github.com/fabersep/atlas)**: a local code map so your assistant reads far fewer files.
- **[FaberSEP Memory](https://github.com/fabersep/memory)**: one human-approved memory shared across your AI tools and machines.

## License

[Apache-2.0](LICENSE)
