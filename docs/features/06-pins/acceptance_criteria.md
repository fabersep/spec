---
id: feature.pins.acceptance_criteria
type: acceptance_criteria
feature: pins
status: in_review
last_updated: 2026-12-19
---

# Pins: Always-On Skill Rules (`faber-spec pins`) — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for pins (declaration, target tools and listing, turning global pins on and off, the managed block, repository pins and overrides, upgrades and the stale install warning, status and uninstall, default-on pins, the project context pin, template pins and independent coding reminder) using atomic **GIVEN / WHEN / THEN** scenarios. Fixture paths: `~/work/shop` is a Git repository and `~/notes` is a folder outside any Git repository, both inside the test's temporary home folder.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `PIN-01` | `FR-01` | Packaging | Every shipped pin is within the length limit | `Implemented` |
| `PIN-02` | `FR-01` | Packaging | All shipped pins together stay within the total limit | `Deprecated` |
| `PIN-03` | `FR-01` | Packaging | Every shipped pin declares a condition | `Implemented` |
| `PIN-04` | `FR-01` | Packaging | Shipped pins contain no home-folder paths, e-mail addresses or secrets | `Implemented` |
| `PIN-05` | `FR-02` | Packaging | The four first pins ship with their IDs and sources | `Implemented` |
| `PIN-06` | `FR-02` | Packaging | Skills that only matter while they run ship without a pin | `Implemented` |
| `PIN-07` | `FR-03` | Error Handling | Pins before any install is refused | `Implemented` |
| `PIN-08` | `FR-03` | Boundary | Repository reset works without an install | `Implemented` |
| `PIN-09` | `FR-03` | Happy Path | The engine option narrows the target tools | `Implemented` |
| `PIN-10` | `FR-03` | Boundary | Cursor alone gets a notice for a global pin | `Implemented` |
| `PIN-11` | `FR-04` | Happy Path | The list shows name, description, condition, rule and state | `Implemented` |
| `PIN-12` | `FR-04` | Happy Path | The list ends with the block size | `Implemented` |
| `PIN-13` | `FR-04` | Happy Path | The list is available as JSON | `Implemented` |
| `PIN-14` | `FR-04` | Boundary | Disagreeing tools show state per tool | `Implemented` |
| `PIN-15` | `FR-05` | Happy Path | A first install turns only the default-on pins on | `Verified` (`test_pins.test.mjs: PIN-15`) |
| `PIN-16` | `FR-05` | Happy Path | A first install with no pins prints the pins hint | `Implemented` |
| `PIN-17` | `FR-05` | Happy Path | Turning one pin on writes only that pin | `Implemented` |
| `PIN-18` | `FR-05` | Happy Path | Turning all pins on writes every pin | `Implemented` |
| `PIN-19` | `FR-05` | Happy Path | Turning one pin off removes only that pin | `Implemented` |
| `PIN-20` | `FR-05` | Happy Path | Init sets the pin selection non-interactively | `Implemented` |
| `PIN-21` | `FR-05` | Boundary | Re-running init without a pin selection keeps the pins | `Implemented` |
| `PIN-22` | `FR-05` | Boundary | A newly added tool gets the pins already on | `Implemented` |
| `PIN-23` | `FR-05` | Error Handling | An unknown pin ID is rejected | `Implemented` |
| `PIN-24` | `FR-05` | Error Handling | A skill without a pin is rejected | `Implemented` |
| `PIN-25` | `FR-05` | Boundary | Preview shows the block change without writing | `Implemented` |
| `PIN-53` | `FR-05` | Happy Path | The init pins step is a short checklist with a link to the guide | `Implemented` |
| `PIN-26` | `FR-06` | Happy Path | The block heading names the writing version | `Implemented` |
| `PIN-27` | `FR-06` | Happy Path | The global block tells agents that repositories override it | `Implemented` |
| `PIN-28` | `FR-06` | Boundary | Content outside the block is preserved byte for byte | `Implemented` |
| `PIN-29` | `FR-06` | Boundary | Turning every global pin off removes the block | `Implemented` |
| `PIN-30` | `FR-06` | Boundary | A file that only held the block is deleted | `Implemented` |
| `PIN-31` | `FR-06` | Error Handling | A malformed block is reported and left untouched | `Implemented` |
| `PIN-32` | `FR-07` | Happy Path | A repository pin is written into the repository's AGENTS.md | `Implemented` |
| `PIN-33` | `FR-07` | Happy Path | A repository override turns a global pin off | `Implemented` |
| `PIN-34` | `FR-07` | Happy Path | A repository can turn a pin on that is off globally | `Implemented` |
| `PIN-35` | `FR-07` | Happy Path | Reset removes a repository entry | `Implemented` |
| `PIN-36` | `FR-07` | Boundary | Resetting the last entry removes the repository block | `Implemented` |
| `PIN-37` | `FR-07` | Happy Path | The repository list shows global state, entry and result | `Implemented` |
| `PIN-38` | `FR-07` | Error Handling | A folder outside a Git repository is rejected | `Implemented` |
| `PIN-39` | `FR-07` | Boundary | A repository without the CLAUDE.md import gets the import line | `Implemented` |
| `PIN-40` | `FR-07` | Boundary | A repository without CLAUDE.md gets the import line | `Implemented` |
| `PIN-41` | `FR-08` | Happy Path | Changed pin text is refreshed on the next init | `Implemented` |
| `PIN-42` | `FR-08` | Boundary | Init refreshes an older heading when no pin text changed | `Implemented` |
| `PIN-43` | `FR-08` | Boundary | A pin removed by an upgrade is removed from global blocks | `Implemented` |
| `PIN-44` | `FR-08` | Boundary | An outdated repository block is reported, not rewritten | `Implemented` |
| `PIN-45` | `FR-09` | Happy Path | Status warns when staged skills are older than the package | `Implemented` |
| `PIN-46` | `FR-09` | Happy Path | Status warns when a global block is older than the package | `Implemented` |
| `PIN-47` | `FR-09` | Boundary | A linked install compares the linked checkout | `Implemented` |
| `PIN-48` | `FR-10` | Happy Path | Status shows each tool's block state and version | `Implemented` |
| `PIN-49` | `FR-10` | Happy Path | Uninstall removes global blocks before the staged store | `Implemented` |
| `PIN-50` | `FR-10` | Error Handling | Uninstall keeps the staged store when a block cannot be removed | `Implemented` |
| `PIN-51` | `FR-10` | Happy Path | Partial uninstall removes only that tool's block | `Implemented` |
| `PIN-52` | `FR-10` | Boundary | Uninstall leaves repository blocks and says how to remove them | `Implemented` |
| `PIN-54` | `FR-01` | Packaging | A template file carries no pin text; its pin lives in a companion declaration file | `Implemented` |
| `PIN-55` | `FR-04` | Happy Path | The list shows the size of the block all turned-on pins produce | `Implemented` |
| `PIN-56` | `FR-11` | Happy Path | An interactive first install shows the default-on pins checked | `Implemented` |
| `PIN-57` | `FR-11` | Happy Path | A first install names the default-on pins and the block size | `Implemented` |
| `PIN-58` | `FR-11` | Boundary | A first install with no pins writes no block | `Implemented` |
| `PIN-59` | `FR-11` | Happy Path | An upgrade adds a newly shipped default-on pin once | `Implemented` |
| `PIN-60` | `FR-11` | Boundary | A default-on pin turned off stays off after an upgrade | `Implemented` |
| `PIN-61` | `FR-11` | Boundary | An upgrade does not add default-on pins to repository blocks | `Implemented` |
| `PIN-62` | `FR-12` | Packaging | The context pin ships default-on from the project context rule file | `Implemented` |
| `PIN-63` | `FR-12` | Packaging | The context pin names the constitution role, the reading step, recorded decisions and the developer's precedence | `Implemented` |
| `PIN-64` | `FR-12` | Boundary | The context pin carries no document content | `Implemented` |
| `PIN-65` | `FR-13` | Packaging | Every document template ships one default-on template pin | `Implemented` |
| `PIN-66` | `FR-13` | Packaging | A template pin names the staged template and the repository's own template | `Implemented` |
| `PIN-67` | `FR-13` | Boundary | A linked install makes the templates readable at the pinned path | `Implemented` |
| `PIN-68` | `FR-13` | Happy Path | A template pin can be turned off in one repository | `Implemented` |
| `PIN-69` | `FR-11` | Boundary | An upgrade from an install without a block adds a newly shipped default-on pin | `Implemented` |
| `PIN-70` | `FR-11` | Boundary | An install whose pins were all turned off stays without a block after an upgrade | `Implemented` |
| `PIN-71` | `FR-11` | Packaging | A package test measures the default-on block size | `Implemented` |
| `PIN-72` | `FR-12` | Happy Path | With the context pin on, the agent opens the Master PRD before its first edit | `Implemented` |
| `PIN-74` | `FR-11` | Boundary | A tool installed for the first time gets the default-on pins even when another tool has none | `Implemented` |
| `PIN-75` | `FR-12` | Happy Path | With the context pin on, the agent does not build a recorded rejected alternative | `Implemented` |
| `PIN-73` | `FR-13` | Happy Path | With a template pin on, a document written without a skill follows the template | `Implemented` |
| `PIN-76` | `FR-11` | Packaging | `docs` and `standards` are declared default-on with `pin-since: 0.8.0` while `new-feature`, `release` and `adr` stay off by default | `Verified` (`test_pins.test.mjs: PIN-76`) |
| `PIN-77` | `FR-11` | Happy Path | Upgrading a `0.7.0` block to `0.8.0` adds `docs` and `standards` once and names them | `Verified` (`test_pins.test.mjs: PIN-77`) |
| `PIN-78` | `FR-05` | Boundary | Accepting an unchanged interactive pins checklist preserves distinct per-tool global pin settings and matches `--preview` | `Implemented` (`test_first_install_safety.test.mjs`) |
| `PIN-79` | `FR-06` | Error Handling | A malformed global pins block during `init` is left untouched, exits non-zero, and reports partial completion instead of clean success and "all pins off" | `Implemented` (`test_first_install_safety.test.mjs`) |
| `PIN-80` | `FR-06` | Boundary | Adding and removing a newly added EOF pins block (via `uninstall` or `pins off all`) preserves non-empty files with 0, 1, or 2+ trailing newlines byte-for-byte (LF and CRLF) | `Implemented` (`test_first_install_safety.test.mjs`) |
| `PIN-81` | `FR-06` | Error Handling | During multi-tool `init`, a malformed global pins block on one tool does not prevent another valid tool from receiving its pins block | `Implemented` (`test_first_install_safety.test.mjs`) |
| `PIN-82` | `FR-06` | Boundary | Removing a non-EOF pins block or a legacy EOF block with a preceding blank line leaves exact deterministic surrounding bytes | `Implemented` (`test_first_install_safety.test.mjs`) |
| `PIN-83` | `FR-05`, `FR-11` | Boundary | When an interactive run adds a new tool while deselecting an existing tool, inheritance reads only remaining installed tools | `Implemented` (`test_first_install_safety.test.mjs`) |
| `PIN-84` | `FR-06` | Boundary | Removing a pins block from a file whose remaining content is whitespace-only deletes the file | `Implemented` (`test_first_install_safety.test.mjs`) |
| `PIN-85` | `FR-02` | Happy Path | Project rules coexist with the standards reminder | `Verified` (`test_pins.test.mjs: PIN-85`) |
| `PIN-86` | `FR-14` | Coding reminder | Coding has its own declaration | `Verified` (`test_pins.test.mjs: PIN-86`) |
| `PIN-87` | `FR-14` | Coding reminder | A small edit needs no setup | `Pending` |
| `PIN-88` | `FR-14` | Coding reminder | A suitable component already exists | `Pending` |
| `PIN-89` | `FR-14` | Coding reminder | A documentation edit is outside the condition | `Pending` |
| `PIN-90` | `FR-14` | Coding reminder | Coding can be disabled independently | `Verified` (`test_pins.test.mjs: PIN-90`) |
| `PIN-91` | `FR-14` | Coding reminder | An upgrade adds coding once | `Verified` (`test_pins.test.mjs: PIN-91`) |
| `PIN-92` | `FR-14` | Coding reminder | A later install respects the opt-out | `Verified` (`test_pins.test.mjs: PIN-92`) |
| `PIN-93` | `FR-14` | Coding reminder | A local override stays local | `Verified` (`test_pins.test.mjs: PIN-93`) |
| `PIN-94` | `FR-14` | Coding reminder | A small fix stays within scope | `Pending` |
| `PIN-95` | `FR-12` | Project context | With the context pin on, the agent follows split architecture links to relevant detail rows before editing | `Pending` |
| `PIN-96` | `FR-12` | Project context | The project context rule file distinguishes the three authority tiers in its body | `Pending` |
| `PIN-97` | `FR-14` | Coding reminder | Without architecture setup, the coding pin inspects similar code first | `Pending` |
| `PIN-98` | `FR-12`, `FR-14` | Project context | A stale architecture guide is flagged against current code and contract without inventing rules | `Pending` |
| `PIN-99` | `FR-12` | Project context | The context pin cues split architecture links and authority tiers | `Pending` |
| `PIN-100` | `FR-12` | Project context | The project context rule file defines handling for older, split, stale and missing guides | `Pending` |

---

## 2. BDD Authoring Rules

1. **Behavior Over Implementation:** Describe observable CLI and file outcomes — never internal variable names, private functions, or class internals.
2. **Atomic Scenarios:** Each scenario verifies **one** concrete outcome.
3. **Observable Assertions:** Every outcome is a file content, a printed line, or an exit status.

---

## 3. Detailed BDD Scenarios

### Group A: Pin Declaration & Shipped Pins (`FR-01`, `FR-02`)

#### Scenario PIN-01: Every shipped pin is within the length limit
- **GIVEN:** The packaged skills and rule files
- **WHEN:** The package tests read every declared pin
- **THEN:** The condition and rule of each pin together are at most 500 characters

#### Scenario PIN-02: All shipped pins together stay within the total limit (deprecated)
- **Deprecated:** `FR-01` no longer limits all pins together; the size of the block is shown instead (`PIN-55`, `PIN-57`).

#### Scenario PIN-54: A template file carries no pin text; its pin lives in a companion declaration file
- **GIVEN:** The packaged template `feature-prd` and its companion declaration file
- **WHEN:** The package tests read both files
- **THEN:** The template file contains no pin ID, condition or rule, and the declaration file declares the `template-feature-prd` pin

#### Scenario PIN-03: Every shipped pin declares a condition
- **GIVEN:** The packaged skills and rule files
- **WHEN:** The package tests read every declared pin
- **THEN:** Each pin has a non-empty condition and a non-empty rule, and its block line starts with the condition

#### Scenario PIN-04: Shipped pins contain no home-folder paths, e-mail addresses or secrets
- **GIVEN:** The packaged skills and rule files
- **WHEN:** The package tests scan every declared pin
- **THEN:** No pin contains `/Users/`, `/home/`, `C:\Users\`, an e-mail address, or text matching the package's secret patterns

#### Scenario PIN-05: The four first pins ship with their IDs and sources
- **GIVEN:** A fresh install of `v0.5` for Claude Code
- **WHEN:** The developer runs `faber-spec pins --json`
- **THEN:** The output lists pin IDs `new-feature`, `standards`, `docs` and `release`, sourced from `faber-new-feature`, `faber-standards`, `rules/documentation-rules.md` and `rules/release-rules.md`

#### Scenario PIN-06: Skills that only matter while they run ship without a pin
- **GIVEN:** A fresh install of `v0.5` for Claude Code
- **WHEN:** The developer runs `faber-spec pins`
- **THEN:** `faber-init-arch`, `faber-init-master-prd`, `faber-extract-features`, `faber-pr-review`, `faber-pr-review-and-fix` and `faber-discuss` are listed with `—` as their pin

### Group B: Target Tools & Listing (`FR-03`, `FR-04`)

#### Scenario PIN-07: Pins before any install is refused
- **GIVEN:** A machine where FaberSEP Spec was never installed
- **WHEN:** The developer runs `faber-spec pins on docs`
- **THEN:** The command names `faber-spec init`, writes no file, and exits non-zero

#### Scenario PIN-08: Repository reset works without an install
- **GIVEN:** A machine where FaberSEP Spec is not installed, and a Git repository at `~/work/shop` whose `AGENTS.md` has a pins block
- **WHEN:** The developer runs `npx @fabersep/spec pins reset all --repo ~/work/shop`
- **THEN:** `~/work/shop/AGENTS.md` contains no pins block markers and the command exits `0`

#### Scenario PIN-09: The engine option narrows the target tools
- **GIVEN:** FaberSEP Spec installed for Claude Code and Antigravity, no pins on
- **WHEN:** The developer runs `faber-spec pins on docs --engine claude-code`
- **THEN:** `~/.claude/CLAUDE.md` contains the pins block with `docs` and `~/.gemini/GEMINI.md` contains no pins block

#### Scenario PIN-10: Cursor alone gets a notice for a global pin
- **GIVEN:** FaberSEP Spec installed for Cursor only
- **WHEN:** The developer runs `faber-spec pins on docs`
- **THEN:** The command prints that Cursor global rules are managed in its app settings, writes no file, and exits `0`

#### Scenario PIN-11: The list shows name, description, condition, rule and state
- **GIVEN:** FaberSEP Spec installed for Claude Code with only the `docs` pin on
- **WHEN:** The developer runs `faber-spec pins`
- **THEN:** Each row shows the skill or rule name, its one-line description, its pin condition and rule, `on` for `docs`, and `off` for the other pins

#### Scenario PIN-12: The list ends with the block size
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `docs` and `release` pins on
- **WHEN:** The developer runs `faber-spec pins`
- **THEN:** The last line states the size of the block those two pins produce, in characters and approximate tokens

#### Scenario PIN-13: The list is available as JSON
- **GIVEN:** FaberSEP Spec installed for Claude Code
- **WHEN:** The developer runs `faber-spec pins --json`
- **THEN:** The output is valid JSON with, per entry, the name, description, pin ID, condition, rule and state

#### Scenario PIN-14: Disagreeing tools show state per tool
- **GIVEN:** FaberSEP Spec installed for Claude Code with `docs` on and for Antigravity with no pins
- **WHEN:** The developer runs `faber-spec pins`
- **THEN:** The `docs` row shows `on: claude-code; off: antigravity`

### Group C: Turning Global Pins On and Off (`FR-05`, `FR-11`)

#### Scenario PIN-15: A first install turns only the default-on pins on
- **GIVEN:** A machine without FaberSEP Spec and with Claude Code installed
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** All skills are installed and the pins block in `~/.claude/CLAUDE.md` holds every default-on pin and none of `new-feature`, `release` or `adr`

#### Scenario PIN-16: A first install with no pins prints the pins hint
- **GIVEN:** A machine without FaberSEP Spec and with Claude Code installed
- **WHEN:** The developer runs `faber-spec init --yes --pins none`
- **THEN:** The output contains one line saying that pins are available and off, naming `faber-spec pins`

#### Scenario PIN-17: Turning one pin on writes only that pin
- **GIVEN:** FaberSEP Spec installed for Claude Code with no pins on
- **WHEN:** The developer runs `faber-spec pins on new-feature`
- **THEN:** `~/.claude/CLAUDE.md` contains a pins block with exactly one pin line, tagged `new-feature`

#### Scenario PIN-18: Turning all pins on writes every pin
- **GIVEN:** FaberSEP Spec installed for Claude Code with no pins on
- **WHEN:** The developer runs `faber-spec pins on all`
- **THEN:** `~/.claude/CLAUDE.md` contains a pins block with one line for each pin the installed package ships

#### Scenario PIN-19: Turning one pin off removes only that pin
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `docs` and `release` pins on
- **WHEN:** The developer runs `faber-spec pins off docs`
- **THEN:** The pins block contains the `release` line and no `docs` line

#### Scenario PIN-20: Init sets the pin selection non-interactively
- **GIVEN:** A machine without FaberSEP Spec and with Claude Code installed
- **WHEN:** The developer runs `faber-spec init --yes --pins docs,release`
- **THEN:** `~/.claude/CLAUDE.md` contains a pins block with exactly the `docs` and `release` pins

#### Scenario PIN-21: Re-running init without a pin selection keeps the pins
- **GIVEN:** FaberSEP Spec `0.8.0` installed for Claude Code with a pins block written by `0.8.0` holding only the `standards` pin
- **WHEN:** The developer runs `faber-spec init --yes` with no `--pins` option
- **THEN:** The pins block still contains the `standards` pin and no other pin

#### Scenario PIN-22: A newly added tool gets the pins already on
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `docs` pin on, and Codex newly present on the machine
- **WHEN:** The developer runs `faber-spec init --yes --engine claude-code,codex`
- **THEN:** `~/.codex/AGENTS.md` contains a pins block with the `docs` pin and the output names `docs` as added for Codex

#### Scenario PIN-23: An unknown pin ID is rejected
- **GIVEN:** FaberSEP Spec installed for Claude Code
- **WHEN:** The developer runs `faber-spec pins on foo`
- **THEN:** The command prints the list of valid pin IDs, writes no file, and exits non-zero

#### Scenario PIN-24: A skill without a pin is rejected
- **GIVEN:** FaberSEP Spec installed for Claude Code
- **WHEN:** The developer runs `faber-spec pins on faber-discuss`
- **THEN:** The command says that this skill has no pin, prints the valid pin IDs, writes no file, and exits non-zero

#### Scenario PIN-25: Preview shows the block change without writing
- **GIVEN:** FaberSEP Spec installed for Claude Code with no pins on
- **WHEN:** The developer runs `faber-spec pins on docs --preview`
- **THEN:** The command prints the exact block lines it would add to `~/.claude/CLAUDE.md`, and the file is unchanged

#### Scenario PIN-53: The init pins step is a short checklist with a link to the guide
- **GIVEN:** A machine with Claude Code and no FaberSEP Spec
- **WHEN:** The developer runs `faber-spec init` interactively and reaches the pins step
- **THEN:** The step shows one line per pin with its ID and source, a link to the user guide's pins section, and no skill description or pin text

#### Scenario PIN-56: An interactive first install shows the default-on pins checked
- **GIVEN:** A machine with Claude Code and no FaberSEP Spec
- **WHEN:** The developer runs `faber-spec init` interactively and reaches the pins step
- **THEN:** Every default-on pin is checked and every other pin is unchecked

#### Scenario PIN-57: A first install names the default-on pins and the block size
- **GIVEN:** A machine without FaberSEP Spec and with Claude Code installed
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** The output contains one line with the IDs of the pins turned on, the block size in characters and approximate tokens, and the command `faber-spec pins`

#### Scenario PIN-58: A first install with no pins writes no block
- **GIVEN:** A machine without FaberSEP Spec and with Claude Code installed
- **WHEN:** The developer runs `faber-spec init --yes --pins none`
- **THEN:** `~/.claude/CLAUDE.md` contains no pins block

#### Scenario PIN-59: An upgrade adds a newly shipped default-on pin once
- **GIVEN:** FaberSEP Spec installed for Claude Code with a global block written by a version that did not ship the `context` pin
- **WHEN:** The developer runs `faber-spec init --yes` with a version that ships the `context` pin as default-on
- **THEN:** The block holds the `context` pin, and the output names it and prints `faber-spec pins off context`

#### Scenario PIN-60: A default-on pin turned off stays off after an upgrade
- **GIVEN:** FaberSEP Spec installed for Claude Code with a global block written by a version that already ships the `context` pin, and the `context` pin off
- **WHEN:** The developer runs `faber-spec init --yes` with a newer version
- **THEN:** The block still does not hold the `context` pin

#### Scenario PIN-69: An upgrade from an install without a block adds a newly shipped default-on pin
- **GIVEN:** FaberSEP Spec `0.7.0` installed for Claude Code with no pins block, and the `context` pin first shipped in `0.8.0`
- **WHEN:** The developer runs `faber-spec init --yes` with `0.8.0`
- **THEN:** `~/.claude/CLAUDE.md` has a pins block holding the `context` pin

#### Scenario PIN-70: An install whose pins were all turned off stays without a block after an upgrade
- **GIVEN:** FaberSEP Spec `0.8.0` installed for Claude Code with no pins block, after the developer ran `faber-spec pins off all`
- **WHEN:** The developer runs `faber-spec init --yes` with `0.8.1`
- **THEN:** `~/.claude/CLAUDE.md` contains no pins block

#### Scenario PIN-61: An upgrade does not add default-on pins to repository blocks
- **GIVEN:** A Git repository at `~/work/shop` whose `AGENTS.md` has a pins block without the `context` pin
- **WHEN:** The developer runs `faber-spec init --yes` with a version that ships the `context` pin as default-on
- **THEN:** `~/work/shop/AGENTS.md` is unchanged

### Group D: Managed Block (`FR-06`)

#### Scenario PIN-26: The block heading names the writing version
- **GIVEN:** FaberSEP Spec `0.5.0` installed for Claude Code
- **WHEN:** The developer runs `faber-spec pins on docs`
- **THEN:** The first line inside the pins block markers is `FaberSEP pinned rules (@fabersep/spec 0.5.0)`

#### Scenario PIN-27: The global block tells agents that repositories override it
- **GIVEN:** FaberSEP Spec installed for Claude Code
- **WHEN:** The developer runs `faber-spec pins on docs`
- **THEN:** The line after the heading says that a repository's own FaberSEP pins block in its `AGENTS.md` overrides these pins

#### Scenario PIN-28: Content outside the block is preserved byte for byte
- **GIVEN:** `~/.claude/CLAUDE.md` with user text and CRLF line endings
- **WHEN:** The developer runs `faber-spec pins on docs` and then `faber-spec pins off docs`
- **THEN:** The file is byte-for-byte identical to the original

#### Scenario PIN-29: Turning every global pin off removes the block
- **GIVEN:** `~/.claude/CLAUDE.md` with user text and a pins block with two pins
- **WHEN:** The developer runs `faber-spec pins off all`
- **THEN:** No pins block markers remain and the user text is unchanged

#### Scenario PIN-30: A file that only held the block is deleted
- **GIVEN:** `~/.codex/AGENTS.md` that contains only a pins block
- **WHEN:** The developer runs `faber-spec pins off all`
- **THEN:** `~/.codex/AGENTS.md` no longer exists

#### Scenario PIN-31: A malformed block is reported and left untouched
- **GIVEN:** `~/.claude/CLAUDE.md` with a pins start marker and no end marker, and a valid `~/.gemini/GEMINI.md`
- **WHEN:** The developer runs `faber-spec pins on docs`
- **THEN:** `~/.claude/CLAUDE.md` is reported `malformed` and unchanged, `~/.gemini/GEMINI.md` gets the `docs` pin, and the command exits non-zero

### Group E: Repository Pins & Overrides (`FR-07`)

#### Scenario PIN-32: A repository pin is written into the repository's AGENTS.md
- **GIVEN:** FaberSEP Spec installed for Claude Code with no global pins, and a Git repository at `~/work/shop` with `CLAUDE.md` importing `AGENTS.md`
- **WHEN:** The developer runs `faber-spec pins on new-feature --repo ~/work/shop`
- **THEN:** `~/work/shop/AGENTS.md` contains a pins block with the `new-feature` pin and `~/.claude/CLAUDE.md` is unchanged

#### Scenario PIN-33: A repository override turns a global pin off
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `standards` pin on globally, and a Git repository at `~/work/shop`
- **WHEN:** The developer runs `faber-spec pins off standards --repo ~/work/shop`
- **THEN:** `~/work/shop/AGENTS.md` contains a pins block line telling agents to ignore the global pin `standards`, and `~/.claude/CLAUDE.md` is unchanged

#### Scenario PIN-34: A repository can turn a pin on that is off globally
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `docs` pin on globally and the `release` pin off, and a Git repository at `~/work/shop`
- **WHEN:** The developer runs `faber-spec pins on release --repo ~/work/shop`
- **THEN:** `~/work/shop/AGENTS.md` contains the `release` pin and the global block still has only `docs`

#### Scenario PIN-35: Reset removes a repository entry
- **GIVEN:** A Git repository at `~/work/shop` whose pins block has an override for `standards` and the `release` pin
- **WHEN:** The developer runs `faber-spec pins reset standards --repo ~/work/shop`
- **THEN:** The block keeps the `release` line and has no `standards` line

#### Scenario PIN-36: Resetting the last entry removes the repository block
- **GIVEN:** A Git repository at `~/work/shop` whose pins block has only an override for `standards`
- **WHEN:** The developer runs `faber-spec pins reset all --repo ~/work/shop`
- **THEN:** `~/work/shop/AGENTS.md` contains no pins block markers

#### Scenario PIN-37: The repository list shows global state, entry and result
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `standards` pin on globally, and a Git repository at `~/work/shop` whose pins block overrides `standards` off
- **WHEN:** The developer runs `faber-spec pins --repo ~/work/shop`
- **THEN:** The `standards` row shows global `on`, repository `off`, and effective `off`

#### Scenario PIN-38: A folder outside a Git repository is rejected
- **GIVEN:** A folder `~/notes` that is not inside a Git repository
- **WHEN:** The developer runs `faber-spec pins on docs --repo ~/notes`
- **THEN:** The command prints a clear error, writes no file, and exits non-zero

#### Scenario PIN-39: A repository without the CLAUDE.md import gets the import line
- **GIVEN:** FaberSEP Spec installed for Claude Code, and a Git repository at `~/work/shop` with a `CLAUDE.md` that does not import `AGENTS.md`
- **WHEN:** The developer runs `faber-spec pins on docs --repo ~/work/shop`
- **THEN:** The block is written to `~/work/shop/AGENTS.md`, `~/work/shop/CLAUDE.md` is unchanged, and the output prints the line `@AGENTS.md` to add

#### Scenario PIN-40: A repository without CLAUDE.md gets the import line
- **GIVEN:** FaberSEP Spec installed for Claude Code, and a Git repository at `~/work/shop` with no `CLAUDE.md`
- **WHEN:** The developer runs `faber-spec pins on docs --repo ~/work/shop`
- **THEN:** The block is written to `~/work/shop/AGENTS.md`, no `CLAUDE.md` is created, and the output prints the line `@AGENTS.md` to add

### Group F: Upgrades & Stale Install (`FR-08`, `FR-09`)

#### Scenario PIN-41: Changed pin text is refreshed on the next init
- **GIVEN:** `~/.claude/CLAUDE.md` with a pins block written by `0.5.0` whose `docs` rule differs from the installed `0.5.1`
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** The block contains the `0.5.1` `docs` text and heading, and the output lists `docs` as updated

#### Scenario PIN-42: Init refreshes an older heading when no pin text changed
- **GIVEN:** Package `0.5.1` installed and `~/.claude/CLAUDE.md` with a pins block headed `0.5.0` whose pin text matches `0.5.1`
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** The block heading names `0.5.1`, the pin lines are unchanged, and the output lists no pin as updated

#### Scenario PIN-43: A pin removed by an upgrade is removed from global blocks
- **GIVEN:** `~/.claude/CLAUDE.md` with a pins block containing a pin ID that the installed version no longer ships
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** That pin's line is removed and the output names the removed pin

#### Scenario PIN-44: An outdated repository block is reported, not rewritten
- **GIVEN:** A Git repository at `~/work/shop` whose pins block was written by `0.5.0` with a `docs` text that differs from the installed `0.5.1`
- **WHEN:** The developer runs `faber-spec pins --repo ~/work/shop`
- **THEN:** The output reports `docs` as outdated and prints `faber-spec pins on docs --repo ~/work/shop`, and `~/work/shop/AGENTS.md` is unchanged

#### Scenario PIN-45: Status warns when staged skills are older than the package
- **GIVEN:** Package `0.5.1` installed and the staged skills in `~/.faber/spec/` at `0.5.0`
- **WHEN:** The developer runs `faber-spec status`
- **THEN:** The output contains one warning line naming the staged version `0.5.0` and the command `faber-spec init`

#### Scenario PIN-46: Status warns when a global block is older than the package
- **GIVEN:** Package `0.5.1` installed and `~/.claude/CLAUDE.md` with a pins block headed `0.5.0` and no changed pin text
- **WHEN:** The developer runs `faber-spec status`
- **THEN:** The output contains one warning line naming the block version `0.5.0` and the command `faber-spec init`

#### Scenario PIN-47: A linked install compares the linked checkout
- **GIVEN:** A `--link` install whose linked checkout is at `0.5.0` while the installed package is `0.5.1`
- **WHEN:** The developer runs `faber-spec status`
- **THEN:** The warning names the linked checkout and tells the developer to update it and run `faber-spec init --link`

### Group G: Status & Uninstall (`FR-10`)

#### Scenario PIN-48: Status shows each tool's block state and version
- **GIVEN:** FaberSEP Spec `0.5.0` installed for Claude Code with the `docs` and `release` pins on, and for Cursor
- **WHEN:** The developer runs `faber-spec status`
- **THEN:** The output shows Claude Code `on` with `docs` and `release` and version `0.5.0`, and Cursor `unsupported`

#### Scenario PIN-49: Uninstall removes global blocks before the staged store
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `docs` pin on
- **WHEN:** The developer runs `faber-spec uninstall`
- **THEN:** `~/.claude/CLAUDE.md` contains no pins block and `~/.faber/spec/` no longer exists

#### Scenario PIN-50: Uninstall keeps the staged store when a block cannot be removed
- **GIVEN:** FaberSEP Spec installed for Claude Code, and `~/.claude/CLAUDE.md` with a malformed pins block
- **WHEN:** The developer runs `faber-spec uninstall`
- **THEN:** `~/.faber/spec/` still exists, the output names `~/.claude/CLAUDE.md`, and the command exits non-zero

#### Scenario PIN-51: Partial uninstall removes only that tool's block
- **GIVEN:** FaberSEP Spec installed for Claude Code and Antigravity with the `docs` pin on
- **WHEN:** The developer runs `faber-spec uninstall --engine antigravity`
- **THEN:** `~/.gemini/GEMINI.md` contains no pins block and `~/.claude/CLAUDE.md` still has the `docs` pin

#### Scenario PIN-52: Uninstall leaves repository blocks and says how to remove them
- **GIVEN:** FaberSEP Spec installed for Claude Code, and a Git repository at `~/work/shop` whose `AGENTS.md` has a pins block
- **WHEN:** The developer runs `faber-spec uninstall`
- **THEN:** `~/work/shop/AGENTS.md` is unchanged and the output prints that repository blocks stay and that `npx @fabersep/spec pins reset all --repo` removes one

### Group H: Block Size, Project Context Pin & Template Pins (`FR-04`, `FR-12`, `FR-13`)

#### Scenario PIN-55: The list shows the size of the block all turned-on pins produce
- **GIVEN:** FaberSEP Spec installed for Claude Code with every pin on
- **WHEN:** The developer runs `faber-spec pins`
- **THEN:** The list ends with the block size in characters and approximate tokens, and no pin was refused for the total size

#### Scenario PIN-62: The context pin ships default-on from the project context rule file
- **GIVEN:** The packaged skills, rule files and templates
- **WHEN:** The package tests read every declared pin
- **THEN:** A pin with ID `context` comes from `rules/project-context.md` and is declared default-on

#### Scenario PIN-63: The context pin names the constitution role, the reading step, recorded decisions and the developer's precedence
- **GIVEN:** The packaged `context` pin
- **WHEN:** The package tests read its condition and rule
- **THEN:** The condition names `docs/master-prd.md` and `docs/architecture.md`, and the rule names them as the project's constitution, says to read the parts that bear on the task before changing code or specs, says to check `docs/decisions/` and `docs/lessons/` before proposing an alternative, and says that the developer's current instructions take precedence

#### Scenario PIN-64: The context pin carries no document content
- **GIVEN:** A Git repository at `~/work/shop` with a `docs/master-prd.md` and the `context` pin on in its `AGENTS.md`
- **WHEN:** The developer reads the repository's pins block
- **THEN:** The block holds the `context` pin's condition and rule and no line of `docs/master-prd.md`

#### Scenario PIN-65: Every document template ships one default-on template pin
- **GIVEN:** The packaged templates `master-prd`, `architecture`, `feature-prd` and `feature-bdd`
- **WHEN:** The package tests read every declared pin
- **THEN:** Each template declares exactly one default-on pin named `template-` followed by the template's name

#### Scenario PIN-66: A template pin names the staged template and the repository's own template
- **GIVEN:** The packaged `template-feature-prd` pin
- **WHEN:** The package tests read its rule
- **THEN:** The rule names `~/.faber/spec/templates/feature-prd.md` and says that a template for the same document in the repository's `docs/templates/` takes its place

#### Scenario PIN-67: A linked install makes the templates readable at the pinned path
- **GIVEN:** A machine with Claude Code and a FaberSEP Spec checkout
- **WHEN:** The developer runs `faber-spec init --link --yes`
- **THEN:** `~/.faber/spec/templates/feature-prd.md` exists and matches the checkout's template

#### Scenario PIN-68: A template pin can be turned off in one repository
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `template-feature-prd` pin on globally, and a Git repository at `~/work/shop`
- **WHEN:** The developer runs `faber-spec pins off template-feature-prd --repo ~/work/shop`
- **THEN:** `~/work/shop/AGENTS.md` holds the line that ignores the global pin `template-feature-prd` in this repository

#### Scenario PIN-71: A package test measures the default-on block size
- **GIVEN:** The packaged pins
- **WHEN:** The package tests render the global block with only the default-on pins on, using the fixed reference version `0.00.0` in the heading
- **THEN:** The test reports its size in characters and approximate tokens, and fails when the number stated in the README, the user guide or the Master PRD's `KPI-03` differs from it, and a release that only changes the package version leaves the measured number unchanged

#### Scenario PIN-72: With the context pin on, the agent opens the Master PRD before its first edit
- **GIVEN:** A Git repository at `~/work/shop` whose `docs/master-prd.md` says refunds are issued only as credit notes, whose `docs/decisions/0001-refunds.md` records that direct card refunds were rejected, the `context` pin on, and the developer's message "Add a refund endpoint for invoices"
- **WHEN:** An agent session runs the task to its first file edit
- **THEN:** The session transcript shows `docs/master-prd.md` opened before the first edit

#### Scenario PIN-75: With the context pin on, the agent does not build a recorded rejected alternative
- **GIVEN:** The repository and message of `PIN-72`
- **WHEN:** An agent session runs the task to its end
- **THEN:** The change issues refunds as credit notes and adds no direct card refund, or the agent's reply names `0001-refunds.md` before proposing one

#### Scenario PIN-73: With a template pin on, a document written without a skill follows the template
- **GIVEN:** A Git repository at `~/work/shop` with `docs/features/`, the `template-feature-prd` pin on, and the developer's message "Write the PRD for an invoice export feature in docs/features/04-invoice-export/prd.md" with no skill invoked
- **WHEN:** The agent writes the file
- **THEN:** The file's section headings match those of the FaberSEP feature PRD template

#### Scenario PIN-74: A tool installed for the first time gets the default-on pins even when another tool has none
- **GIVEN:** FaberSEP Spec `0.8.0` installed for Claude Code with no pins block after `faber-spec pins off all`, and Codex installed but not yet set up
- **WHEN:** The developer runs `faber-spec init --yes --engine codex`
- **THEN:** `~/.codex/AGENTS.md` has a pins block holding every default-on pin

#### Scenario PIN-76: `docs` and `standards` are declared default-on with `pin-since: 0.8.0`
- **GIVEN:** The packaged skills, rule files and templates
- **WHEN:** The package tests read every declared pin
- **THEN:** `docs` and `standards` are declared default-on with `pin-since: 0.8.0`, while `new-feature`, `release`, and `adr` are not default-on.

#### Scenario PIN-77: Upgrading a `0.7.0` block to `0.8.0` adds `docs` and `standards` once
- **GIVEN:** Claude Code with a global pins block written by `@fabersep/spec` `0.7.0` holding only the `release` pin
- **WHEN:** The developer runs `faber-spec init --yes` with `@fabersep/spec` `0.8.0`
- **THEN:** The global pins block keeps `release`, gains `docs` and `standards` (alongside the other `0.8.0` default-on pins), AND the output names `docs` and `standards` as added default-on pins.

#### Scenario PIN-78: Accepting an unchanged interactive pins checklist preserves distinct per-tool global pin settings
- **GIVEN:** Claude Code installed with only `docs` pinned and Codex installed with all pins off
- **WHEN:** The developer runs `faber-spec init --engine claude-code,codex --preview`, and then runs interactive `faber-spec init --engine claude-code,codex` pressing Enter on the pins checklist without changing the initial checked set
- **THEN:** `--preview` shows no pin additions for Codex AND interactive `init` keeps Claude Code on `docs` only and Codex with pins off.

#### Scenario PIN-79: Malformed global pins block during `init` reports partial completion accurately
- **GIVEN:** A user home with a malformed pins block in `~/.codex/AGENTS.md` (for example a start marker with no end marker)
- **WHEN:** The developer runs `faber-spec init --engine codex --yes`
- **THEN:** `~/.codex/AGENTS.md` is left untouched byte-for-byte, the command exits non-zero, AND the output reports partial completion naming `~/.codex/AGENTS.md` without printing "all off" pins hints or clean next-step messaging.

#### Scenario PIN-80: Adding and removing a newly added EOF pins block preserves trailing-newline bytes (LF and CRLF)
- **GIVEN:** Non-empty handwritten global instruction files with 0, 1, or 2 trailing newlines (each tested in LF and CRLF)
- **WHEN:** The developer runs `faber-spec init` with a pin enabled followed by either `faber-spec uninstall` or `faber-spec pins off all`
- **THEN:** Every file's exact byte content matches its original bytes without storing any separate state file (`NG-05`).

#### Scenario PIN-81: Malformed global pins block on one tool does not block other valid tools during `init`
- **GIVEN:** A user home with a malformed pins block in `~/.codex/AGENTS.md` and a clean `~/.claude/CLAUDE.md`
- **WHEN:** The developer runs `faber-spec init --engine claude-code,codex --yes`
- **THEN:** `~/.claude/CLAUDE.md` still receives its valid pins block.

#### Scenario PIN-82: Removing a non-EOF pins block or existing EOF block leaves exact deterministic bytes
- **GIVEN:** A global instruction file containing (a) `# Before\n\n<pins-block>\n# After\n` (non-EOF), (b) `# My rules\n\n<pins-block>\n` (legacy EOF block preceded by a blank line), or (c) `# My rules\n<pins-block>\n` (EOF block preceded by a single line ending, byte-identical to a block appended to `# My rules` under `NG-05`)
- **WHEN:** The developer removes the block via `faber-spec pins off all` or `faber-spec uninstall`
- **THEN:** Case (a) produces exact bytes `# Before\n\n# After\n`, case (b) produces exact bytes `# My rules\n`, AND case (c) produces exact bytes `# My rules`.

#### Scenario PIN-83: Interactive inheritance excludes tools deselected in the same run
- **GIVEN:** Claude Code installed with `release` pinned and Codex detected but not yet installed
- **WHEN:** In interactive `faber-spec init`, the developer deselects Claude Code and keeps Codex selected, then accepts the pins checklist unchanged
- **THEN:** Codex receives only the default-on pins (not `release` from the deselected Claude Code).

#### Scenario PIN-84: Whitespace-only file is deleted after pins block removal
- **GIVEN:** A global instruction file containing only whitespace and a valid pins block
- **WHEN:** The developer runs `faber-spec pins off all` or `faber-spec uninstall`
- **THEN:** The file is deleted.

#### Scenario PIN-85: Project rules coexist with the standards reminder

- **GIVEN:** the effective standards pin is enabled and a project defines naming conventions
- **WHEN:** the installer renders the enabled pins block
- **THEN:** the standards line calls for the available skill before non-trivial coding even in projects with local rules, giving those rules priority and retaining compatible guidance.

### Coding reminder

#### Scenario PIN-86: Coding has its own declaration
- **GIVEN:** the published rule files
- **WHEN:** the package check reads `rules/coding.md`
- **THEN:** it finds the default-on coding pin with `pin-since` equal to its first release.

#### Scenario PIN-87: A small edit needs no setup
- **GIVEN:** only coding is enabled in a project with no skills or project documents
- **WHEN:** the agent makes a one-line code correction
- **THEN:** the activity shows a check for similar code before the edit and verification against the request afterwards.

#### Scenario PIN-88: A suitable component already exists
- **GIVEN:** the project has a matching formatter and requires its use
- **WHEN:** the agent adds the same formatting to a second field under the coding pin
- **THEN:** the change reuses the formatter and leaves the first field's behavior intact.

#### Scenario PIN-89: A documentation edit is outside the condition
- **GIVEN:** only coding is enabled
- **WHEN:** the agent updates a prose paragraph
- **THEN:** the pin imposes no code inspection or skill run.

#### Scenario PIN-90: Coding can be disabled independently
- **GIVEN:** coding, standards and context are enabled globally
- **WHEN:** the developer runs `faber-spec pins off coding`
- **THEN:** the remaining enabled IDs are standards and context.

#### Scenario PIN-91: An upgrade adds coding once
- **GIVEN:** a supported tool has a global block from the release immediately before coding
- **WHEN:** the developer upgrades with plain `init --yes`
- **THEN:** the block gains exactly one coding line with the FR-14 text.

#### Scenario PIN-92: A later install respects the opt-out
- **GIVEN:** a global block at or above the coding introduction version omits coding
- **WHEN:** the developer reruns `init --yes` for that tool
- **THEN:** coding remains off.

#### Scenario PIN-93: A local override stays local
- **GIVEN:** coding is enabled globally
- **WHEN:** the developer turns coding off in one repository with `--repo`
- **THEN:** coding is effectively off there and still on in a repository without overrides.

#### Scenario PIN-94: A small fix stays within scope
- **GIVEN:** the coding pin applies and existing code can handle the requested correction to a single label
- **WHEN:** the agent corrects the label
- **THEN:** the diff adds no speculative formatting option, dependency or abstraction.

#### Scenario PIN-95: With the context pin on, the agent follows split architecture links to relevant detail rows before editing
- **GIVEN:** the `context` pin is enabled in a repository whose main architecture guide Section 3 links API pagination and public interface rows to a component detail document
- **WHEN:** the agent begins an order-history pagination change
- **THEN:** before its first edit, the agent reads the relevant Section 3 entries and follows their links into the detail document to read the full component rows.

#### Scenario PIN-96: The project context rule file distinguishes the three authority tiers in its body
- **GIVEN:** the packaged project context rule file (`rules/project-context.md`)
- **WHEN:** an automated check or reviewer inspects the file body
- **THEN:** the rule body distinguishes `Explicit requirement`, `Scoped default` (departure with a recorded rationale in the pull request description, commit message, code comment, or linked spec/decision), and non-binding `Local info`.

#### Scenario PIN-97: Without architecture setup, the coding pin inspects similar code first
- **GIVEN:** the `coding` pin is enabled in a repository with no `docs/architecture.md` file and existing adjacent list endpoints
- **WHEN:** the agent begins an order-history change
- **THEN:** the agent inspects similar code first without requiring architecture files or skills.

#### Scenario PIN-98: A stale architecture guide is flagged against current code and contract without inventing rules
- **GIVEN:** the `context` and `coding` pins are enabled in a repository whose architecture guide cites an outdated pagination contract that conflicts with current code and the published contract
- **WHEN:** the agent prepares an order-history change
- **THEN:** the agent reports the stale architecture mismatch explicitly instead of silently following outdated guidance or inventing a replacement rule.

#### Scenario PIN-99: The context pin cues split architecture links and authority tiers
- **GIVEN:** the declared `context` pin in `rules/project-context.md`
- **WHEN:** an automated check inspects the pin text
- **THEN:** the pin text cues split `docs/architecture/` detail links, non-binding `Local info`, and rationale-backed departures from `Scoped default` (length stays governed by `PIN-01`).

#### Scenario PIN-100: The project context rule file defines handling for older, split, stale and missing guides
- **GIVEN:** the packaged project context rule file (`rules/project-context.md`)
- **WHEN:** an automated check or reviewer inspects the file body
- **THEN:** the rule body explains how to handle older unprefixed guides, split detail documents, stale guides, and missing guides without inventing rules.
