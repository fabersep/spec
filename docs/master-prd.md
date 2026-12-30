---
id: project.master_prd
type: master_prd
status: draft
last_updated: 2026-12-30
---

# FaberSEP Spec — Master Product Requirements Document (PRD)

> **Purpose:** Defines the vision, target users, core workflows, scope boundaries, and quality signals for **FaberSEP Spec** (`@fabersep/spec`). Low-level layout and installer mechanics live in `docs/architecture.md`.

---

## 1. Executive Summary & Vision

### 1.1 What is FaberSEP Spec?
FaberSEP Spec (`@fabersep/spec`) is a standalone, open-source (Apache-2.0) spec-driven documentation and coding-standards kit for any software project. It packages project-agnostic documentation templates, governance rules, tiered coding standards, and eight `faber-*` AI coding agent skills into a single zero-dependency npm package with a one-command interactive installer (`npx @fabersep/spec init`).

### 1.2 Core Value Proposition
- **For Developers Using AI Coding Agents:** Install once with `npx @fabersep/spec init` across Antigravity, Claude Code / Desktop, OpenAI Codex, and Cursor, then turn any undocumented repo or raw feature idea into structured draft specs that the owner reviews and approves.
- **For Engineering Teams & Open-Source Maintainers:** Keep product intent (PRD), codebase reality (Architecture), behavioral verification (BDD), cross-model design review (`faber-discuss`), and spec-aware pull request review (`faber-pr-review`) cleanly separated and free from AI hallucinations.
- **Key Differentiator:** One-command interactive setup (auto-detects installed AI tools with toggleable checkboxes), zero target-repo boilerplate, a small measured always-on addition (the default-on pins block, estimated at 778 tokens per session, or none with `--pins none`; the host's own skill listing and instructions come on top), and zero runtime npm dependencies.

---

## 2. Problem Statement & Value Pillars

### 2.1 The Core Problem
AI coding agents move fast, but without clear architecture docs, Master PRDs, and testable BDD acceptance criteria, they drift into inconsistent abstractions, invent nonexistent APIs, and produce untestable changes. Existing spec frameworks either require heavy web UIs/servers or force developers to manually clone repos, create symlinks, or copy dozens of template files into every repository.

### 2.2 Core Value Pillars
- **Pillar 1 (One-Command Multi-Agent Install):** `npx @fabersep/spec init` detects installed AI coding tools, pre-selects them in an interactive checklist, and wires everything cleanly from a single `~/.faber/spec/` source.
- **Pillar 2 (Evidence-First, Anti-Hallucination Discipline):** Brownfield workflows ground every claim in verified code reality and record unknowns explicitly as `GAP-XX`.
- **Pillar 3 (Universal, Composable Ecosystem):** Works cleanly on CLIs, libraries, MCP servers, APIs, web apps, and mobile apps — and composes naturally with `@fabersep/memory` (shared memory), `@fabersep/atlas` (codebase maps), and `@fabersep/blueprints` (verified scaffolds).

---

## 3. Target Audience & Ecosystem

```mermaid
flowchart LR
    Dev["Developer / Maintainer"] <--> Agent["AI Coding Agent<br/>(Antigravity, Claude, Codex, Cursor)"]
    Agent <--> Spec["@fabersep/spec<br/>(8 faber-* skills)"]
    Agent <-.->|Layer 0| Mem["@fabersep/memory"]
    Agent <-.->|Layer 2| Atlas["@fabersep/atlas"]
    Agent --> Repo["User Project (docs/)"]
```

| Persona / Role | Context / Environment | Primary Goal | Key Touchpoints |
| :--- | :--- | :--- | :--- |
| **Individual Developer** | Building or maintaining a repo with Antigravity, Claude Code, Codex, or Cursor | Install in seconds and bootstrap clean specs without manual copy-paste | `npx @fabersep/spec init`, `faber-init-arch`, `faber-init-master-prd`, `faber-new-feature` |
| **Brownfield Maintainer** | Bringing an existing undocumented repo up to spec-driven standards | Reverse-engineer accurate architecture, Master PRD, and feature BDDs from code | `faber-init-arch`, `faber-extract-features` |
| **Tech Lead / Reviewer** | Stress-testing a complex feature design or reviewing a pull request against specs | Run structured, read-only design discussions and evidence-verified PR reviews, and fix verified defects in bounded rounds | `faber-discuss`, `faber-pr-review`, `faber-pr-review-and-fix` |
| **Ecosystem Contributor** | Extending FaberSEP templates, rules, or agent adapters | Add clean, reusable templates or support new agent hosts | `templates/`, `rules/`, `skills/`, `src/` |

---

## 4. Core User Journeys

### Journey 1: One-Command Setup & First Value (Onboarding)
1. **Install:** Developer runs `npx @fabersep/spec init` in any terminal.
2. **Select Tools:** CLI auto-detects installed AI tools (`~/.gemini`, `~/.claude`, `~/.codex`, `~/.cursor`) and displays them pre-checked; developer toggles if needed and presses Enter.
3. **First Value:** Developer opens any repository in their AI tool and runs `faber-init-arch` followed by `faber-init-master-prd`, receiving evidence-grounded `docs/architecture.md` and `docs/master-prd.md` drafts (`status: draft`, unknowns recorded as `GAP-XX`) with zero template clutter added to the repo.
4. **Owner Review:** The developer reads the drafts, corrects or confirms the gaps, and only then marks a document `verified` (`rules/documentation-rules.md` §4); an agent never sets `verified` on its own.

### Journey 2: Specifying a New Feature (Greenfield Core Loop)
1. **Talk First:** Developer talks through the feature idea, trade-offs, and boundaries freely in plain chat, then asks `faber-new-feature` to write the spec.
2. **Outline Confirmation:** Agent checks `docs/master-prd.md` and `docs/architecture.md`, presents a concise (~10-line) outline (FR titles, non-goals, flow, assumptions, open questions), and waits for explicit yes.
3. **Output:** Agent writes `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md` (with `FR-XX` to `AC-XX` traceability) and updates `docs/features/README.md` for owner review before implementation.

### Journey 3: Cross-Model Design & Spec Review (`faber-discuss`)
1. **Trigger:** Developer explicitly asks the active agent to run `faber-discuss` on a design or feature spec.
2. **Loop:** Active agent (`author`) briefs an external read-only reviewer CLI (`agy`, `claude` or `codex`), rules on numbered findings (`F-n`), tracks token budgets and warm cache windows, and verifies the resulting PRD/BDD.
3. **Outcome:** Developer receives a concise key-point summary, numbered owner questions (`OQ-n`) with recommended defaults, and full stats in the run ledger.

### Journey 4: Spec-Aware Deep Pull Request Review (`faber-pr-review`)
1. **Trigger:** Developer invokes `faber-pr-review` on an open PR number/URL, local branch, or explicit working tree.
2. **Review & Verification:** Active agent collects base-commit governance rules and linked feature specs, isolates remote PRs in a temporary worktree, reviews in one conversation (freely, then against the project's documents, with more angles on request; `standalone` by default or read-only `cross-model`), tries its suspicions in a throwaway copy, verifies every finding on disk with a confidence rubric, and redacts any secrets.
3. **Outcome:** Developer receives a strict verdict (`REQUEST_CHANGES` / `NEEDS_DECISION` / `APPROVE`), verified actionable findings, numbered `OQ-n` owner questions, an out-of-repo ledger under `~/.faber/reviews/`, and optional surgical fixes (`action=fix`) with at most one short verification pass.

---

## 5. Capability Overview

| Capability | Status | Feature Spec | Summary |
| :--- | :--- | :--- | :--- |
| **Core Spec Plugin (`v0.1`)** | `Implemented` | [01-antigravity-spec-plugin](features/01-antigravity-spec-plugin/prd.md) | Antigravity plugin manifest, 4 project-agnostic templates, documentation rules, and 4 `faber-*` workflow skills |
| **Multi-Agent CLI Installer & `faber-discuss` (`v0.2`)** | `Implemented` | [02-cli-installer-and-cross-model-discuss](features/02-cli-installer-and-cross-model-discuss/prd.md) | Interactive `npx @fabersep/spec init` for Antigravity, Claude Code/Desktop, Codex, and Cursor; Claude plugin manifest; model-agnostic `faber-discuss` review loop |
| **Spec-Aware Deep PR Review (`faber-pr-review`, `v0.3`)** | `Implemented` | [03-pr-review](features/03-pr-review/prd.md) | PR/branch review (free, then fit with the specs; more angles on request) with temp worktree isolation, base-commit spec trust, `standalone` and read-only `cross-model` modes, out-of-repo `~/.faber/reviews/` ledger, and bounded `1+1` fix verification |
| **Coding Standards (`faber-standards`, `v0.3`)** | `Implemented` | [04-coding-standards](features/04-coding-standards/prd.md) | Tiered `standards/` catalog (`universal.md` + stack/topic packs), stable Rule IDs, deterministic `resolve.mjs`, 49 core and ten stack rules, local rule pages and task-specific checks |
| **PR Review Handoff & Fix Loop (`faber-pr-review-and-fix`, `v0.4`)** | `Implemented` | [05-pr-review-handoff-and-fix-loop](features/05-pr-review-handoff-and-fix-loop/prd.md) | `output=compact` and a secret-masked `result.json` handoff for `faber-pr-review`; a review-then-fix skill with fast-path exit, cross-model alignment on disputed findings, and bounded fix/verify cycles under one shared budget |
| **Pins (`faber-spec pins`, `v0.5`–`v0.8`)** | `Implemented` | [06-pins](features/06-pins/prd.md) | Short conditional always-on rules declared by rules, skills and templates; a managed block in the global instruction file of Claude Code, Codex or Antigravity (Cursor has none; it uses repository pins) or in a repository's `AGENTS.md`; independent default-on reminders for coding, standards and project context. A local web page to browse and toggle pins is `Planned` |
| **Spec Review Record & Discussion Gate (`v0.6`)** | `Implemented` | [07-spec-review-record](features/07-spec-review-record/prd.md) | A Review & Approval Record in every feature PRD; a behavior change needs a `done` discussion or owner waiver, then owner approval, before code. `faber-pr-review` notes a missing discussion as advisory only; it is not a merge gate |
| **Benchmark Suite (`bench-1`)** | `In Progress` | [08-benchmark-suite](features/08-benchmark-suite/prd.md) | Single-claim component benchmarks with hidden keys and published per-stage results under `bench/results/`. The scope matrix in the feature PRD separates done, in-progress, planned and retired slices; it is not part of the npm package |
| **Decision Records & Lessons (`v0.8`)** | `In Progress` | [09-decision-records-and-lessons](features/09-decision-records-and-lessons/prd.md) | Decisions section in feature PRDs, ADR and lesson templates and pins. Templates and pins ship; the `adr` pin stays off by default because its proposal step fails its agent check, and most agent checks are still pending |
| **Thin Spec MCP Server (`@fabersep/spec mcp`)** | `Planned` | — | Optional MCP server and deterministic spec linter (no release planned yet) |

---

## 6. Constraints & Operating Boundaries

- **Runtime / Platform Constraints:** Node.js >=20 for the CLI installer (zero runtime dependencies). Python 3 (standard library only) for the helper scripts of `faber-pr-review` in both modes (handoff `result.json` and masking), `faber-pr-review-and-fix` and `faber-discuss`; CI tests Python 3.12. Git for reviews; the Git host's CLI (for example `gh`) for remote pull requests; a reviewer CLI (`agy`, `claude` or `codex`) only for `faber-discuss` and `cross-model` review (`faber-pr-review` and `faber-pr-review-and-fix`).
- **Privacy & Security Guarantees:** The installer runs locally, makes no network calls and sends no telemetry. Skills run inside the user's own AI assistant, which sends what it reads to its provider under the user's account. Only `faber-discuss` and `cross-model` review (`faber-pr-review` and `faber-pr-review-and-fix`) start a separate reviewer CLI session, which may use the same provider as the author or a different one. The reviewer receives a brief and can read files: `agy` and `claude` are limited by read-only tool allow and deny lists, and `codex` reads through its shell inside a read-only sandbox, so it can read whatever that sandbox permits. Masking covers the brief and saved records, not the files the reviewer can open.
- **Checked Concerns:** telemetry and accounts `None` (checked `src/`, the `skills/*/` helpers and `package.json`: no telemetry, account or server code); network calls by the installer `None` (checked `src/`: only the Node.js `fs`, `os`, `path`, `readline` and `url` modules; the only URL is a documentation link printed to the terminal); hosted service or database `N/A` (a local npm package and Markdown kit; nothing is deployed); automated check of this repository's own docs `GAP-03` (package tests check the shipped templates and a few stated numbers, not the consistency of `docs/features/` statuses and links).
- **Packaging / Distribution:** Open-source npm package (`@fabersep/spec`, Apache-2.0) and GitHub repository (`github.com/fabersep/spec`).

---

## 7. Explicit Non-Goals (Scope Containment)

- **NG-01 (No Heavy Web UI or Orchestration Server):** FaberSEP Spec is a lightweight plugin + CLI kit, never a standalone agency dashboard or multi-agent server.
- **NG-02 (No Code Scaffolds or Stack Recipes):** Stack-specific code generation, boilerplate templates, and build-verified recipes belong in FaberSEP Blueprints, not Spec. Coding standards state concise quality invariants and violation signals only.
- **NG-03 (No Codebase AST Indexing):** Deterministic code mapping and import graphs belong in FaberSEP Atlas; Spec integrates with Atlas optionally rather than duplicating it.
- **NG-04 (No Bulk Coding Standards Dump):** Language/framework coding standards are pulled in incrementally only as real needs arise.

---

## 8. Success Metrics & Quality Signals

| Metric ID | Objective | Target / Signal | Measurement Method |
| :--- | :--- | :--- | :--- |
| **KPI-01** | Zero target-repo clutter | 0 template/plugin files written into target user repos (the documentation skills write only the requested `docs/` files; `faber-pr-review` with `action=fix` and `faber-pr-review-and-fix` edit the reviewed code, uncommitted; `faber-spec pins on <id> --repo <path>` writes a pins block into that repository's `AGENTS.md` only when the user runs it) | Installer tests run in an isolated home (`FABER_USER_HOME`); no test or recorded dogfooding check covers a real target repository |
| **KPI-02** | Fast zero-friction onboarding | Single `npx @fabersep/spec init` command wires all detected tools | Automated installer tests (`npm test`) |
| **KPI-03** | Small, measured idle footprint (default install) | Only the default-on pins block is injected when no `faber-*` skill is active: 778 tokens per session for the default-on pins; 0 tokens with `--pins none` | Package test that renders the default-on block and checks this number, the README and the user guide (`06-pins` `PIN-71`). The number is an estimate (characters divided by four, rounded up, at a fixed reference version); the host's skill listing and own instructions are not included |
| **KPI-04** | Spec completeness & traceability | 100% of `FR-XX` mapped to atomic `AC-XX` with 0 unresolved placeholders | Automated tests check the shipped templates and skill guidance; this repository's own feature specs are checked by hand (`GAP-03`) |

---

## 9. Context Gaps, Assumptions & Open Questions

- **GAP-01:** Automated GitHub Actions CI workflow and thin MCP linter server are deferred to `v0.3`. *(2026-12-15: the CI part is resolved: `.github/workflows/test.yml` runs `npm test` on Node 20 and 22 with Python 3.12 for every push to `main` and every pull request, and `.github/workflows/release.yml` runs release-please and npm publishing. The MCP server is still `Planned` with no release set.)*
- **GAP-02:** Exact Antigravity Marketplace submission metadata (e.g., square SVG logo) is optional for npm/GitHub install and will be added if published to a catalog.
- **GAP-03:** No automated check keeps this repository's own `docs/features/` index statuses, Master PRD capability rows and relative links consistent with the feature PRDs; they are reconciled by hand.
- **GAP-04:** Many agent-behavior scenarios (live model runs) are still `Pending` or recorded as partial across features 02, 03, 05 and 09; a passing package test or schema check does not establish a live model outcome. Recorded runs are under `docs/testing/results/` and `bench/results/`.
