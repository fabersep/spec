---
id: feature.cli-installer-and-cross-model-discuss.acceptance_criteria
type: acceptance_criteria
feature: cli-installer-and-cross-model-discuss
status: in_review
last_updated: 2026-12-15
---

# Multi-Agent CLI Installer & Cross-Model Discuss — Acceptance Criteria (BDD)

> **Purpose:** Atomic **GIVEN / WHEN / THEN** verification contract for `02-cli-installer-and-cross-model-discuss`.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `AC-01` | `FR-01` | Auto-Detection | Installer detects present AI coding tool directories and marks missing ones as not detected | `Verified` |
| `AC-02` | `FR-01` | Dry Run | Running `init --dry-run` reports planned changes without creating files on disk | `Verified` |
| `AC-03` | `FR-02` | Multi-Agent Wiring | Running `init` stages `~/.faber/spec/` and wires plugin and per-skill targets cleanly | `Verified` |
| `AC-04` | `FR-02` | Backup Safety | An unmanaged existing directory at a target path is backed up before linking | `Verified` |
| `AC-05` | `FR-02` | Cross-Agent Skill Paths | Every `faber-*` skill provides both relative and `~/.faber/spec/` fallback paths | `Verified` |
| `AC-06` | `FR-03` | Status & Uninstall | `status` reports installed tools and `uninstall` removes managed links and canonical store cleanly | `Verified` |
| `AC-07` | `FR-04` | Read-Only Reviewer | `faber-discuss` builds strictly read-only commands for both `agy` and `claude` CLIs | `Verified` |
| `AC-08` | `FR-04` | Test Model Guard | Passing `--test` enforces only the cheapest test models and rejects expensive models | `Verified` |
| `AC-09` | `FR-01` | Preview Alias | `init --preview` previews like `--dry-run`, and `init --apply` installs like plain `init` | `Verified` |
| `AC-10` | `FR-01` | Empty Tool List | `init --engine=` is rejected and nothing is written | `Verified` |
| `AC-11` | `FR-02` | Stale Skill Cleanup | Re-running `init` removes the managed link of a skill the new version no longer ships | `Verified` |
| `AC-12` | `FR-03` | Foreign Links Kept | `uninstall` leaves a user's own link at a `faber-*` path in place | `Verified` |
| `AC-13` | `FR-03` | Honest Status | `status` reports a folder FaberSEP Spec does not own as not managed | `Verified` |
| `AC-14` | `FR-03` | Linked Checkout Status | After `init --link`, `status` reports the tools as linked to the checkout | `Verified` |
| `AC-15` | `FR-02` | Valid Plugin Manifests | Every shipped rule declares a trigger and the Antigravity manifest has at most three suggested prompts | `Verified` |
| `AC-16` | `FR-04` | Codex Read-Only Command | `--cli codex` builds a read-only, non-ephemeral `codex exec` with the prompt on stdin | `Verified` |
| `AC-17` | `FR-04` | Codex Resume | A later round resumes the recorded Codex session | `Verified` |
| `AC-18` | `FR-04` | Codex Usage Ledger | Codex JSON events are normalized into the ledger's usage keys, reply text and status | `Verified` |
| `AC-19` | `FR-04` | Codex Test Guard & Inference | `--test` allows only `gpt-6-luna` at low effort for Codex, and a `gpt-6-*` model selects Codex | `Verified` |
| `AC-20` | `FR-04` | Hydrogen Test Models | `--test` with `agy` allows only the Gemini 4 Hydrogen test models | `Verified` |
| `AC-21` | `FR-04` | Phase 2 Outline Exemption | `faber-discuss` Phase 2 proceeds directly without an outline pause when zero `OWNER` items remain | `Verified` (`test_skills_audit_behavior.test.mjs: F-4, F-12, F-13`) |
| `AC-22` | `FR-04` | Direct Spec Handoff | `faber-discuss` `phase=spec` reviews a new spec without `decisions.md` as `whole spec` | `Verified` (`test_skills_audit_behavior.test.mjs: F-4, F-12, F-13`) |
| `AC-23` | `FR-04` | Out-of-Repo Discuss Ledger | `faber-discuss` defaults its ledger to `${FABER_USER_HOME:-~}/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` | `Verified` (`test_skills_audit_behavior.test.mjs: F-4, F-12, F-13`) |
| `AC-24` | `FR-04` | Critical Owner Decision | An unresolved critical decision is checkpointed before another review round or dependent spec writing | `Pending` |
| `AC-25` | `FR-04` | Direct Spec Handoff | `faber-discuss` `phase=spec` scopes an existing spec edit without `decisions.md` to changed items (or `whole spec` if unsure) | `Verified` (`test_skills_audit_behavior.test.mjs: F-4, F-12, F-13`) |
| `AC-26` | `FR-04` | Codex Resume Accounting | Per-round deltas drive run totals and budget checks | `Verified` (`test_faber_discuss.py`) |
| `AC-27` | `FR-04` | Codex Resume Accounting | An older ledger without raw counters records a fallback | `Verified` (`test_faber_discuss.py`) |
| `AC-28` | `FR-04` | Discuss Project Context | Architecture and Master PRD are given to the reviewer when present | `Pending` |
| `AC-29` | `FR-04` | Discuss Project Context | Missing architecture and Master PRD are named and the review continues | `Pending` |
| `AC-30` | `FR-04` | Discuss Owner Boundary | Consequential access and security choices go to the owner | `Pending` |
| `AC-31` | `FR-04` | Discuss Spec Coverage | An uncovered feature-shaping concern is reported in spec review | `Pending` |
| `AC-32` | `FR-04` | Discuss Missing Input | A missing spec path stops the run before any round | `Pending` |
| `AC-33` | `FR-04` | Execution Context | A busy main session delegates without inheriting its transcript | `Pending` |
| `AC-34` | `FR-04` | Execution Context | A dedicated fresh session runs directly | `Pending` |
| `AC-35` | `FR-04` | Execution Context | Unavailable isolation is disclosed | `Pending` |
| `AC-36` | `FR-04` | Brief | Direct spec review retains the standard brief | `Pending` |
| `AC-37` | `FR-04` | Assumptions | A low-risk choice does not interrupt the run | `Pending` |
| `AC-38` | `FR-04` | Assumptions | The other model checks the chosen default | `Pending` |
| `AC-39` | `FR-04` | Outcome | Selecting a default does not close a technical blocker | `Pending` |
| `AC-40` | `FR-04` | Outcome | Reviewed low-risk assumptions allow completion | `Pending` |
| `AC-41` | `FR-04` | User Instructions | Explicit instructions to ask are respected | `Pending` |
| `AC-42` | `FR-04` | Resume | An owner answer returns to the retained author session | `Pending` |
| `AC-43` | `FR-04` | Resume | Replacing the author preserves the reviewer conversation | `Pending` |
| `AC-44` | `FR-04` | Resume | A spec-only run resumes without Phase 1 decisions | `Pending` |
| `AC-45` | `FR-04` | Budget | An added allowance includes prior spending | `Pending` |
| `AC-46` | `FR-04` | Resume | Continued rounds preserve prior attempts | `Pending` (partial: `test_faber_discuss.py` `test_ac46_*` cover the used-tag rejection, preserved attempts and snapshots, and rejection of a changed pair; the [snapshot integrity run](../../testing/results/2026-12-13-discuss-snapshot-integrity.md) exercised continuation on a test relay, ended at its attempt cap and recorded one capped discussion row; adding a later discussion event while an earlier recorded outcome is preserved is not shown) |
| `AC-47` | `FR-04` | Reporting | Chosen defaults are reported completely | `Pending` |
| `AC-48` | `FR-04` | Reporting | Unavailable author cost is not reported as zero | `Pending` |
| `AC-49` | `FR-04` | Execution Context | The loop author does not recursively delegate | `Pending` |
| `AC-50` | `FR-04` | User Instructions | Existing owner decisions are reused | `Pending` |
| `AC-51` | `FR-04` | Review Depth | A new run can reach a sixth reviewer attempt by default | `Pending` |
| `AC-52` | `FR-04` | Shared Budget | Phase 1 can use more than half the total by default | `Pending` |
| `AC-53` | `FR-04` | Shared Budget | Spending in both phases can prevent another launch | `Pending` |
| `AC-54` | `FR-04` | Resume | A continuation can proceed past two additional attempts within the saved allowance | `Pending` |
| `AC-55` | `FR-04` | Explicit Limits | A requested attempt cap stops another launch | `Pending` |
| `AC-56` | `FR-03` | Ownership Proof | `status` reports an independent `faber-*` skill with `SKILL.md` as not managed, including in a mixed directory alongside managed skills | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-57` | `FR-03` | Uninstall Validation | `uninstall` and `init --undo` reject empty, unknown, and mixed `--engine` lists before mutating global pin blocks, links, or the store | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-58` | `FR-03` | Store Protection | `uninstall` and `init --undo` leave an unowned `~/.faber/spec/` directory untouched | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-59` | `FR-01` | Cancel Safety | Cancelling on the interactive tool screen (`q`, `Esc`, or `Ctrl+C`) leaves disk completely unchanged | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-60` | `FR-02` | Backup Retention | A timestamped `.bak` backup (including a backed-up symlink or marker-bearing copy) is never removed as stale on a later `init` | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-61` | `FR-01`, `FR-03` | Preview Accuracy | `init --preview` reports planned backups for conflicting unmanaged `faber-*` skills and unowned `~/.faber/spec/` without modifying disk | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-62` | `FR-02`, `FR-03` | Ownership Proof | `init` backs up an independent `faber-*` skill or external user symlink to a `SKILL.md` folder to a collision-safe `.bak` path before linking | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-63` | `FR-03` | Ownership Proof | `uninstall` and `init --undo` leave an independent `faber-*` skill with `SKILL.md` and an external user symlink to a `SKILL.md` folder untouched | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-64` | `FR-02` | Safe Staging | `init` stages the new store before moving an unowned `~/.faber/spec/` to a collision-safe `.bak` backup | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-65` | `FR-02`, `FR-03` | Pre-Mutation Ownership | Pre-mutation canonical ownership distinguishes retired managed links (`AC-11`) from unowned-store links, dangling external links, and symlinks traversing `~/.faber/spec/` to external user content (refusing store replacement when preservation cannot be guaranteed) | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-66` | `FR-02`, `FR-03` | Contributor Link Safety | `init --link` backs up an unowned `~/.faber/spec/` parent directory without modifying the linked checkout and marks copy-fallback ownership | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-67` | `FR-01` | Cancel Safety | Cancelling on the interactive pins screen (`q`, `Esc`, or `Ctrl+C`) leaves disk completely unchanged, preserving existing store, links, pins, and deselected tools | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-68` | `FR-02` | Failure Recovery | A swap/publish failure after moving an existing unowned or managed store restores the original path and exits non-zero | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-69` | `FR-02`, `FR-03` | Contributor Link Lifecycle | Selective `uninstall` retains `--link` shared templates while another managed tool remains installed | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-70` | `FR-01`, `FR-02` | Contributor Link Preview | `init --link --preview` reports the exact planned backup path for both an unowned `~/.faber/spec/` parent and an owned parent with an unowned `templates` entry without modifying disk | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-71` | `FR-02` | Failure Recovery | A staging failure leaves an existing unowned or managed `~/.faber/spec/` intact with no replacement published and exits non-zero | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-72` | `FR-02` | Failure Recovery | A backup failure leaves an existing unowned `~/.faber/spec/` intact with no replacement published and exits non-zero | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-73` | `FR-02`, `FR-03` | Contributor Link Safety | `init --link` backs up an unowned `templates` child inside an owned store outside `~/.faber/spec/` (to `~/.faber/spec-templates.bak.<timestamp>`) without modifying the checkout | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-74` | `FR-02`, `FR-03` | Contributor Link Lifecycle | Final `uninstall` of the last `--link` tool removes only the managed `templates` entry and preserves sibling user files in `~/.faber/spec/` | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-75` | `FR-02` | Backup Retention | A `~/.faber/spec-templates.bak.<timestamp>` backup created by `init --link` survives later ordinary `init` and `uninstall` runs with its original bytes intact | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-76` | `FR-02` | Backup Retention | Relocating an unowned relative `templates` symlink outside `~/.faber/spec/` preserves access to the original templates across later `init`/`uninstall` (or refuses before moving when target preservation cannot be guaranteed) | `Implemented` (`test_first_install_safety.test.mjs`) |

---

## 2. BDD Authoring Rules

1. Describe observable developer and CLI outcomes — never internal code identifiers.
2. Keep each scenario atomic (one verifiable outcome).
3. State exact observable outputs and file locations.

---

## 3. Detailed BDD Scenarios

### Group A: Auto-Detection & Multi-Agent Installation

#### Scenario AC-01: Auto-detection of installed AI coding tools
- **GIVEN:** A user home directory containing Antigravity and Claude configuration folders, but no Codex or Cursor folders
- **WHEN:** The installer inspects the user's environment
- **THEN:** Antigravity and Claude Code / Desktop are reported as detected AND OpenAI Codex and Cursor are reported as not detected.

#### Scenario AC-02: Non-destructive dry-run preview
- **GIVEN:** A clean user home directory with detected AI coding tools
- **WHEN:** The developer runs `faber-spec init --yes --dry-run`
- **THEN:** The command exits with status 0, prints the planned canonical store and target paths, AND writes no files or links to disk.

#### Scenario AC-03: Canonical staging and multi-agent wiring
- **GIVEN:** A user home directory with Antigravity, Claude Code, Codex, and Cursor selected
- **WHEN:** The developer runs `faber-spec init --engine antigravity,claude-code,codex,cursor`
- **THEN:** `~/.faber/spec/` contains the rules, templates, manifests, and all five `faber-*` skills, Antigravity and Claude Code receive plugin links, AND Codex and Cursor receive individual links for every `faber-*` skill.

#### Scenario AC-04: Unmanaged directory backup protection
- **GIVEN:** An existing non-FaberSEP directory at the Antigravity plugin target path
- **WHEN:** The developer runs `faber-spec init --engine antigravity`
- **THEN:** The existing directory is moved to a timestamped `.bak` path before the `faber-spec` link is created AND no user files are deleted.

#### Scenario AC-05: Universal rule and template path resolution
- **GIVEN:** All five `faber-*` skills installed either as a plugin or as standalone per-skill folders
- **WHEN:** The skill instructions are inspected
- **THEN:** Every skill uses the `faber-` prefix AND references both relative plugin paths and `~/.faber/spec/` fallback paths for governance rules and templates.

### Group B: Status, Uninstall & Cross-Model Discuss

#### Scenario AC-06: Status reporting and clean uninstall
- **GIVEN:** FaberSEP Spec is installed into one or more AI coding tools
- **WHEN:** The developer runs `faber-spec status` followed by `faber-spec uninstall`
- **THEN:** `status` reports the installed version and linked tools AND `uninstall` removes the managed links and `~/.faber/spec/` while leaving all project `docs/` folders untouched.

#### Scenario AC-07: Strict read-only reviewer commands
- **GIVEN:** A `faber-discuss` round targeting the `agy` or `claude` reviewer CLI (Codex: see `AC-16`)
- **WHEN:** The reviewer invocation command is constructed
- **THEN:** File-editing and shell-execution tools are explicitly denied AND only read-only file inspection is permitted.

#### Scenario AC-08: Cheapest-model guard in test mode
- **GIVEN:** A developer testing `faber-discuss` with `--test`
- **WHEN:** A non-test flagship model is requested
- **THEN:** The command is rejected with an error listing the allowed cheapest test models.

### Group C: Safe Updates, Ownership & Previews (v0.2.1)

#### Scenario AC-09: Preview and apply aliases
- **GIVEN:** A user home directory with a detected AI coding tool
- **WHEN:** The developer runs `faber-spec init --yes --preview`, and later `faber-spec init --yes --apply`
- **THEN:** The preview run exits 0 and writes nothing to disk, AND the `--apply` run installs exactly like `faber-spec init --yes`.

#### Scenario AC-10: Empty tool list is rejected
- **GIVEN:** Any user home directory
- **WHEN:** The developer runs `faber-spec init --engine=`
- **THEN:** The command exits non-zero with the list of supported tools AND writes nothing to disk.

#### Scenario AC-11: Removed skills leave no broken links
- **GIVEN:** Codex holds a FaberSEP Spec link for a skill the current version no longer ships
- **WHEN:** The developer re-runs `faber-spec init` for Codex
- **THEN:** That skill's link is removed AND every skill the current version ships is linked.

#### Scenario AC-12: A user's own link is never removed
- **GIVEN:** A link the user made at a `faber-*` skill path that points to a folder outside FaberSEP Spec
- **WHEN:** The developer runs `faber-spec uninstall`
- **THEN:** The user's link and the folder it points to are left in place.

#### Scenario AC-13: Status does not claim foreign folders
- **GIVEN:** A folder that FaberSEP Spec did not create sits at the Claude Code plugin path
- **WHEN:** The developer runs `faber-spec status`
- **THEN:** Claude Code is reported as not managed, not as installed.

#### Scenario AC-14: Status after a contributor link install
- **GIVEN:** The developer ran `faber-spec init --link` from a local checkout
- **WHEN:** The developer runs `faber-spec status`
- **THEN:** The selected tools are reported as installed AND the source is reported as the linked checkout, not as "not installed".

#### Scenario AC-15: Plugin manifests pass the tools' validators
- **GIVEN:** The packaged plugin
- **WHEN:** Its manifests and rules are inspected
- **THEN:** Every rule file declares a trigger AND the Antigravity manifest lists at most three suggested prompts.

### Group D: Codex Reviewer (v0.7.0)

#### Scenario AC-16: Codex read-only command
- **GIVEN:** A round with `--cli codex`, a model, an effort and one `--add-dir` folder
- **WHEN:** The reviewer command is built
- **THEN:** It is `codex exec` with `-c sandbox_mode="read-only"`, `-c approval_policy="never"`, `--json`, `--skip-git-repo-check`, `-m <model>`, `-c model_reasoning_effort=<effort>` (default `medium`) and `-` AND the prompt is passed on stdin AND `--ephemeral`, `resume` and every sandbox bypass flag are absent.

#### Scenario AC-17: Codex resumes the recorded session
- **GIVEN:** Round 1 ran on Codex and recorded session id `S` as its conversation id
- **WHEN:** Round 2 runs with `--conversation S`
- **THEN:** The command is `codex exec resume S -` with the same read-only flags AND an answer in another session exits `5` with `NEW CONVERSATION`.

#### Scenario AC-18: Codex usage, reply and errors in the ledger
- **GIVEN:** Codex JSON events holding a session id, an agent message and a usage event
- **WHEN:** The round's reply is normalized
- **THEN:** The ledger records `cli: codex`, the session id, the last agent message as the response, and input, output, thinking and cache-read tokens per turn AND a usage-limit or sign-in error stops the round with exit `2`.

#### Scenario AC-19: Codex test guard and model inference
- **GIVEN:** A developer running `discuss_round.py` without `--cli`
- **WHEN:** The model is `gpt-6-sol`, or `--test` is set with `--cli codex`
- **THEN:** `gpt-6-sol` selects `codex`. With `--test`, Codex runs only `gpt-6-luna` at low effort, defaulting to low if omitted and rejecting a different model or effort.

#### Scenario AC-20: Hydrogen test models for agy
- **GIVEN:** A developer testing with `--test --cli agy`
- **WHEN:** No model is given, or `gemini-4-neon-medium` is requested
- **THEN:** The default is `gemini-4-hydrogen-low` AND the Neon model is rejected with the list `gemini-4-hydrogen-low`, `gemini-4-hydrogen-medium`.

#### Scenario AC-21: `faber-discuss` Phase 2 proceeds directly when zero `OWNER` items remain
- **GIVEN:** A `faber-discuss` run finishing Phase 1 (`decisions.md` written) with zero `OWNER` or `STALEMATE` items remaining
- **WHEN:** The run transitions to Phase 2 (`spec`)
- **THEN:** It proceeds directly to writing and reviewing the spec without pausing for a separate outline confirmation, keeping the reviewer's prompt cache warm.

#### Scenario AC-24: A critical owner question pauses dependent work
- **GIVEN:** A discussion with an unresolved choice that could cause production data loss and no prior owner decision authorizing a choice
- **WHEN:** The author identifies the choice in the initial brief or confirms it during review
- **THEN:** The owner receives a numbered question with a recommended option after the checkpoint is saved and before another reviewer call or any dependent spec writing.

#### Scenario AC-22: Direct `faber-discuss` `phase=spec` handoff on a new spec without `decisions.md`
- **GIVEN:** A new feature spec written by `faber-new-feature` with no `approval` rows, absent on the base branch, and no prior `decisions.md`
- **WHEN:** The developer invokes `faber-discuss` with `phase=spec` pointing at that spec
- **THEN:** `faber-discuss` runs Phase 2 directly without requiring `decisions.md` AND scopes the review as `whole spec`.

#### Scenario AC-25: Direct `faber-discuss` `phase=spec` handoff on an existing spec edit without `decisions.md`
- **GIVEN:** An existing feature spec modified against the base branch (or listed in a `faber-new-feature` handoff) with no prior `decisions.md`
- **WHEN:** The developer invokes `faber-discuss` with `phase=spec` pointing at that spec
- **THEN:** `faber-discuss` runs Phase 2 directly scoped to the changed items and what they touch (or falls back to `whole spec` if the changed items cannot be determined).

#### Scenario AC-23: Out-of-repo default ledger for `faber-discuss`
- **GIVEN:** A developer running `faber-discuss` without specifying a custom `ledger` path
- **WHEN:** The skill resolves the default ledger location
- **THEN:** It writes the ledger under `${FABER_USER_HOME:-~}/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` (appending `-2`, `-3` on collision), outside both the repository and `~/.faber/spec/`, AND records `private` in the PRD's Review & Approval Record.

#### Scenario AC-26: Resumed Codex usage drives the budget
- **GIVEN:** Three rounds in one Codex session report cumulative uncached costs of 450, 680 and 855 tokens
- **WHEN:** The second and third rounds resume the recorded session
- **THEN:** The ledger retains the provider counters and records round costs of 450, 230 and 175. The stats and budget count 855 tokens spent, and the budget estimates 175 tokens for the next round.

#### Scenario AC-27: Older ledgers can resume without a baseline
- **GIVEN:** The previous round exists in the ledger and its raw cumulative counters are unavailable
- **WHEN:** Codex resumes the same session and reports usage
- **THEN:** The round uses the reported counters, flags the fallback in the ledger and stats, and saves the new counters for the next round.

#### Scenario AC-28: The reviewer reads the project's architecture and Master PRD
- **GIVEN:** The target repository has an architecture guide with rules for new code and a Master PRD with non-goals
- **WHEN:** The developer runs `faber-discuss` on a design topic
- **THEN:** The reviewer brief lists both documents among the files to read.

#### Scenario AC-29: Missing project guides do not block the discussion
- **GIVEN:** The target repository has neither an architecture guide nor a Master PRD
- **WHEN:** The developer runs `faber-discuss` on a design topic
- **THEN:** The brief states that both documents are absent, names no invented project rule, and the first round runs.

#### Scenario AC-30: A consequential access control choice is routed to the owner
- **GIVEN:** A design discussion in which the reviewer raises who may delete shared records
- **WHEN:** The reviewer answers the round
- **THEN:** The item appears as an owner question, and the author asks for the owner's answer before settling it.

#### Scenario AC-31: Spec review reports an uncovered feature-shaping concern
- **GIVEN:** A feature spec that changes stored data and says nothing about what happens when two users edit the same record
- **WHEN:** The reviewer runs the spec review round
- **THEN:** The reviewer reports the missing concurrency behavior as a finding or an owner question.

#### Scenario AC-32: A missing spec path stops the run before any round
- **GIVEN:** The developer asks for a spec review of a feature folder that does not exist
- **WHEN:** `faber-discuss` starts with `phase=spec`
- **THEN:** No reviewer round runs and no file is written, and the developer sees the missing path and the suggestion to create the spec with `faber-new-feature` first.

#### Scenario AC-33: A busy main session delegates without inheriting its transcript
- **GIVEN:** A main session with substantial unrelated history and a host supporting subagents
- **WHEN:** the developer requests a discussion
- **THEN:** the loop runs in a fresh author subagent of the same model and effort, supplied with the compact brief and files rather than the main transcript.

#### Scenario AC-34: A dedicated fresh session runs directly
- **GIVEN:** A fresh session opened only for the requested discussion
- **WHEN:** the discussion starts
- **THEN:** the loop runs in that session with the dedicated-session reason recorded and no extra author subagent.

#### Scenario AC-35: Unavailable isolation is disclosed
- **GIVEN:** A busy main session on a host without subagents
- **WHEN:** the discussion starts
- **THEN:** the developer is told that the loop will grow the main context before it runs there.

#### Scenario AC-36: Direct spec review retains the standard brief
- **GIVEN:** A direct spec review with owner constraints and a known changed scope
- **WHEN:** the initial brief is saved
- **THEN:** it contains the standard headings including the spec paths, constraints, changed scope, question policy and execution limits, without the raw transcript.

#### Scenario AC-37: A low-risk choice does not interrupt the run
- **GIVEN:** An unresolved reversible wording choice within the requested scope
- **WHEN:** the author evaluates the choice
- **THEN:** the author selects and records a reasoned default and continues without asking the owner.

#### Scenario AC-38: The other model checks the chosen default
- **GIVEN:** A cross-model discussion with a recorded low-risk default
- **WHEN:** the next reviewer round runs
- **THEN:** the reviewer assesses the default against its stated effect and constraints.

#### Scenario AC-39: Selecting a default does not close a technical blocker
- **GIVEN:** A defaulted choice that still has a verified unresolved blocker
- **WHEN:** the run ends
- **THEN:** the discussion outcome is not done.

#### Scenario AC-40: Reviewed low-risk assumptions allow completion
- **GIVEN:** A completed spec review with accepted low-risk assumptions and no remaining blocker or major finding
- **WHEN:** the discussion row is recorded
- **THEN:** the outcome is done without representing the assumptions as owner approval.

#### Scenario AC-41: Explicit instructions to ask are respected
- **GIVEN:** An instruction to ask before choosing even reversible defaults
- **WHEN:** a low-risk unresolved choice appears
- **THEN:** the author asks the owner instead of applying its usual default.

#### Scenario AC-42: An owner answer returns to the retained author session
- **GIVEN:** A paused critical question and a host able to resume the author subagent
- **WHEN:** the owner answers
- **THEN:** the same author session receives the verbatim answer and checkpoint reference.

#### Scenario AC-43: Replacing the author preserves the reviewer conversation
- **GIVEN:** A paused run whose author session cannot resume but whose reviewer conversation is available
- **WHEN:** the owner answers
- **THEN:** the replacement author resumes the recorded reviewer conversation subject to the existing vendor-specific warm/cold policy.

#### Scenario AC-44: A spec-only run resumes without Phase 1 decisions
- **GIVEN:** An explicitly selected spec-only ledger containing a run record and snapshots but no Phase 1 decisions
- **WHEN:** the developer requests continue
- **THEN:** the run resumes from the saved spec-review state without requiring Phase 1 decisions.

#### Scenario AC-45: An added allowance includes prior spending
- **GIVEN:** A run with an initial reviewer allowance of 100K tokens, 80K spent and a requested additional allowance of 50K
- **WHEN:** the run continues
- **THEN:** its cumulative reviewer spending is checked against 150K and the increment is retained in the run history.

#### Scenario AC-46: Continued rounds preserve prior attempts
- **GIVEN:** A discuss run has saved round attempts, a unique-tag check and an earlier discussion outcome
- **WHEN:** A used attempt tag is requested, followed by a continuation with a new tag
- **THEN:** The runner rejects the used tag before launching a reviewer. The continuation adds new artifacts and the later discussion event while preserving earlier artifacts, including the first Phase 2 PRD and BDD snapshots, and outcomes. A pair that has changed cannot be used as review evidence.

#### Scenario AC-47: Chosen defaults are reported completely
- **GIVEN:** A completed discussion with multiple defaulted choices
- **WHEN:** the author returns its result
- **THEN:** every defaulted choice is listed with its effect and reviewer disposition in the compact result or an accompanying decision table.

#### Scenario AC-48: Unavailable author cost is not reported as zero
- **GIVEN:** A run with measured reviewer usage but no author token measurement
- **WHEN:** the cost report is produced
- **THEN:** reviewer usage is identified separately and author usage is labelled unknown.

#### Scenario AC-49: The loop author does not recursively delegate
- **GIVEN:** An author subagent already designated to execute the loop
- **WHEN:** it loads the discussion workflow
- **THEN:** it executes the loop itself rather than creating another author for that same loop.

#### Scenario AC-50: Existing owner decisions are reused
- **GIVEN:** A critical topic already settled by explicit owner instructions within the requested scope
- **WHEN:** the reviewer raises the same question without new conflicting evidence
- **THEN:** the author applies the recorded decision without asking the owner again.

#### Scenario AC-51: A new review can reach a sixth attempt
- **GIVEN:** A new discussion with five completed attempts in the current phase, an open finding still making progress and enough reviewer tokens for the next round
- **WHEN:** the author requests a sixth attempt without a configured attempt cap
- **THEN:** the reviewer is launched.

#### Scenario AC-52: Phase 1 can use more than half the total
- **GIVEN:** A new two-phase discussion without a configured Phase 1 ceiling and with more than half the total allowance already spent in Phase 1
- **WHEN:** another Phase 1 round is needed and its estimated cost fits the total remainder
- **THEN:** the reviewer is launched.

#### Scenario AC-53: Both phases spend from the same allowance
- **GIVEN:** A discussion with a 500,000-token allowance, 320,000 tokens spent on design and 150,000 spent on spec review
- **WHEN:** a further spec round is estimated to cost 40,000 tokens
- **THEN:** the run stops for the budget before launching that round.

#### Scenario AC-54: Continuing does not impose a new attempt cap
- **GIVEN:** A resumed run without an attempt cap, no explicitly added allowance and enough of the original shared allowance after two attempts in the resumed segment
- **WHEN:** an open finding still making progress needs a third attempt in that segment
- **THEN:** the third attempt is charged against the original shared allowance.

#### Scenario AC-55: An explicit attempt cap is enforced
- **GIVEN:** A run with an explicit two-attempt cap and reviewer tokens still available
- **WHEN:** the author reaches the cap and another round would otherwise be needed
- **THEN:** the run stops at the cap before launching that round.

### Group E: First-Install Ownership, Store & Cancel Safety

#### Scenario AC-56: `status` surfaces independent `faber-*` skills as not managed, including in mixed directories
- **GIVEN:** A user home with either (a) only a custom `.codex/skills/faber-discuss/` containing a handwritten `SKILL.md` and sibling note, or (b) managed Codex skills alongside one unmanaged `.codex/skills/faber-discuss/` directory
- **WHEN:** The developer runs `faber-spec status`
- **THEN:** In case (a) Codex is reported as not managed (not installed), AND in case (b) `status` reports the unmanaged skill alongside the managed skill count rather than hiding it.

#### Scenario AC-57: `uninstall` and `init --undo` validate the complete engine list before any mutation
- **GIVEN:** A user home with Codex installed (including managed global pins and skill links) and/or an unmarked `.faber/spec/` directory
- **WHEN:** The developer runs `faber-spec uninstall` or `faber-spec init --undo` with `--engine=`, `--engine invalid`, or `--engine codex,invalid`
- **THEN:** The command exits non-zero listing the valid engine names AND makes zero changes to global pin blocks (Feature 06 `FR-10`), skill links, or `~/.faber/spec/`.

#### Scenario AC-58: `uninstall` and `init --undo` leave an unowned canonical store untouched
- **GIVEN:** A user home containing `.faber/spec/local-note.md` with no valid FaberSEP Spec install marker
- **WHEN:** The developer runs `faber-spec uninstall` or `faber-spec init --undo`
- **THEN:** `.faber/spec/local-note.md` remains intact on disk with identical content.

#### Scenario AC-59: Cancelling on the interactive tool screen makes zero filesystem changes
- **GIVEN:** A user home with `.codex` detected (or an existing install with links and pins)
- **WHEN:** The developer runs interactive `faber-spec init` in a terminal and presses `q`, `Esc`, or `Ctrl+C` on the tool selection screen
- **THEN:** The command prints a cancellation message with no installation success or next steps AND leaves disk completely unchanged.

#### Scenario AC-60: Backups of unmanaged `faber-*` skills are never removed as stale
- **GIVEN:** A `.codex/skills/faber-discuss.bak.<timestamp>` backup entry (including a backed-up symlink pointing into the store or a directory carrying an install marker)
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** The `.bak` backup entry and all of its contents remain intact.

#### Scenario AC-61: `init --preview` reports planned backups without modifying disk
- **GIVEN:** A user home with an unmanaged `.codex/skills/faber-discuss/` containing `SKILL.md` (alone or alongside managed skills) and/or an unowned `.faber/spec/local-note.md`
- **WHEN:** The developer runs `faber-spec init --engine codex --preview`
- **THEN:** The command exits 0, names each conflicting unmanaged path that would be backed up, AND makes zero filesystem changes.

#### Scenario AC-62: `init` backs up an independent `faber-*` skill or external symlink before linking
- **GIVEN:** A user home with `.codex/skills/faber-discuss/` containing a handwritten `SKILL.md` and sibling note (or an external user symlink pointing to a folder containing `SKILL.md`)
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** The unmanaged directory or symlink is moved to a collision-safe timestamped `.bak` path with all original files/targets intact before the managed skill link is created.

#### Scenario AC-63: `uninstall` and `init --undo` leave independent `faber-*` skills and external symlinks untouched
- **GIVEN:** A user home with no FaberSEP Spec install and either a custom `.cursor/skills/faber-new-feature/SKILL.md` directory or an external user symlink pointing to a folder containing `SKILL.md`
- **WHEN:** The developer runs `faber-spec uninstall --engine cursor` or `faber-spec init --undo`
- **THEN:** The custom directory or external symlink and its target files remain in place unchanged.

#### Scenario AC-64: `init` stages before moving an unowned store to a collision-safe backup
- **GIVEN:** A user home containing an unowned `.faber/spec/local-note.md` alongside an already-existing `.faber/spec.bak.<timestamp>` name collision
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** The new store is staged before moving `.faber/spec` to a non-colliding `.bak` backup containing `local-note.md` AND the existing `.bak` directory is untouched.

#### Scenario AC-65: Pre-mutation canonical ownership blocks unowned, dangling, and escaping symlinks
- **GIVEN:** A user home with (a) an unowned `.faber/spec/local-note.md` and a user symlink `.codex/skills/faber-discuss` pointing into `.faber/spec/skills/faber-discuss`, (b) a dangling symlink at `.codex/skills/faber-discuss` pointing outside any owned store, or (c) an owned `.faber/spec/` with an intermediate symlink `.faber/spec/skills/faber-discuss` resolving to a user directory outside `.faber/spec/` AND an outer Codex symlink `.codex/skills/faber-discuss -> .faber/spec/skills/faber-discuss` (tested both when Codex is selected and when another tool is targeted)
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none` or `faber-spec uninstall --engine codex` (or `faber-spec uninstall` / `faber-spec init --engine claude-code --pins none` in case (c))
- **THEN:** In cases (a) and (b) the user symlink is treated as unmanaged (backed up on `init`, untouched on `uninstall`); in case (c) BOTH `init` and `uninstall` refuse before replacing or removing `.faber/spec` (exiting non-zero with recovery guidance) AND `.codex/skills/faber-discuss` still resolves to the original user directory; whereas a dangling retired-skill link whose literal target is `<ownedCanonicalRoot>/skills/<retired-name>` is still cleaned up per `AC-11`.

#### Scenario AC-66: `init --link` backs up an unowned parent store without modifying the checkout
- **GIVEN:** A user home with an unowned `.faber/spec/` containing `templates/custom.md` (and no valid install marker)
- **WHEN:** The developer runs `faber-spec init --link --engine codex --pins none`
- **THEN:** The unowned parent `.faber/spec` is moved to a collision-safe `.faber/spec.bak.<timestamp>` backup before wiring `.faber/spec/templates` (writing the install marker when copy fallback is used) AND the linked checkout directory is untouched.

#### Scenario AC-67: Cancelling on the interactive pins screen makes zero filesystem changes
- **GIVEN:** A user home with `.codex` detected, OR an existing Claude Code + Codex install where the user deselects Claude Code on screen 1
- **WHEN:** The developer runs interactive `faber-spec init` (or `faber-spec init --engine codex`) in a terminal and presses `q`, `Esc`, or `Ctrl+C` on the pins checklist screen
- **THEN:** The command prints a cancellation message with no installation success or next steps AND leaves disk completely identical to the pre-command state (store, links, pins, and the deselected tool are all untouched).

#### Scenario AC-68: Swap failure restores an existing unowned or managed store
- **GIVEN:** A user home containing either an unowned `.faber/spec/local-note.md` or a previously working managed `.faber/spec/` install, and a simulated failure after moving `.faber/spec` aside while publishing the staged store
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** The command exits non-zero AND the original `.faber/spec` directory and its contents are restored intact at `.faber/spec`.

#### Scenario AC-69: Selective `uninstall` retains `--link` shared templates while another tool remains
- **GIVEN:** Two tools (`claude-code` and `codex`) installed via `faber-spec init --link --pins none`
- **WHEN:** The developer runs `faber-spec uninstall --engine codex`
- **THEN:** `.faber/spec/templates` remains wired for `claude-code`.

#### Scenario AC-70: `init --link --preview` reports the exact planned backup path without modifying disk
- **GIVEN:** Two separate isolated homes: (a) an unowned `.faber/spec/` containing `templates/custom.md` (no install marker), and (b) an owned `.faber/spec/` (valid install marker) whose `templates` child is an unowned directory containing `custom.md`
- **WHEN:** The developer runs `faber-spec init --link --engine codex --preview` in each home
- **THEN:** Each run exits 0, reports the exact planned backup destination (`.faber/spec` -> `.faber/spec.bak.<timestamp>` in case (a), `.faber/spec/templates` -> `.faber/spec-templates.bak.<timestamp>` in case (b)), AND makes zero filesystem changes.

#### Scenario AC-71: Staging failure leaves existing store intact
- **GIVEN:** A user home containing an existing unowned `.faber/spec/local-note.md` (or a previously working managed `.faber/spec/` install) and a simulated failure during temporary store staging
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** The command exits non-zero, `.faber/spec` and its original contents remain intact at `.faber/spec`, AND no replacement store is published.

#### Scenario AC-72: Backup failure leaves existing unowned store intact
- **GIVEN:** A user home containing an unowned `.faber/spec/local-note.md` and a simulated failure when moving `.faber/spec` to its `.bak` backup path
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** The command exits non-zero, `.faber/spec/local-note.md` remains intact at `.faber/spec`, AND no replacement store is published.

#### Scenario AC-73: `init --link` backs up an unowned `templates` child outside `~/.faber/spec/`
- **GIVEN:** A user home with an owned `.faber/spec/` (carrying a valid install marker) whose `templates` child is an unowned directory containing `custom.md`
- **WHEN:** The developer runs `faber-spec init --link --engine codex --pins none`
- **THEN:** `.faber/spec/templates` is moved outside the replaceable store to a collision-safe `.faber/spec-templates.bak.<timestamp>` backup before wiring the checkout's templates AND the linked checkout is untouched.

#### Scenario AC-74: Final `uninstall` of the last `--link` tool removes only managed templates and keeps sibling user files
- **GIVEN:** One tool (`claude-code`) installed via `faber-spec init --link --pins none`, plus an unrelated user file `.faber/spec/local-note.md` beside the managed `.faber/spec/templates` link
- **WHEN:** The developer runs `faber-spec uninstall --engine claude-code`
- **THEN:** `.faber/spec/templates` is removed AND `.faber/spec/local-note.md` remains intact inside `.faber/spec/`.

#### Scenario AC-75: Template backup created outside `~/.faber/spec/` survives later `init` and `uninstall`
- **GIVEN:** A user home where `init --link` moved an unowned `templates` directory containing `custom.md` to `.faber/spec-templates.bak.<timestamp>`
- **WHEN:** The developer later runs `faber-spec init --engine codex --pins none` and then `faber-spec uninstall`
- **THEN:** `.faber/spec-templates.bak.<timestamp>/custom.md` remains intact with identical bytes.

#### Scenario AC-76: Relocated unowned `templates` symlink preserves target access or refuses safely
- **GIVEN:** Two isolated homes with an owned `.faber/spec/`: (a) `.faber/spec/templates` is an unowned relative symlink `../../my-templates` pointing to `~/my-templates/custom.md`, and (b) `.faber/spec/templates` is an unowned symlink pointing into `.faber/spec/custom-templates`
- **WHEN:** The developer runs `faber-spec init --link --engine codex --pins none` (and in case (a) follows with an ordinary `init` and `uninstall`)
- **THEN:** In case (a) the relocated `.faber/spec-templates.bak.<timestamp>` backup still resolves to `~/my-templates/custom.md` after subsequent `init` and `uninstall`, AND in case (b) `init --link` refuses non-zero before moving `.faber/spec/templates` so the original link stays intact.
