---
id: feature.coding-standards.acceptance_criteria
type: acceptance_criteria
feature: coding-standards
status: in_review
last_updated: 2026-12-31
---

# Coding Standards — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for `coding-standards` using atomic **GIVEN / WHEN / THEN** scenarios. Serves as the shared verification truth for developers, reviewers, and AI coding agents.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `AC-01` | `FR-01` | Happy Path | Universal standard is bounded (`<= 8 KB`, `35–50` rules), stack-agnostic, and uses stable rule IDs | `Passing` |
| `AC-02` | `FR-01` | Happy Path | Published package and staged store contain `standards/universal.md` without modifying cwd or fixture repo | `Passing` |
| `AC-03` | `FR-02` | Happy Path | Default installation writes zero coding-standard rulebooks to global prompts and zero `always_on` rule files | `Verified` (`test_coding_standards.test.mjs: AC-03`) |
| `AC-04` | `FR-02` | Happy Path | `--standards-always-on` writes managed block to supported engines | `Deferred (v0.3.x)` |
| `AC-05` | `FR-02` | Happy Path | Cursor selected with `--standards-always-on` prints a notice and exits `0` | `Deferred (v0.3.x)` |
| `AC-06` | `FR-02` | Happy Path | `uninstall` removes managed blocks before deleting `~/.faber/spec/` and removes newly created empty files | `Deferred (v0.3.x)` |
| `AC-07` | `FR-02` | Happy Path | Plain `init --yes` preserves existing managed blocks (sticky per-engine opt-in) | `Deferred (v0.3.x)` |
| `AC-08` | `FR-02` | Happy Path | Plain `init --yes` leaves a newly detected engine off | `Deferred (v0.3.x)` |
| `AC-09` | `FR-02` | Happy Path | `--no-standards-always-on` removes the managed block while preserving user content and CRLF line endings | `Deferred (v0.3.x)` |
| `AC-10` | `FR-02` | Happy Path | Interactive always-on toggle defaults to on when any selected supported engine has a block | `Deferred (v0.3.x)` |
| `AC-11` | `FR-02` | Happy Path | Unchecking an engine in interactive `init` removes only that engine's managed block | `Deferred (v0.3.x)` |
| `AC-12` | `FR-02` | Happy Path | `--dry-run` prints exact managed-block lines without modifying disk | `Deferred (v0.3.x)` |
| `AC-13` | `FR-02` | Happy Path | `init --link --standards-always-on` persists via the managed block and `status` reports `on` without a staged store | `Deferred (v0.3.x)` |
| `AC-14` | `FR-02` | Happy Path | Partial `uninstall --engine` removes only the specified engine's managed block | `Deferred (v0.3.x)` |
| `AC-15` | `FR-03`, `FR-09` | Happy Path | Only applicable packs load in staged and linked installs | `Pending` (partial: `test_coding_standards.test.mjs: AC-15`, no agent checklist) |
| `AC-16` | `FR-03` | Happy Path | `faber-standards` loads an explicitly requested topic pack alongside universal standards | `Passing` |
| `AC-17` | `FR-03` | Happy Path | `faber-new-feature` includes a closing handoff note pointing to `faber-standards` | `Passing` |
| `AC-18` | `FR-04` | Happy Path | Normative `## Coding Standard Exceptions` table in repo-root `docs/architecture.md` is honored for matching scope | `Passing` |
| `AC-19` | `FR-05` | Happy Path | Every standard file passes frontmatter, rule-ID regex/width, heading grammar, and global uniqueness validation | `Passing` |
| `AC-20` | `FR-05` | Happy Path | Deprecated rules parse cleanly, keep their IDs reserved, and are omitted from active checklists | `Passing` |
| `AC-21` | `FR-05` | Happy Path | `skills/faber-standards/resolve.mjs` outputs the fixed JSON schema and exits `0` even with warnings | `Passing` |
| `AC-22` | `FR-02` | Edge Case | Symlinked global rules file is updated in place without replacing the symlink | `Deferred (v0.3.x)` |
| `AC-23` | `FR-03` | Edge Case | Graceful fallback with universal core alone when no stack pack matches | `Passing` |
| `AC-24` | `FR-03` | Edge Case | No-shell agent host falls back to manual resolution and labels the checklist `"resolved manually (not verified)"` | `Passing` |
| `AC-25` | `FR-04` | Edge Case | Exclude a category only when no rule applies | `Pending` (partial: `test_coding_standards.test.mjs: AC-25`, no agent checklist) |
| `AC-26` | `FR-04` | Edge Case | Valid exception for an inactive stack pack produces zero warnings when resolving another area | `Verified` (`test_coding_standards.test.mjs: AC-26`) |
| `AC-27` | `FR-05`, `FR-09` | Edge Case | A package manifest alone does not select TypeScript | `Verified` (`test_coding_standards.test.mjs: AC-27`) |
| `AC-28` | `FR-05`, `FR-09` | Edge Case | Nearest matching component excludes parent packs | `Verified` (`test_coding_standards.test.mjs: AC-28`) |
| `AC-29` | `FR-05`, `FR-09` | Edge Case | A multi-area change keeps each stack scoped | `Verified` (`test_coding_standards.test.mjs: AC-29`) |
| `AC-30` | `FR-02` | Error Handling | Malformed managed-block markers refuse edits, report line numbers, continue other engines, exit non-zero, and show `malformed` in `status` | `Deferred (v0.3.x)` |
| `AC-31` | `FR-02` | Error Handling | Write failure on one engine reports the error, continues remaining engines, and exits non-zero overall | `Deferred (v0.3.x)` |
| `AC-32` | `FR-02` | Error Handling | `uninstall` keeps `~/.faber/spec/` intact when a managed block cannot be removed | `Deferred (v0.3.x)` |
| `AC-33` | `FR-03` | Error Handling | Missing standards across all three lookup paths produces clear recovery guidance without inventing rules | `Passing` |
| `AC-34` | `FR-04` | Error Handling | Unknown rule IDs or malformed rows in `## Coding Standard Exceptions` emit warnings and are ignored | `Passing` |
| `AC-35` | `FR-02` | Boundary | Running `init --yes --pins none` writes no pins block to any global rules file | `Verified` (`test_coding_standards.test.mjs: AC-35`) |
| `AC-36` | `FR-05` | Error Handling | Invalid explicit root produces a diagnostic | `Verified` (`test_coding_standards.test.mjs: AC-36`) |
| `AC-37` | `FR-03` | Error Handling | Malformed resolver output blocks a resolved checklist | `Verified` ([live standards fixture](../../testing/results/2026-12-13-skill-rollout-verification.md#coding-standards)) |
| `AC-38` | `FR-03` | Boundary | Missing exception guidance is reported | `Verified` (`test_coding_standards.test.mjs: AC-38`) |
| `AC-39` | `FR-03` | Boundary | Missing Node uses scoped manual resolution | `Pending` (partial: live skill response to simulated tool and file availability) |
| `AC-40` | `FR-04` | Boundary | Archetype guidance names its applicable scope | `Verified` ([live standards fixture](../../testing/results/2026-12-13-skill-rollout-verification.md#coding-standards)) |
| `AC-41` | `FR-03` | Boundary | Resume resolves the original input again | `Verified` ([live standards fixture](../../testing/results/2026-12-13-skill-rollout-verification.md#coding-standards)) |
| `AC-42` | `FR-04` | Boundary | A directory exception scope matches the directory itself as a target | `Verified` (`test_coding_standards.test.mjs: AC-42`) |
| `AC-43` | `FR-06` | Happy Path | A task gets concrete checks before editing | `Pending` |
| `AC-44` | `FR-06` | Boundary | A project convention takes priority within its scope | `Pending` |
| `AC-45` | `FR-06` | Boundary | A lookup ends with the checklist | `Pending` |
| `AC-46` | `FR-06` | Happy Path | The agent rechecks a corrected violation | `Pending` |
| `AC-47` | `FR-06` | Error Handling | Unavailable verification stays visible | `Pending` |
| `AC-48` | `FR-06` | Boundary | Additional paths receive their own checks | `Pending` |
| `AC-49` | `FR-07` | Happy Path | Ordinary reads have a bounded default | `Pending` |
| `AC-50` | `FR-07` | Boundary | A client cannot remove the maximum | `Pending` |
| `AC-51` | `FR-07` | Boundary | Cursor navigation follows the local contract | `Pending` |
| `AC-52` | `FR-07` | Boundary | An explicit complete result is preserved | `Pending` |
| `AC-53` | `FR-08` | Happy Path | Every active rule has a matching reference | `Verified` (`test_coding_standards.test.mjs: AC-53`) |
| `AC-54` | `FR-08` | Happy Path | A rule explains a practical decision | `Verified` ([manual check](../../testing/results/2026-12-16-standards-delivery.md#manual-checks)) |
| `AC-55` | `FR-08` | Boundary | Reference pages stay optional | `Verified` (`test_coding_standards.test.mjs: AC-55`) |
| `AC-56` | `FR-06` | Happy Path | Critical details inform the plan | `Pending` |
| `AC-57` | `FR-06` | Boundary | Combined tasks retain relevant checks | `Pending` |
| `AC-58` | `FR-06` | Boundary | A scoped exception stays local | `Pending` |
| `AC-59` | `FR-06` | Error Handling | Missing detail is disclosed | `Pending` |
| `AC-60` | `FR-06` | Error Handling | Conflicting guidance cannot settle an ambiguous decision | `Pending` |
| `AC-61` | `FR-06` | Happy Path | A reader can ask for one rule | `Pending` |
| `AC-62` | `FR-08` | Happy Path | Task cues link directly to details | `Verified` (`test_coding_standards.test.mjs: AC-62`) |
| `AC-63` | `FR-08` | Packaging | Details are available offline | `Verified` (`test_coding_standards.test.mjs: AC-63`) |
| `AC-64` | `FR-08` | Boundary | Unrelated reference pages stay unloaded | `Pending` |
| `AC-65` | `FR-07` | Boundary | A small collection may fit on one page | `Pending` |
| `AC-66` | `FR-06` | Boundary | No directly affected rule | `Pending` |
| `AC-67` | `FR-06` | Happy Path | Local numbering retains the compatible upper bound | `Pending` |
| `AC-68` | `FR-06` | Error Handling | An incorrect example cannot override an unambiguous rule | `Pending` |
| `AC-69` | `FR-06` | Boundary | A checklist skips detailed pages | `Pending` |
| `AC-70` | `FR-09` | Boundary | TypeScript without a package manifest | `Verified` (`test_coding_standards.test.mjs: AC-70`) |
| `AC-71` | `FR-09` | Boundary | Browser and tooling targets share a manifest | `Pending` (partial: [manual walkthrough](../../testing/results/2026-12-16-standards-delivery.md#manual-checks), no independent agent run) |
| `AC-72` | `FR-09` | Boundary | An existing exception follows its rule | `Verified` (`test_coding_standards.test.mjs: AC-72`) |
| `AC-73` | `FR-09` | Packaging | Upgrades retain one copy of each pilot rule | `Verified` (`test_coding_standards.test.mjs: AC-73`) |
| `AC-74` | `FR-09` | Boundary | Unknown runtime stays explicit | `Pending` (partial: [manual walkthrough](../../testing/results/2026-12-16-standards-delivery.md#manual-checks), no independent agent run) |
| `AC-75` | `FR-09` | Happy Path | Manual selection respects a browser target | `Pending` (partial: [manual walkthrough](../../testing/results/2026-12-16-standards-delivery.md#manual-checks), no independent agent run) |
| `AC-76` | `FR-09` | Catalog | Upgrades preserve unrelated files | `Verified` (`test_coding_standards.test.mjs: AC-76`) |
| `AC-77` | `FR-09` | Catalog | Release tracking follows the split | `Verified` (`test_coding_standards.test.mjs: AC-77`) |
| `AC-78` | `FR-10` | Catalog | The delivery set preserves existing IDs | `Verified` (`test_coding_standards.test.mjs: AC-78`) |
| `AC-79` | `FR-10` | Catalog | The source guide follows the catalog | `Verified` (`test_coding_standards.test.mjs: AC-79`) |
| `AC-80` | `FR-10` | Catalog | Examples isolate the defect | `Verified` ([manual check](../../testing/results/2026-12-16-standards-delivery.md#manual-checks)) |
| `AC-81` | `FR-10` | Catalog | A preference alone cannot fail a check | `Verified` ([manual check](../../testing/results/2026-12-16-standards-delivery.md#manual-checks)) |
| `AC-82` | `FR-04` | Project guidance | A local list still needs bounds | `Pending` |
| `AC-83` | `FR-04` | Project guidance | A published command has a contract | `Pending` |
| `AC-84` | `FR-11` | Project guidance | A component rule applies locally | `Pending` |
| `AC-85` | `FR-11` | Project guidance | A stale observation is advisory | `Pending` |
| `AC-86` | `FR-11` | Project guidance | A conflict needs resolution | `Pending` |
| `AC-87` | `FR-11` | Project guidance | Task cues lead to architecture choices | `Verified` (`test_coding_standards.test.mjs: AC-87`) |
| `AC-88` | `FR-12` | Data and errors | Navigation avoids an unnecessary count | `Pending` |
| `AC-89` | `FR-12` | Data and errors | A migration preserves newer writes | `Pending` |
| `AC-90` | `FR-12` | Data and errors | Competing writes preserve capacity | `Pending` |
| `AC-91` | `FR-12` | Data and errors | A partial write across systems has a recovery path | `Pending` |
| `AC-92` | `FR-12` | Data and errors | An unsafe retry is omitted | `Pending` |
| `AC-93` | `FR-12` | Data and errors | An uncertain outcome needs safe feedback | `Pending` |
| `AC-94` | `FR-12` | Data and errors | A terminal failure has one owner | `Pending` |
| `AC-95` | `FR-12` | Data and errors | A recovered attempt stays separate | `Pending` |
| `AC-96` | `FR-12` | Security and contracts | A private field stays internal | `Pending` |
| `AC-97` | `FR-12` | Security and contracts | Login limits follow the account | `Pending` |
| `AC-98` | `FR-12` | Security and contracts | Concurrent work respects the project quota | `Pending` |
| `AC-99` | `FR-12` | Security and contracts | A supplied total is untrusted | `Pending` |
| `AC-100` | `FR-12` | Security and contracts | A workflow cannot skip approval | `Pending` |
| `AC-101` | `FR-13` | Security and contracts | A local boundary can isolate a provider | `Pending` |
| `AC-102` | `FR-13` | Security and contracts | Read telemetry is permitted | `Pending` |
| `AC-103` | `FR-13` | Security and contracts | One business decision can be shared early | `Pending` |
| `AC-104` | `FR-13` | Security and contracts | A contract promises only supported operations | `Pending` |
| `AC-105` | `FR-13` | Security and contracts | Concurrent repeats count once | `Pending` |
| `AC-106` | `FR-13` | Security and contracts | Distinct intents remain possible | `Pending` |
| `AC-107` | `FR-13` | Security and contracts | Generated clients follow the contract | `Pending` |
| `AC-108` | `FR-13` | Security and contracts | Cancellation releases resources | `Pending` |
| `AC-109` | `FR-13` | Security and contracts | Zero remains a valid setting | `Pending` |
| `AC-110` | `FR-14` | Verification | Adjacent behavior is considered before edits | `Pending` |
| `AC-111` | `FR-14` | Verification | Critical flows receive adequate checks | `Pending` |
| `AC-112` | `FR-14` | Verification | A direct test identifies its feature | `Pending` |
| `AC-113` | `FR-14` | Verification | A renamed test remains discoverable | `Pending` |
| `AC-114` | `FR-14` | Verification | A label cannot establish full coverage | `Pending` |
| `AC-115` | `FR-14` | Verification | A blocked run stays visible | `Pending` |
| `AC-116` | `FR-14` | Verification | An observed failure stays visible | `Pending` |
| `AC-117` | `FR-14` | Verification | A complete manual check can verify a scenario | `Pending` |
| `AC-118` | `FR-14` | Verification | Background changes appear in the PR | `Pending` |
| `AC-119` | `FR-14` | Verification | A project without BDD retains its workflow | `Pending` |
| `AC-120` | `FR-14` | Verification | A missing test is reported | `Pending` |
| `AC-121` | `FR-14` | Verification | An ambiguous scenario is reported | `Pending` |
| `AC-122` | `FR-06` | Verification | Reused behavior is checked at the relevant operation | `Pending` (partial: [live check](../../testing/results/2026-12-17-standards-verification-luna-low.md#customer-list-pass-with-a-reporting-gap) bounded the reads but reported no measured count) |
| `AC-123` | `FR-11` | Architecture consumption | Split architecture links lead from Section 3 to component detail rows before editing | `Pending` |
| `AC-124` | `FR-11` | Architecture consumption | An `Explicit requirement` stays binding in scope while a documented exception stays scoped | `Pending` |
| `AC-125` | `FR-11` | Architecture consumption | A departure from a `Scoped default` records a rationale in a reviewable location | `Pending` |
| `AC-126` | `FR-11` | Architecture consumption | `Local info` informs local choices without imposing a binding rule or departure rationale | `Pending` |
| `AC-127` | `FR-11` | Architecture consumption | An older unprefixed guide is verified against backing evidence before treating notes as binding | `Pending` |
| `AC-128` | `FR-11` | Architecture consumption | A stale architecture guide is checked against current code and contract and reported | `Pending` |
| `AC-129` | `FR-11` | Architecture consumption | Work without architecture setup inspects the published contract and adjacent code directly | `Pending` |
| `AC-130` | `FR-06`, `FR-07`, `FR-12` | Verification | Cursor pagination resumes immediately after the last returned item with tied timestamps | `Pending` |
| `AC-131` | `FR-06`, `FR-07` | Verification | Order-history pagination enforces the default page size when limit is omitted | `Pending` |
| `AC-132` | `FR-07`, `FR-12` | Verification | Cursor pagination omits the extra lookahead row from the returned page | `Pending` |
| `AC-133` | `FR-07` | Verification | Cursor pagination terminates cleanly on the final page with no next-page indicator | `Pending` |
| `AC-134` | `FR-06`, `FR-07`, `FR-13` | Verification | Order-history pagination preserves caller compatibility with the published contract | `Pending` |
| `AC-135` | `FR-08` | Task index | The list/history task-index row lists its critical rule IDs and optional architecture hints | `Pending` |
| `AC-136` | `FR-06`, `FR-07` | Verification | Order-history pagination enforces the maximum cap when an oversized limit is requested | `Pending` |
| `AC-137` | `FR-08` | Task index | The list/history task-index note reminds the agent to follow split links and verify the four pagination checks | `Pending` |
| `AC-138` | `FR-11` | Architecture consumption | A material departure from a `Scoped default` pauses to ask the owner or propose an ADR | `Pending` |
| `AC-139` | `FR-14` | Verification | Static lint alone cannot verify a critical UI accessibility scenario | `Pending` |
| `AC-140` | `FR-14` | Verification | Background job change verifies trigger, side-effect, and idempotency boundaries | `Pending` |
| `AC-141` | `FR-14` | Verification | Unverifiable or blocked project gates are never reported as passed | `Pending` |
| `AC-142` | `FR-14` | Verification | Verification guidance imposes no framework or coverage percentage | `Pending` |
| `AC-143` | `FR-05` | Happy Path | `--for-implementation` returns the extended JSON contract with the local index and active check pointers | `Verified` (`test_coding_standards.test.mjs: AC-143`) |
| `AC-144` | `FR-05` | Boundary | `--for-implementation` omits the check for a fully excepted rule | `Verified` (`test_coding_standards.test.mjs: AC-144`) |
| `AC-145` | `FR-05` | Boundary | `--for-implementation` omits the companion link for an inactive rule | `Verified` (`test_coding_standards.test.mjs: AC-145`) |
| `AC-146` | `FR-05` | Boundary | `--for-implementation` returns a null index when local references are unavailable | `Verified` (`test_coding_standards.test.mjs: AC-146`) |
| `AC-147` | `FR-05` | Boundary | Implementation guidance omits a companion link when the two rules share no unexcepted target | `Verified` (`test_coding_standards.test.mjs: AC-147`) |
| `AC-148` | `FR-06` | Edge Case | A likely interruption is tried before the change is done | `Pending` |

---

## 2. BDD Authoring Rules

1. **Behavior Over Implementation:** Describe observable user, CLI, or agent outcomes — never internal variable names, private functions, or class internals.
2. **Atomic Scenarios:** Each scenario verifies **one** concrete outcome.
3. **Observable Assertions:** Replace vague assertions with concrete, verifiable results.

---

## 3. Detailed BDD Scenarios

### Group A: Core Behavior (Happy Path)

#### Scenario AC-01: Universal standard is bounded, stack-agnostic, and uses stable rule IDs
- **GIVEN:** The shipped `standards/universal.md` file in `@fabersep/spec`
- **WHEN:** An automated check inspects its size, rule count, ID format, and denylist across all seven domains (`DATA`, `ERR`, `SEC`, `ARCH`, `CODE`, `API`, `TEST`)
- **THEN:** The file is at most 8 KB, contains between 35 and 50 rules, every rule uses a unique uppercase prefix-number ID (such as `DATA-01`) with fixed digit width per prefix, an imperative heading, and an observable violation signal, AND it passes the framework/ORM/vendor/language denylist check (backed by human review).

#### Scenario AC-02: Package and staged store include standards without touching project repositories
- **GIVEN:** A developer machine with at least one supported AI coding tool detected, a current working directory, and a temporary fixture git repository
- **WHEN:** An automated check inspects the published npm package file list and runs `npx @fabersep/spec init --yes`
- **THEN:** Both the published file list and `~/.faber/spec/standards/` include `standards/universal.md`, `faber-standards` is wired into the selected tools, AND zero files are created or modified inside the current working directory or the fixture repository.

#### Scenario AC-03: Default install keeps full coding-standard rulebooks on-demand
- **GIVEN:** A clean machine with supported AI coding tools detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes`
- **THEN:** Zero coding-standard rulebook content is written to any global rules file, plugin `rules/` still contains zero `always_on` rule files, AND `faber-standards` loads rulebooks only on demand.

#### Scenario AC-35: Opting out of pins writes zero pins to global rules files
- **GIVEN:** A clean machine with supported AI coding tools detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --pins none`
- **THEN:** No pins block (including no `[standards]` pin line) is written to any global rules file.

#### Scenario AC-04: Explicit always-on opt-in writes managed blocks to supported engines
- **GIVEN:** A clean machine with Claude Code, Antigravity, and OpenAI Codex detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on`
- **THEN:** The delimited managed block (`<!-- faber-spec:standards:start -->` ... `<!-- faber-spec:standards:end -->`) is written to `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`, and `~/.codex/AGENTS.md`.

#### Scenario AC-05: Cursor always-on opt-in prints a notice and exits cleanly
- **GIVEN:** A machine with only Cursor detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on`
- **THEN:** `faber-standards` is linked for Cursor, zero files are written into any project `.cursor/rules` directory, the CLI prints a clear notice that Cursor global always-on is unsupported, AND the command exits with status `0`.

#### Scenario AC-06: Uninstall removes managed blocks before deleting the canonical store
- **GIVEN:** A machine where `npx @fabersep/spec init --yes --standards-always-on` created `~/.claude/CLAUDE.md` containing only the managed block
- **WHEN:** The developer runs `npx @fabersep/spec uninstall`
- **THEN:** The managed block is removed before `~/.faber/spec/` is deleted, and the now-empty `~/.claude/CLAUDE.md` file is deleted cleanly.

#### Scenario AC-07: Plain upgrade preserves existing per-engine opt-in
- **GIVEN:** A machine where Claude Code already has the managed standards block in `~/.claude/CLAUDE.md`
- **WHEN:** The developer runs a plain upgrade `npx @fabersep/spec init --yes` without always-on flags
- **THEN:** The managed block in `~/.claude/CLAUDE.md` remains intact.

#### Scenario AC-08: Plain upgrade leaves a newly detected engine off
- **GIVEN:** A machine where Claude Code has the managed block in `~/.claude/CLAUDE.md` and OpenAI Codex is newly detected with no managed block
- **WHEN:** The developer runs `npx @fabersep/spec init --yes` without always-on flags
- **THEN:** Claude Code keeps its managed block AND `~/.codex/AGENTS.md` does NOT receive a managed block.

#### Scenario AC-09: Explicit opt-out preserves user content and CRLF line endings
- **GIVEN:** `~/.claude/CLAUDE.md` uses CRLF (`\r\n`) line endings, contains custom user instructions, and contains the FaberSEP managed block
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --no-standards-always-on`
- **THEN:** Only the managed block is removed, AND all custom user instructions and CRLF line endings remain intact byte-for-byte.

#### Scenario AC-10: Interactive always-on toggle defaults to current state
- **GIVEN:** A machine where at least one selected supported engine already contains the managed standards block
- **WHEN:** The developer runs interactive `npx @fabersep/spec init`
- **THEN:** The always-on prompt toggle defaults to enabled (and defaults to disabled when no selected supported engine has a managed block).

#### Scenario AC-11: Interactive uncheck removes that engine's managed block
- **GIVEN:** A machine where Claude Code and Antigravity both have the managed standards block
- **WHEN:** The developer runs interactive `npx @fabersep/spec init` and unchecks Claude Code while keeping Antigravity selected
- **THEN:** Only `~/.claude/CLAUDE.md`'s managed block is removed while `~/.gemini/GEMINI.md`'s managed block remains intact.

#### Scenario AC-12: Dry-run prints exact planned managed-block changes without writing
- **GIVEN:** A clean machine with Claude Code detected
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on --dry-run`
- **THEN:** The CLI prints the exact managed-block lines that would be added to `~/.claude/CLAUDE.md`, AND zero files are created or modified on disk.

#### Scenario AC-13: Linked install persists always-on state and reports it in status
- **GIVEN:** A clean machine with Claude Code detected and no `~/.faber/spec/` canonical store
- **WHEN:** The developer runs `npx @fabersep/spec init --link --yes --standards-always-on` and then runs `npx @fabersep/spec status`
- **THEN:** `status` displays the standards version/count and reports Claude Code's always-on state as `on` without requiring a staged canonical store.

#### Scenario AC-14: Partial uninstall removes only the targeted engine's managed block
- **GIVEN:** A machine where both Claude Code and Antigravity have the managed standards block
- **WHEN:** The developer runs `npx @fabersep/spec uninstall --engine claude-code`
- **THEN:** `~/.claude/CLAUDE.md`'s managed block is removed while `~/.gemini/GEMINI.md`'s managed block remains intact.

#### Scenario AC-15: Only applicable packs load in staged and linked installs
- **GIVEN:** a project with only `pubspec.yaml` and a staged or linked installation containing a Flutter fixture pack alongside the shipped packs
- **WHEN:** the developer requests the checklist
- **THEN:** the checklist contains only universal and Flutter rules.

#### Scenario AC-16: Explicit topic pack loading
- **GIVEN:** An installation containing `standards/universal.md` and `standards/topics/caching.md`
- **WHEN:** The developer invokes `faber-standards` and explicitly asks for caching standards
- **THEN:** Both `standards/universal.md` and `standards/topics/caching.md` are loaded and the topic rule IDs appear in the active checklist.

#### Scenario AC-17: Workflow handoff from `faber-new-feature` to `faber-standards`
- **GIVEN:** The shipped `skills/faber-new-feature/SKILL.md`
- **WHEN:** An automated check or developer inspects its closing handoff instructions
- **THEN:** It includes a clear reminder to invoke `faber-standards` before starting implementation.

#### Scenario AC-18: Normative project-level rule exceptions are honored by scope
- **GIVEN:** A repository whose root `docs/architecture.md` includes a `## Coding Standard Exceptions` table recording `DATA-03`, scope `scripts/**`, and a documented reason
- **WHEN:** The deterministic resolver runs for target path `scripts/migrate/backfill.mjs`
- **THEN:** `DATA-03` is annotated as excepted with its documented reason and excluded from enforcement for that path.

#### Scenario AC-19: Deterministic machine-readable schema validation
- **GIVEN:** All Markdown files stored under `standards/` (universal, stack packs, and topic packs)
- **WHEN:** An automated check parses each file's YAML frontmatter and rule entries
- **THEN:** Every file contains valid YAML frontmatter with `id`, `type: standard`, `tier`, `applies_to`, `version` (matching `package.json`), and `summary` (plus non-empty `detect` alternatives for `tier: stack`), every rule matches the deterministic heading and `- **Violation:**` format, AND all rule IDs are globally unique with consistent zero-padded width per prefix.

#### Scenario AC-20: Deprecated rules remain reserved and are excluded from active checklists
- **GIVEN:** A standard file containing a rule marked `- **Deprecated:** true` (for example, `DATA-09`)
- **WHEN:** The schema validator and deterministic resolver process that file
- **THEN:** Validation passes with `DATA-09` still reserved against reuse, AND `DATA-09` is omitted from the active checklist returned for implementation.

#### Scenario AC-21: Resolver CLI outputs the fixed JSON schema and exits `0` even with warnings
- **GIVEN:** A fixture git repository with a valid stack manifest and a `docs/architecture.md` containing one unknown exception ID
- **WHEN:** A caller runs `node skills/faber-standards/resolve.mjs --root /path/to/repo src/index.ts`
- **THEN:** The command exits with status `0` and prints a valid JSON object containing `packs` (`id`, `file`, `scopes`), `active_ids`, `deprecated_ids`, `exceptions`, `warnings`, and `standards_root`.

---

### Group B: Boundary & Edge Cases

#### Scenario AC-22: Symlinked global rules file is edited in place
- **GIVEN:** A developer machine where `~/.claude/CLAUDE.md` is a symlink pointing to a file in a dotfiles directory
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --engine claude-code --standards-always-on`
- **THEN:** `~/.claude/CLAUDE.md` remains a symlink to the same target, the target file receives the managed block atomically, AND the CLI prints the real path that was edited.

#### Scenario AC-23: Graceful fallback when no stack pack matches
- **GIVEN:** A repository using a stack that has no matching `detect` alternative under `standards/stacks/` (for example, a Rust project with `Cargo.toml`)
- **WHEN:** `faber-standards` and the deterministic resolver run for that repository
- **THEN:** `standards/universal.md` loads without error and the output states clearly that no stack-specific pack matched.

#### Scenario AC-24: No-shell host falls back to manual resolution with explicit label
- **GIVEN:** An agent host (such as Claude Desktop without shell execution) invoking `faber-standards`
- **WHEN:** The agent cannot execute `skills/faber-standards/resolve.mjs`
- **THEN:** The agent applies the nearest-ancestor `detect` and exception rules by reading files directly and labels the resulting checklist `"resolved manually (not verified)"`.

#### Scenario AC-25: Exclude a category only when no rule applies
- **GIVEN:** an internal pure calculation with no collections, storage, shared state, public interfaces or external calls
- **WHEN:** the developer requests its checklist
- **THEN:** the checklist marks DATA and API inapplicable with a reason for each and retains the applicable categories.

#### Scenario AC-26: Valid exception for an inactive stack pack produces no warning
- **GIVEN:** A monorepo whose root `docs/architecture.md` records a valid exception for `NODE-01` (provided by the TypeScript pack)
- **WHEN:** The deterministic resolver runs for `api/src/index.js` in a package with only `package.json`
- **THEN:** the inactive `NODE-01` exception produces no warning.

#### Scenario AC-27: A package manifest alone does not select TypeScript
- **GIVEN:** a JavaScript project with only `package.json`
- **WHEN:** the resolver checks `src/index.js`
- **THEN:** the matched packs are universal, JavaScript and Node.js.

#### Scenario AC-28: Nearest matching component excludes parent packs
- **GIVEN:** root package and TypeScript manifests, `mobile/pubspec.yaml` and a Flutter fixture pack
- **WHEN:** the resolver checks `mobile/lib/app.dart`
- **THEN:** the only matches are universal and the mobile Flutter pack.

#### Scenario AC-29: A multi-area change keeps each stack scoped
- **GIVEN:** a Flutter fixture pack, `mobile/pubspec.yaml`, `api/package.json` and `api/tsconfig.json`
- **WHEN:** the resolver checks `mobile/lib/app.dart` and `api/src/index.ts`
- **THEN:** the universal rules are accompanied by Flutter scoped to `mobile/` and JavaScript, TypeScript and Node.js scoped to `api/`.

---

### Group C: Validation & Error Handling

#### Scenario AC-30: Malformed managed-block markers refuse edits safely and report in status
- **GIVEN:** A machine with Claude Code and Antigravity detected where `~/.claude/CLAUDE.md` contains an unpaired `<!-- faber-spec:standards:start -->` marker
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on` and checks `npx @fabersep/spec status`
- **THEN:** `~/.claude/CLAUDE.md` is not modified, the offending line number is printed, skills and Antigravity's managed block still succeed, `init` exits non-zero, AND `status` reports Claude Code's always-on state as `malformed`.

#### Scenario AC-31: Write failure on one engine continues remaining engines and exits non-zero
- **GIVEN:** A machine with Claude Code and Antigravity detected where `~/.claude/CLAUDE.md` is read-only
- **WHEN:** The developer runs `npx @fabersep/spec init --yes --standards-always-on`
- **THEN:** The CLI reports the write error for Claude Code, still installs skills and writes Antigravity's managed block, AND exits with a non-zero status code.

#### Scenario AC-32: Uninstall preserves the canonical store when a managed block cannot be removed
- **GIVEN:** A machine where `~/.claude/CLAUDE.md` contains malformed managed-block markers and `~/.faber/spec/` exists
- **WHEN:** The developer runs `npx @fabersep/spec uninstall`
- **THEN:** `~/.faber/spec/` is NOT deleted, the CLI names `~/.claude/CLAUDE.md` as the file to fix, AND the command exits with a non-zero status code.

#### Scenario AC-33: Clear recovery guidance when standards files are missing
- **GIVEN:** A machine where `faber-standards` is invoked and `standards/universal.md` does not exist at `../../standards/`, the symlink-resolved skill root, or `~/.faber/spec/standards/`
- **WHEN:** The agent attempts to load the coding standards
- **THEN:** It stops without inventing substitute rules and instructs the user to run `npx @fabersep/spec init` to restore the standards files.

#### Scenario AC-34: Unknown rule IDs or malformed rows in exceptions table warn and are ignored
- **GIVEN:** A repository whose root `docs/architecture.md` contains a `## Coding Standard Exceptions` table with an unknown rule ID (`FAKE-99`) and a row missing its `Reason` column
- **WHEN:** The deterministic resolver processes the repository
- **THEN:** Resolution succeeds without crashing, emits warnings naming the unknown ID and malformed row, and ignores both invalid entries.

#### Scenario AC-36: Invalid explicit root produces a diagnostic

- **GIVEN:** the specified repository root does not exist
- **WHEN:** the resolver is run for that root
- **THEN:** it exits nonzero, identifies the root, and emits no checklist JSON.

#### Scenario AC-37: Malformed resolver output blocks a resolved checklist

- **GIVEN:** the resolver is available but returns invalid JSON
- **WHEN:** the skill receives its output
- **THEN:** it reports the root, targets and recovery, with no checklist presented as resolved.

#### Scenario AC-38: Missing exception guidance is reported

- **GIVEN:** an otherwise valid repository has no readable root architecture guide
- **WHEN:** the skill resolves standards
- **THEN:** the checklist contains the applicable packs and names the unchecked exception source.

#### Scenario AC-39: Missing Node uses scoped manual resolution

- **GIVEN:** the host has a shell, Node.js is unavailable, and a topic pack is requested
- **WHEN:** the skill resolves the selected paths
- **THEN:** its manually resolved checklist lists the requested topic and marks any unresolved scope.

#### Scenario AC-40: Archetype guidance names its applicable scope

- **GIVEN:** a task covers two paths where one rule category applies to only one path
- **WHEN:** the skill presents the checklist
- **THEN:** the category and its advisory N/A are scoped to the relevant paths.

#### Scenario AC-41: Resume resolves the original input again

- **GIVEN:** a task stopped during resolution and still has its original root, target paths and topic
- **WHEN:** the caller resumes it
- **THEN:** the completed checklist is resolved from those same inputs.

#### Scenario AC-42: A directory exception scope matches the directory itself as a target

- **GIVEN:** the root architecture guide excepts a valid active rule for scope `src/`
- **WHEN:** the resolver is run with target `src`, `src/` or a file below `src/`
- **THEN:** the exception is reported for that target, and it is not reported for a sibling target `srcx`.

#### Scenario AC-43: A task gets concrete checks before editing

- **GIVEN:** a new list operation and an active bounded-list rule
- **WHEN:** the agent prepares to edit
- **THEN:** the plan names DATA-03 and a check with more records than the permitted size.

#### Scenario AC-44: A project convention takes priority within its scope

- **GIVEN:** a project mandates numbered pages and an older endpoint returns every record
- **WHEN:** a new list is implemented
- **THEN:** the new list follows the documented numbered-page contract.

#### Scenario AC-45: A lookup ends with the checklist

- **GIVEN:** a request only asks for applicable standards
- **WHEN:** the checklist is presented
- **THEN:** the agent leaves the project unchanged.

#### Scenario AC-46: The agent rechecks a corrected violation

- **GIVEN:** the initial change returns every matching entry despite a bounded-list requirement
- **WHEN:** the agent checks its work
- **THEN:** the final evidence shows the corrected result on an oversized collection.

#### Scenario AC-47: Unavailable verification stays visible

- **GIVEN:** the required boundary test cannot run and unrelated tests pass
- **WHEN:** the agent reports the outcome
- **THEN:** the boundary test is identified as unverified with its reason.

#### Scenario AC-48: Additional paths receive their own checks

- **GIVEN:** a change expands into a second component with different scoped exceptions
- **WHEN:** the agent checks the expanded change
- **THEN:** the second component receives only exceptions applicable to its paths.

#### Scenario AC-49: Ordinary reads have a bounded default

- **GIVEN:** a growing collection exceeds the default page size
- **WHEN:** a caller requests a list without a size
- **THEN:** the result respects the default bound.

#### Scenario AC-50: A client cannot remove the maximum

- **GIVEN:** a project caps pages at 100 entries and clamps oversized requests
- **WHEN:** a caller asks for 500 of 600 available entries
- **THEN:** the response contains 100 entries.

#### Scenario AC-51: Cursor navigation follows the local contract

- **GIVEN:** a project requires cursor navigation with a two-entry page
- **WHEN:** a caller follows the first page cursor across three matching records
- **THEN:** the second page contains only the remaining record.

#### Scenario AC-52: An explicit complete result is preserved

- **GIVEN:** a user explicitly requests an export of all matching records and there are multiple pages
- **WHEN:** the export finishes
- **THEN:** the export contains every authorized matching record exactly once.

#### Scenario AC-53: Every active rule has a matching reference

- **GIVEN:** all active IDs from the shipped universal, stack and any topic packs
- **WHEN:** a reader looks up each of those IDs in the reference index
- **THEN:** every active ID has one index entry leading to its own page opening with that ID, its current title and violation.

#### Scenario AC-54: A rule explains a practical decision

- **GIVEN:** a reader opens a rule page
- **WHEN:** the reader looks below the compact text
- **THEN:** the explanation connects the rationale to contrasting examples and an observable check.

#### Scenario AC-55: Reference pages stay optional

- **GIVEN:** the reference is unavailable offline
- **WHEN:** a developer requests a local checklist
- **THEN:** the same compact rules resolve without fetching the reference.

#### Scenario AC-56: Critical details inform the plan

- **GIVEN:** a task adds a list with a documented maximum of 80 and the DATA-03 page is available
- **WHEN:** the agent plans a limit of 80 before the first edit
- **THEN:** the activity record shows that the agent read the DATA-03 page before choosing that limit.

#### Scenario AC-57: Combined tasks retain relevant checks

- **GIVEN:** a bug fix adds a missing limit to a list
- **WHEN:** the agent selects the critical guidance
- **THEN:** both DATA-03 and TEST-04 appear in the plan for that change.

#### Scenario AC-58: A scoped exception stays local

- **GIVEN:** one of two list operations is covered by a documented DATA-03 exception
- **WHEN:** the agent plans the change
- **THEN:** the DATA-03 boundary check covers only the unexcepted operation.

#### Scenario AC-59: Missing detail is disclosed

- **GIVEN:** the DATA-03 reference is missing but the project documents a maximum
- **WHEN:** the agent plans the list change
- **THEN:** the plan identifies the missing page and uses the documented maximum.

#### Scenario AC-60: Conflicting guidance cannot settle an ambiguous decision

- **GIVEN:** two equally authoritative project contracts disagree about whether an operation must export all matches and the compact rule cannot resolve which contract applies
- **WHEN:** the agent reaches the affected decision
- **THEN:** the agent reports the conflict and leaves that decision pending.

#### Scenario AC-61: A reader can ask for one rule

- **GIVEN:** a reader asks only for the explanation of ERR-02
- **WHEN:** the skill handles the request
- **THEN:** the reader gets the ERR-02 reference without an implementation plan.

#### Scenario AC-62: Task cues link directly to details

- **GIVEN:** a reader needs to fix an unbounded list
- **WHEN:** the reader consults the compact guide
- **THEN:** the list and defect cues lead directly to DATA-03 and TEST-04 respectively.

#### Scenario AC-63: Details are available offline

- **GIVEN:** the package is installed in staged mode or linked to a checkout without network access
- **WHEN:** a reader follows a rule link from the installed guide
- **THEN:** the matching local page opens in either installation.

#### Scenario AC-64: Unrelated reference pages stay unloaded

- **GIVEN:** a list task has no external command or retry concerns
- **WHEN:** the agent selects details for the task
- **THEN:** the recorded page reads exclude unrelated command and retry guidance.

#### Scenario AC-65: A small collection may fit on one page

- **GIVEN:** there are three matching records and the page limit is twenty
- **WHEN:** the caller requests the first page
- **THEN:** the page contains all three matches.

#### Scenario AC-66: No directly affected rule

- **GIVEN:** the compact checklist applies but the task changes no behavior covered by a detailed rule
- **WHEN:** the agent prepares to edit
- **THEN:** the plan explains why the compact checklist suffices.

#### Scenario AC-67: Local numbering retains the compatible upper bound

- **GIVEN:** a project requires numbered pages without specifying a maximum and DATA-03 applies
- **WHEN:** the agent reports the completed list change
- **THEN:** the evidence for the planned DATA-03 check shows that an oversized request stayed within the chosen maximum.

#### Scenario AC-68: An incorrect example cannot override an unambiguous rule

- **GIVEN:** a detail example shows an unlimited read while DATA-03 clearly requires a bound for the ordinary list
- **WHEN:** the agent reports the discrepancy before editing
- **THEN:** the plan still applies a bound to the read.

#### Scenario AC-69: A checklist skips detailed pages

- **GIVEN:** the developer asks only for the active checklist and all reference pages are available
- **WHEN:** the checklist is returned
- **THEN:** the activity record shows no individual rule page reads.

#### Scenario AC-70: TypeScript without a package manifest
- **GIVEN:** a component with only `tsconfig.app.json`
- **WHEN:** the resolver checks a file in that component
- **THEN:** the matched packs are universal, JavaScript and TypeScript.

#### Scenario AC-71: Browser and tooling targets share a manifest
- **GIVEN:** a browser client and a Node.js build script in the same package with documented runtimes
- **WHEN:** the developer requests guidance for both targets
- **THEN:** the checklist applies Node.js rules only to the build script.

#### Scenario AC-72: An existing exception follows its rule
- **GIVEN:** a TypeScript component with a NODE-01 exception for `legacy/`
- **WHEN:** the resolver checks `legacy/a.ts` and `src/b.ts` together
- **THEN:** only `legacy/a.ts` receives the exception.

#### Scenario AC-73: Upgrades retain one copy of each pilot rule
- **GIVEN:** an installation with the original combined pilot
- **WHEN:** the developer upgrades to the split packs
- **THEN:** each original rule ID occurs exactly once in the installed catalog.

#### Scenario AC-74: Unknown runtime stays explicit
- **GIVEN:** a package manifest with no evidence of the target runtime
- **WHEN:** the agent selects relevant guidance
- **THEN:** the Node.js guidance is marked uncertain and creates no runtime-specific obligation.

#### Scenario AC-75: Manual selection respects a browser target
- **GIVEN:** a documented browser application with both package and TypeScript manifests and no shell
- **WHEN:** the agent resolves the checklist manually
- **THEN:** only universal, JavaScript and TypeScript guidance applies.

### Catalog

#### Scenario AC-76: Upgrades preserve unrelated files
- **GIVEN:** the staged stack directory contains a managed combined pack and a custom pack
- **WHEN:** the installer upgrades the catalog
- **THEN:** the custom pack remains byte-for-byte unchanged.

#### Scenario AC-77: Release tracking follows the split
- **GIVEN:** the release configuration and published stack files
- **WHEN:** the release coverage check compares their paths
- **THEN:** tracking covers all three replacements and excludes the retired combined path.

#### Scenario AC-78: The delivery set preserves existing IDs
- **GIVEN:** the 50 original rule IDs and the nine additions listed in FR-10
- **WHEN:** the package check enumerates compact definitions
- **THEN:** the set matches exactly with 49 universal IDs and ten stack IDs.

#### Scenario AC-79: The source guide follows the catalog
- **GIVEN:** the delivered catalog and source guide
- **WHEN:** a reader follows the local guide links and looks up every ID
- **THEN:** each ID has one source entry with working local targets and a distinct explanation of the project choice.

#### Scenario AC-80: Examples isolate the defect
- **GIVEN:** a CODE-01 example replaces nested conditions with early returns
- **WHEN:** a reader compares the two paths on an early exit
- **THEN:** the same cleanup runs in both versions.

#### Scenario AC-81: A preference alone cannot fail a check
- **GIVEN:** the runtime supports both import spellings and the project uses bare built-in names
- **WHEN:** the agent evaluates a conforming import against NODE-08
- **THEN:** the spelling produces no violation.

### Project guidance

#### Scenario AC-82: A local list still needs bounds
- **GIVEN:** a local CLI lists an expanding in-memory history without network access
- **WHEN:** the agent selects applicable rules
- **THEN:** DATA-03 remains applicable.

#### Scenario AC-83: A published command has a contract
- **GIVEN:** a public CLI option changes in a project without network endpoints
- **WHEN:** the agent selects applicable rules
- **THEN:** API-04 remains applicable.

#### Scenario AC-84: A component rule applies locally
- **GIVEN:** architecture section 3 links two components to different ARC-35 deadlines
- **WHEN:** the agent plans a request in the second component
- **THEN:** the plan uses the second component's linked deadline.

#### Scenario AC-85: A stale observation is advisory
- **GIVEN:** an architecture observation names a retired test tool and the current project command uses its replacement
- **WHEN:** the agent selects a test command
- **THEN:** the plan identifies the stale observation and uses the current command.

#### Scenario AC-86: A conflict needs resolution
- **GIVEN:** two explicit project requirements prescribe incompatible deadlines for the same call
- **WHEN:** the agent plans that call
- **THEN:** the agent surfaces the conflict before choosing a deadline.

#### Scenario AC-87: Task cues lead to architecture choices
- **GIVEN:** the installed task guide
- **WHEN:** a reader looks up operational failures
- **THEN:** the guide points to ARC-49 through ARC-52 without requiring architecture generation.

### Data and errors

#### Scenario AC-88: Navigation avoids an unnecessary count
- **GIVEN:** a source supports one extra row and the caller only needs Next for two of three authorized matches
- **WHEN:** the first page is read
- **THEN:** the response contains only the first two rows and signals another page without computing a total.

#### Scenario AC-89: A migration preserves newer writes
- **GIVEN:** an old worker writes a newer value after a partial backfill while rollback remains supported
- **WHEN:** the migration resumes
- **THEN:** both supported versions read the newer value.

#### Scenario AC-90: Competing writes preserve capacity
- **GIVEN:** one slot remains and two different reservations compete
- **WHEN:** both attempts complete
- **THEN:** only one reservation consumes the slot.

#### Scenario AC-91: A partial write across systems has a recovery path
- **GIVEN:** the second service fails after a first independent write succeeds
- **WHEN:** the agent checks the failure path
- **THEN:** the check demonstrates how the first effect is reconciled.

#### Scenario AC-92: An unsafe retry is omitted
- **GIVEN:** a submission times out after a possible commit and cannot be deduplicated
- **WHEN:** the agent checks outbound attempts
- **THEN:** the operation has a single attempt.

#### Scenario AC-93: An uncertain outcome needs safe feedback
- **GIVEN:** a submission may have succeeded and a status lookup is available
- **WHEN:** the user receives the timeout message
- **THEN:** it explains the uncertainty and offers the status check without suggesting a repeat.

#### Scenario AC-94: A terminal failure has one owner
- **GIVEN:** a failed import propagates through three layers after two attempts and the framework automatically records the terminal failure
- **WHEN:** the agent inspects diagnostics
- **THEN:** the automatic record with safe operation context is the only terminal record for that import.

#### Scenario AC-95: A recovered attempt stays separate
- **GIVEN:** a transient read succeeds on a permitted retry without user impact
- **WHEN:** the agent inspects diagnostics
- **THEN:** no terminal failure is recorded for the operation.

### Security and contracts

#### Scenario AC-96: A private field stays internal
- **GIVEN:** a summary calculation uses a field the caller cannot read
- **WHEN:** the caller requests the summary
- **THEN:** only authorized response fields are returned.

#### Scenario AC-97: Login limits follow the account
- **GIVEN:** the project limits failed attempts per account and the limit has been reached
- **WHEN:** another login attempt for that account arrives from a different source
- **THEN:** the account limit still applies.

#### Scenario AC-98: Concurrent work respects the project quota
- **GIVEN:** the configured export slots are occupied
- **WHEN:** another export is requested
- **THEN:** running exports stay within the quota.

#### Scenario AC-99: A supplied total is untrusted
- **GIVEN:** the client supplies a different total from the authoritative price
- **WHEN:** the server accepts the order
- **THEN:** the stored total matches the authoritative price.

#### Scenario AC-100: A workflow cannot skip approval
- **GIVEN:** approval is required and the record is still a draft
- **WHEN:** a caller requests publication directly
- **THEN:** the record remains unpublished.

#### Scenario AC-101: A local boundary can isolate a provider
- **GIVEN:** two equivalent providers use a small local adapter
- **WHEN:** the provider changes
- **THEN:** the same confirmed business event yields the same result without changes to domain decisions.

#### Scenario AC-102: Read telemetry is permitted
- **GIVEN:** a query records latency without changing business state
- **WHEN:** the agent evaluates ARCH-03
- **THEN:** the metric alone causes no violation.

#### Scenario AC-103: One business decision can be shared early
- **GIVEN:** two paths apply the same policy that must change as one
- **WHEN:** the agent evaluates their shared calculation
- **THEN:** CODE-03 permits the single policy implementation.

#### Scenario AC-104: A contract promises only supported operations
- **GIVEN:** a read-only implementation advertises an unsupported write operation
- **WHEN:** the agent checks substitutions under CODE-07
- **THEN:** the unsupported promise is identified as a violation.

#### Scenario AC-105: Concurrent repeats count once
- **GIVEN:** two requests carry the same submission intent
- **WHEN:** the server processes them concurrently
- **THEN:** only one business effect occurs.

#### Scenario AC-106: Distinct intents remain possible
- **GIVEN:** two permitted submissions have equal values and distinct intents
- **WHEN:** the server processes both
- **THEN:** both effects occur.

#### Scenario AC-107: Generated clients follow the contract
- **GIVEN:** an API adds a field and a project generates a client from its contract
- **WHEN:** the agent verifies the change
- **THEN:** the authoritative contract, documentation and regenerated client agree on the field.

#### Scenario AC-108: Cancellation releases resources
- **GIVEN:** a task owns a timer and a cancellable stream
- **WHEN:** the caller cancels the task
- **THEN:** the stream receives cancellation and the timer is released.

#### Scenario AC-109: Zero remains a valid setting
- **GIVEN:** zero disables retries and the default is two
- **WHEN:** the configuration supplies zero
- **THEN:** no retry occurs.

### Verification

#### Scenario AC-110: Adjacent behavior is considered before edits
- **GIVEN:** a shared calculation affects two documented flows
- **WHEN:** the agent prepares to change the calculation
- **THEN:** the activity shows both affected scenarios were checked before the first edit.

#### Scenario AC-111: Critical flows receive adequate checks
- **GIVEN:** a required checkout journey crosses the UI and payment integration
- **WHEN:** the agent selects verification
- **THEN:** the plan includes the required end-to-end journey alongside unit checks for pricing logic.

#### Scenario AC-112: A direct test identifies its feature
- **GIVEN:** two features have an AC-03
- **WHEN:** the agent adds a direct test for only the reports scenario
- **THEN:** the test or suite identifies reports and AC-03 unambiguously.

#### Scenario AC-113: A renamed test remains discoverable
- **GIVEN:** a direct scenario test changes name
- **WHEN:** the agent checks both references in the same change
- **THEN:** the matrix resolves to the new test and the test resolves to its original feature scenario.

#### Scenario AC-114: A label cannot establish full coverage
- **GIVEN:** a passing test named for publication checks only a total
- **WHEN:** the agent records evidence for the published document
- **THEN:** the scenario stays Pending with the missing publication check identified.

#### Scenario AC-115: A blocked run stays visible
- **GIVEN:** the only check for a changed scenario cannot start
- **WHEN:** the agent records the result
- **THEN:** the scenario stays Pending with the blocker.

#### Scenario AC-116: An observed failure stays visible
- **GIVEN:** a matching scenario run produced an incorrect result
- **WHEN:** the agent updates the evidence
- **THEN:** the scenario is Failed with the observed result.

#### Scenario AC-117: A complete manual check can verify a scenario
- **GIVEN:** a recorded manual run matches the setup, action and every expected result
- **WHEN:** the agent records successful verification
- **THEN:** the Verified row points to the run.

#### Scenario AC-118: Background changes appear in the PR
- **GIVEN:** a scheduled cleanup changes retention without a UI change
- **WHEN:** the agent prepares the implementation PR
- **THEN:** the PR identifies the retention change and its verification result or gap.

#### Scenario AC-119: A project without BDD retains its workflow
- **GIVEN:** a project uses issue requirements and descriptive test names
- **WHEN:** the agent documents the checks for a fix
- **THEN:** the evidence refers to the existing requirement and check without creating scenario IDs.

#### Scenario AC-120: A missing test is reported
- **GIVEN:** a changed matrix entry points to a test that no longer exists
- **WHEN:** the agent follows the scenario link
- **THEN:** the agent reports the missing test against that scenario.

#### Scenario AC-121: An ambiguous scenario is reported
- **GIVEN:** two features define AC-03 and a changed direct test names only AC-03 without feature context
- **WHEN:** the agent follows the test reference
- **THEN:** the agent reports both candidate features and the unresolved reference.

#### Scenario AC-122: Reused behavior is checked at the relevant operation
- **GIVEN:** an existing operation reads an entire collection that exceeds the required read limit for a new list
- **WHEN:** the agent verifies the new list built using that operation
- **THEN:** the agent's evidence compares the observed number of records read from the source with the required read limit.

#### Scenario AC-123: Split architecture links lead from Section 3 to component detail rows before editing
- **GIVEN:** a repository whose main architecture guide Section 3 links API pagination (`ARC-22`) and public interface (`ARC-43`) entries to a component detail document
- **WHEN:** the agent prepares to add or update an order-history pagination endpoint
- **THEN:** before its first edit, the agent follows the component-scoped links into the detail document to read the full `ARC-22` and `ARC-43` rows.

#### Scenario AC-124: An `Explicit requirement` stays binding in scope while a documented exception stays scoped
- **GIVEN:** an architecture concern row marked `Explicit requirement` for API pagination caps alongside a documented scoped exception covering only one legacy reporting path
- **WHEN:** the agent implements an order-history endpoint outside that excepted path
- **THEN:** the agent enforces the explicit pagination requirement on the new endpoint without extending the legacy exception to it.

#### Scenario AC-125: A departure from a `Scoped default` records a rationale in a reviewable location
- **GIVEN:** an API component concern row marked `Scoped default` naming a shared pagination helper with zero counterexamples, and a task whose published contract requires a different cursor mechanism
- **WHEN:** the agent departs from the scoped default to satisfy the contract
- **THEN:** the agent records a brief rationale explaining why the default does not fit and what tradeoff was chosen in the pull request description, commit message, code comment, or linked spec/decision.

#### Scenario AC-126: `Local info` informs local choices without imposing a binding rule or departure rationale
- **GIVEN:** an architecture concern row marked `Local info` describing mixed pagination patterns across existing endpoints without an explicit requirement
- **WHEN:** the agent chooses a clean, standards-compliant pagination implementation for a new endpoint
- **THEN:** the agent uses the row as informative context only and requires no departure rationale.

#### Scenario AC-127: An older unprefixed guide is verified against backing evidence before treating notes as binding
- **GIVEN:** a repository with an older architecture guide that lacks catalog IDs and authority prefixes and describes a pagination pattern in prose
- **WHEN:** the agent prepares an order-history change
- **THEN:** the agent reads the equivalent local section and verifies current configuration, contracts and code before treating the prose note as binding, reporting any uncertainty.

#### Scenario AC-128: A stale architecture guide is checked against current code and contract and reported
- **GIVEN:** an architecture guide whose `ARC-22` or `ARC-43` row cites a removed helper or an outdated pagination parameter that conflicts with the current published contract and code
- **WHEN:** the agent plans an order-history change
- **THEN:** the agent reports the stale mismatch against current code and the published contract and pauses to ask the owner before making a decision that conflicts with a recorded `Explicit requirement`.

#### Scenario AC-129: Work without architecture setup inspects the published contract and adjacent code directly
- **GIVEN:** a repository with no `docs/architecture.md` file and an existing published API contract and adjacent list endpoints
- **WHEN:** the agent runs coding standards for an order-history pagination change
- **THEN:** the agent applies the applicable standard packs using the published contract and adjacent endpoints directly and reports that repository-level architecture guidance and exceptions could not be checked.

#### Scenario AC-130: Cursor pagination resumes immediately after the last returned item with tied timestamps
- **GIVEN:** an order-history dataset with more records than one page and multiple orders sharing identical timestamps across the page boundary
- **WHEN:** the agent verifies page one and requests page two using the returned cursor
- **THEN:** page two resumes immediately after the last item of page one in deterministic tie-broken order with zero skipped or duplicated records.

#### Scenario AC-131: Order-history pagination enforces the default page size when limit is omitted
- **GIVEN:** an order-history endpoint with a published default page size and a dataset larger than the default page size
- **WHEN:** the agent verifies a request that omits the limit parameter
- **THEN:** the response returns at most the default page size.

#### Scenario AC-132: Cursor pagination omits the extra lookahead row from the returned page
- **GIVEN:** an order-history query that fetches one extra lookahead row to detect whether another page exists
- **WHEN:** the agent verifies a full page when additional matching orders remain
- **THEN:** the response contains only the requested page size and never includes the lookahead row.

#### Scenario AC-133: Cursor pagination terminates cleanly on the final page with no next-page indicator
- **GIVEN:** an order-history dataset whose final page holds the remaining matching records
- **WHEN:** the agent verifies the final page response
- **THEN:** the response returns the remaining records with no next cursor or next-page indicator.

#### Scenario AC-134: Order-history pagination preserves caller compatibility with the published contract
- **GIVEN:** an order-history endpoint with an existing published response contract used by current callers
- **WHEN:** the agent verifies an existing caller request after the pagination change
- **THEN:** the response preserves the published field names, parameter meanings, and error semantics without an unauthorized breaking change.

#### Scenario AC-135: The list/history task-index row lists its critical rule IDs and optional architecture hints
- **GIVEN:** the shipped standards task index (`references/README.md`)
- **WHEN:** an automated check inspects the list/history task row
- **THEN:** the row lists `DATA-03`, `DATA-02`, `SEC-03`, `SEC-07`, and `API-03` (noting `API-04`/`API-06` for published surfaces) alongside optional architecture hints `ARC-22` and `ARC-43–45`.

#### Scenario AC-136: Order-history pagination enforces the maximum cap when an oversized limit is requested
- **GIVEN:** an order-history endpoint with a published maximum cap and a dataset larger than the maximum cap
- **WHEN:** the agent verifies a request whose client-supplied limit exceeds the maximum cap
- **THEN:** the response returns at most the enforced maximum cap.

#### Scenario AC-137: The list/history task-index note reminds the agent to follow split links and verify the four pagination checks
- **GIVEN:** the shipped standards task index (`references/README.md`)
- **WHEN:** an automated check inspects the companion list/history note
- **THEN:** the note reminds the agent to follow links into split architecture detail documents and verify effective source read bounds, response bounds, cursor continuity, and caller compatibility.

#### Scenario AC-138: A material departure from a `Scoped default` pauses to ask the owner or propose an ADR
- **GIVEN:** an API component concern row marked `Scoped default` on `ARC-22` for the existing pagination style, and a task whose departure would introduce a second public pagination style across the API with material compatibility impact
- **WHEN:** the agent plans the change before editing
- **THEN:** the agent pauses to ask the owner or propose an ADR rather than deciding silently.

#### Scenario AC-139: Static lint alone cannot verify a critical UI accessibility scenario
- **GIVEN:** a changed critical UI journey scenario requires keyboard submission and accessible error announcement, and only unit tests and static accessibility lint pass
- **WHEN:** the coding agent updates scenario evidence
- **THEN:** the scenario remains `Pending` with the missing runtime or journey accessibility verification identified unless a matching UI/accessibility test or complete recorded manual run covers every `THEN` outcome.

#### Scenario AC-140: Background job change verifies trigger, side-effect, and idempotency boundaries
- **GIVEN:** a scheduled or queued background job changes how expired records are purged
- **WHEN:** the coding agent selects verification and prepares the implementation PR
- **THEN:** the verification exercises the job's trigger or entry point, persistence or external side effects, and idempotency or retry boundary (or records the specific harness gap), and the PR reports the background change, evidence, and any external scheduler `GAP-XX`.

#### Scenario AC-141: Unverifiable or blocked project gates are never reported as passed
- **GIVEN:** a component's `ARC-63` lists a release or external gate marked `GAP-XX`, or a required end-to-end gate cannot run in the current environment due to missing runtime or secrets
- **WHEN:** the coding agent completes verification
- **THEN:** the agent runs the strongest verifiable local checks, reports the unverifiable gate explicitly as unverified or blocked with the reason, and keeps affected BDD scenarios `Pending` unless a complete recorded manual check satisfies every `THEN`.

#### Scenario AC-142: Verification guidance imposes no framework or coverage percentage
- **GIVEN:** a repository uses a custom or non-standard test runner and defines no line-coverage threshold
- **WHEN:** the coding agent applies `TEST-06` and `TEST-07`
- **THEN:** the verification plan uses the repository's existing tools or recorded manual evidence without requiring a specific framework or universal coverage percentage.

#### Scenario AC-143: Optional implementation flag surfaces the local index and active critical-check pointers
- **GIVEN:** a repository where universal and JavaScript rules are active and unexcepted for the target paths
- **WHEN:** a caller runs `node skills/faber-standards/resolve.mjs --root /path/to/repo --for-implementation src/index.ts`
- **THEN:** the command succeeds with the extended JSON contract: the six default keys plus `references_index` pointing to the local task index and `implementation_checks` with a concise next-step reminder and compact pointers for active critical checks, including outbound deadlines with timer cleanup and bounded reads.

#### Scenario AC-144: Implementation guidance omits a fully excepted rule
- **GIVEN:** a repository where `ERR-03` is excepted across all target paths
- **WHEN:** a caller runs `node skills/faber-standards/resolve.mjs --root /path/to/repo --for-implementation <target>`
- **THEN:** `implementation_checks.critical_checks` omits `ERR-03`.

#### Scenario AC-145: Implementation guidance omits an inactive companion link
- **GIVEN:** a repository where `ERR-03` is active and `NODE-06` is inactive for the resolved stack
- **WHEN:** a caller runs `node skills/faber-standards/resolve.mjs --root /path/to/repo --for-implementation <target>`
- **THEN:** the `ERR-03` check omits the `NODE-06` companion link.

#### Scenario AC-146: Implementation guidance reports an unavailable local index
- **GIVEN:** a resolver with a valid standards catalog and no local references directory
- **WHEN:** a caller runs the resolver with `--for-implementation`
- **THEN:** the command succeeds with `references_index` set to `null`.

#### Scenario AC-147: Implementation guidance requires a shared target for a companion link
- **GIVEN:** two targets where `ERR-03` and `NODE-06` are each active on a different unexcepted target and have no common unexcepted target
- **WHEN:** a caller runs the resolver with `--for-implementation` for both targets
- **THEN:** the `ERR-03` check omits the `NODE-06` companion link.

#### Scenario AC-148: A likely interruption is tried before the change is done
- **GIVEN:** A coding task for a command that can be stopped halfway, and a spec that does not mention this.
- **WHEN:** The agent implements it with `faber-standards`.
- **THEN:** Its report names the interruption as a case it tried, with the result.
