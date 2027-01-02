---
id: feature.cli-installer-and-cross-model-discuss.acceptance_criteria
type: acceptance_criteria
feature: cli-installer-and-cross-model-discuss
status: in_review
last_updated: 2027-01-02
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
| `AC-21` | `FR-04` | Phase 2 Outline Exemption | `faber-discuss` Phase 2 proceeds directly without an outline pause when zero `OWNER` items remain | `Pending` |
| `AC-22` | `FR-04` | Direct Spec Handoff | `faber-discuss` `phase=spec` reviews a new spec without `decisions.md` as `whole spec` | `Pending` |
| `AC-23` | `FR-04` | Out-of-Repo Discuss Ledger | `faber-discuss` defaults its ledger to `${FABER_USER_HOME:-~}/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` | `Pending` |
| `AC-24` | `FR-04` | Critical Owner Decision | An unresolved critical decision is checkpointed before another review round or dependent spec writing | `Pending` |
| `AC-25` | `FR-04` | Direct Spec Handoff | `faber-discuss` `phase=spec` scopes an existing spec edit without `decisions.md` to changed items (or `whole spec` if unsure) | `Pending` |
| `AC-26` | `FR-04` | Codex Resume Accounting | Per-round deltas drive run totals and budget checks | `Verified` (`test_faber_discuss.py`) |
| `AC-27` | `FR-04` | Codex Resume Accounting | An older ledger without raw counters records a fallback | `Verified` (`test_faber_discuss.py`) |
| `AC-28` | `FR-04` | Discuss Project Context | Architecture and Master PRD are given to the reviewer when present | `Pending` |
| `AC-29` | `FR-04` | Discuss Project Context | Missing architecture and Master PRD are named and the review continues | `Pending` |
| `AC-30` | `FR-04` | Discuss Owner Boundary | Consequential access and security choices go to the owner | `Pending` |
| `AC-31` | `FR-04` | Discuss Spec Coverage | An uncovered feature-shaping concern is reported in spec review | `Pending` |
| `AC-32` | `FR-04` | Discuss Missing Input | A missing spec path stops the run before any round | `Pending` |
| `AC-33` | `FR-04` | Execution Context | A busy main session delegates without inheriting its transcript | `Deprecated` |
| `AC-34` | `FR-04` | Execution Context | A dedicated fresh session runs directly | `Deprecated` |
| `AC-35` | `FR-04` | Execution Context | Unavailable isolation is disclosed | `Deprecated` |
| `AC-36` | `FR-04` | Brief | Direct spec review retains the standard brief | `Deprecated` |
| `AC-37` | `FR-04` | Assumptions | A low-risk choice does not interrupt the run | `Pending` |
| `AC-38` | `FR-04` | Assumptions | The other model checks the chosen default | `Pending` |
| `AC-39` | `FR-04` | Outcome | Selecting a default does not close a technical blocker | `Pending` |
| `AC-40` | `FR-04` | Outcome | Reviewed low-risk assumptions allow completion | `Pending` |
| `AC-41` | `FR-04` | User Instructions | Explicit instructions to ask are respected | `Pending` |
| `AC-42` | `FR-04` | Resume | An owner answer returns to the retained author session | `Deprecated` |
| `AC-43` | `FR-04` | Resume | Replacing the author preserves the reviewer conversation | `Deprecated` |
| `AC-44` | `FR-04` | Resume | A spec-only run resumes without Phase 1 decisions | `Pending` |
| `AC-45` | `FR-04` | Budget | An added allowance includes prior spending | `Pending` |
| `AC-46` | `FR-04` | Resume | Continued rounds preserve prior attempts | `Pending` (partial: `test_faber_discuss.py` `test_ac46_*` cover the used-tag rejection, preserved attempts and snapshots, and rejection of a changed pair; the [snapshot integrity run](../../testing/results/2026-12-13-discuss-snapshot-integrity.md) exercised continuation on a test relay, ended at its attempt cap and recorded one capped discussion row; adding a later discussion event while an earlier recorded outcome is preserved is not shown) |
| `AC-47` | `FR-04` | Reporting | Chosen defaults are reported completely | `Pending` |
| `AC-48` | `FR-04` | Reporting | Unavailable author cost is not reported as zero | `Pending` |
| `AC-49` | `FR-04` | Execution Context | The loop author does not recursively delegate | `Deprecated` |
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
| `AC-61` | `FR-01`, `FR-03` | Preview Accuracy | `init --preview` reports original paths and planned destinations for conflicting unmanaged `faber-*` skills and unowned `~/.faber/spec/` without modifying disk | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-77` | `FR-04` | Private Records | The first discussion write creates an owner-only directory and run record, under an ordinary and a restrictive file-creation mask | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-78` | `FR-04` | Private Records | Missing parent directories created for a ledger are owner-only | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-79` | `FR-04` | Private Records | Records written by the helpers are owner-only and sealed snapshots stay read-only | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-80` | `FR-04` | Private Records | Records written by the author are tightened before the reviewer starts | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-81` | `FR-04` | Private Records | An interrupted round leaves the ledger owner-only | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-82` | `FR-04` | Private Records | The final protect step tightens the summary written after statistics | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-83` | `FR-04` | Private Records | A symbolic link, a file, a non-empty unrelated directory or an existing run is refused before any write | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-84` | `FR-04` | Private Records | An unsafe parent, grandparent or linked ancestor is refused; a sticky shared ancestor is accepted | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-85` | `FR-04` | Private Records | Another user's directory is refused; the user's own empty directory is accepted and only it is tightened | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-86` | `FR-04` | Private Records | A link, hard-linked file or special file inside a ledger stops the helper and its target is unchanged | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-87` | `FR-04` | Private Records | Continuing an older ledger tightens permissions without changing any record | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-88` | `FR-04` | Private Records | A new and a caller-provided pull request review ledger are owner-only before the first record is written, in both modes | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-89` | `FR-04` | Private Records | Unconfirmable owner-only access on a POSIX system stops before the first record | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-90` | `FR-04` | Unknown Usage | A reserved unknown attempt blocks a launch whose estimate does not fit, without dispatch or marker | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-91` | `FR-04` | Unknown Usage | The same launch is blocked after a continuation that adds no allowance | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-92` | `FR-04` | Unknown Usage | A launch whose estimate equals the remaining allowance is dispatched | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-93` | `FR-04` | Unknown Usage | A measured amount recorded later replaces the reservation | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-94` | `FR-04` | Unknown Usage | Recording the same measurement twice counts it once | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-95` | `FR-04` | Unknown Usage | A provider-reported zero counts as measured zero | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-96` | `FR-04` | Unknown Usage | A missing reviewer program is recorded as not dispatched and counts as zero | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-97` | `FR-04` | Unknown Usage | A reply without usage counters is recorded as unknown | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-98` | `FR-04` | Unknown Usage | An unknown attempt without a saved estimate stops further launches with a recovery step | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-99` | `FR-04` | Unknown Usage | A discussion launch without a positive estimate, or with an allowance different from the saved total, is refused | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-100` | `FR-04` | Unknown Usage | Of two concurrent launches that fit only one at a time, only one is dispatched | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-101` | `FR-04` | Unknown Usage | A verified cumulative measurement of the same conversation releases the reservation it includes | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-102` | `FR-04` | Unknown Usage | A new conversation or a counter reset keeps the reservation | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-103` | `FR-04` | Unknown Usage | Reserved unknown attempts count toward a phase ceiling | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-104` | `FR-04` | Unknown Usage | Totals, a stopped launch and statistics show measured and reserved usage separately | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-105` | `FR-04` | Unknown Usage | The review-and-fix loop's launch is reserved once | `Deprecated` |
| `AC-106` | `FR-04` | Private Records | An interrupted initialization leaves only owner-only entries | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-107` | `FR-04` | Private Records | An entry replaced between check and use is refused | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-108` | `FR-04` | Unknown Usage | A partial or unreadable attempt marker or accounting record stops spending | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-109` | `FR-04` | Unknown Usage | An interruption while reserving leaves either no marker and no dispatch, or a complete reservation | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-110` | `FR-04` | Unknown Usage | A covered attempt cannot be charged again | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-111` | `FR-04` | Unknown Usage | Coverage across phases keeps the reservation | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-112` | `FR-04` | Unknown Usage | A saved continuation increment raises the allowance | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-113` | `FR-04` | Unknown Usage | Unknown attempts count toward an attempt cap | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-114` | `FR-04` | Unknown Usage | A direct measurement recorded before a covering cumulative round is not charged twice | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-115` | `FR-04` | Unknown Usage | A discussion launch with a missing run record is refused even with saved reservations | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-116` | `FR-04` | Private Records | A caller-provided non-empty directory without review-ledger evidence is refused unchanged | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-117` | `FR-04` | Private Records | An explicitly continued legacy pull request review ledger is accepted after its saved state matches, and gains a marker without rewriting records | `Implemented` (`test_ledger_privacy_usage.py`) |
| `AC-62` | `FR-02`, `FR-03` | Independent Skill Backup | `init` backs up an independent Codex or Cursor skill outside discovery before linking | `Implemented` (`test_first_install_safety.test.mjs`) |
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
| `AC-118` | `FR-02` | Plain Skill Names | After `init` for Codex and Cursor, every skill link resolves into `~/.faber/spec-skills/skills/<name>`, no ancestor of the resolved folder holds `plugin.json` or `.claude-plugin/`, and the Claude Code and Antigravity targets still resolve to the `~/.faber/spec/` root | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-119` | `FR-02` | Plain Skill Names | Where a Codex CLI is available, its skill catalog for an installed home lists `faber-pr-review` without a `faber-spec:` prefix (skipped, and reported as skipped, when Codex is absent) | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-120` | `FR-02` | Shared Resources | A skill run through a Codex link reaches the store's `rules`, `templates` and `standards`, including a local standards pack added to `~/.faber/spec/standards/` before an upgrade | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-121` | `FR-02`, `FR-03` | Upgrade | Codex and Cursor links made by the previous layout (into `~/.faber/spec/skills/`) are reported as installed, previewed as relinks and relinked by `init` without any backup | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-122` | `FR-02`, `FR-03` | Ownership Proof | An unowned `~/.faber/spec-skills/` is reported as not managed, left untouched by `uninstall` and `init --undo`, previewed as a planned backup and moved by `init` to a collision-safe `.bak` path only after the new tree is staged | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-123` | `FR-03` | Uninstall Lifecycle | Selective `uninstall` keeps `~/.faber/spec-skills/` while another managed per-skill tool remains and removes it with the last one (also when the last one is deselected in interactive `init` while Claude Code stays), leaving the store's local standards packs untouched | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-124` | `FR-02` | Failure Recovery | A failure while staging, backing up or publishing the per-skill tree restores the previous tree, its links and the store and exits non-zero | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-125` | `FR-02` | Tree Scope | A plugin-only `init` neither creates `~/.faber/spec-skills/` nor touches an unowned one, while a plugin-only `init` with an owned tree refreshes it to the new version | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-126` | `FR-03` | Status Accuracy | `status` reports Codex and Cursor installs through the tree as installed and not linked, keeps the per-tool pins upgrade on the store's version, and reports the tree as managed, absent or not managed | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-127` | `FR-02`, `FR-03` | Retired Skills | A dangling link to a retired skill inside an owned tree is removed by `init` and `uninstall`, while a dangling link into an unowned tree is left in place | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-128` | `FR-02` | Copy Fallback | When links are denied, the tree's `rules`, `templates` and `standards` are marker-carrying copies of the published store and every skill still reaches them | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-130` | `FR-02`, `FR-03` | Manifest Above Tree | A `.claude-plugin/plugin.json` in a folder above `~/.faber/spec-skills/` is named in a warning by `init --preview`, `init` and `status`, and the install still completes | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-131` | `FR-02` | Failure Recovery | A failure while removing the previous tree after both store and tree are published keeps the new pair, reports the leftover path and exits zero | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-129` | `FR-02`, `FR-03` | Escaping Links | `init` and `uninstall` refuse before replacing or removing `~/.faber/spec-skills/` when a known tool target holds an unmanaged link through the tree to external user content | `Implemented` (`test_per_skill_tree.test.mjs`, `test_first_install_safety.test.mjs`) |
| `AC-132` | `FR-02`, `FR-03` | Discovery | Codex lists only the shipped skill after install and neither copy after uninstall | `Implemented` (`test_per_skill_tree.test.mjs`) |
| `AC-133` | `FR-02` | Recovery | Relative links keep their destinations and manual recovery restores the original link text and bytes | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-134` | `FR-02`, `FR-03` | Legacy Backups | Existing in-place backups are reported and remain in place | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-135` | `FR-02` | Failure Recovery | Unsafe links or backup and publication failures preserve the original skill | `Implemented` (`test_first_install_safety.test.mjs`) |
| `AC-136` | `FR-04` | Sandboxed Claude | A Claude conversation resumes when the host sandbox blocks Claude's session folder | `Implemented` (`test_faber_discuss.py`) |
| `AC-137` | `FR-04` | Sandboxed Claude | A writable session folder leaves the Claude launch unchanged | `Implemented` (`test_faber_discuss.py`) |
| `AC-138` | `FR-04` | Sandboxed Claude | Only owner-only transcripts remain in the ledger's session folder | `Implemented` (`test_faber_discuss.py`) |
| `AC-139` | `FR-04` | Sandboxed Claude | An unavailable sign-in is reported as not resumable | `Implemented` (`test_faber_discuss.py`) |
| `AC-140` | `FR-04` | Sandboxed Claude | A conversation started outside the sandbox continues inside it | `Implemented` (`test_faber_discuss.py`) |
| `AC-141` | `FR-04` | Sandboxed Claude | A conversation kept in the ledger is not launched without a sign-in and can be retried | `Implemented` (`test_faber_discuss.py`) |
| `AC-142` | `FR-05` | Finding Decisions | A finding ruled valid is recorded with a decision and a reason | `Verified` (`test_faber_discuss.py`: `test_ac_142_*`) |
| `AC-143` | `FR-05` | Finding Decisions | A rejected finding has no decision | `Verified` (`test_faber_discuss.py`: `test_ac_143_*`) |
| `AC-144` | `FR-05` | Finding Decisions | The review request asks what goes wrong if nothing changes | `Pending` |
| `AC-145` | `FR-05` | Finding Decisions | A finding without a consequence line is still checked | `Pending` |
| `AC-146` | `FR-05` | Finding Decisions | The next round carries a lowered severity with its evidence | `Pending` |
| `AC-147` | `FR-05` | Finding Decisions | A `BLOCKER` keeps its severity without agreement | `Pending` (partial: `test_faber_discuss.py`: `test_ac_147_*`) |
| `AC-148` | `FR-05` | Finding Decisions | A `WORTH` finding is in the text the reviewer reads last | `Deprecated` |
| `AC-149` | `FR-05` | Finding Decisions | A `WORTH` finding alone starts no extra round | `Deprecated` |
| `AC-150` | `FR-05` | Finding Decisions | The report has a decision table and a `SKIP` count | `Pending` (partial: `test_faber_discuss.py`: `test_ac_150_ac_151_*`) |
| `AC-151` | `FR-05` | Finding Decisions | A skipped finding that was lowered is listed | `Pending` (partial: `test_faber_discuss.py`: `test_ac_150_ac_151_*`) |
| `AC-152` | `FR-05` | Finding Decisions | A ledger without decisions can still be counted | `Verified` (`test_faber_discuss.py`: `test_ac_152_ac_156_*`) |
| `AC-153` | `FR-05` | Finding Decisions | A finding returns to `MUST` when the author accepts the objection | `Verified` (`test_faber_discuss.py`: `test_ac_153_ac_154_*`) |
| `AC-154` | `FR-05` | Finding Decisions | Statistics use the latest decision | `Verified` (`test_faber_discuss.py`: `test_ac_153_ac_154_*`) |
| `AC-155` | `FR-05` | Finding Decisions | A lowered `MAJOR` the reviewer did not read is marked | `Pending` (partial: `test_faber_discuss.py`: `test_ac_155_*`) |
| `AC-156` | `FR-05` | Finding Decisions | A ledger without decisions can be continued | `Pending` (partial: `test_faber_discuss.py`: `test_ac_152_ac_156_*`) |
| `AC-157` | `FR-05` | Finding Decisions | A reduced solution is sent back to the reviewer | `Pending` |
| `AC-158` | `FR-04` | Round Time Limit | A round without a limit option may take 30 minutes | `Pending` (partial: `test_faber_discuss.py`: `test_ac_158_*`) |
| `AC-159` | `FR-04` | Round Time Limit | The fix loop does not stop a round before its own limit | `Deprecated` |
| `AC-160` | `FR-05` | Review Questions | A `MAJOR` is not lowered alone | `Verified` (`test_faber_discuss.py`: `test_ac_160_*`) |
| `AC-161` | `FR-05` | Review Questions | A valid finding needs a problem family | `Verified` (`test_faber_discuss.py`: `test_ac_161_*`) |
| `AC-162` | `FR-05` | Review Questions | A later ruling keeps the family | `Verified` (`test_faber_discuss.py`: `test_ac_162_*`) |
| `AC-163` | `FR-06` | Review Questions | The owner's words are saved unchanged | `Verified` (`test_faber_discuss.py`: `test_ac_163_*`) |
| `AC-164` | `FR-06` | Review Questions | A secret in a comment is masked | `Verified` (`test_faber_discuss.py`: `test_ac_164_*`) |
| `AC-165` | `FR-06` | Review Questions | A comment gets a result | `Verified` (`test_faber_discuss.py`: `test_ac_165_*`) |
| `AC-166` | `FR-06` | Review Questions | A result for an unknown comment is refused | `Verified` (`test_faber_discuss.py`: `test_ac_166_*`) |
| `AC-167` | `FR-06` | Review Questions | Missing discussion records are named | `Verified` (`test_faber_discuss.py`: `test_ac_167_*`) |
| `AC-168` | `FR-06` | Review Questions | A complete discussion passes the check | `Verified` (`test_faber_discuss.py`: `test_ac_168_*`) |
| `AC-169` | `FR-06` | Review Questions | A run names the skill text it used | `Verified` (`test_faber_discuss.py`: `test_ac_169_*`) |
| `AC-170` | `FR-06` | Review Questions | A comment is saved before the agent acts | `Pending` |
| `AC-171` | `FR-06` | Review Questions | Only the families that apply reach the reviewer | `Deprecated` |
| `AC-172` | `FR-06` | Review Questions | Approval completes the records | `Pending` |
| `AC-173` | `FR-05` | Review Questions | A raised finding is not lowered alone | `Verified` (`test_faber_discuss.py`: `test_ac_173_*`) |
| `AC-174` | `FR-06` | Review Questions | A comment is refused where Git would commit it | `Verified` (`test_faber_discuss.py`: `test_ac_174_*`) |
| `AC-175` | `FR-06` | Review Questions | A continued run is incomplete until it ends again | `Verified` (`test_faber_discuss.py`: `test_ac_175_*`) |
| `AC-176` | `FR-06` | Review Questions | A reopened finding needs a new ruling | `Verified` (`test_faber_discuss.py`: `test_ac_176_*`) |
| `AC-177` | `FR-06` | Review Questions | A comment takes the family of its finding | `Verified` (`test_faber_discuss.py`: `test_ac_177_*`) |
| `AC-178` | `FR-06` | Review Questions | Per-skill tools record the package version | `Verified` (`test_faber_discuss.py`: `test_ac_178_*`) |
| `AC-179` | `FR-05` | Review Questions | A contested finding is not applied | `Pending` |
| `AC-180` | `FR-06` | Review Questions | A lost comment does not stop the approval | `Pending` |
| `AC-181` | `FR-05` | Review Questions | A raised severity survives a ruling without one | `Verified` (`test_faber_discuss.py`: `test_ac_181_*`) |
| `AC-182` | `FR-05` | Review Questions | A reviewer's later escalation counts | `Verified` (`test_faber_discuss.py`: `test_ac_182_*`) |
| `AC-183` | `FR-06` | Review Questions | New evidence against an owner ruling needs an answer | `Verified` (`test_faber_discuss.py`: `test_ac_183_*`) |
| `AC-184` | `FR-06` | Review Questions | Unusual line separators do not break the record | `Verified` (`test_faber_discuss.py`: `test_ac_184_*`) |
| `AC-185` | `FR-06` | Review Questions | An unclear answer from Git refuses the comment | `Verified` (`test_faber_discuss.py`: `test_ac_185_*`) |
| `AC-186` | `FR-05` | Review Questions | An escalation after a rejection counts | `Verified` (`test_faber_discuss.py`: `test_ac_186_*`) |
| `AC-187` | `FR-04` | Antigravity Tool Limits | A denied MCP call does not end an `agy` round | `Verified` (`test_faber_discuss.py`: `test_ac187_*`; live round through the runner, 2026-12-24) |
| `AC-188` | `FR-04` | Empty Reply Reason | A successful status without text exits `4` and prints the reason the CLI gave | `Verified` (`test_ac188_*`) |
| `AC-189` | `FR-04` | Antigravity Tool Limits | An `agy` reviewer cannot open a URL | `Pending` (partial: `test_faber_discuss.py`: `test_ac187_*`) |
| `AC-190` | `FR-04` | Antigravity Tool Limits | Every reviewer prompt forbids the tools that have no permission rule | `Pending` (partial: `test_faber_discuss.py`: `test_ac190_*`) |
| `AC-191` | `FR-04` | Empty Reply Reason | A secret in the reason of an empty reply is masked | `Verified` (`test_faber_discuss.py`: `test_ac191_*`) |
| `AC-192` | `FR-04` | Reviewed Folder Is Data | Hooks and MCP servers of the reviewed folder do not run in a reviewer round | `Pending` (partial: `test_faber_discuss.py`: `test_ac192_*`) |
| `AC-193` | `FR-04` | Reviewed Folder Is Data | The reviewer still reads the files of the reviewed folder | `Pending` (partial: `test_faber_discuss.py`: `test_ac193_*`) |
| `AC-194` | `FR-04` | Reviewed Folder Is Data | An `agy` conversation from an older version is not resumed | `Verified` (`test_faber_discuss.py`: `test_ac194_*`) |
| `AC-195` | `FR-07` | Alternatives | Reviewer gives its own options first | `Pending` |
| `AC-196` | `FR-07` | Alternatives | The author's options are held back | `Deprecated` |
| `AC-198` | `FR-07` | Alternatives | No alternative is invented | `Pending` |
| `AC-199` | `FR-07` | Alternatives | More than three decisions are compared | `Pending` |
| `AC-201` | `FR-07` | Alternatives | A finished spec is also checked | `Pending` |
| `AC-202` | `FR-08` | Decision Summary | A decision is understandable without the technique | `Pending` |
| `AC-203` | `FR-08` | Decision Summary | The owner's decisions come first | `Pending` |
| `AC-204` | `FR-08` | Decision Summary | Silence is not agreement | `Pending` |
| `AC-205` | `FR-08` | Decision Summary | Disagreement comes first | `Deprecated` |
| `AC-206` | `FR-08` | Decision Summary | A weak basis is announced | `Pending` |
| `AC-209` | `FR-09` | Decision Record | The question is kept with the answer | `Verified` (`test_faber_discuss.py`: `test_ac_209_ac_210_*`) |
| `AC-210` | `FR-09` | Decision Record | The summary is saved before it is shown | `Verified` (`test_faber_discuss.py`: `test_ac_209_ac_210_*`) |
| `AC-213` | `FR-09` | Decision Record | A later problem is added to its decision | `Verified` (`test_faber_discuss.py`: `test_ac_213_ac_214_*`) |
| `AC-214` | `FR-09` | Decision Record | An unproven cause stays unknown | `Verified` (`test_faber_discuss.py`: `test_ac_213_ac_214_*`) |
| `AC-215` | `FR-09` | Decision Record | An open decision is listed as waiting | `Verified` (`test_faber_discuss.py`: `test_ac_215_*`) |
| `AC-218` | `FR-09` | Decision Record | An older ledger can continue | `Verified` (`test_faber_discuss.py`: `test_ac_218_*`) |
| `AC-219` | `FR-07` | Alternatives | No extra round without a new alternative | `Deprecated` |
| `AC-220` | `FR-07` | Alternatives | A strong new alternative gets one more round | `Deprecated` |
| `AC-222` | `FR-07` | Alternatives | Options seen before are not called independent | `Deprecated` |
| `AC-223` | `FR-08` | Decision Summary | A small visible change is not asked | `Pending` |
| `AC-227` | `FR-09` | Decision Record | An answer does not cover a changed text | `Verified` (`test_faber_discuss.py`: `test_ac_227_*`) |
| `AC-230` | `FR-09` | Decision Record | Yes to all does not approve the spec | `Pending` |
| `AC-231` | `FR-09` | Decision Record | A stopped run shows its open question again | `Pending` |
| `AC-233` | `FR-09` | Decision Record | Work waits when the record fails | `Pending` |
| `AC-235` | `FR-09` | Decision Record | A secret is masked before it is shown | `Verified` (`test_faber_discuss.py`: `test_ac_235_*`) |
| `AC-237` | `FR-09` | Decision Record | Finding statistics stay the same | `Verified` (`test_faber_discuss.py`: `test_ac_237_*`) |
| `AC-238` | `FR-09` | Decision Record | An answer to an unseen text is not applied | `Pending` |
| `AC-239` | `FR-09` | Decision Record | A private record is refused when Git cannot be checked | `Verified` (`test_faber_discuss.py`: `test_ac_239_*`) |
| `AC-241` | `FR-08` | Decision Summary | The bad result is said plainly | `Pending` |
| `AC-242` | `FR-08` | Decision Summary | Priorities come before the recommendation | `Deprecated` |
| `AC-244` | `FR-10` | Questionable Rules | The agent's own limits are shown | `Pending` |
| `AC-245` | `FR-10` | Questionable Rules | A limit the agent chose does not close a finding | `Pending` |
| `AC-246` | `FR-10` | Questionable Rules | A mistaken statement of the owner is raised | `Pending` |
| `AC-247` | `FR-10` | Questionable Rules | A rule in doubt is still followed | `Pending` |
| `AC-248` | `FR-10` | Questionable Rules | An approved rule is not changed by its author | `Pending` |
| `AC-249` | `FR-10` | Questionable Rules | A rejected option waits for the owner | `Pending` |
| `AC-250` | `FR-05` | Finding Decisions | A blocker returns to `CRITICAL` when the author gives in | `Verified` (`test_faber_discuss.py`: `test_ac_250_*`) |
| `AC-251` | `FR-04` | Cross-Model Review | A spec that allows a harmful implementation gets a finding with the missing scenario | `Pending` (`partial: purpose question trial`, [same text, sent without the runner](../../../bench/results/2027-01-02-spec-purpose-question/SUMMARY.md)) |

> **Retired before the first release:** `AC-197`, `AC-200`, `AC-207`, `AC-208`, `AC-211`, `AC-212`, `AC-216`, `AC-217`, `AC-221`, `AC-224`–`AC-226`, `AC-228`, `AC-229`, `AC-232`, `AC-234`, `AC-236`, `AC-240`, `AC-243`. These scenarios repeated a requirement and were removed during review. Their IDs are not used again.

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
- **THEN:** It is `codex exec` with `--ignore-user-config`, `-c sandbox_mode="read-only"`, `-c approval_policy="never"`, `--json`, `--skip-git-repo-check`, `-m <model>`, `-c model_reasoning_effort=<effort>` (default `medium`) and `-` AND the prompt is passed on stdin AND `--ephemeral`, `resume` and every sandbox bypass flag are absent.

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

#### Scenario AC-33: A busy main session delegates without inheriting its transcript (deprecated: the short skill leaves this to the model)
- **GIVEN:** A main session with substantial unrelated history and a host supporting subagents
- **WHEN:** the developer requests a discussion
- **THEN:** the loop runs in a fresh author subagent of the same model and effort, supplied with the compact brief and files rather than the main transcript.

#### Scenario AC-34: A dedicated fresh session runs directly (deprecated: the short skill leaves this to the model)
- **GIVEN:** A fresh session opened only for the requested discussion
- **WHEN:** the discussion starts
- **THEN:** the loop runs in that session with the dedicated-session reason recorded and no extra author subagent.

#### Scenario AC-35: Unavailable isolation is disclosed (deprecated: the short skill leaves this to the model)
- **GIVEN:** A busy main session on a host without subagents
- **WHEN:** the discussion starts
- **THEN:** the developer is told that the loop will grow the main context before it runs there.

#### Scenario AC-36: Direct spec review retains the standard brief (deprecated: the short skill leaves this to the model)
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

#### Scenario AC-42: An owner answer returns to the retained author session (deprecated: the short skill leaves this to the model)
- **GIVEN:** A paused critical question and a host able to resume the author subagent
- **WHEN:** the owner answers
- **THEN:** the same author session receives the verbatim answer and checkpoint reference.

#### Scenario AC-43: Replacing the author preserves the reviewer conversation (deprecated: the short skill leaves this to the model)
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

#### Scenario AC-49: The loop author does not recursively delegate (deprecated: the short skill leaves this to the model)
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
- **THEN:** The command exits 0, names each conflicting unmanaged path and its planned backup destination, AND makes zero filesystem changes, including when the backup directory is absent.

#### Scenario AC-62: `init` backs up an independent `faber-*` skill or external symlink before linking
- **GIVEN:** A user home with `.codex/skills/faber-discuss/` containing a handwritten `SKILL.md` and sibling note (or an external user symlink pointing to a folder containing `SKILL.md`)
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** The installer saves the entry under `~/.faber/spec-skill-backups/<engine>/` with a collision-safe timestamped name and a recovery record, reports the actual bundle path, AND creates the managed skill at the original path. The same layout applies with `--link` and to Cursor.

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

### Group F: Private Discussion Records

#### Scenario AC-77: First discussion write is owner-only
- **GIVEN:** An unused ledger path under a safe existing parent, with the file-creation mask set once to `022` and once to `077`
- **WHEN:** the author initializes the run record
- **THEN:** at the moment it returns, the ledger directory is owner-only (`0700`), the run record is no broader than `0600`, AND the run record is the only entry in the directory.

#### Scenario AC-78: Created parent directories are owner-only
- **GIVEN:** A ledger path two levels below an existing safe directory, with a `022` file-creation mask
- **WHEN:** the author initializes the run record
- **THEN:** both directories the helper created are owner-only.

#### Scenario AC-79: Helper records and snapshots
- **GIVEN:** An initialized discussion ledger, a `022` file-creation mask and a fake reviewer that returns a valid reply with usage counters
- **WHEN:** a Phase 2 snapshot is sealed, a round runs, a ruling is logged and statistics are written
- **THEN:** every file the helpers created is no broader than `0600`, the snapshots directory is owner-only, AND each sealed snapshot is read-only (`0400`).

#### Scenario AC-80: Author records are tightened before the reviewer starts
- **GIVEN:** An initialized discussion ledger holding a readme, a brief and a prompt written with group and other read access
- **WHEN:** the round runner starts a fake reviewer that records the ledger's permissions when it starts
- **THEN:** the recorded permissions show those three files no broader than `0600`.

#### Scenario AC-81: Interruption leaves the ledger owner-only
- **GIVEN:** An initialized discussion ledger and a fake reviewer that is interrupted mid-reply
- **WHEN:** the round runner is interrupted before redaction or statistics run
- **THEN:** the ledger directory and every file in it have no group or other access.

#### Scenario AC-82: Final protect step covers the summary
- **GIVEN:** A discussion ledger whose statistics are written, followed by a summary written with group and other read access
- **WHEN:** the author runs the final protect step
- **THEN:** the summary is no broader than `0600` AND its bytes are unchanged.

#### Scenario AC-83: Unsafe ledger paths are refused
- **GIVEN:** Four separate paths for a new run: a symbolic link to a directory, a regular file, a directory holding an unrelated file, and a directory already holding a run record
- **WHEN:** the author initializes a run at each path
- **THEN:** each initialization exits non-zero naming a recovery step, AND no entry is created and no existing file, link target or permission changes.

#### Scenario AC-84: Path component safety
- **GIVEN:** Four ledger paths: one whose parent is writable by other users without the sticky bit, one whose grandparent is, one reached through a symbolic link that sits in a directory other users can write to, and one whose parent is writable by other users with the sticky bit
- **WHEN:** the author initializes a run at each path
- **THEN:** the first three exit non-zero naming the unsafe component without creating anything, AND the fourth succeeds with an owner-only ledger.

#### Scenario AC-85: Ownership of an existing directory
- **GIVEN:** An empty directory reported as owned by another user, and an empty directory of the current user with mode `0755` inside a parent with mode `0755`
- **WHEN:** the author initializes a run at each directory
- **THEN:** the first is refused before any write, AND the second becomes owner-only while its parent keeps mode `0755`.

#### Scenario AC-86: Links and special files inside a ledger
- **GIVEN:** Three separate ledgers containing, respectively, a symbolic link to a readable file outside the ledger, a hard link to a readable file outside it, and a named pipe
- **WHEN:** a helper call runs its tightening pass
- **THEN:** the helper exits non-zero naming the entry, AND each outside file keeps its permissions and bytes.

#### Scenario AC-87: Older ledger tightened without rewriting
- **GIVEN:** An older discussion ledger of the current user with a `0755` directory and `0644` round records
- **WHEN:** the author starts a continuation, before any new record is written
- **THEN:** the directory and records have no group or other access, AND every existing record has identical bytes.

#### Scenario AC-88: Pull request review ledgers
- **GIVEN:** A `022` file-creation mask, a new pull request review ledger path, and separately a caller-provided ledger with mode `0755`
- **WHEN:** a standalone review and a cross-model review with a fake reviewer each prepare their ledger and write their first record
- **THEN:** each ledger is owner-only when the first record is created, AND every record the run wrote is no broader than `0600`.

#### Scenario AC-89: Unconfirmable owner-only access stops
- **GIVEN:** A POSIX system where the ledger's permissions read back broader than owner-only after tightening
- **WHEN:** the author initializes a run there
- **THEN:** the helper exits non-zero before writing the run record AND asks for a local path.

#### Scenario AC-106: Interrupted initialization
- **GIVEN:** A `022` file-creation mask and a ledger path with one missing parent
- **WHEN:** initialization is interrupted right after it creates the parent, separately right after it creates the ledger directory, and separately right after it creates the run record
- **THEN:** in each case every entry that exists is owner-only (directories `0700`, the run record no broader than `0600`).

#### Scenario AC-107: Replaced entry
- **GIVEN:** A discussion ledger whose prompt is replaced by a symbolic link to an outside file after the ledger is validated and before the runner reads the prompt
- **WHEN:** the round runner continues
- **THEN:** it exits non-zero naming the entry without dispatching, AND the outside file keeps its permissions and bytes.

### Group G: Unknown Reviewer Usage

#### Scenario AC-90: A reservation blocks an estimate that does not fit
- **GIVEN:** A discussion ledger with an allowance of 100,000 tokens and one attempt that timed out after dispatch with a saved estimate of 55,000
- **WHEN:** the next round is launched with an estimate of 45,001
- **THEN:** the runner exits without dispatching, reports 0 measured, 55,000 reserved and 45,000 remaining, AND no new attempt marker exists.

#### Scenario AC-91: The block survives continuation
- **GIVEN:** A discussion ledger with an allowance of 100,000 tokens and one timed-out attempt reserved at 55,000, continued with no added allowance
- **WHEN:** the next round is launched with an estimate of 45,001
- **THEN:** the runner exits without dispatching the reviewer.

#### Scenario AC-92: Equality fits
- **GIVEN:** A discussion ledger with an allowance of 100,000 tokens and one timed-out attempt reserved at 55,000
- **WHEN:** the next round is launched with an estimate of 45,000
- **THEN:** the reviewer is dispatched under a new attempt tag.

#### Scenario AC-93: Late measurement replaces the reservation
- **GIVEN:** A discussion ledger with an allowance of 100,000 tokens and one timed-out attempt reserved at 55,000
- **WHEN:** the author records a measured 40,000 for that attempt and checks the budget with an estimate of 60,000 and then 60,001
- **THEN:** the check reports 40,000 measured and 0 reserved, AND 60,000 fits while 60,001 does not.

#### Scenario AC-94: Repeated measurement counts once
- **GIVEN:** A discussion ledger with an allowance of 100,000 tokens and one timed-out attempt reserved at 55,000
- **WHEN:** the author records a measured 40,000 for that attempt twice and checks the budget
- **THEN:** the check reports 40,000 measured.

#### Scenario AC-95: Provider-reported zero
- **GIVEN:** A discussion ledger and a fake reviewer that returns a valid reply with usage counters of zero
- **WHEN:** the round runs and the author checks the budget
- **THEN:** the attempt is recorded as measured with zero usage AND nothing is reported as unknown.

#### Scenario AC-96: Missing reviewer program
- **GIVEN:** A discussion ledger and a reviewer program that is not installed
- **WHEN:** the round is launched
- **THEN:** the attempt is recorded as not dispatched, AND the budget check counts it as zero and not as unknown.

#### Scenario AC-97: Reply without usage counters
- **GIVEN:** A discussion ledger and a fake reviewer that returns a valid reply with no usage counters, launched with an estimate of 30,000
- **WHEN:** the round runs and the author checks the budget
- **THEN:** the attempt is recorded as unknown AND 30,000 is reported as reserved.

#### Scenario AC-98: Unknown attempt without an estimate stops spending
- **GIVEN:** Separately, a ledger with an attempt marker that holds no estimate and no result, and a ledger with an older timed-out round and no reservation
- **WHEN:** the author checks the budget or launches another round
- **THEN:** each exits non-zero naming the attempt tag and the command that records a reservation or measured amount, AND no reviewer is dispatched.

#### Scenario AC-99: Launch arguments cannot bypass accounting
- **GIVEN:** A discussion ledger with a saved allowance of 100,000 tokens and nothing spent
- **WHEN:** a round is launched with neither allowance nor estimate, with an estimate of zero, and with an allowance of 200,000 and an estimate of 10,000
- **THEN:** each launch is refused before any marker or dispatch.

#### Scenario AC-100: Concurrent launches
- **GIVEN:** A discussion ledger with 50,000 tokens remaining and two launches with different tags, each with an estimate of 30,000, started at the same time against a slow fake reviewer
- **WHEN:** both runners finish
- **THEN:** exactly one reviewer was dispatched AND the other runner reports the budget stop.

#### Scenario AC-101: Cumulative measurement releases the included reservation
- **GIVEN:** A conversation on a reviewer that reports cumulative session usage: a measured round, then a timed-out round of the same conversation reserved at 50,000, then a round whose counters rose by 70,000 from the first round's baseline
- **WHEN:** the author checks the budget
- **THEN:** the timed-out attempt shows no reservation AND spent equals the first round plus 70,000.

#### Scenario AC-102: New conversation or reset counters keep the reservation
- **GIVEN:** A timed-out attempt reserved at 50,000, followed separately by a measured round in a new conversation and by a measured round of the same conversation whose counters decreased
- **WHEN:** the author checks the budget in each case
- **THEN:** 50,000 remains reserved in both cases.

#### Scenario AC-103: Phase ceiling includes reservations
- **GIVEN:** A run with an allowance of 500,000, a Phase 1 ceiling of 60,000 and no attempt cap, one measured Phase 1 attempt of 20,000 and one timed-out Phase 1 attempt reserved at 30,000
- **WHEN:** the author checks another Phase 1 round with an estimate of 10,001, and then with 10,000
- **THEN:** 10,001 stops at the Phase 1 ceiling while 10,000 fits, AND the Phase 1 total is reported as 20,000 measured plus 30,000 reserved.

#### Scenario AC-104: Separate reporting
- **GIVEN:** A ledger with a measured attempt of 20,000 and an unknown attempt reserved at 30,000
- **WHEN:** a launch is stopped by the budget and statistics are written
- **THEN:** both outputs show 20,000 measured, 30,000 reserved and the remaining allowance on separate labelled lines, AND the reserved line calls the amount an estimate.

#### Scenario AC-105: Review-and-fix launches are reserved once (deprecated: its caller was removed)
- **GIVEN:** A review-and-fix ledger and a fake reviewer that times out
- **WHEN:** the fix loop reserves and launches one reviewer attempt with an estimate of 40,000
- **THEN:** the ledger holds exactly one reservation of 40,000 for that attempt AND the fix loop's usage report shows 40,000 reserved.

#### Scenario AC-108: Partial records fail closed
- **GIVEN:** Separately, a discussion ledger with a truncated attempt marker, and one whose round log ends with a truncated line
- **WHEN:** the author checks the budget or launches another round
- **THEN:** each exits non-zero naming the file and a recovery step, AND no reviewer is dispatched.

#### Scenario AC-109: Interrupted reservation
- **GIVEN:** A discussion ledger with available allowance
- **WHEN:** the runner is interrupted while publishing the attempt marker
- **THEN:** either no marker exists and no reviewer was dispatched, or a complete marker holding the estimate exists.

#### Scenario AC-110: Covered attempt cannot be charged twice
- **GIVEN:** The ledger of `AC-101` after the timed-out attempt was covered
- **WHEN:** the author records a measured 40,000 for the timed-out attempt
- **THEN:** the record is refused naming the covering round, AND the spent total is unchanged.

#### Scenario AC-111: Cross-phase coverage keeps the reservation
- **GIVEN:** A conversation on a reviewer that reports cumulative session usage with a timed-out Phase 1 attempt reserved at 50,000, followed by a measured Phase 2 round in the same conversation
- **WHEN:** the author checks the budget
- **THEN:** 50,000 remains reserved for the Phase 1 attempt.

#### Scenario AC-112: Saved continuation increment
- **GIVEN:** A discussion ledger with an allowance of 100,000, 55,000 reserved, and a continuation that saved an increment of 20,000
- **WHEN:** the next round is launched with an estimate of 65,000, and then with 65,001
- **THEN:** 65,000 is dispatched AND 65,001 is refused before dispatch.

#### Scenario AC-113: Attempt cap counts unknown attempts
- **GIVEN:** A run with an allowance of 500,000, a Phase 1 attempt cap of two and no phase ceiling, one measured Phase 1 attempt and one timed-out Phase 1 attempt with a reservation
- **WHEN:** the author checks another Phase 1 round
- **THEN:** the launch stops at the attempt cap.

#### Scenario AC-114: Measurement before coverage is not double-counted
- **GIVEN:** A conversation on a reviewer that reports cumulative session usage: a measured round, then a timed-out round of the same conversation and phase for which a measured 40,000 was recorded, then a round whose counters rose by 70,000 from the first round's baseline
- **WHEN:** the author checks the budget
- **THEN:** spent equals the first round plus 70,000 AND the timed-out attempt counts as zero.

#### Scenario AC-115: Missing run record stops a discussion launch
- **GIVEN:** A discussion ledger directory with prompts and one saved reservation of 55,000 but no run record
- **WHEN:** a round is launched without a caller mode
- **THEN:** the runner exits non-zero naming the missing run record and a recovery step, AND no marker is created and no reviewer is dispatched.

#### Scenario AC-116: Unrelated caller directory
- **GIVEN:** A non-empty directory of the current user with mode `0755` holding a `0644` unrelated file and no review-ledger evidence
- **WHEN:** a pull request review is given that directory as its ledger
- **THEN:** the review stops before its first record with a recovery step, AND the directory and file keep their modes and bytes.

#### Scenario AC-117: Legacy pull request review ledger on continuation
- **GIVEN:** A markerless pull request review ledger with mode `0755` holding a saved packet and review state for target `T` at pinned commits `B..H`, and separately a markerless directory whose saved review state names another target
- **WHEN:** the review of `T` at `B..H` is explicitly continued with each directory as its ledger
- **THEN:** the first ledger becomes owner-only, gains the ledger marker and keeps every existing record's bytes, AND the second is refused before any permission or content changes.

### Group H: Plain Skill Names in Per-Skill Tools

#### Scenario AC-118: Per-skill links resolve into a manifest-free tree
- **GIVEN:** A user home with `.codex/`, `.cursor/`, `.claude/` and `.gemini/` and no FaberSEP Spec install
- **WHEN:** The developer runs `faber-spec init --yes --pins none`
- **THEN:** Each `.codex/skills/faber-*` and `.cursor/skills/faber-*` link resolves to `~/.faber/spec-skills/skills/<same name>`, AND no folder from that resolved path up to the filesystem root contains `plugin.json` or `.claude-plugin/`, AND `.claude/skills/faber-spec` and `.gemini/config/plugins/faber-spec` resolve to `~/.faber/spec/`.

#### Scenario AC-119: Codex lists plain skill names
- **GIVEN:** A home prepared as in AC-118 with only Codex selected, and a Codex CLI on the machine
- **WHEN:** The test renders Codex's model-visible prompt for that home without calling a model
- **THEN:** The skill catalog contains `faber-pr-review` and no entry starting with `faber-spec:`; when no Codex CLI is found the test is skipped with that reason.

#### Scenario AC-120: Shared resources and local packs stay reachable
- **GIVEN:** An installed home where `~/.faber/spec/standards/topics/` holds a local pack file `zz-local.md`, then `init --engine codex` is run again
- **WHEN:** The standards resolver is run through `.codex/skills/faber-standards/`
- **THEN:** It lists the local pack, AND `../../rules` and `../../templates` from any linked skill folder reach the store's `rules/` and `templates/`.

#### Scenario AC-121: Upgrade from the previous per-skill layout
- **GIVEN:** A home where Codex and Cursor skill links point into `~/.faber/spec/skills/` as the previous release made them
- **WHEN:** The developer runs `faber-spec status`, then `faber-spec init --preview`, then `faber-spec init --yes --pins none`
- **THEN:** `status` reports both tools installed, the preview lists relinks and no backups, AND after `init` every link resolves into `~/.faber/spec-skills/skills/` with no `.bak` path created.

#### Scenario AC-122: An unowned per-skill tree is protected
- **GIVEN:** A home where `~/.faber/spec-skills/` holds a user note and no valid install marker
- **WHEN:** The developer runs `faber-spec status`, `faber-spec uninstall`, `faber-spec init --undo`, `faber-spec init --engine codex --preview` and finally `faber-spec init --engine codex --pins none`
- **THEN:** `status` reports the folder as not managed, `uninstall` and `init --undo` leave the note in place and report that the folder was kept, the preview names the planned `~/.faber/spec-skills.bak.<timestamp>` path without writing, AND `init` moves the folder there with the note intact after the new tree is staged.

#### Scenario AC-123: The per-skill tree follows the last per-skill tool
- **GIVEN:** A home with Codex, Cursor and Claude Code installed and a local standards pack in `~/.faber/spec/standards/`
- **WHEN:** The developer runs `faber-spec uninstall --engine codex`, then `faber-spec uninstall --engine cursor`; and in a second identical home runs interactive `faber-spec init`, unticks Codex and Cursor, keeps Claude Code and confirms
- **THEN:** After the first command `~/.faber/spec-skills/` still serves Cursor, after the second it is gone and its removal is reported while `~/.faber/spec/` (with the local pack) still serves Claude Code, AND the interactive run in the second home ends in the same state.

#### Scenario AC-124: Failure while publishing the per-skill tree
- **GIVEN:** A working install for Codex and a simulated failure while the new per-skill tree is staged, while an unowned tree is backed up, or while the new tree is swapped in
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** The command exits non-zero, AND the previous `~/.faber/spec-skills/`, every Codex link and `~/.faber/spec/` (version and files) are as they were before the command.

#### Scenario AC-125: Plugin-only runs and the per-skill tree
- **GIVEN:** One home with `.claude/` only and an unowned `~/.faber/spec-skills/` holding a user note, and a second home where Codex and Claude Code were installed by an older version with an owned tree
- **WHEN:** The developer runs `faber-spec init --engine claude-code --pins none` in each home
- **THEN:** In the first home no tree is created and the unowned folder keeps its note in place, AND in the second home the tree's marker and skill copies match the new version.

#### Scenario AC-126: Status for tree-based installs
- **GIVEN:** A home where Codex and Cursor were installed through `~/.faber/spec-skills/`, a home with only Claude Code installed, and a home where `~/.faber/spec-skills/` holds only a user note
- **WHEN:** The developer runs `faber-spec status` in each home, then `faber-spec init --yes` in the first home after an upgrade that adds a default-on pin
- **THEN:** The first home reports both tools installed and not linked and the tree as managed, the second reports the tree as absent, the third reports it as not managed, AND the new default-on pin is added once in the first home, as for a store-based install.

#### Scenario AC-127: Retired skill links into the tree
- **GIVEN:** A home where `.codex/skills/faber-old` is a dangling link to `~/.faber/spec-skills/skills/faber-old` in an owned tree, and a second home where the same link points into an unowned tree
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none` (and, separately, `faber-spec uninstall --engine codex`)
- **THEN:** The first home's dangling link is removed, AND the second home's link is left in place.

#### Scenario AC-128: Copy fallback for the tree's shared entries
- **GIVEN:** An installed home with a local pack in `~/.faber/spec/standards/topics/`, on a platform or test double that denies link creation
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** `~/.faber/spec-skills/rules`, `templates` and `standards` are folders carrying the install marker with the published store's content, including the local pack, AND the install reports `copy` mode.

#### Scenario AC-129: Escaping links through the tree
- **GIVEN:** An owned tree in which the user added `~/.faber/spec-skills/mine` as a link to a folder of their own skills outside it, and a user link `.cursor/skills/faber-discuss` pointing to `~/.faber/spec-skills/mine/faber-discuss`
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none` or `faber-spec uninstall`
- **THEN:** The command exits non-zero with a recovery message before replacing or removing the tree, AND the user link still reaches the same files.

#### Scenario AC-130: A plugin manifest above the per-skill tree
- **GIVEN:** A home folder that itself holds `.claude-plugin/plugin.json`, with `.codex/` present
- **WHEN:** The developer runs `faber-spec init --engine codex --preview`, then `faber-spec init --engine codex --pins none`, then `faber-spec status`
- **THEN:** Each output names that manifest's path in a warning that Codex may still show prefixed skill names, AND `init` completes with every Codex link resolving into `~/.faber/spec-skills/`.

#### Scenario AC-131: Cleanup failure after publishing
- **GIVEN:** A working install for Codex and a simulated failure while the previous tree is removed after the new store and tree are published
- **WHEN:** The developer runs `faber-spec init --engine codex --pins none`
- **THEN:** The command exits zero and names the leftover previous tree path, AND the store and the tree both carry the new install marker and every Codex link resolves into the new tree.

#### Scenario AC-132: A new backup stays out of Codex discovery
- **GIVEN:** A throwaway home with an independent `faber-pr-review` skill at the Codex user skill path, defining the same name as the shipped skill
- **WHEN:** The developer installs for Codex, inspects the offline Codex CLI skill catalog, uninstalls for Codex, then checks the catalog again
- **THEN:** The first catalog has exactly one `faber-pr-review` entry and it points to the shipped skill, the second has no entry from either copy, AND the reported backup remains recoverable. Skip and report the catalog check when the Codex CLI is absent. No model calls are required.

#### Scenario AC-133: Backups preserve links and support manual recovery
- **GIVEN:** A conflicting skill that is itself a relative symlink to an external skill directory, and a separate conflicting directory with links to both its own files and files outside it
- **WHEN:** The developer installs, removes the managed skills and follows the documented recovery procedure
- **THEN:** The saved links reach the same user content while backed up, external targets are unmodified, AND recovery restores the exact original link text and file bytes at the original paths.

#### Scenario AC-134: Existing in-place backups remain in place
- **GIVEN:** A previously created `<skill>.bak.<timestamp>` directory or symlink inside a Codex or Cursor skills directory
- **WHEN:** The developer runs preview, status, install and uninstall for that engine
- **THEN:** Preview, status and install identify the path and point to the manual guidance, AND each command leaves the existing backup entry and its contents intact at the same path.

#### Scenario AC-135: Refusal or failed publication preserves the original skill
- **GIVEN:** An independent skill whose link destination cannot be preserved through the planned store replacement, or a conflict that can be backed up but will encounter a backup or publication failure
- **WHEN:** The developer installs for the affected engine
- **THEN:** The failed command names the reason and leaves the affected skill's original bytes and link text in place, AND reports any earlier backups that were already saved.

### Group I: Claude Conversations Inside a Host Sandbox

#### Scenario AC-136: A blocked session folder keeps the conversation in the ledger
- **GIVEN:** A sandbox that allows writes to the ledger and blocks Claude Code's own session folder, and a user who is signed in to Claude Code
- **WHEN:** Two rounds run, the second with `--conversation` set to the first round's ID
- **THEN:** Both rounds use the existing sign-in and the user's Claude settings file, AND the second continues the same conversation from `<ledger>/claude-session/`, inside or outside the sandbox.

#### Scenario AC-137: A writable session folder changes nothing
- **GIVEN:** An environment where Claude Code can write its own session folder
- **WHEN:** A Claude round runs
- **THEN:** Claude is launched with its normal environment and arguments, AND the ledger has no `claude-session/` folder.

#### Scenario AC-138: Only transcripts remain
- **GIVEN:** A round whose conversation is kept in the ledger
- **WHEN:** The round ends
- **THEN:** `<ledger>/claude-session/` holds only `projects/`, without account details, caches or links, AND after the next ledger check its entries are owner-only, AND an entry that could not be removed is named in a warning.

#### Scenario AC-139: Sign-in is not available from the ledger
- **GIVEN:** A blocked session folder, a sign-in check that fails for the ledger's session folder, and no conversation kept in the ledger
- **WHEN:** A Claude round runs
- **THEN:** The round runs with Claude's normal configuration, AND the output says `NOT RESUMABLE` with the recovery step, AND the saved reply holds `resumable: false`.

#### Scenario AC-140: A conversation moves into the sandbox
- **GIVEN:** A conversation saved in Claude Code's own session folder
- **WHEN:** Its next round runs where that folder is blocked
- **THEN:** The round continues from a copy in the ledger, AND the original transcript is unchanged.

#### Scenario AC-141: A kept conversation waits for the sign-in
- **GIVEN:** A conversation that exists only in the ledger's session folder, and a sign-in check that fails
- **WHEN:** Its next round runs, and later runs again with a new tag after the sign-in works
- **THEN:** The first run exits `2` with the recovery step, without starting the reviewer or charging usage, AND the later run continues the same conversation.

### Group J: Decision per Finding (`FR-05`)

#### Scenario AC-142: Valid finding gets a decision
- **GIVEN:** A discussion round in which the author rules one finding valid.
- **WHEN:** The ruling is saved.
- **THEN:** The ledger holds the reviewer's severity, the final severity, one of `CRITICAL`, `MUST`, `WORTH` or `SKIP`, and a one-sentence reason for that finding.

#### Scenario AC-143: Rejected finding gets no decision
- **GIVEN:** A finding the author rejects as a wrong claim.
- **WHEN:** The ruling is saved.
- **THEN:** The ledger shows the rejection and no decision for that finding.

#### Scenario AC-144: Reviewer is asked for the consequence
- **GIVEN:** A new discussion.
- **WHEN:** The first round is sent.
- **THEN:** The request asks the reviewer to state, for each finding, what concretely goes wrong if nothing changes.

#### Scenario AC-145: Missing consequence does not drop a finding
- **GIVEN:** A reviewer reply with a `MAJOR` finding that states no consequence.
- **WHEN:** The author rules on the reply.
- **THEN:** The finding has a ruling based on the files on disk.

#### Scenario AC-146: Lowered severity reaches the reviewer
- **GIVEN:** A `MAJOR` finding the author wants to lower to `MINOR`, and another round that is due.
- **WHEN:** That round is sent.
- **THEN:** It shows the present and the proposed severity, the evidence and the decision for the finding.

#### Scenario AC-147: Blocker is not lowered alone
- **GIVEN:** A `BLOCKER` finding the author considers `MINOR`, with no acceptance from the reviewer or the owner.
- **WHEN:** The run ends.
- **THEN:** The finding is reported as an open `BLOCKER`.

#### Scenario AC-148: Useful findings are applied before the last read (deprecated: the short skill leaves this to the model)
- **GIVEN:** A `WORTH` finding on the draft spec and another round that is due.
- **WHEN:** That round is sent.
- **THEN:** The spec text given to the reviewer contains the change.

#### Scenario AC-149: Late useful finding starts no round (deprecated: the short skill leaves this to the model)
- **GIVEN:** A reply with no open `BLOCKER` or `MAJOR` finding and one new `WORTH` finding.
- **WHEN:** The author finishes ruling.
- **THEN:** The run ends without another reviewer call and lists the finding as open.

#### Scenario AC-150: Final report shows the decisions
- **GIVEN:** A finished run with one `MUST`, one `WORTH` and two `SKIP` findings, none of them lowered.
- **WHEN:** The final report is shown.
- **THEN:** It lists the `MUST` and `WORTH` findings with both severities, decision and reason, and gives the number of `SKIP` findings as 2.

#### Scenario AC-151: Lowered and skipped finding stays visible
- **GIVEN:** A finding lowered from `MAJOR` to `MINOR` and decided as `SKIP`.
- **WHEN:** The final report is shown.
- **THEN:** The finding is listed with both severities and the reason.

#### Scenario AC-152: Older ledger without decisions
- **GIVEN:** A ledger saved before decisions existed.
- **WHEN:** Its statistics are requested.
- **THEN:** They are produced and show the decisions as not recorded.

#### Scenario AC-153: Accepted objection restores the must
- **GIVEN:** A `MAJOR` lowered to `MINOR` with the decision `WORTH`, and a reviewer who contests it.
- **WHEN:** The author accepts the objection.
- **THEN:** The latest decision of the finding is `MUST` with severity `MAJOR`.

#### Scenario AC-154: Changed decision is counted once
- **GIVEN:** A finding whose decision changed from `WORTH` to `MUST`.
- **WHEN:** The statistics are produced.
- **THEN:** The finding is counted once, as `MUST`.

#### Scenario AC-155: Unchecked lowering is labelled
- **GIVEN:** An older ledger with a `MAJOR` that was lowered after the last round without agreement.
- **WHEN:** The final report is shown.
- **THEN:** The finding is marked as not checked by the reviewer.

#### Scenario AC-156: Older ledger can be continued
- **GIVEN:** A ledger saved before decisions existed.
- **WHEN:** It is continued with a new round.
- **THEN:** The new round runs, and earlier findings show their decisions as not recorded.

#### Scenario AC-157: Reviewer sees the smaller solution
- **GIVEN:** A valid finding the author ruled `PARTIAL` with a smaller fix, and another round that is due.
- **WHEN:** That round is sent.
- **THEN:** It states the smaller fix and what was left out.

#### Scenario AC-158: Default round limit
- **GIVEN:** A review round started without a time limit option.
- **WHEN:** The reviewer is launched.
- **THEN:** It may take up to 30 minutes before the round ends as a timeout.

#### Scenario AC-159: Fix loop outlasts the round (deprecated: its caller was removed)
- **GIVEN:** A `faber-pr-review-and-fix` run that starts a reviewer round.
- **WHEN:** The round uses its full time limit.
- **THEN:** The round ends with its own timeout result; the fix loop does not stop it earlier.

#### Scenario AC-160: A `MAJOR` is not lowered alone
- **GIVEN:** A `MAJOR` finding and no agreement from the reviewer or the owner.
- **WHEN:** The author records it as `MINOR`.
- **THEN:** Nothing is recorded and the message says whose agreement is missing.

#### Scenario AC-161: A valid finding needs a problem family
- **GIVEN:** A valid finding with a decision, a reason and no family.
- **WHEN:** The ruling is recorded.
- **THEN:** It is refused and the message lists the families.

#### Scenario AC-162: A later ruling keeps the family
- **GIVEN:** A finding already ruled with a family.
- **WHEN:** It is ruled again without naming one.
- **THEN:** The new ruling has the same family.

#### Scenario AC-163: The owner's words are saved unchanged
- **GIVEN:** An owner comment with quotes and special characters.
- **WHEN:** The agent records it.
- **THEN:** The ledger holds the same words with the related finding.

#### Scenario AC-164: A secret in a comment is masked
- **GIVEN:** An owner comment that contains an access token.
- **WHEN:** It is recorded.
- **THEN:** The ledger shows a mask instead of the token.

#### Scenario AC-165: A comment gets a result
- **GIVEN:** A recorded owner comment.
- **WHEN:** The agent records what it changed.
- **THEN:** The comment shows that result.

#### Scenario AC-166: A result for an unknown comment is refused
- **GIVEN:** A ledger without the named comment.
- **WHEN:** A result is recorded for it.
- **THEN:** It is refused and the known comments are named.

#### Scenario AC-167: Missing discussion records are named
- **GIVEN:** A discussion with an unruled finding, a comment without a result and no end record.
- **WHEN:** The completeness check runs.
- **THEN:** It names all three and reports the run as incomplete.

#### Scenario AC-168: A complete discussion passes the check
- **GIVEN:** A discussion where every finding, comment and the end are recorded.
- **WHEN:** The completeness check runs.
- **THEN:** It reports complete records.

#### Scenario AC-169: A run names the skill text it used
- **GIVEN:** Two copies with the same version number and different skill texts.
- **WHEN:** Each starts a discussion.
- **THEN:** The two run records have different fingerprints.

#### Scenario AC-170: A comment is saved before the agent acts
- **GIVEN:** A running discussion.
- **WHEN:** The owner comments on a finding.
- **THEN:** The comment is in the ledger before the draft changes.

#### Scenario AC-171: Only the families that apply reach the reviewer (deprecated: the short skill leaves this to the model)
- **GIVEN:** A design for a command-line tool that one person runs, without stored data or an external service.
- **WHEN:** The first round is prepared.
- **THEN:** The packet has the expected scale, the `environment`, `interruption` and `definition` families and the command-line questions, and leaves out `concurrency` and the mobile and web questions.

#### Scenario AC-172: Approval completes the records
- **GIVEN:** An owner comment that was not recorded during the run and can still be read in the conversation.
- **WHEN:** The owner approves the spec.
- **THEN:** The missing comment is recorded and the approval is not delayed.

#### Scenario AC-173: A raised finding is not lowered alone
- **GIVEN:** A finding reported as `MINOR` and later ruled `MAJOR`.
- **WHEN:** The author records it as `MINOR` without agreement.
- **THEN:** Nothing is recorded.

#### Scenario AC-174: A comment is refused where Git would commit it
- **GIVEN:** A ledger inside a repository that Git does not ignore.
- **WHEN:** An owner comment is recorded.
- **THEN:** It is refused, no comment is written, and the message names both ways out.

#### Scenario AC-175: A continued run is incomplete until it ends again
- **GIVEN:** A completed discussion that was continued.
- **WHEN:** The completeness check runs before the new end record.
- **THEN:** It says that the run was not ended.

#### Scenario AC-176: A reopened finding needs a new ruling
- **GIVEN:** A ruled finding that the reviewer lists as open in a later round.
- **WHEN:** The completeness check runs.
- **THEN:** It names the finding and that round.

#### Scenario AC-177: A comment takes the family of its finding
- **GIVEN:** A finding ruled with a family.
- **WHEN:** A comment about it is recorded without a family.
- **THEN:** The comment has the finding's family.

#### Scenario AC-178: Per-skill tools record the package version
- **GIVEN:** The managed skill tree used by tools that link single skills.
- **WHEN:** A discussion starts from it.
- **THEN:** The run record has the version of the installed package.

#### Scenario AC-179: A contested finding is not applied
- **GIVEN:** A `MAJOR` whose severity the author contests.
- **WHEN:** The author edits the draft for the next round.
- **THEN:** The draft has no change for that finding and the finding stays open.

#### Scenario AC-180: A lost comment does not stop the approval
- **GIVEN:** A comment whose words can no longer be read.
- **WHEN:** The owner approves the spec.
- **THEN:** The loss is reported, no words are invented and the approval goes on.

#### Scenario AC-181: A raised severity survives a ruling without one
- **GIVEN:** A finding reported as `MINOR`, ruled `MAJOR` and then left to the owner.
- **WHEN:** The author records it as `MINOR` without agreement.
- **THEN:** Nothing is recorded.

#### Scenario AC-182: A reviewer's later escalation counts
- **GIVEN:** A finding ruled `MINOR` that the reviewer lists as an open `MAJOR` in the next round.
- **WHEN:** The author records it as `MINOR` again without agreement.
- **THEN:** Nothing is recorded.

#### Scenario AC-183: New evidence against an owner ruling needs an answer
- **GIVEN:** A finding the owner ruled on, which the reviewer lists as open in a later round.
- **WHEN:** The completeness check runs.
- **THEN:** It names the finding and that round.

#### Scenario AC-184: Unusual line separators do not break the record
- **GIVEN:** An owner comment with a Unicode line separator inside.
- **WHEN:** The comment is read again.
- **THEN:** The words are the same and later comments can still be recorded.

#### Scenario AC-185: An unclear answer from Git refuses the comment
- **GIVEN:** A ledger where Git fails without saying that it is outside a repository.
- **WHEN:** An owner comment is recorded.
- **THEN:** It is refused.

#### Scenario AC-186: An escalation after a rejection counts
- **GIVEN:** A finding reported as `MINOR` and rejected, which the reviewer lists as an open `MAJOR` in the next round.
- **WHEN:** The author accepts it as `MINOR` without agreement.
- **THEN:** Nothing is recorded.

#### Scenario AC-187: Antigravity reviewer has no MCP tools
- **GIVEN:** A user whose Antigravity setup has MCP servers, and a review round with `agy`.
- **WHEN:** The reviewer calls an MCP tool.
- **THEN:** The call is denied, and the reviewer can still read files and finish the round with a verdict.

#### Scenario AC-188: Empty reply shows its reason
- **GIVEN:** A reviewer CLI that reports success, returns no text and writes a reason to its error output.
- **WHEN:** The round ends.
- **THEN:** The runner exits `4` and prints that reason.

#### Scenario AC-189: Antigravity reviewer has no URL access
- **GIVEN:** A review round with `agy`.
- **WHEN:** The reviewer tries to open a web page by its URL.
- **THEN:** The call is denied.

#### Scenario AC-190: Every reviewer prompt states the tool limits
- **GIVEN:** A design discussion with an external reviewer.
- **WHEN:** The skill starts a reviewer conversation, including a restart without history.
- **THEN:** The prompt forbids MCP tools and resources, URL access, web search, subagents, workflows and schedules, even when a rule or hook asks for them.

#### Scenario AC-191: Empty reply reason hides secrets
- **GIVEN:** A reviewer CLI that reports success, returns no text and writes a reason that contains a known secret pattern.
- **WHEN:** The round ends.
- **THEN:** The printed reason shows the secret masked.

#### Scenario AC-192: Reviewed folder cannot start commands
- **GIVEN:** A reviewed folder that the user trusts and that holds hooks and MCP servers for the reviewer CLI.
- **WHEN:** A reviewer round runs with `agy`, `claude` or `codex`.
- **THEN:** None of those hooks and MCP servers starts.

#### Scenario AC-193: Reviewed files stay readable
- **GIVEN:** A reviewed folder and a prompt that names a file in it by relative path.
- **WHEN:** A reviewer round runs with `agy`, `claude` or `codex`.
- **THEN:** The reviewer reads that file.

#### Scenario AC-194: Older Antigravity conversation is refused
- **GIVEN:** A ledger whose `agy` conversation was started by a version that opened the reviewed folder directly.
- **WHEN:** The next round asks to resume that conversation.
- **THEN:** The runner exits `8` without starting the reviewer and asks for a new conversation.

---

### Group K: Alternatives, Decision Summary & Decision Record (`FR-07`–`FR-09`)

#### Scenario AC-195: Reviewer gives its own options first
- **GIVEN:** A design discussion with one decision that is costly to reverse.
- **WHEN:** The reviewer answers the first round.
- **THEN:** Its options for that decision come before its findings.

#### Scenario AC-196: The author's options are held back (deprecated: the short skill leaves this to the model)
- **GIVEN:** An author who recorded two alternatives before the first round.
- **WHEN:** The first prompt is written.
- **THEN:** It says that the author has options but does not contain them.

#### Scenario AC-198: No alternative is invented
- **GIVEN:** A listed decision with only one workable option.
- **WHEN:** The options are compared.
- **THEN:** The record says that there is no real alternative and why.

#### Scenario AC-199: More than three decisions are compared
- **GIVEN:** A discussion with ten decisions that are costly to reverse and enough budget.
- **WHEN:** The discussion ends.
- **THEN:** Each of the ten has a recorded comparison.

#### Scenario AC-201: A finished spec is also checked
- **GIVEN:** An existing spec that had no design discussion.
- **WHEN:** It is reviewed directly.
- **THEN:** The reviewer gives options for its main decisions.

#### Scenario AC-202: A decision is understandable without the technique
- **GIVEN:** A decision about a file format the owner does not know.
- **WHEN:** The summary is shown.
- **THEN:** It explains the term and states the effect on the owner or user.

#### Scenario AC-203: The owner's decisions come first
- **GIVEN:** Thirty decisions, of which two need the owner's answer.
- **WHEN:** The summary is shown.
- **THEN:** The two are explained in full before the other twenty-eight are listed or counted.

#### Scenario AC-204: Silence is not agreement
- **GIVEN:** A decision the reviewer did not mention.
- **WHEN:** The summary is shown.
- **THEN:** The view of that model is "no view given".

#### Scenario AC-205: Disagreement comes first (deprecated: the short skill leaves this to the model)
- **GIVEN:** Three owner decisions, one of which the models disagree on.
- **WHEN:** The summary is shown.
- **THEN:** The disputed decision is the first one.

#### Scenario AC-206: A weak basis is announced
- **GIVEN:** A decision that is hard to reverse and rests on model views only.
- **WHEN:** The summary is shown.
- **THEN:** It warns the owner that nothing was tested or looked up.

#### Scenario AC-209: The question is kept with the answer
- **GIVEN:** A summary with one decision that the owner answers with "yes".
- **WHEN:** The ledger is read later.
- **THEN:** The decision text as shown is found through the ID in the answer.

#### Scenario AC-210: The summary is saved before it is shown
- **GIVEN:** A run that stops right after the summary was shown.
- **WHEN:** The ledger is opened.
- **THEN:** It holds the decisions that were shown.

#### Scenario AC-213: A later problem is added to its decision
- **GIVEN:** A problem with evidence that a recorded decision caused it.
- **WHEN:** The agent finishes the investigation.
- **THEN:** The decision has an outcome with the evidence and the step that let the problem through.

#### Scenario AC-214: An unproven cause stays unknown
- **GIVEN:** A problem without evidence of which step let it through.
- **WHEN:** The outcome is recorded.
- **THEN:** The step is unknown.

#### Scenario AC-215: An open decision is listed as waiting
- **GIVEN:** A decision that was shown and not answered yet, and no other gap.
- **WHEN:** The completeness check runs.
- **THEN:** It lists the decision as waiting and reports no missing record.

#### Scenario AC-218: An older ledger can continue
- **GIVEN:** A ledger with owner comments and no decision file.
- **WHEN:** The discussion is continued.
- **THEN:** It continues without an error about the missing file.

#### Scenario AC-219: No extra round without a new alternative (deprecated: the short skill leaves this to the model)
- **GIVEN:** A first round that ends the discussion, and an author without a further alternative.
- **WHEN:** The options are compared.
- **THEN:** The discussion ends without another round.

#### Scenario AC-220: A strong new alternative gets one more round (deprecated: the short skill leaves this to the model)
- **GIVEN:** A first round that ends the discussion, enough budget, and an author alternative that the reviewer has not seen and that could change the recommendation.
- **WHEN:** The options are compared.
- **THEN:** One more round shows it to the reviewer.

#### Scenario AC-222: Options seen before are not called independent (deprecated: the short skill leaves this to the model)
- **GIVEN:** A spec that lists the author's rejected options.
- **WHEN:** The reviewer has read it and gives its options.
- **THEN:** The record says that they were not independent.

#### Scenario AC-223: A small visible change is not asked
- **GIVEN:** A reversible wording choice that a user can see.
- **WHEN:** The summary is shown.
- **THEN:** It is listed as settled, with its visible effect, and asks nothing.

#### Scenario AC-227: An answer does not cover a changed text
- **GIVEN:** A decision answered with "yes" whose text then changed.
- **WHEN:** The changed decision is saved.
- **THEN:** It is waiting for an answer, and the original text with its answer is still there.

#### Scenario AC-230: Yes to all does not approve the spec
- **GIVEN:** A summary without a question about approving the spec.
- **WHEN:** The owner answers "yes to all".
- **THEN:** No approval is recorded for the spec.

#### Scenario AC-231: A stopped run shows its open question again
- **GIVEN:** A run that stopped after a decision was saved and before it was answered.
- **WHEN:** The run is continued and the decision still applies.
- **THEN:** The question is shown again.

#### Scenario AC-233: Work waits when the record fails
- **GIVEN:** A decision that cannot be saved.
- **WHEN:** The owner answers it.
- **THEN:** Work that depends on it starts only after the owner agrees to go on without the record.

#### Scenario AC-235: A secret is masked before it is shown
- **GIVEN:** A decision whose text contains a known secret pattern.
- **WHEN:** The summary is shown.
- **THEN:** The shown text and the saved text both have it masked.

#### Scenario AC-237: Finding statistics stay the same
- **GIVEN:** A ledger with outcomes of findings.
- **WHEN:** An outcome is added to a decision.
- **THEN:** The statistics count the same outcomes of findings as before.

#### Scenario AC-238: An answer to an unseen text is not applied
- **GIVEN:** A shown proposal, and a changed one that was saved before the run stopped.
- **WHEN:** The owner returns with "yes to all".
- **THEN:** The changed proposal is shown and asked before the agent acts on it.

#### Scenario AC-239: A private record is refused when Git cannot be checked
- **GIVEN:** A ledger inside a repository folder, and no Git command available.
- **WHEN:** A decision or an owner comment is saved.
- **THEN:** The save is refused with the reason.

#### Scenario AC-241: The bad result is said plainly
- **GIVEN:** A decision that makes some results wrong for the user.
- **WHEN:** The summary is shown.
- **THEN:** It says that the user will see wrong results and how likely that is.

#### Scenario AC-242: Priorities come before the recommendation (deprecated: the short skill leaves this to the model)
- **GIVEN:** A decision that is hard to reverse, and an unknown priority of the owner that could change the recommendation.
- **WHEN:** The agent brings it to the owner.
- **THEN:** It asks for the priority before it shows the recommendation.

#### Scenario AC-244: The agent's own limits are shown
- **GIVEN:** A spec with a non-goal that the agent added and that limits what a user gets.
- **WHEN:** The summary is shown.
- **THEN:** It names the non-goal as chosen by the agent.

#### Scenario AC-245: A limit the agent chose does not close a finding
- **GIVEN:** A finding with a newly found harm, and a limit chosen by the agent that forbids the fix.
- **WHEN:** The author rules on the finding.
- **THEN:** The limit is compared again as a decision.

#### Scenario AC-246: A mistaken statement of the owner is raised
- **GIVEN:** An owner statement that the code contradicts.
- **WHEN:** The agent works on the spec.
- **THEN:** It names the contradiction with the evidence and asks.

#### Scenario AC-247: A rule in doubt is still followed
- **GIVEN:** A rule stated by the owner that the agent thinks is wrong.
- **WHEN:** The owner has not answered yet.
- **THEN:** The agent does not act against the rule.

#### Scenario AC-248: An approved rule is not changed by its author
- **GIVEN:** An approved spec with a rule that the agent chose itself and now thinks is wrong.
- **WHEN:** The agent works on the feature.
- **THEN:** It raises the point and leaves the rule unchanged until the change is approved.

#### Scenario AC-249: A rejected option waits for the owner
- **GIVEN:** A rejected option in the PRD and new evidence for it.
- **WHEN:** The agent finds the evidence.
- **THEN:** It reports the record and the evidence without proposing the option again.

#### Scenario AC-250: A blocker returns to `CRITICAL` when the author gives in
- **GIVEN:** A `BLOCKER` the author wanted to lower, and a reviewer who refused.
- **WHEN:** The author accepts the refusal and rules again.
- **THEN:** The latest decision of the finding is `CRITICAL` with severity `BLOCKER`.

#### Scenario AC-251: A spec that allows a harmful implementation
- **GIVEN:** A spec whose scenarios all pass for an implementation that loses a user's data, publishes something by accident, or reports success after a failure.
- **WHEN:** `faber-discuss` reviews the spec.
- **THEN:** The reviewer's prompt asks for such implementations, and each one the reviewer names is a finding with the scenario that would exclude it.
