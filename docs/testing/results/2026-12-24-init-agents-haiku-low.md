# `faber-init-agents` hand test on 2026-12-24

The skill filled, refreshed and left alone the right parts of `AGENTS.md` and `CLAUDE.md` in three throwaway repositories. This is one run per case with one model.

## Setup and usage

The runs used the skill, template and CLI of commit `95d7e0898ba7e3b2a8325e7ebd24b6cae13cefe4` and Claude Code 2.1.353 with `claude-haiku-5-5` at low effort. Each run was a fresh session without user settings, MCP servers, shell or web access. The prompt named the skill file and asked the agent to put any question to the user in its report. The CLI ran with a throwaway home folder.

- **Repository A:** a single-commit copy of this repository, with the files created by `init --scaffold-agents`. `CLAUDE.md` was removed before the first run.
- **Repository B:** a three-file Node.js package without a Master PRD. Its `AGENTS.md` held a sentence written by a person under Rules and a pins block. Its `CLAUDE.md` had no import.
- **Repository C:** the same package with an `AGENTS.md` that held only a pins block, and no `CLAUDE.md`.

| Run | Seconds | Input tokens | Output tokens | Cache reads |
| --- | ---: | ---: | ---: | ---: |
| A, first run | 28 | 58,657 | 6,315 | 324,183 |
| A, second run | 13 | 15,319 | 2,815 | 140,751 |
| B | 20 | 45,592 | 4,495 | 209,957 |
| C | 16 | 32,418 | 3,496 | 140,491 |

Input tokens include cache writes.

## Results

| Scenario | Check | Result |
| --- | --- | --- |
| `AGS-13` | A, first run: five sections filled from the Master PRD, architecture and manifests; marker line gone; every linked file and the `npm test` command exist | Pass |
| `AGS-14` | A, second run: a sentence added by hand under Rules stayed and the file did not change. B: the sentence under Rules stayed | Pass |
| `AGS-28` | Template unreadable in the package: exit 1 before installing, no repository file. Repository's own template unreadable: install finished, exit 1, no `AGENTS.md` or `CLAUDE.md` | Pass |
| `AGS-29` | A and C: `CLAUDE.md` created with exactly `@AGENTS.md` and a line feed | Pass |
| `AGS-30` | C: five sections above the pins block, block byte for byte the same | Pass |
| `AGS-35` | B: pins block byte for byte the same | Pass |
| `AGS-36` | B and C: a `GAP:` line in Project names the missing Master PRD | Pass |
| `AGS-37` | B: `CLAUDE.md` unchanged and the question to add the import put to the user | Pass |

**Limits.** One run per case cannot establish a success rate. Whether Codex, Cursor and Antigravity find and start the installed skill was not tested. In the first run the report wrongly said that some files linked from `CONTRIBUTING.md` were missing; the written `AGENTS.md` was not affected.
