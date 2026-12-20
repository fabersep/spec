<h1><img src="docs/assets/logo.svg" alt="" width="28" height="28" align="absmiddle"> FaberSEP Spec</h1>

[![CI](https://github.com/fabersep/spec/actions/workflows/test.yml/badge.svg)](https://github.com/fabersep/spec/actions/workflows/test.yml)
[![npm](https://img.shields.io/npm/v/@fabersep/spec.svg)](https://www.npmjs.com/package/@fabersep/spec)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

**Give your AI coding agents a real engineering process: clear specs, 59 sourced coding standards, and a second AI model that challenges every design and pull request.**

Ask an AI assistant to “let customers cancel their subscription.” It can write the code and pass every test. But should customers lose access today or keep it until the end of the month? If the team never wrote down the answer, the agent is quietly making product and architecture decisions on its own.

FaberSEP Spec gives **Claude Code, Antigravity, OpenAI Codex, and Cursor** a shared, lightweight foundation alongside your code — think of it like building a house: your **Master PRD** and **Architecture** form the foundation, each **feature** is a new floor built to your **coding standards**, and a **second AI model** acts as an independent inspector before code is written and before any PR merges.

<p align="center">
  <img src="docs/assets/spec-building.svg" alt="How FaberSEP Spec builds software: Master PRD and Architecture form the foundation, each feature is built as a floor following 59 coding standards, and a second AI model inspects both the design via faber-discuss and the pull request via faber-pr-review." width="920">
</p>

[All 8 skills](#all-8-skills-at-a-glance) · [Try in 2 minutes](#try-a-review-on-your-branch) · [Worked example](docs/examples/invite-expiry.md) · [Benchmarks](docs/benchmarks.md) · [FAQ](docs/faq.md)

---

### Why teams adopt it

- **Cross-model verification:** One model writes; a second, read-only model challenges the design (`faber-discuss`) and audits the PR (`faber-pr-review`) — catching blind spots a single model misses.
- **Proven engineering standards on demand:** 59 universal and stack-aware rules (`faber-standards`) grounded in classic software engineering, loaded only when coding.
- **Tool-independent & zero repo clutter:** Installed once globally (`~/.faber/spec/`). Switch between Claude Code, Antigravity, Codex, and Cursor anytime — only the `docs/` you ask for enter your repository.
- **Low overhead & open source:** Skills load only when called; default always-on rules cost **778 tokens** per session (or **0** with `--pins none`). Local, no account, no server, Apache-2.0.

> **Start small or adopt the full flow:** Want to test it without adding a single file to your repo? Run [`faber-pr-review`](#faber-pr-review-audit-the-pull-request-with-a-second-model) on an existing branch in 2 minutes. Ready for the full system? Lay the foundation once, then build every new feature as a checked floor.

---

## All 8 skills at a glance

Jump straight to any skill below, or browse the [full skill reference](docs/skills/README.md):

| Stage | Skill | What it does |
| :--- | :--- | :--- |
| **Foundation** | **[`faber-init-master-prd`](#faber-init-master-prd-set-product-direction)** | Capture product vision, users, promises, and non-goals (`docs/master-prd.md`) |
| **Foundation** | **[`faber-init-arch`](#faber-init-arch-map-how-the-architecture-works)** | Trace the codebase to document components, boundaries, and conventions (`docs/architecture.md`) |
| **Foundation** | **[`faber-extract-features`](#faber-extract-features-recover-specs-from-existing-code)** | Recover requirements and tests for features in an existing repo (`docs/features/`) |
| **Design & Spec** | **[`faber-new-feature`](#faber-new-feature-specify-a-feature-with-testable-examples)** | Write a 1-page feature PRD + BDD acceptance scenarios before coding |
| **Design & Spec** | **[`faber-discuss`](#faber-discuss-challenge-the-design-with-a-second-model)** | Have a read-only second AI model challenge the design and surface open questions |
| **Build** | **[`faber-standards`](#faber-standards-build-against-59-sourced-coding-standards)** | Load 59 sourced universal + stack-specific engineering rules before implementing |
| **Review & Fix** | **[`faber-pr-review`](#faber-pr-review-audit-the-pull-request-with-a-second-model)** | Run a 5-axis, base-commit-verified PR review (standalone or cross-model) |
| **Review & Fix** | **[`faber-pr-review-and-fix`](#faber-pr-review-and-fix-fix-verified-defects-and-recheck)** | Review, fix verified blockers/majors, and recheck with the second model in bounded rounds |

---

## The foundation: project context

Before building any new floor, give every agent the same understanding of what the product promises and how the system is built.

### `faber-init-master-prd`: Set product direction

The **Master PRD** (`docs/master-prd.md`) tells the agent who the product serves, what it promises them, and what is out of scope. If the product promises access for the full paid period, the agent has a clear reason to keep access active after cancellation.

> Run `faber-init-master-prd` and flag any gaps in our product goals.

*Evidence:* In [six tasks on a sample billing service](bench/results/2026-12-08-2b-master-prd-orientation/SUMMARY.md), the agent passed all six core test suites but made only **3/6** goal-aligned decisions without a Master PRD; with it, **5/6** matched product goals (5/6 suites passed).

[Skill guide](docs/skills/faber-init-master-prd.md) · [Read ours](docs/master-prd.md)

### `faber-init-arch`: Map how the architecture works

Where does the system enforce access? Is there a background job that ends it? `faber-init-arch` traces real code to draft `docs/architecture.md` — recording components, boundaries, conventions, and anything it could not verify. Spec's [default context rule](rules/project-context.md) asks agents to consult both foundation documents before making changes.

> Run `faber-init-arch` on this repository and flag anything you can't verify.

*Evidence:* Reading [only the architecture guide and Master PRD](bench/results/2026-12-10-r3-v2-docs-comprehension/SUMMARY.md), a fresh agent answered **17 of 21** questions about a billing service accurately; across [five coding tasks](docs/benchmarks.md#faber-init-arch), agents passed **10/10** convention checks.

[Skill guide](docs/skills/faber-init-arch.md) · [Read ours](docs/architecture.md)

### `faber-extract-features`: Recover specs from existing code

Already have a shipping product? Start from the existing code and tests. `faber-extract-features` drafts concise requirements and acceptance examples under `docs/features/` so your team can review them and avoid turning old bugs into permanent requirements.

> Run `faber-extract-features` and show me the feature list before writing files.

[Skill guide](docs/skills/faber-extract-features.md)

---

## Each floor: specify, challenge, build, and audit

Every new feature follows the same disciplined loop — so behavior stays clear, code follows engineering standards, and a second model catches blind spots before anything ships.

### `faber-new-feature`: Specify a feature with testable examples

Talk through the feature with your agent. Once you agree, it confirms a short outline and writes two concise files under `docs/features/`:

- **`prd.md`** — the requirement and its purpose (e.g., customers who cancel keep access through the period they paid for).
- **`acceptance_criteria.md`** — concrete behavior-driven (BDD) examples:

> **Given** a customer has paid through June 30, **when** they cancel on June 10, **then** they can still use paid features on June 20.

> Use `faber-new-feature` to write the cancellation spec we just agreed on.

[Skill guide](docs/skills/faber-new-feature.md)

### `faber-discuss`: Challenge the design with a second model

What if a customer cancels twice? What if a migration fails halfway? Asking the same model to critique its own draft rarely catches its own blind spots. With `faber-discuss`, your active agent briefs a **strictly read-only second AI model** (for example Claude debating Gemini, or vice versa), closes numbered findings against real files on disk, and hands you a short summary with numbered yes/no questions (`OQ-n`) to approve.

> Run `faber-discuss` on the cancellation spec. Look for missing cases.

*Evidence:* In [our installer design](docs/benchmarks.md#featured-one-decision-through-a-real-spec-discussion), the second model caught a missing mid-install recovery plan (leading to 3 new scenarios and tests). Across [27 real feature discussions](docs/benchmarks.md#real-use-27-spec-discussions), reviewers surfaced **160 product questions** before a line of code was written.

[Skill guide](docs/skills/faber-discuss.md) · [What the second model reads and costs](docs/trust-privacy-cost.md)

### `faber-standards`: Build against 59 sourced coding standards

Where should the cancellation rule live? How should errors, secrets, boundaries, and tests be structured? `faber-standards` loads a compact, stack-aware engineering checklist right before you code — grounded in established references like Alistair Cockburn's *Hexagonal Architecture* ([ARCH-01](skills/faber-standards/references/ARCH-01.md)) and Martin Fowler's *Service Layer* ([ARCH-02](skills/faber-standards/references/ARCH-02.md)).

- **59 sourced rules** ([full index](skills/faber-standards/references/README.md) · [source guide](docs/standards/SOURCES.md)) across architecture, data, security, errors, APIs, and testing.
- **Stack-aware & scoped:** detects your stack automatically, selects rules relevant to the files you touch, and honors documented project exceptions in `docs/architecture.md`.
- **Tests tied to promises:** links each BDD scenario to the tests that prove it ([TEST-07](skills/faber-standards/references/TEST-07.md)), so swapping an implementation never silently breaks customer behavior.

> Run `faber-standards`, then implement the approved cancellation spec and write tests for each acceptance scenario.

[Skill guide](docs/skills/faber-standards.md) · [Browse all 59 rules](skills/faber-standards/references/README.md)

### `faber-pr-review`: Audit the pull request with a second model

Suppose a patch cuts off access on June 10 and updates its own test to expect that result. The test suite is green. `faber-pr-review` reads **governance rules and feature specs from the base commit** — so a PR cannot quietly relax its own rules — inspects the diff across five axes (spec alignment, correctness & callers, security, architecture, and tests), verifies every finding on disk, and redacts secrets.

> Run `faber-pr-review` on this branch in cross-model mode. Show the evidence for each finding.

Runs in **standalone** mode (your current agent, read-only) or **cross-model** mode (a second model inspects the patch without editing it). Every review saves a machine-readable `result.json` outside your repo (`~/.faber/reviews/`).

<details>
<summary><strong>See what a real base-commit check catches (tests green, spec broken)</strong></summary>

In the [worked invite-expiry example](docs/examples/invite-expiry.md), acceptance criterion **AC-03** requires rejecting an invite at the exact expiry timestamp (`now >= expiresAt`) with HTTP `410`. A later patch changes `>=` to `>`, switches the status to `400`, and shifts its own test by 1 ms (`5_001`) so every test still passes:

| Check | Agreed spec (base commit `AC-03`) | Patched PR (all tests green) |
| :--- | :--- | :--- |
| At `5,000 ms` (exact expiry) | Reject with HTTP `410` | **Accepts** (boundary untested) |
| At `5,001 ms` | Reject with HTTP `410` | Rejects with HTTP **`400`** |

Because `faber-pr-review` reads `AC-03` from the **base commit**, it flags the boundary regression, the status change, and the weakened test, returning `REQUEST_CHANGES` with an explicit question for the product owner.

</details>

[Skill guide](docs/skills/faber-pr-review.md) · [Cross-model review results](bench/results/2026-12-03-hydrogen-sonnet/SUMMARY.md)

### `faber-pr-review-and-fix`: Fix verified defects and recheck

Fixing one bug often introduces another. `faber-pr-review-and-fix` runs the review, settles any disputed findings with the second model, applies surgical fixes for verified `BLOCKER`/`MAJOR` defects, runs project checks, and asks the reviewer to verify each round (capped at 5 rounds by default). Edits always stay uncommitted for you to inspect — it never commits, pushes, or merges.

> Run `faber-pr-review-and-fix` on this branch in cross-model mode.

*Evidence:* On [our own PR #77](docs/benchmarks.md#faber-pr-review-and-fix), the loop caught **3 regressions** introduced by earlier fixes — even though the test suite passed after every round.

[Skill guide](docs/skills/faber-pr-review-and-fix.md)

---

## What the next floor inherits

When someone adds a “resume subscription” button months later, a fresh agent reads the Master PRD, the architecture map, and the cancellation spec, applies the same coding standards, and runs the existing acceptance tests alongside the new ones. Nobody has to hunt through old chat logs to remember why a customer who cancelled on June 10 still has access on June 20.

---

## How it compares

Plenty of tools generate spec templates or run diff-only PR reviews. FaberSEP Spec combines **cross-model verification**, **base-commit trust**, and **sourced coding standards** in one lightweight setup:

| | Generic PR / prompt skills | Heavy spec frameworks | **FaberSEP Spec** |
| :--- | :--- | :--- | :--- |
| **Second-model critique** | None (single model checks itself) | Rarely built in | **Read-only cross-model loops** (`faber-discuss`, `faber-pr-review`, `-and-fix`) |
| **PR trust boundary** | Diff-only; PR can relax its own rules | Usually no deep PR review | **Reads specs & rules from base commit**, verifies on disk, redacts secrets |
| **Coding standards** | Ad-hoc prompt notes | Usually none | **59 sourced, stack-aware rules** loaded on demand (`faber-standards`) |
| **Repo footprint** | Copy-pasted files per repo | Dozens of templates & configs | **Zero boilerplate** — installed in `~/.faber/spec/`; only the `docs/` you ask for |
| **AI tool support** | Usually one tool | Single tool or custom wrapper | **Claude Code, Antigravity, OpenAI Codex, Cursor** — same `docs/` & skills |
| **Token cost & safety** | Grows per rule; unbounded loops | Heavy always-on prompts | **778 tokens** idle (**0** with `--pins none`); bounded rounds, never auto-commits |

See **[Why FaberSEP Spec?](docs/why-faber-spec.md)** for full comparisons and when a short `AGENTS.md` is enough.

---

## By the numbers

Real measurements from our own repositories and public fixtures — with limits documented openly in [What has been measured](docs/benchmarks.md):

| Area | Measured result | Source |
| :--- | :--- | :--- |
| **Design blind spots** | **160** product questions surfaced across 27 real feature discussions | [`faber-discuss`](docs/benchmarks.md#real-use-27-spec-discussions) |
| **Coding standards** | **59** sourced engineering rules loaded on demand (0 idle bloat) | [`faber-standards`](skills/faber-standards/references/README.md) |
| **Architecture comprehension** | **17 / 21** billing-service questions answered from docs alone; **10 / 10** convention checks passed | [`faber-init-arch`](docs/benchmarks.md#faber-init-arch) |
| **Fix-loop regressions** | **3** regressions caught on PR #77 while the test suite was green | [`faber-pr-review-and-fix`](docs/benchmarks.md#faber-pr-review-and-fix) |
| **Idle context footprint** | **778 tokens** per session for the default-on pins (**0** with `--pins none`) | [`faber-spec pins`](docs/guide.md#pins-always-on-rules) |

---

## Try a review on your branch

You need **Node.js 20 or newer**, npm, Git, **Python 3**, and one of the supported coding assistants (Claude Code, Antigravity, OpenAI Codex, or Cursor).

Setup updates settings in the AI tools you select across projects. Standalone review uses only your current assistant. Design discussions and cross-model reviews require a second signed-in tool that can read project files and uses its own tokens. [See what changes, what gets shared, and how to control costs](docs/trust-privacy-cost.md).

**1. Install once:**

```bash
npm install -g @fabersep/spec
```

**2. Connect your AI tools** (`init` preselects detected tools and lets you pick always-on pins; backs up any existing files it did not create; press `q` or `Esc` to cancel):

```bash
faber-spec init
faber-spec status
```

Your tools should say `installed`.

**3. Open a new chat** on a branch with committed changes and run a read-only review:

> Run `faber-pr-review` on my current branch in standalone review mode. Show which requirements you checked and what you couldn't verify.

The agent reports the commits reviewed, its verdict, and file-backed evidence. Your code stays untouched and the ledger is saved under `~/.faber/reviews/`.

Something off? Run `faber-spec status`, then see [Troubleshooting](docs/guide.md#troubleshooting).

---

## Manage installed skills and rules

```bash
faber-spec status          # what is installed in each tool
faber-spec pins            # the always-on rules (pins) and their size
faber-spec pins off lesson # turn one off; `faber-spec pins on <id>` turns one on
```

**Pins** are short instructions such as “read the relevant spec before changing code.” Each one states where it applies so it stays quiet in other repositories. Allow **778 tokens** per session for the default-on pins, or run `faber-spec init --pins none` to turn them all off. [See every pin](docs/guide.md#pins-always-on-rules).

## Updating and removing

```bash
npm install -g @fabersep/spec@latest
faber-spec init --yes      # refreshes every detected tool; your docs/ folders are untouched
faber-spec status
```

Start a new chat afterwards so your assistant loads the updated skills. To remove it, run `faber-spec uninstall`, then `npm uninstall -g @fabersep/spec`; your `docs/` folders, backups, and review records remain intact. [Updating from 0.9.0 and what remains after removal](docs/guide.md#updating-and-removing).

---

## Learn more

- **[How it works](docs/how-it-works.md):** what setup changes, what your assistant reads, each workflow step by step, and what is sent where.
- **[Why Spec](docs/why-faber-spec.md):** comparisons with plain `AGENTS.md`, heavy spec frameworks, and generic skill packs.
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
