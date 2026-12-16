---
id: feature.coding-standards.prd
type: prd
feature: coding-standards
status: in_review
last_updated: 2026-12-16
---

# Coding Standards — Product Requirements Document (PRD)

> **Purpose:** Defines how `@fabersep/spec` packages, organizes, and delivers universal and stack-specific coding standards to AI coding agents without idle token overhead or external package dependencies. Verification scenarios live in `acceptance_criteria.md`.

---

## 1. Capability Scope Matrix

| Capability | Target Release | Priority | Primary User / Caller | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Tiered Coding Standards Catalog (`standards/`)** | `v0.3.0` | `P0 (Must Have)` | Developer & AI coding agent | `Implemented` |
| **Universal Core Standard (`standards/universal.md`)** | `v0.3.0` | `P0 (Must Have)` | Developer & AI coding agent | `Implemented` |
| **On-Demand Standards Skill (`faber-standards`)** | `v0.3.0` | `P0 (Must Have)` | Developer / AI coding agent before or during implementation | `Implemented` |
| **Task guidance, individual rule references and change verification** | Next release | P0 | Developers and coding agents | `Planned` |
| **Separate JavaScript, TypeScript and Node.js guidance** | Next release | P0 | Developers and coding agents | `Planned` |
| **Deterministic Standards Resolver & Pack/Exception Contract** | `v0.3.0` | `P0 (Must Have)` | Developer, AI coding agent, automated tests, and future PR review / MCP consumers | `Implemented` |
| **Optional Per-Engine Always-On Opt-In (`init`)** | `v0.3.x` | `P2 (Deferred from v0.3.0)` | Developer who explicitly wants a coding-time trigger active every session | `Superseded by 06-pins` |

---

## 2. Problem Statement & Value

### 2.1 Problem
Even when a project has clear PRDs and architecture docs, AI coding agents repeatedly introduce the same structural defects during implementation: N+1 queries inside loops, loading entire tables into memory instead of filtering in the database, empty error-swallowing `catch` blocks, missing timeouts on external calls, or hardcoded secrets.

Existing ways to share coding standards with AI tools fail in two opposite ways:
1. **Dumping massive, framework-heavy rulebooks** into every chat wastes tens of thousands of tokens, dilutes model attention, and pollutes unrelated projects (for example, showing ORM-specific or web-framework rules inside a CLI or mobile app).
2. **Relying on ad-hoc prompts or per-tool global notes** drifts across projects and AI tools, and gives code reviewers no shared rule identifiers to check against.

### 2.2 Expected Outcome
A developer installs `@fabersep/spec` once (upgrading from `0.2.1` to `v0.3.0`) and gains a compact, stack-agnostic universal engineering standard (`universal.md`) plus optional stack- and topic-specific packs under `~/.faber/spec/standards/`:
- **Zero full rulebook content by default:** Full coding-standard rulebooks are never injected into non-coding chats; a default install loads only the short default-on pins block (`06-pins` `FR-11`), and `--pins none` keeps zero pins.
- **Right rules for the right project:** Only the universal core and the active area's matching stack pack(s) load when needed, resolved deterministically from repository manifests.
- **One shared rule vocabulary:** Every rule carries a globally unique, stable ID (for example, `DATA-01`, `ERR-01`, `SEC-01`, `NODE-01`) so coding agents, automated tests, and future PR review / MCP workflows reference the exact same rules.

---

## 3. Explicit Non-Goals

- **NG-01 (No External Package Dependency):** Coding standards must work standalone inside `@fabersep/spec` without requiring `@fabersep/memory` or any runtime npm dependency.
- **NG-02 (No MCP Server Implementation in This Feature):** This feature defines a clean, machine-readable file layout and zero-dependency resolver ready for a future deferred MCP tool (`@fabersep/spec mcp`), but does not implement the MCP server itself.
- **NG-03 (No PR Review Engine Changes Here):** Automated PR compliance checking belongs to `faber-pr-review` (planned Feature 03, a future consumer rather than a blocking prerequisite); this feature only guarantees stable rule IDs, deterministic manifest detection, and documented exception tables that review skills can consume.
- **NG-04 (No Exhaustive Multi-Language Pack Dump on Day One):** Initial delivery focuses on the universal core standard and the stack/topic pack contract (plus an optional pilot stack pack per OQ-04); individual stack packs are added incrementally as real needs arise.
- **NG-05 (No Target-Repo File Pollution):** Installing or invoking standards must never copy standard files into the user's repository (nor write per-repo rule files such as `.cursor/rules`).
- **NG-06 (Standards Are Not Code Scaffolds or Stack Recipes):** Consistent with Master PRD `NG-02`, stack packs state concise quality invariants and violation signals — never boilerplate scaffolds, starter templates, or code-generation recipes.

---

## 4. Functional Requirements

### FR-01: Tiered Coding Standards Catalog, Packaging & Stable Rule IDs
- `@fabersep/spec` must ship a canonical `standards/` directory included in the published npm package file list and staged into `~/.faber/spec/standards/` by `npx @fabersep/spec init`, organized into three tiers:
  1. `standards/universal.md` — a compact, technology-agnostic core containing **35–50 rules** with a hard file size cap of **<= 8 KB** (enforced by automated tests), covering universal engineering invariants across 7 domains:
     - `DATA`: Data access and query discipline (no queries inside loops / N+1 prevention, push filtering/sorting/aggregation to the data store instead of loading full datasets into memory, bounded list queries/pagination, transactional multi-entity mutations, minimal field projection).
     - `ERR`: Error handling and resilience (no empty `catch` or silent swallowing, no fake fallback values masking failures, explicit timeouts on outbound calls, no raw stack traces exposed to end users, fail-fast boundary validation).
     - `SEC`: Security and privacy (no hardcoded secrets, parameterized queries/commands, authorization and ownership checks on protected operations, allowlist input validation, no secrets or PII in logs).
     - `ARCH`: Architecture and boundaries (inward dependency direction, no business logic in thin transport/UI handlers, command-query separation without hidden read side effects, centralized configuration access).
     - `CODE`: Code clarity and change hygiene (small focused functions with early returns, surgical diffs without unrelated refactors or dead commented code, Rule of Three before abstracting, least-astonishment naming).
     - `API`: Contracts and external integrations (idempotency for retryable state-mutating operations, bounded concurrency, predictable error contracts).
     - `TEST`: Verification discipline (cover empty/error/boundary cases, no mocked-out assertions that hide broken production behavior).
  2. `standards/stacks/` — stack-specific packs (such as `javascript.md`, `typescript.md` and `node.md`) loaded only when working on a project area matching that stack.
  3. `standards/topics/` — optional cross-cutting topic packs (such as `caching.md`, `idempotency.md`, `feature-flags.md`) loaded only when the task touches that concern.
- `standards/universal.md` must contain zero framework-, ORM-, language-, or vendor-specific rules (verified by an automated denylist test plus human review).

### FR-02: Zero Auto-Loading by Default & Optional Per-Engine Always-On Opt-In
> **Superseded by [`06-pins`](../06-pins/prd.md) (2026-12-02; updated 2026-12-07):** the always-on opt-in below was never built. Feature 06 generalizes it to pins (the `standards` pin) with the same file-handling guarantees; the `--standards-always-on` / `--no-standards-always-on` flags and the `faber-spec:standards` markers will not be built. As of `v0.8` (`06-pins` `FR-11`), the short conditional `standards` pin ships default-on (turned off via `--pins none` or `faber-spec pins off standards`), while full coding-standard rulebooks remain strictly on-demand and plugin `rules/` continues to have zero `always_on` rule files.

- By default, `npx @fabersep/spec init` must keep full coding-standard rulebooks strictly on-demand (zero rulebook content injected into global prompts; the short conditional `standards` pin is governed by `06-pins` `FR-11`, and `--pins none` keeps zero pins). Plugin `rules/` continues to have zero `always_on` rule files.
- During `npx @fabersep/spec init`, the installer must offer an explicit opt-in (interactive toggle and non-interactive CLI flags `--standards-always-on` / `--no-standards-always-on`) for users who want a concise coding-time trigger active in every session.
- **Per-Engine Global Target Table:**
  | Engine | Global Rules Target | Always-On Support |
  | :--- | :--- | :--- |
  | **Claude Code / Desktop** | `~/.claude/CLAUDE.md` | Supported |
  | **OpenAI Codex** | `~/.codex/AGENTS.md` | Supported |
  | **Antigravity** | `~/.gemini/GEMINI.md` | Supported |
  | **Cursor** | *(App settings only; `.cursor/rules` is per-project)* | **Unsupported** (installer prints a clear notice and exits `0` when Cursor is selected with `--standards-always-on`) |
- **Managed Block Contract & Single Source of Truth:**
  - The managed block is delimited by exact markers: `<!-- faber-spec:standards:start -->` and `<!-- faber-spec:standards:end -->`.
  - The default injected content is a single self-guarded trigger line that is safe to ignore when the skill is unavailable (for example, when another tool such as Gemini CLI reads `~/.gemini/GEMINI.md`): `"If the faber-standards skill is available, load it before writing code."` (subject to OQ-01).
  - The managed block in each engine's global rules file is the **single source of truth** for that engine's always-on state (working identically in both staged and `--link` installs, with no separate state file that can drift).
  - **Sticky Per-Engine Behavior:** Running `npx @fabersep/spec init --yes` without `--standards-always-on` or `--no-standards-always-on` preserves each engine's existing managed-block state (so upgrades never silently disable opt-in) and leaves newly detected engines off. In interactive mode, the always-on toggle defaults to **on** if any selected supported engine already contains a managed block, otherwise **off**.
  - If a target file does not exist when opting in, the installer creates it in UTF-8 (`\n`). When opting out or uninstalling, the installer removes only the managed block and deletes the file **only** if it is completely empty (whitespace-only) after removing the block.
  - All user-authored content outside the managed block must be preserved byte-for-byte, including existing CRLF or LF line endings.
- **CLI Path Coverage, Error Continuation & Exit Codes:**
  - `--dry-run` / `--preview`: prints the exact managed-block lines that would be added or removed for each affected engine without modifying disk.
  - `npx @fabersep/spec status`: displays the installed standards version/count and each engine's always-on state (`on`, `off`, `malformed`, or `unsupported`).
  - Partial uninstall (`npx @fabersep/spec uninstall --engine claude-code` or unchecking an engine in interactive `init`): removes only that engine's managed block.
  - **Unified Continuation & Exit-Code Rule:**
    1. A per-engine global-file error (malformed markers or write failure) never stops skill linking or processing other selected engines.
    2. Overall CLI exit code is non-zero if any managed-block operation failed; Cursor-only `--standards-always-on` exits `0` with a clear notice.
    3. During `uninstall`, managed blocks are removed **before** deleting `~/.faber/spec/`. If any managed block cannot be removed (for example, malformed markers or write error), `uninstall` keeps `~/.faber/spec/` intact, names the offending file to fix, and exits non-zero so no global file ever points to a deleted store.

### FR-03: On-Demand Delivery via `faber-standards` Skill & Workflow Handoff
- `@fabersep/spec` must provide a `faber-standards` skill (following the `faber-` prefix rule in `CONTRIBUTING.md`) whose concise manifest description (~30–50 tokens) clearly matches the start of implementation tasks so Antigravity, Claude Code / Desktop, OpenAI Codex, and Cursor discover it with minimal idle token cost.
- `faber-new-feature` must include a closing handoff note reminding the developer/agent to run `faber-standards` before starting implementation (zero idle token cost).
- **Three-Step Standards Lookup Order** (ensuring both staged and `--link` installs work across all 4 engines):
  1. Try `../../standards/` relative to the `SKILL.md` path that was read.
  2. If not found, resolve symlinks on the skill directory and retry `../../standards/` relative to the resolved real path.
  3. If still not found, fall back to `~/.faber/spec/standards/`.
  - Only when all three fail does `faber-standards` stop and report the missing-standards recovery message.
- When invoked before or during implementation, `faber-standards` must:
  1. Load `standards/universal.md`.
  2. Resolve matching `standards/stacks/` pack(s) and repo-root exceptions using the deterministic resolver defined in FR-05.
  3. Load any `standards/topics/` pack when explicitly requested by the user or advisory-matched to the current task.
  4. Present a concise, actionable checklist of active rule IDs (excluding `Deprecated: true` rules), tagging each stack pack with the path prefix(es) it covers.
- If no matching stack pack exists for the detected stack, `faber-standards` must still succeed using `standards/universal.md` alone and state clearly that no stack pack matched.

- When the host has no shell or Node.js is unavailable, use the manual resolver and label the result as manually resolved. Resolve the requested topic and path scopes with the same lookup order, and report any part that could not be checked. When the available resolver exits with an error or returns invalid JSON, report the failure against the exact root and target paths before presenting a checklist as resolved. Give a recovery step using those same targets.
- Treat the repository-root architecture document as optional context. If it is absent or unreadable, identify its path and continue with the applicable standard packs. The result reports that repository-level exceptions could not be checked. Preserve warnings for exceptions that are present but malformed.
- If a run is interrupted, resolve the original root, targets and requested topic again before presenting the checklist.

### FR-04: Project Archetype Filtering & Normative Rule Exceptions
- **Advisory Archetype Filtering:** When a rule category clearly does not apply to the project archetype (for example, `DATA` in a stateless local CLI with no database, or `API` in a pure local library), `faber-standards` marks that category `N/A` with a one-line reason. Archetype `N/A` filtering and implicit topic selection are **advisory** (agent-guided), not part of the deterministic parser contract.
- In a checklist for multiple target paths, identify the applicable scope of each archetype-specific warning or advisory `N/A`.
- **Normative Project Exceptions:**
  - Only the repository-root `docs/architecture.md` is normative for rule exceptions.
  - Exceptions are declared under a fixed section heading `## Coding Standard Exceptions` containing a Markdown table with three columns: `Rule ID | Scope | Reason`. `templates/architecture.md` must include this section as an optional block.
  - `Scope` patterns are relative to the repository root and use gitignore-style glob syntax (`**` crosses directory boundaries, `*` matches within a single path segment; `*` or `**` matches the entire repository). A pattern ending in `/` (for example, `src/`) matches that directory itself, whether the target is given as `src` or `src/`, and every path below it; it does not match a sibling whose name only begins with the same characters (for example, `srcx`).
  - **Validation:** Every exception's `Rule ID` is validated against **all shipped files under `standards/`** (including deprecated IDs), regardless of which stack packs are active for the current target path. An exception whose ID is valid across `standards/` but not active for the current path is ignored silently with zero warnings. Truly unknown rule IDs, duplicate rows, or malformed table rows are reported as warnings and ignored rather than crashing resolution.
  - When valid exceptions match the target path(s), `faber-standards` (and future review consumers) annotate those rule IDs as excepted with their scope and reason and skip enforcing them within that scope.
  - External memory tools (if used by a developer) are treated as **non-normative** hints and are not guaranteed to be reproducible by automated PR review.

### FR-05: Deterministic Machine-Readable Schema, Manifest Resolution & Zero-Dependency Resolver
- Every Markdown file under `standards/` must start with valid YAML frontmatter declaring:
  - `id`: unique identifier (e.g., `standard.universal`, `standard.stack.typescript`, `standard.topic.caching`)
  - `type`: `standard` (aligned with the repository document frontmatter contract)
  - `tier`: `universal` | `stack` | `topic`
  - `applies_to`: non-empty list of canonical tokens (`["*"]` for universal, or stack/topic slugs such as `["node", "typescript"]`)
  - `detect`: *(required for `tier: stack`, omitted otherwise)* non-empty list of **alternatives**, where each alternative is a list of manifest filenames/globs that must **all** be present in the same directory (for example, `[["tsconfig.json"], ["tsconfig.*.json"]]` for `typescript`, or `[["pubspec.yaml"]]` for `flutter`)
  - `version`: semantic version string synchronized with the package version
  - `summary`: one-line plain-language description
- **Rule ID & Heading Grammar (grammar notation below):**
  ```text
  # Grammar notation:
  # ID regex: ^[A-Z][A-Z0-9]*-\d{2,3}$ (fixed zero-padded width per prefix; default 2 digits)
  ### DATA-01 — Concise imperative rule statement
  - **Violation:** Observable violation signal
  - **Deprecated:** true   # optional; retired IDs remain parseable, are never reused, and are excluded from active checklists
  ```
  - Multi-word stacks and topics use defined short uppercase prefixes (e.g., `NODE` for Node.js, `FLUTTER` for `flutter`, `PY` for `python`, `REACT` for `react`, `CACHE` for `caching`, `IDEMP` for `idempotency`, `FLAG` for `feature-flags`).
  - Rule IDs are globally unique across all files under `standards/`.
- **Deterministic Nearest-Ancestor Monorepo Resolution:**
  - For each target file or directory path in a task or PR diff, walk upward from its directory to the repository root.
  - Stop at the **nearest ancestor directory** where at least one stack pack's `detect` alternative matches (parent directories above that first match never add extra packs for that path).
  - If multiple stack packs match at that same nearest ancestor directory, load all matching packs and list each.
  - For a task or diff spanning multiple areas (for example, `mobile/lib/app.dart` and `api/src/index.ts`), the active rule set is `universal` plus the union of resolved stack packs, each tagged with the path prefix(es) it covers.
- **Zero-Dependency Resolver Utility (pending OQ-06):**
  - `@fabersep/spec` ships a small zero-dependency Node.js resolver at `skills/faber-standards/resolve.mjs` (alongside `SKILL.md`, matching `faber-discuss` so it is automatically staged and linked into all 4 engines, and directly importable by automated tests and the future `@fabersep/spec mcp` server).
  - **CLI Interface & Repo Root (grammar notation):**
    ```text
    node resolve.mjs --root <dir> <path>...
    ```
    When `--root` is omitted, the resolver determines the repository root as the nearest ancestor directory containing `.git`, falling back to the current working directory.
  - Reject an explicitly supplied repository root that is missing or is not a directory. Exit nonzero, identify the root in the diagnostic, and emit no checklist JSON. Target paths may refer to files planned within a valid repository.
  - **JSON Output Contract:** Prints a single JSON object to stdout with fixed top-level keys: `packs` (array of `{ id, file, scopes }`), `active_ids`, `deprecated_ids`, `exceptions`, `warnings`, and `standards_root`, and exits `0` even when `warnings` is non-empty (exits non-zero only on fatal errors such as missing `standards/universal.md`).
  - **Manual Fallback (No-Shell Environments / If OQ-06 Is Declined):** When an agent host cannot execute shell commands or Node.js is unavailable (or if OQ-06 is declined), `faber-standards` applies the same nearest-ancestor `detect` and exception rules in prose and labels the output checklist `"resolved manually (not verified)"` (if OQ-06 is declined, `AC-21` is dropped and `AC-18`, `AC-20`, `AC-23`, `AC-26`–`AC-29`, and `AC-34` become manual evaluation checks).

### FR-06: Apply standards to the current change

- For implementation, read the project instructions and the relevant architecture and feature contracts alongside the active rules. Follow explicit project conventions where they overlap, and retain compatible rules elsewhere. A legacy example cannot override a documented requirement. Keep formal exceptions scoped as in FR-04. Surface unresolved conflicts before making the affected decision.
- For a checklist lookup, finish after FR-03 without loading detailed pages. A reader may also request a rule by ID. This opens its page without starting implementation or activating that rule elsewhere.
- For implementation, use the compact task guide in FR-08 to identify the changes being made. Combine matches across tasks. A rule is critical when the change directly introduces or alters the behavior that the rule protects. Include each applicable critical rule, even on an unlisted task. Filter per path for active packs, exceptions and applicability before consulting details. Keep other applicable rules in force.
- Before editing, read the individual pages for those critical rules, even when familiar. Other relevant pages are available on demand. Translate each selected ID into a concrete decision for this change and an observable check. Keep this plan concise. An ID list alone is insufficient. If no rule directly applies, proceed with the compact checklist and explain why no detail was needed.
- If a page or guide is missing, unreadable or inconsistent with the compact rule, name the affected resource and use the compact rule and project contract. Never claim to have reviewed unavailable guidance. Pause the affected decision if those sources are insufficient. The missing universal pack and resolver failure rules in FR-03 still apply.
- After editing, inspect the actual change against the selected checks and any new risks it introduced. Revisit applicable packs and exceptions if the changed paths expand. Correct in-scope violations and recheck. Run relevant tests where available. Report brief evidence for each highlighted rule, identifying skipped, failed or blocked checks and why. A passing unrelated suite cannot establish compliance. No extra reviewer or persistent report is required.

### FR-07: Bound list results by default (DATA-03)

- Apply a bounded default and an enforced maximum to ordinary list reads and responses, including in-memory lists. Limit work at the source where possible. A client-supplied size alone provides no ceiling.
- Follow the requested or documented navigation and response contract. Page numbers with totals, cursors and a simple capped result are all valid where the task permits them. No universal field names, page sizes or totals are required.
- Only an explicit request or product contract authorizes an uncapped complete result within the caller's permitted scope. A bounded page can naturally contain all matches when the set is small. Preserve existing public contracts. An export may process bounded batches while delivering every matching record. Check behavior with more records than fit in one response.

### FR-08: Explain individual rules on demand

- Keep two levels of guidance. The compact level pairs the existing ID, rule and violation with a short applicability cue and a direct local link per ID in a companion index. Group related IDs by task, including lists, external calls, writes, uploads, fixes and refactoring. For example, a new list points to DATA-03 and a bug fix to TEST-04. These cues aid selection without defining an exhaustive set or overriding scope. Keep the 8 KB universal limit, pack grammar and resolver output unchanged.
- Ship the index and one addressable English page per active rule inside the standards skill's `references/` directory, separate from the pack catalog. The same local files serve readers and agents offline in both staged and linked installs. No extra service, runtime dependency or target repository copy is required. Neither routine resolution nor task selection loads all pages by default.
- Open each page with the exact compact ID, title and violation from its pack. Explain the intent, rationale, trade-offs, when it applies, when it does not and any exceptions. Include short incorrect and correct examples of the same task and a concrete verification step. Use technology-neutral examples for universal rules and the relevant language for stack rules. Examples do not prescribe frameworks, response formats or new exemptions. Check index coverage, targets and text agreement on every catalog change.

### FR-09: Compose language and runtime guidance

- Replace the combined pilot with three non-empty stack packs. Keep each rule in exactly one pack. Preserve the ten existing IDs, scoped exceptions and reference links. New rules use the prefix of their own pack. Future framework packs ship when they have applicable rules and tested selection criteria.

| Stack file | Pack ID | Manifest alternatives in the same directory | Retained IDs | New prefix |
| --- | --- | --- | --- | --- |
| `javascript.md` | `standard.stack.javascript` | `package.json`, `tsconfig.json` or `tsconfig.*.json` | NODE-04, NODE-06, NODE-10 | JS |
| `typescript.md` | `standard.stack.typescript` | `tsconfig.json` or `tsconfig.*.json` | NODE-01, NODE-02, NODE-03, NODE-07 | TS |
| `node.md` | `standard.stack.node` | `package.json` | NODE-05, NODE-08, NODE-09 | NODE |

- Keep FR-05 nearest-directory matching and JSON fields. Manifest matches identify candidate guidance. For both checklist and implementation requests, narrow it per target using project architecture, entry points and build configuration. A package manifest alone cannot establish a Node.js runtime. Apply the Node.js rules to Node.js targets, including tooling in a web project. Mark them inapplicable to browser code. If runtime evidence is missing, report the uncertainty and avoid imposing runtime-specific rules. Apply the same distinction during manual resolution.
- Keep the universal pack and the exception grammar unchanged by the split. Document replacement pack paths and IDs for consumers. Fresh installations, upgrades and linked installs must expose each shipped ID once. Preserve unrelated files during migration.

---

## 5. Primary User / Execution Flow

```mermaid
flowchart TD
    A["Developer runs npx @fabersep/spec init"] --> B{"Always-on opt-in?"}
    B -->|Default (06-pins FR-11)| C["Stage ~/.faber/spec/standards/<br/>+ lazy faber-standards skill (+ short standards pin)"]
    B -->|Yes (--standards-always-on)| D["Stage standards + write managed block<br/>in supported engine global files"]
    C --> E["Developer starts coding task<br/>(or follows faber-new-feature handoff)"]
    D --> E
    E --> F["Invoke faber-standards"]
    F --> G["3-step lookup for standards/universal.md"]
    G --> H["Run deterministic resolver:<br/>nearest-ancestor detect + root exceptions"]
    H --> I{"Stack pack(s) matched?"}
    I -->|Yes| J["Load universal + matched stack pack(s)<br/>+ requested topic pack(s)"]
    I -->|No| K["Load universal only<br/>(note no stack pack matched)"]
    J --> L["Exclude deprecated IDs & matched exceptions;<br/>apply advisory N/A categories"]
    K --> L
    L --> M["Present concise active checklist<br/>with stable Rule IDs & path scopes"]
    M --> N{"Implementation task?"}
    N -->|Yes| O["Use task cues, read critical details and plan checks"]
    O --> P["Apply rules, inspect the change and report evidence or gaps"]
    N -->|No| Q["Return the checklist"]
```

---

## 6. Edge Cases & Failure Modes

| Condition | Expected System Response |
| :--- | :--- |
| **Target global rules file is a symlink (e.g., dotfiles repo)** | Resolve the symlink to its real path, write atomically via a temporary file in the real path's directory and rename over the real path, preserve the symlink itself, and report the real path edited. |
| **Target global rules file has malformed markers** (unpaired start/end, multiple blocks, or end before start) | Refuse to modify that file, print the offending line numbers, continue linking skills and processing other engines, and exit non-zero overall. `status` reports that engine as `malformed`. During `uninstall`, keep `~/.faber/spec/` intact and name the file to fix. |
| **Write fails for one engine's global rules file** (read-only file or permission error) | Report the error for that engine, continue linking skills and processing remaining engines, and exit non-zero overall. During `uninstall`, keep `~/.faber/spec/` intact. |
| **Target global rules file uses CRLF (`\r\n`) line endings** | Detect existing line endings and preserve them when writing or removing the managed block; default to LF (`\n`) when creating a new file. |
| **User selects Cursor only with `--standards-always-on`** | Install `faber-standards` skill normally, skip global always-on block for Cursor, print a clear notice explaining that Cursor global rules are managed in app settings, and exit `0`. |
| **Developer runs `init --link --standards-always-on` and later `status` or `init --link --yes`** | Managed block in the engine's global file acts as the source of truth, so `status` reports `on` and subsequent plain `init --link --yes` preserves the opt-in without requiring `~/.faber/spec/` to be staged. |
| **JavaScript project with only a package manifest** | Select shared JavaScript and Node.js candidates plus universal rules. Apply runtime guidance per target under FR-09. |
| **Monorepo diff touches multiple stacks (e.g., `mobile/` and `api/`)** | Nearest-ancestor manifest resolution loads both matching stack packs alongside `universal.md` and tags each pack with the path prefix(es) it covers; parent-directory manifests above a match are not added. |
| **Stateless project with no database or network calls** | `DATA` and `API` categories are marked `N/A` (advisory) with a one-line reason while applicable categories remain active. |
| **Malformed or unknown row in `## Coding Standard Exceptions`** | Resolver emits a warning naming the offending row or unknown ID and ignores it without aborting resolution. |
| **Standards directory missing across all three lookup paths** | `faber-standards` stops without inventing substitute rules and instructs the user to run `npx @fabersep/spec init`. |

---

## 7. Affected Existing Docs & Tests

When Feature 04 is implemented, the following repository docs and tests must be updated in the same PR:
- `docs/architecture.md`: Update skill count and list to include `faber-standards`, add `standards/` and the resolver utility to the module table, update the CLI flags (`--standards-always-on`, `--no-standards-always-on`) and `status` states (`on`, `off`, `malformed`, `unsupported`), and restate the zero-idle-tokens invariant as "zero idle tokens by default; explicit opt-in adds one managed trigger line."
- `docs/master-prd.md`: Add Feature 04 to the Capability Overview table, update skill count, clarify `NG-02` (standards vs code scaffolds/recipes), and update `KPI-03` to verify zero idle tokens on the default install.
- `CONTRIBUTING.md`: Clarify the "Zero idle tokens" bullet (default-off + explicit managed opt-in) and update the "Versions" bullet so `standards/` frontmatter `version` moves with `package.json`.
- `CHANGELOG.md` & `docs/guide.md`: Document Feature 04 release entry, CLI flags, `standards/` layout, and `## Coding Standard Exceptions` usage.
- `templates/architecture.md`: Add optional `## Coding Standard Exceptions` table block.
- `skills/faber-new-feature/SKILL.md`: Add closing handoff note pointing to `faber-standards` before implementation.
- `package.json` & installer staging: Include `standards` in published files and staged canonical store.
- `tests/`: Keep existing plugin-structure test asserting zero `always_on` rules inside `rules/`, and add automated tests for `standards/` schema, byte cap (`<= 8 KB`), rule count (`35–50`), denylist stack-agnosticism, packaging, deterministic resolver, managed-block lifecycle, symlink/malformed-marker/write-failure handling, `--link`, `--dry-run`, `status`, and partial uninstall.

---

## 8. Open Questions & Dependencies

| ID | Question / Dependency | Resolution / Decision | Status |
| :--- | :--- | :--- | :--- |
| **OQ-01** | Always-on managed block content (`v0.3.x`) | One-line self-guarded trigger (`"If the faber-standards skill is available, load it before writing code."`) | `Resolved` |
| **OQ-02** | Cursor global always-on support (`v0.3.x`) | Explicitly `unsupported` (prints notice, exits `0`; `faber-standards` skill works on demand) | `Resolved` |
| **OQ-03** | Always-on opt-in release timing | Deferred to `v0.3.x` (`P2`); `v0.3.0` ships the zero-idle on-demand path (`standards/`, `faber-standards`, `resolve.mjs`) first while keeping the full `FR-02` contract specified here | `Resolved` |
| **OQ-04** | Initial stack pack(s) in `v0.3.0` | Ship `standards/universal.md` + `standards/stacks/node-typescript.md` pilot pack | `Resolved` |
| **OQ-05** | Always-on opt-in stickiness across `init` re-runs (`v0.3.x`) | Sticky per engine; `--no-standards-always-on` disables explicitly | `Resolved` |
| **OQ-06** | Zero-dependency resolver utility (`skills/faber-standards/resolve.mjs`) | Included in `v0.3.0` (`P0`, zero runtime dependencies, reused by tests, future MCP, and PR review) | `Resolved` |
| **DEP-01** | Downstream consumers: future `faber-pr-review` (planned Feature 03) and future `@fabersep/spec mcp` (`standards_get`) | Both consume `~/.faber/spec/standards/`, `detect:` alternatives, stable Rule IDs, and `## Coding Standard Exceptions` (non-blocking for Feature 04) | `Dependency` |

---

## 9. Review & Approval Record

> One row per event, appended at the end, never rewritten. **Kind:** `discussion`, `waiver` or `approval`. **Scope:** the requirement and scenario IDs covered, an ID-less item by section and first words, or `whole spec`. **Outcome** of a discussion: `done`, `cap`, `budget`, `stalemate`, `stopped` or `error` (only `done` qualifies); a waiver holds the owner's reason, an approval the approver. **Ledger:** a publishable reference, or `private`. Rules: `rules/documentation-rules.md` §6.

| Date | Kind | Scope | Author model | Reviewer model | Outcome | Ledger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-07 | discussion | §2.2, `FR-02` note and first bullet, §5 flowchart (`standards` default-on pin alignment with `06-pins` `FR-11`); `AC-03`, `AC-35` | Gemini 4 Neon (medium) | Claude Opus | done | private |
| 2026-12-07 | approval | items of the 2026-12-07 discussion row | Gemini 4 Neon (medium) | none | Approved by the owner | private |
| 2026-12-13 | waiver | `FR-03` resolution diagnostics and resume, `FR-04` scoped advisory, `FR-05` explicit root and fallback, `AC-36`–`AC-41` | Codex | none | Owner directed direct implementation of the approved draft | private |
| 2026-12-13 | approval | items of the 2026-12-13 waiver row | Codex | none | Approved by the owner | private |
| 2026-12-15 | waiver | `FR-04` directory exception scope matches the directory itself, `AC-42` | Claude Opus 5.5 | none | Owner chose "Waive and approve": bug fix found in the 2026-12-15 live standards check | private |
| 2026-12-15 | approval | items of the 2026-12-15 waiver row | Claude Opus 5.5 | none | Approved by the owner | private |
| 2026-12-16 | discussion | §1 task guidance row, `FR-06`–`FR-08`, §5 implementation branch, `AC-43`–`AC-69` | GPT-6 | Gemini 4 Neon (medium) | done | private |
| 2026-12-16 | approval | items of the preceding 2026-12-16 discussion row | GPT-6 | none | Approved by the owner for implementation | private |
