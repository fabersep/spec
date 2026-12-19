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

[Why Spec](docs/why-faber-spec.md) · [How it works](docs/how-it-works.md) · [All eight skills](docs/skills/README.md) · [Setup and commands](docs/guide.md) · [Trust, privacy and cost](docs/trust-privacy-cost.md)

---

## Everyday use

Ask your assistant in plain words and name the skill. Each one runs only when you ask for it.

| You want to | Ask your assistant | You get |
| :--- | :--- | :--- |
| Specify a feature you have talked through | *"Use faber-new-feature to write the spec for invite expiry."* | A short outline to approve, then `prd.md` and `acceptance_criteria.md` under `docs/features/` |
| Describe the product | *"Run faber-init-master-prd."* | `docs/master-prd.md`: users, journeys, non-goals, open gaps |
| Document how the code is built | *"Run faber-init-arch."* | `docs/architecture.md`, checked against the code |
| Bring an existing project up to date | *"Run faber-extract-features."* | One short spec per feature in `docs/features/` |
| Load coding rules before you change code | *"Run faber-standards before implementing this."* | [Applicable rules](docs/standards/README.md) and checks for the finished change |
| Get a second model's view on a design | *"Run faber-discuss on this design."* | Checked objections, a reviewed spec and questions for you |
| Review a pull request or branch | *"Run faber-pr-review on PR #42."* | A verdict with evidence; your code is not changed |
| Review, fix and re-check in bounded rounds | *"Run faber-pr-review-and-fix on this branch."* | Uncommitted fixes for verified problems, stopping when clean or when a cap is reached |

`faber-discuss` and the optional `cross-model` review use a second AI tool, which reads your project and uses its own tokens. Everything else runs in the assistant you already use. Each skill's page has its options and examples: [all eight skills](docs/skills/README.md).

In the terminal:

```bash
faber-spec status          # what is installed in each tool
faber-spec pins            # the always-on rules (pins) and their size
faber-spec pins off lesson # turn one off; `faber-spec pins on <id>` turns one on
```

**Pins** are short rules that hold in every session, such as "read the relevant spec before changing code". Each one says where it applies, so it stays quiet in other repositories. Idle cost: **778 tokens** per session for the default-on pins; `faber-spec init --pins none` makes it zero. [Every pin](docs/guide.md#pins-always-on-rules).

## Measured

In the maintainers' own work, a second model reviewed 27 real feature specs before any code was written. It raised 479 findings and 160 questions for the owner. The authoring model accepted almost all of the findings, which shows the two models agreed, not that every finding was right. [What each skill did in tests and real use, what people still did, and what is not measured yet](docs/benchmarks.md)

## Updating and removing

```bash
npm install -g @fabersep/spec@latest
faber-spec init --yes      # refreshes every detected tool; your docs/ folders are untouched
faber-spec status
```

Start a new chat afterwards so your assistant loads the new skills. To remove it, run `faber-spec uninstall`, then `npm uninstall -g @fabersep/spec`; your `docs/` folders, backups and review records stay. [Updating from 0.9.0 and what remains after removal](docs/guide.md#updating-and-removing).

## Common questions

**Do I need to know how to write specs?**
No. Talk through the idea in plain chat first; when you say write, the assistant confirms a short outline, writes the spec and gives you a summary to approve.

**Does my team need to install it?**
No. The specs are plain Markdown in your repository; anyone can read them and review against them. [What teammates get](docs/trust-privacy-cost.md#7-what-do-teammates-get-without-installing-it).

**Can I run it without installing globally?**
Yes: `npx @fabersep/spec init`. See [Commands and flags](docs/guide.md#commands-and-flags).

**When is it not worth it?**
Throwaway scripts and tiny projects where a short `CLAUDE.md` already keeps your assistant on track. [Why Spec](docs/why-faber-spec.md) compares it with plain instruction files and other spec tools.

**Something went wrong.**
Run `faber-spec status`, then see [Troubleshooting](docs/guide.md#troubleshooting) or [open an issue](https://github.com/fabersep/spec/issues).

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
