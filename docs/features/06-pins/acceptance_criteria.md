---
id: feature.pins.acceptance_criteria
type: acceptance_criteria
feature: pins
status: draft
last_updated: 2026-12-02
---

# Pins: Always-On Skill Rules (`faber-spec pins`) — Acceptance Criteria (BDD)

> **Purpose:** Defines the testable behavioral contract for pins (declaration, listing, turning on and off, global and repository scope, the managed block, upgrades, stale install warning, status and uninstall) using atomic **GIVEN / WHEN / THEN** scenarios.

---

## 1. Scenario Coverage & Traceability Matrix

| Scenario ID | Requirement | Group | Summary | Status |
| :--- | :--- | :--- | :--- | :--- |
| `PIN-01` | `FR-01` | Packaging | Every shipped pin is within the length limit | `Pending` |
| `PIN-02` | `FR-01` | Packaging | All shipped pins together stay within the total limit | `Pending` |
| `PIN-03` | `FR-01` | Packaging | Every shipped pin states its own condition | `Pending` |
| `PIN-04` | `FR-01` | Packaging | Shipped pins contain no machine paths or personal data | `Pending` |
| `PIN-05` | `FR-02` | Packaging | The four first pins ship with their IDs and sources | `Pending` |
| `PIN-06` | `FR-02` | Packaging | Skills without a rule for other moments ship without a pin | `Pending` |
| `PIN-07` | `FR-03` | Happy Path | The pins list shows name, description, exact pin text and state | `Pending` |
| `PIN-08` | `FR-03` | Happy Path | The pins list ends with the block size | `Pending` |
| `PIN-09` | `FR-03` | Happy Path | The pins list is available as JSON | `Pending` |
| `PIN-10` | `FR-04` | Happy Path | A first install turns no pin on | `Pending` |
| `PIN-11` | `FR-04` | Happy Path | Turning one pin on writes only that pin | `Pending` |
| `PIN-12` | `FR-04` | Happy Path | Turning all pins on writes every pin | `Pending` |
| `PIN-13` | `FR-04` | Boundary | Re-running init without a pin selection keeps the pin state | `Pending` |
| `PIN-14` | `FR-04` | Error Handling | An unknown pin ID is rejected | `Pending` |
| `PIN-15` | `FR-04` | Error Handling | Turning on a skill without a pin is rejected | `Pending` |
| `PIN-16` | `FR-04` | Boundary | Preview shows the block change without writing | `Pending` |
| `PIN-17` | `FR-05` | Happy Path | Global scope writes the block into each selected tool's global file | `Pending` |
| `PIN-18` | `FR-05` | Happy Path | Repository scope writes no global block | `Pending` |
| `PIN-19` | `FR-05` | Happy Path | A repository command writes the block into that repository's `AGENTS.md` | `Pending` |
| `PIN-20` | `FR-05` | Happy Path | A repository override turns a global pin off for that repository | `Pending` |
| `PIN-21` | `FR-05` | Happy Path | The repository pins list shows global state, override and result | `Pending` |
| `PIN-22` | `FR-05` | Error Handling | A repository path that is not a Git repository is rejected | `Pending` |
| `PIN-23` | `FR-05` | Boundary | Cursor with global scope gets a notice and a clean exit | `Pending` |
| `PIN-24` | `FR-06` | Boundary | Content outside the block is preserved byte for byte | `Pending` |
| `PIN-25` | `FR-06` | Boundary | Turning every pin off removes the block | `Pending` |
| `PIN-26` | `FR-06` | Error Handling | A malformed block is reported and left untouched | `Pending` |
| `PIN-27` | `FR-06` | Boundary | A repository with `CLAUDE.md` but no import gets the import hint | `Pending` |
| `PIN-28` | `FR-07` | Happy Path | Changed pin text is refreshed on the next init | `Pending` |
| `PIN-29` | `FR-07` | Boundary | A pin removed by an upgrade is removed from global blocks | `Pending` |
| `PIN-30` | `FR-07` | Boundary | An outdated repository block is reported, not rewritten | `Pending` |
| `PIN-31` | `FR-08` | Happy Path | Status warns when staged skills are older than the package | `Pending` |
| `PIN-32` | `FR-09` | Happy Path | Status shows each tool's block state and the scope | `Pending` |
| `PIN-33` | `FR-09` | Happy Path | Uninstall removes global blocks and leaves repository blocks with a hint | `Pending` |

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
- **THEN:** Each pin text is at most 300 characters

#### Scenario PIN-02: All shipped pins together stay within the total limit
- **GIVEN:** The packaged skills and rule files
- **WHEN:** The package tests add up the length of every declared pin
- **THEN:** The total is at most 1,500 characters

#### Scenario PIN-03: Every shipped pin states its own condition
- **GIVEN:** The packaged skills and rule files
- **WHEN:** The package tests read every declared pin
- **THEN:** Each pin text begins with a condition clause ("In a repository …", "If …", or "When …")

#### Scenario PIN-04: Shipped pins contain no machine paths or personal data
- **GIVEN:** The packaged skills and rule files
- **WHEN:** The package tests scan every declared pin with the package's hygiene check
- **THEN:** No pin contains a home-folder path, an e-mail address, or a secret pattern

#### Scenario PIN-05: The four first pins ship with their IDs and sources
- **GIVEN:** A fresh install of `v0.5`
- **WHEN:** The developer runs `faber-spec pins --json`
- **THEN:** The output lists pin IDs `new-feature`, `standards`, `docs` and `release`, sourced from `faber-new-feature`, `faber-standards`, `rules/documentation-rules.md` and `rules/release-rules.md`

#### Scenario PIN-06: Skills without a rule for other moments ship without a pin
- **GIVEN:** A fresh install of `v0.5`
- **WHEN:** The developer runs `faber-spec pins`
- **THEN:** `faber-init-arch`, `faber-init-prd`, `faber-extract-features`, `faber-pr-review`, `faber-pr-review-and-fix` and `faber-discuss` are listed with `—` as their pin

### Group B: Listing (`FR-03`)

#### Scenario PIN-07: The pins list shows name, description, exact pin text and state
- **GIVEN:** An install with the `docs` pin on and the others off
- **WHEN:** The developer runs `faber-spec pins`
- **THEN:** Each row shows the skill or rule name, its one-line description, its full pin text, and `on` for `docs` and `off` for the other pins

#### Scenario PIN-08: The pins list ends with the block size
- **GIVEN:** An install with two pins on
- **WHEN:** The developer runs `faber-spec pins`
- **THEN:** The last line states the size of the block those two pins produce, in characters and approximate tokens

#### Scenario PIN-09: The pins list is available as JSON
- **GIVEN:** Any install
- **WHEN:** The developer runs `faber-spec pins --json`
- **THEN:** The output is valid JSON with, per entry, the name, description, pin ID, pin text and state

### Group C: Turning Pins On and Off (`FR-04`)

#### Scenario PIN-10: A first install turns no pin on
- **GIVEN:** A machine without FaberSEP Spec and with Claude Code installed
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** All skills are installed and `~/.claude/CLAUDE.md` contains no pins block

#### Scenario PIN-11: Turning one pin on writes only that pin
- **GIVEN:** An install with global scope and no pins on
- **WHEN:** The developer runs `faber-spec pins on new-feature`
- **THEN:** Each selected tool's global file contains a pins block with exactly one pin line, tagged `new-feature`

#### Scenario PIN-12: Turning all pins on writes every pin
- **GIVEN:** An install with global scope and no pins on
- **WHEN:** The developer runs `faber-spec pins on all`
- **THEN:** Each selected tool's global file contains a pins block with one line for each of the four pins

#### Scenario PIN-13: Re-running init without a pin selection keeps the pin state
- **GIVEN:** An install with the `standards` pin on in the global block
- **WHEN:** The developer runs `faber-spec init --yes` with no `--pins` flag
- **THEN:** The global block still contains the `standards` pin and no other pin

#### Scenario PIN-14: An unknown pin ID is rejected
- **GIVEN:** Any install
- **WHEN:** The developer runs `faber-spec pins on foo`
- **THEN:** The command prints the list of valid pin IDs, writes no file, and exits non-zero

#### Scenario PIN-15: Turning on a skill without a pin is rejected
- **GIVEN:** Any install
- **WHEN:** The developer runs `faber-spec pins on faber-discuss`
- **THEN:** The command says that this skill has no pin, prints the valid pin IDs, writes no file, and exits non-zero

#### Scenario PIN-16: Preview shows the block change without writing
- **GIVEN:** An install with global scope and no pins on
- **WHEN:** The developer runs `faber-spec pins on docs --preview`
- **THEN:** The command prints the exact block lines it would add per file, and every global file is unchanged

### Group D: Scope & Repository Override (`FR-05`)

#### Scenario PIN-17: Global scope writes the block into each selected tool's global file
- **GIVEN:** An install for Claude Code, Codex and Antigravity with global scope
- **WHEN:** The developer turns the `release` pin on
- **THEN:** `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md` each contain the pins block with the `release` pin

#### Scenario PIN-18: Repository scope writes no global block
- **GIVEN:** An install with global scope and the `docs` pin on
- **WHEN:** The developer runs `faber-spec init --yes --pins-scope repository`
- **THEN:** No global instruction file contains a pins block

#### Scenario PIN-19: A repository command writes the block into that repository's AGENTS.md
- **GIVEN:** An install with repository scope and a Git repository at a given path
- **WHEN:** The developer runs `faber-spec pins on new-feature --repo <path>`
- **THEN:** The repository's `AGENTS.md` contains a pins block with the `new-feature` pin, and no global file changed

#### Scenario PIN-20: A repository override turns a global pin off for that repository
- **GIVEN:** An install with global scope and the `standards` pin on
- **WHEN:** The developer runs `faber-spec pins off standards --repo <path>`
- **THEN:** The repository's `AGENTS.md` pins block contains an override line turning `standards` off, and the global block is unchanged

#### Scenario PIN-21: The repository pins list shows global state, override and result
- **GIVEN:** The state of `PIN-20`
- **WHEN:** The developer runs `faber-spec pins --repo <path>`
- **THEN:** The `standards` row shows global `on`, repository override `off`, and effective `off`

#### Scenario PIN-22: A repository path that is not a Git repository is rejected
- **GIVEN:** A folder that is not inside a Git repository
- **WHEN:** The developer runs `faber-spec pins on docs --repo <folder>`
- **THEN:** The command prints a clear error, writes no file, and exits non-zero

#### Scenario PIN-23: Cursor with global scope gets a notice and a clean exit
- **GIVEN:** Cursor is the only selected tool and the scope is global
- **WHEN:** The developer runs `faber-spec pins on docs`
- **THEN:** The command prints that Cursor global rules are managed in its app settings, writes no file, and exits `0`

### Group E: Managed Block (`FR-06`)

#### Scenario PIN-24: Content outside the block is preserved byte for byte
- **GIVEN:** A global instruction file with user text and CRLF line endings
- **WHEN:** The developer turns a pin on and then off
- **THEN:** The file is byte-for-byte identical to the original

#### Scenario PIN-25: Turning every pin off removes the block
- **GIVEN:** A global block with two pins on
- **WHEN:** The developer runs `faber-spec pins off all`
- **THEN:** No pins block markers remain in the file

#### Scenario PIN-26: A malformed block is reported and left untouched
- **GIVEN:** A global file with a pins start marker and no end marker, and a second selected tool with a valid file
- **WHEN:** The developer turns a pin on
- **THEN:** The malformed file is reported `malformed` and unchanged, the second tool's file is updated, and the command exits non-zero

#### Scenario PIN-27: A repository with CLAUDE.md but no import gets the import hint
- **GIVEN:** A Git repository with a `CLAUDE.md` that does not import `AGENTS.md`
- **WHEN:** The developer runs `faber-spec pins on docs --repo <path>`
- **THEN:** The block is written to `AGENTS.md` and the command prints the import line to add to `CLAUDE.md`

### Group F: Upgrades & Stale Install (`FR-07`, `FR-08`)

#### Scenario PIN-28: Changed pin text is refreshed on the next init
- **GIVEN:** A global block written by an older version whose `docs` pin text differs from the installed version
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** The block contains the new `docs` pin text and the command lists `docs` as updated

#### Scenario PIN-29: A pin removed by an upgrade is removed from global blocks
- **GIVEN:** A global block containing a pin ID that the installed version no longer ships
- **WHEN:** The developer runs `faber-spec init --yes`
- **THEN:** That pin's line is removed from the block and the command names the removed pin

#### Scenario PIN-30: An outdated repository block is reported, not rewritten
- **GIVEN:** A repository block written by an older version with outdated pin text
- **WHEN:** The developer runs `faber-spec pins --repo <path>`
- **THEN:** The command reports the outdated pin and prints the refresh command, and the repository file is unchanged

#### Scenario PIN-31: Status warns when staged skills are older than the package
- **GIVEN:** The installed package is newer than the staged skills and rules
- **WHEN:** The developer runs `faber-spec status`
- **THEN:** The output contains one warning line naming the stale staged version and the command `faber-spec init`

### Group G: Status & Uninstall (`FR-09`)

#### Scenario PIN-32: Status shows each tool's block state and the scope
- **GIVEN:** An install with global scope, Claude Code with two pins on, and Cursor selected
- **WHEN:** The developer runs `faber-spec status`
- **THEN:** The output shows the pins scope `global`, Claude Code `on` with both pin IDs, and Cursor `unsupported`

#### Scenario PIN-33: Uninstall removes global blocks and leaves repository blocks with a hint
- **GIVEN:** An install with a global block, and a repository whose `AGENTS.md` has a pins block
- **WHEN:** The developer runs `faber-spec uninstall --yes`
- **THEN:** The global block is removed, the repository file is unchanged, and the output says that repository blocks stay and prints `faber-spec pins off all --repo <path>`
