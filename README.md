<h1><img src="docs/assets/logo.svg" alt="" width="28" height="28" align="absmiddle"> FaberSEP Spec</h1>

**Spec-driven development for AI coding agents.** Eight open-source skills for Claude Code, Antigravity, OpenAI Codex and Cursor.

Ask an agent to “let customers cancel their subscription.” It can write the code and pass every test. But should customers lose access today or keep it until the end of the month? If the team never wrote down the answer, the agent is making a product decision.

**We believe every project should keep its goals, architecture and feature requirements alongside the code.** FaberSEP Spec helps you describe the behavior you expect, write tests for it and ask a second model to check the design and the code. The implementation can change many times. The agreed behavior holds until your team decides to change it.

[Get started](#try-a-review-on-your-branch) · [See a worked review](docs/examples/invite-expiry.md) · [Explore the evidence](docs/benchmarks.md) · [FAQ](docs/faq.md)

## Give the agent project context

### Set the direction with a Master PRD

The **Master Product Requirements Document** (`docs/master-prd.md`) tells the agent who the product serves, what it promises them and what's out of scope. If the product promises access for the full paid period, the agent has a reason to keep access active after cancellation.

In [six tasks on a sample billing service](bench/results/2026-12-08-2b-master-prd-orientation/SUMMARY.md), the agent passed all six core test suites but made only **three** decisions that matched the product goals. With the Master PRD and an instruction to consult it, **five** decisions matched and five suites passed.

> Run `faber-init-master-prd` and flag any gaps in our product goals.

[Draft or refresh the Master PRD](docs/skills/faber-init-master-prd.md) · [Read ours](docs/master-prd.md)

### Show the agent how the architecture works

Where does the system enforce access? Is there a background job that ends it? The agent traces the code to draft `docs/architecture.md`, recording how components interact, which conventions to follow and what it couldn't verify. Spec's [default context rule](rules/project-context.md) asks the agent to read the relevant parts of both project documents before making changes.

With [only the architecture guide and Master PRD](bench/results/2026-12-10-r3-v2-docs-comprehension/SUMMARY.md), a fresh agent answered 17 of 21 questions about the billing service correctly, including how subscriptions, storage and webhooks worked. In [five separate coding tasks](docs/benchmarks.md#faber-init-arch), agents passed all 10 convention checks with either version of the architecture guide we tested.

> Run `faber-init-arch` on this repository and flag anything you can't verify.

[Create or refresh the architecture guide](docs/skills/faber-init-arch.md) · [Read ours](docs/architecture.md)

### Recover the behavior of existing features

If a product already ships, start with the code and tests. The agent drafts requirements and acceptance examples under `docs/features/`. Review them with the team so an old bug doesn't become a new requirement.

> Run `faber-extract-features` and show me the feature list before writing files.

[Document a repository or one module](docs/skills/faber-extract-features.md)

## Agree on behavior before coding

### Specify a feature with testable examples

Talk through cancellation with your agent. Once you agree, the agent confirms an outline and writes two files for the feature.

- **`prd.md`** records the requirement and its purpose. Customers who cancel keep access through the period they paid for.
- **`acceptance_criteria.md`** expresses the requirement as concrete examples using behavior-driven development (BDD).

**Given** a customer has paid through June 30, **when** they cancel on June 10, **then** they can still use paid features on June 20.

> Use `faber-new-feature` to write the cancellation spec we just agreed on.

[Write a feature PRD and acceptance scenarios](docs/skills/faber-new-feature.md)

### Ask a second model what the design missed

What if a customer cancels twice? The first draft may say nothing about duplicate emails. With `faber-discuss`, a second model challenges the proposal. Your agent checks the objections and revises the scenarios. You resolve open questions and approve the spec.

> Run `faber-discuss` on the cancellation spec. Look for missing cases.

In [our installer design](docs/benchmarks.md#featured-one-decision-through-a-real-spec-discussion), the reviewer spotted a missing recovery plan if installation failed halfway. The team added three acceptance scenarios and tests. Across [27 feature discussions](docs/benchmarks.md#real-use-27-spec-discussions), reviewers raised 160 product questions for the people making the decisions.

[Run a design discussion](docs/skills/faber-discuss.md) · [What the second model reads and costs](docs/trust-privacy-cost.md)

## Build and review against the spec

### Apply engineering standards to the implementation

Where should the cancellation rule live? Drawing on Alistair Cockburn's *Hexagonal Architecture*, [ARCH-01](skills/faber-standards/references/ARCH-01.md) keeps business decisions separate from the billing provider. Drawing on Martin Fowler's *Service Layer*, [ARCH-02](skills/faber-standards/references/ARCH-02.md) keeps the rule out of the HTTP handler so a background job can use it too.

The [index of 59 rules](skills/faber-standards/references/README.md) connects engineering decisions to examples and checks. The [source guide](docs/standards/SOURCES.md) credits each principle and explains how we apply it. The agent selects the rules for the files you're changing and accounts for project exceptions.

> Run `faber-standards`, then implement the approved cancellation spec and write tests for each acceptance scenario.

**Test the promise to the customer.** If you replace the billing provider, the June 20 test should still pass unchanged. If you change the cancellation policy, update the requirement, BDD scenarios and affected tests together. Link each scenario to the tests that prove it.

[Select standards for your stack](docs/skills/faber-standards.md) · [Trace a scenario to its test](skills/faber-standards/references/TEST-07.md)

### Have another model review the pull request

Suppose the patch cuts off access on June 10 and changes its test to expect that result. The suite passes. A reviewer reading the **spec from before the change** can still point to the June 20 scenario and ask whether the team approved a new policy.

> Run `faber-pr-review` on this branch in cross-model mode. Show the evidence for each finding.

The second model inspects the patch without editing it. Your agent verifies the findings and returns a verdict, leaving product decisions to you. Standalone review uses your current agent alone.

[Review a branch or pull request](docs/skills/faber-pr-review.md) · [See the cross-model review results](bench/results/2026-12-03-hydrogen-sonnet/SUMMARY.md)

### Recheck the fixes

A fix can break another scenario. On [our own PR #77](docs/benchmarks.md#faber-pr-review-and-fix), the reviewer found three regressions introduced by earlier fixes. The test suite had passed after every round.

> Run `faber-pr-review-and-fix` on this branch in cross-model mode.

Your agent fixes verified blockers and major defects, runs project checks and asks the reviewer to verify the edits. The default limit is five rounds. The edits stay uncommitted for you to inspect.

[Set review limits or resume a run](docs/skills/faber-pr-review-and-fix.md)

## What the next feature inherits

When someone adds a “resume subscription” button months later, a new agent can read the cancellation decision, reuse the same access rules and run the existing tests alongside the new ones. Nobody has to find the original chat to explain why a customer who cancelled on June 10 still has access on June 20.

## Try a review on your branch

You need **Node.js 20 or newer**, npm, Git, **Python 3** and one of the supported coding assistants listed above.

Setup changes settings in the AI tools you select across all projects. Standalone review uses only your current assistant. Design discussions and cross-model reviews require a second signed-in tool that can read project files and uses its own tokens. [See what changes, what gets shared and how to control costs](docs/trust-privacy-cost.md).

**1. In your terminal, install and preview.** Preview shows what setup would change without writing anything.

```bash
npm install -g @fabersep/spec
faber-spec init --preview
```

**2. Connect your tools.** `init` preselects detected tools, then asks which always-on rules (pins) to enable. Deselecting an installed tool removes Spec from it. Press `q` or `Esc` to cancel without changes. Setup backs up files it did not create before replacing them.

```bash
faber-spec init
faber-spec status
```

Your tools should say `installed`.

**3. Open a new session** on a branch with committed changes and ask your agent for a review.

> Run `faber-pr-review` on my current branch in standalone review mode. Show which requirements you checked and what you couldn't verify.

The agent reports the commits it reviewed, its verdict and the evidence behind each finding. It leaves your code unchanged and saves the result under `~/.faber/reviews/`.

Something off? Run `faber-spec status`, then see [Troubleshooting](docs/guide.md#troubleshooting).

## Manage installed skills and rules

```bash
faber-spec status          # what is installed in each tool
faber-spec pins            # the always-on rules (pins) and their size
faber-spec pins off lesson # turn one off; `faber-spec pins on <id>` turns one on
```

**Pins** are short instructions such as “read the relevant spec before changing code.” Each one says where it applies. Allow **778 tokens** per session for the default-on pins. Use `faber-spec init --pins none` to turn them all off. [See every pin](docs/guide.md#pins-always-on-rules)

## Updating and removing

```bash
npm install -g @fabersep/spec@latest
faber-spec init --yes      # refreshes every detected tool; your docs/ folders are untouched
faber-spec status
```

Start a new chat afterwards so your assistant loads the new skills. To remove it, run `faber-spec uninstall`, then `npm uninstall -g @fabersep/spec`; your `docs/` folders, backups and review records stay. [Updating from 0.9.0 and what remains after removal](docs/guide.md#updating-and-removing).

## Learn more

- **[How it works](docs/how-it-works.md):** what setup changes, what your assistant reads, each workflow step by step and what is sent where.
- **[Why Spec](docs/why-faber-spec.md):** comparisons and trade-offs.
- **[Trust, privacy and cost](docs/trust-privacy-cost.md):** who reads your work, what changes on your machine and how usage is counted.
- **[User guide](docs/guide.md):** every command and flag, pins, updating, troubleshooting.
- **[Skill reference](docs/skills/README.md):** options, defaults and examples for all eight skills.
- **[What has been measured](docs/benchmarks.md):** one checked example per skill, real-use counts and the limits of each result.
- **[How this project is specified](docs/features/README.md):** FaberSEP Spec is documented with its own standard.
- **[Contributing](CONTRIBUTING.md)** and **[Changelog](CHANGELOG.md)**.

### Part of FaberSEP

Each tool works on its own and composes with the others:

- **FaberSEP Spec** *(this repo)*: specs, design review, coding standards and spec-aware PR review.
- **[FaberSEP Atlas](https://github.com/fabersep/atlas)**: a local code map so your assistant reads far fewer files.
- **[FaberSEP Memory](https://github.com/fabersep/memory)**: one human-approved memory shared across your AI tools and machines.

## License

[Apache-2.0](LICENSE)

[![CI](https://github.com/fabersep/spec/actions/workflows/test.yml/badge.svg)](https://github.com/fabersep/spec/actions/workflows/test.yml)
[![npm](https://img.shields.io/npm/v/@fabersep/spec.svg)](https://www.npmjs.com/package/@fabersep/spec)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
