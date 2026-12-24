<h1><img src="docs/assets/logo.svg" alt="" width="28" height="28" align="absmiddle"> FaberSEP Spec</h1>

[![CI](https://github.com/fabersep/spec/actions/workflows/test.yml/badge.svg)](https://github.com/fabersep/spec/actions/workflows/test.yml)
[![npm](https://img.shields.io/npm/v/@fabersep/spec.svg)](https://www.npmjs.com/package/@fabersep/spec)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

**Stop your AI coding agents from silently making product decisions.**

Turn requirements into testable specs, build against 59 sourced coding standards, and review every change against what your team agreed on — across **Claude Code, Antigravity, OpenAI Codex, and Cursor**.

**Works with a single AI assistant.** Add a second model whenever you want an independent review.

*Pre-1.0 — used daily on our own repositories; feedback and issues are welcome.*

---

Ask an AI assistant to “let customers cancel their subscription.” It writes the code and passes every test. But should customers lose access today or keep it until the end of the month? If the team never wrote down the answer, the agent just made a product decision on its own.

It is like fitting modern uPVC windows to a Victorian house: great windows, wrong house. FaberSEP Spec shows your agent the house first. It keeps your product goals, architecture, and feature behavior alongside the code so every new feature builds on the same foundation instead of old chat history.

<p align="center">
  <img src="docs/assets/spec-building.svg" alt="FaberSEP Spec drawn as a Victorian house. The Master PRD is the foundation, the architecture document is the skeleton, and a new feature is a window that fits. A second model gives a second opinion on the plan, 59 coding standards are the building code, and the pull request review is the final inspection." width="840">
</p>

**[Quick start](#quick-start)** · **[See a real review without installing](docs/examples/invite-expiry.md)** · **[59 coding standards & sources](docs/standards/SOURCES.md)** · [All 9 skills](#all-9-skills-at-a-glance) · [Benchmarks](docs/benchmarks.md) · [FAQ](docs/faq.md)

---

## Quick start

Test a read-only PR review on any branch **without adding files to your repository**.

**Requirements:** **Node.js 20+**, npm, Git, one supported AI tool above, and **Python 3** *(used by the review and discussion helpers; standard library only)*.

Setup updates global settings in the AI tools you select (with automatic backups). Standalone review uses only your current assistant; optional cross-model reviews require a second signed-in tool and use its tokens. [What changes, what is shared, and how costs are tracked](docs/trust-privacy-cost.md).

**1. Install and connect your tools** *(run `faber-spec init --preview` first for a dry run)*:

```bash
npm install -g @fabersep/spec
faber-spec init
faber-spec status
```

`init` preselects detected tools and lets you choose always-on rules (`pins`); press `q` or `Esc` to cancel. Your tools should say `installed`.

**2. Open a new chat** on a branch with committed changes and run a standalone review:

> Run `faber-pr-review` on my current branch in standalone review mode. Show which requirements you checked and what you couldn't verify.

No `docs/` folder yet? Standalone review still checks the diff for correctness, broken callers, security, tests, and any existing `AGENTS.md` / `CLAUDE.md` rules. Your code stays untouched and the report is saved under `~/.faber/reviews/`.

---

## Why FaberSEP Spec

- **Reviews check the original rules, not the PR's edits:** `faber-pr-review` reads specs and governance rules from the **base commit**, flags when a PR weakens its own rules or tests, verifies findings on disk, and masks secrets.
- **Coding standards included, loaded only when needed:** `faber-standards` loads stack-aware rules grounded in established engineering references right before coding — respecting project exceptions without bloating everyday chats.
- **Optional second model, zero repo boilerplate, no tool lock-in:** Add a second read-only AI model (cannot edit files; see [privacy & cost](docs/trust-privacy-cost.md) for what it reads) when you want an independent design or PR review. Installed once globally (`~/.faber/spec/`); no FaberSEP account or server; works across all four tools with the same `docs/`.

See **[Why FaberSEP Spec?](docs/why-faber-spec.md)** for full comparisons and when a short `AGENTS.md` is enough.

---

## All 9 skills at a glance

Jump to any skill below, or see the [full skill reference](docs/skills/README.md):

| Skill | What it does |
| :--- | :--- |
| **[`faber-init-master-prd`](#faber-init-master-prd-set-product-direction)** | Capture product vision, users, promises, and non-goals (`docs/master-prd.md`) |
| **[`faber-init-agents`](#faber-init-agents-write-the-agent-entry-file)** | Create or refresh `AGENTS.md` (and the `CLAUDE.md` import) from the code and project docs |
| **[`faber-init-arch`](#faber-init-arch-map-how-the-architecture-works)** | Trace the codebase to document components, boundaries, and conventions (`docs/architecture.md`) |
| **[`faber-extract-features`](#faber-extract-features-recover-specs-from-existing-code)** | Recover requirements and examples from an existing repo (`docs/features/`) |
| **[`faber-new-feature`](#faber-new-feature-specify-a-feature-with-testable-examples)** | Write a 1-page feature PRD and testable examples before coding |
| **[`faber-discuss`](#faber-discuss-challenge-the-design-with-a-second-model)** | Have a read-only second AI model challenge the design and list open questions |
| **[`faber-standards`](#faber-standards-build-against-sourced-coding-standards)** | Load sourced universal and stack-specific engineering rules before implementing |
| **[`faber-pr-review`](#faber-pr-review-audit-the-pull-request)** | Audit a PR against base-commit specs and rules (standalone or cross-model) |
| **[`faber-pr-review-and-fix`](#faber-pr-review-and-fix-fix-verified-defects-and-recheck)** | Fix verified blockers/majors and recheck with the reviewer in bounded rounds |

---

## Project context

An agent may add a library because it has 100,000 GitHub stars. The library can be excellent and still not belong in your project. These documents tell the agent what you are building and which choices you have already made.

### `faber-init-master-prd`: Set product direction

Records who the product serves, what it promises them, and what is out of scope in `docs/master-prd.md` — so agents know whether cancelled subscriptions keep access until period end.

> Run `faber-init-master-prd` and flag any gaps in our product goals.

[Skill guide](docs/skills/faber-init-master-prd.md) · [Read ours](docs/master-prd.md)

### `faber-init-agents`: Write the agent entry file

Fills `AGENTS.md` (Project, Map, Gates, Rules, Working here) from the code and your project docs, so every agent starts with the same short briefing. `faber-spec init --scaffold-agents` creates the empty file and a one-line `CLAUDE.md` first, without overwriting anything.

> Run `faber-init-agents` for this repository.

[Skill guide](docs/skills/faber-init-agents.md)

### `faber-init-arch`: Map how the architecture works

Traces real files to draft `docs/architecture.md` — components, boundaries, conventions, and explicit gaps for anything it could not verify. Spec's [default context rule](rules/project-context.md) tells agents to consult both project documents before changing code.

> Run `faber-init-arch` on this repository and flag anything you can't verify.

[Skill guide](docs/skills/faber-init-arch.md) · [Read ours](docs/architecture.md)

### `faber-extract-features`: Recover specs from existing code

For an existing codebase, drafts concise PRDs and examples under `docs/features/` from real code and tests so your team can review them without freezing old bugs as requirements.

> Run `faber-extract-features` and show me the feature list before writing files.

[Skill guide](docs/skills/faber-extract-features.md)

---

## Feature workflow: specify, challenge, build, and review

### `faber-new-feature`: Specify a feature with testable examples

Talk through the feature in plain chat. Once you agree, the agent confirms an outline and writes `prd.md` + concrete Given/When/Then examples in `acceptance_criteria.md`:

> **Given** a customer has paid through June 30, **when** they cancel on June 10, **then** they can still use paid features on June 20.

> Use `faber-new-feature` to write the cancellation spec we just agreed on.

[Skill guide](docs/skills/faber-new-feature.md)

### `faber-discuss`: Challenge the design with a second model

Checking every detail in depth takes time and tokens, so a model may give some details only a quick look. A second model comes at the problem differently and may catch what the first one skimmed over.

Your active agent briefs a read-only second AI model (for example Claude Code paired with Codex or Antigravity), checks each objection against real files on disk, updates the spec, and hands you numbered yes/no product questions to approve.

> Run `faber-discuss` on the cancellation spec. Look for missing cases.

[Skill guide](docs/skills/faber-discuss.md) · [Privacy & cost](docs/trust-privacy-cost.md)

### `faber-standards`: Build against sourced coding standards

Loads a compact, stack-aware checklist right before coding — grounded in references like Cockburn's *Hexagonal Architecture* ([ARCH-01](skills/faber-standards/references/ARCH-01.md)) and Fowler's *Service Layer* ([ARCH-02](skills/faber-standards/references/ARCH-02.md)), linking each scenario to the tests that prove it ([TEST-07](skills/faber-standards/references/TEST-07.md)) and honoring repo exceptions in `docs/architecture.md`.

> **Read the principles behind all 59 rules:** [Engineering sources & how we apply them](docs/standards/SOURCES.md) — grounded in OWASP, AWS Builders' Library, Martin Fowler, Alistair Cockburn, MITRE CWE, OpenTelemetry, and more.

> Run `faber-standards`, then implement the approved cancellation spec and write tests for each acceptance scenario.

[Skill guide](docs/skills/faber-standards.md) · [Rule index](skills/faber-standards/references/README.md)

### `faber-pr-review`: Audit the pull request

Suppose a later patch cuts off access on June 10 and updates its own test so the suite stays green. Because `faber-pr-review` reads rules and specs from the **base commit**, it flags the break against the agreed June 20 scenario — along with caller bugs, security issues, and missing tests — and saves a machine-readable `result.json` outside your repo (`~/.faber/reviews/`).

> Run `faber-pr-review` on this branch in cross-model mode. Show the evidence for each finding.

<details>
<summary><strong>Real review output: base-commit check catching a rule-relaxing PR</strong></summary>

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

See also the [worked invite-expiry example](docs/examples/invite-expiry.md), where all tests pass while the base-commit boundary rule is broken.

</details>

[Skill guide](docs/skills/faber-pr-review.md)

### `faber-pr-review-and-fix`: Fix verified defects and recheck

Reviews the branch, settles disputed findings with the reviewer, fixes verified blockers and majors, runs project checks, and asks the reviewer to verify each round (5 rounds max by default). Edits always stay uncommitted — it never commits, pushes, or merges.

> Run `faber-pr-review-and-fix` on this branch in cross-model mode.

[Skill guide](docs/skills/faber-pr-review-and-fix.md)

---

## Evidence and limits

We publish our measurements — including where a skill did **not** beat a plain prompt — in **[What has been measured](docs/benchmarks.md)**:

- **Design discussions (`faber-discuss`):** across 27 internal feature discussions (unblinded real-use count), reviewers raised 160 product questions before coding — including a missing mid-install recovery plan in [our own installer](docs/benchmarks.md#featured-one-decision-through-a-real-spec-discussion).
- **Fix-loop regressions (`faber-pr-review-and-fix`):** on [PR #77](docs/benchmarks.md#faber-pr-review-and-fix), the reviewer caught 3 regressions introduced by earlier fixes while the test suite stayed green.
- **Known limits:** on a small 6-file PR fixture, a plain review prompt caught the same 10 seeded defects as `faber-pr-review` (what the skill added was base-commit rule checking, secret masking, `result.json`, and structured owner questions). Full methodology and trade-offs are in [docs/benchmarks.md](docs/benchmarks.md).

---

## Manage, update, and remove

```bash
faber-spec status          # what is installed in each tool
faber-spec pins            # always-on rules (pins) and their size
faber-spec pins off lesson # turn one off; `faber-spec pins on <id>` turns one on
```

Allow about **778 tokens** per session for the default-on pins (**0** with `faber-spec init --pins none`). Each pin states where it applies so it stays quiet in other repositories. [See every pin](docs/guide.md#pins-always-on-rules).

```bash
npm install -g @fabersep/spec@latest
faber-spec init --yes      # refreshes every detected tool (including newly detected ones); docs/ untouched
faber-spec status
```

Start a new chat afterwards so your assistant loads the updated skills. To remove it, run `faber-spec uninstall`, then `npm uninstall -g @fabersep/spec`; your `docs/` folders, backups, and review records remain intact. [Updating and removing details](docs/guide.md#updating-and-removing) · [Troubleshooting](docs/guide.md#troubleshooting).

---

## Learn more

- **[How it works](docs/how-it-works.md)** · **[Why Spec](docs/why-faber-spec.md)** · **[Trust, privacy and cost](docs/trust-privacy-cost.md)**
- **[User guide](docs/guide.md)** · **[Skill reference](docs/skills/README.md)** · **[What has been measured](docs/benchmarks.md)**
- **[How this project is specified](docs/features/README.md)** · **[Contributing](CONTRIBUTING.md)** · **[Changelog](CHANGELOG.md)**

## License

[Apache-2.0](LICENSE)
