---
id: feature.pins.acceptance_criteria
type: acceptance_criteria
feature: pins
status: verified
last_updated: 2026-12-02
---

# Pins: Always-On Skill Rules (`faber-spec pins`) — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for pins (declaration, target tools and listing, turning global pins on and off, the managed block, repository pins and overrides, upgrades and the stale install warning, status and uninstall) using atomic **GIVEN / WHEN / THEN** scenarios. Fixture paths: `~/work/shop` is a Git repository and `~/notes` is a folder outside any Git repository, both inside the test's temporary home folder.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `PIN-01` | `FR-01` | Packaging | Every shipped pin is within the length limit | `Implemented` |
| `PIN-02` | `FR-01` | Packaging | All shipped pins together stay within the total limit | `Implemented` |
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
| `PIN-15` | `FR-05` | Happy Path | A first install turns no pin on | `Implemented` |
| `PIN-16` | `FR-05` | Happy Path | A first install prints the pins hint | `Implemented` |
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
- **THEN:** The condition and rule of each pin together are at most 300 characters

#### Scenario PIN-02: All shipped pins together stay within the total limit
- **GIVEN:** The packaged skills and rule files
- **WHEN:** The package tests add up the length of every declared pin
- **THEN:** The total is at most 1,500 characters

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
- **THEN:** `faber-init-arch`, `faber-init-prd`, `faber-extract-features`, `faber-pr-review`, `faber-pr-review-and-fix` and `faber-discuss` are listed with `—` as their pin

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

### Group C: Turning Global Pins On and Off (`FR-05`)

#### Scenario PIN-15: A first install turns no pin on
- **GIVEN:** A machine without FaberSEP Spec and with Claude Code installed
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** All skills are installed and `~/.claude/CLAUDE.md` contains no pins block

#### Scenario PIN-16: A first install prints the pins hint
- **GIVEN:** A machine without FaberSEP Spec and with Claude Code installed
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** The output contains one line saying that pins are available and off, naming `faber-spec pins`

#### Scenario PIN-17: Turning one pin on writes only that pin
- **GIVEN:** FaberSEP Spec installed for Claude Code with no pins on
- **WHEN:** The developer runs `faber-spec pins on new-feature`
- **THEN:** `~/.claude/CLAUDE.md` contains a pins block with exactly one pin line, tagged `new-feature`

#### Scenario PIN-18: Turning all pins on writes every pin
- **GIVEN:** FaberSEP Spec installed for Claude Code with no pins on
- **WHEN:** The developer runs `faber-spec pins on all`
- **THEN:** `~/.claude/CLAUDE.md` contains a pins block with one line for each of the four pins

#### Scenario PIN-19: Turning one pin off removes only that pin
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `docs` and `release` pins on
- **WHEN:** The developer runs `faber-spec pins off docs`
- **THEN:** The pins block contains the `release` line and no `docs` line

#### Scenario PIN-20: Init sets the pin selection non-interactively
- **GIVEN:** A machine without FaberSEP Spec and with Claude Code installed
- **WHEN:** The developer runs `faber-spec init --yes --pins docs,release`
- **THEN:** `~/.claude/CLAUDE.md` contains a pins block with exactly the `docs` and `release` pins

#### Scenario PIN-21: Re-running init without a pin selection keeps the pins
- **GIVEN:** FaberSEP Spec installed for Claude Code with the `standards` pin on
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
