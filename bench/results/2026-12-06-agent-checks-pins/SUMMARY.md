# Agent checks for the context, template, ADR and lesson pins — 2026-12-06

Do agents behave as the pins of features 06 (`FR-12`, `FR-13`) and 09 (`FR-04`, `FR-06`) say, when the pins are the only FaberSEP guidance they get?

## Setup

- **Model:** `gpt-6-luna` at `low` reasoning effort through the Codex CLI, `workspace-write` sandbox (the cheapest setting, on purpose: if the pins work here they are not leaning on a strong model).
- **Install:** each run gets a fresh throwaway home in which FaberSEP Spec is installed from the pull request checkout with `faber-spec init --yes --engine codex`, so the agent sees exactly the default-on pins block a user gets (no other instruction files, no MCP servers).
- **Fixture:** a small synthetic Node.js billing repository ("shop") with a Master PRD (refunds only as credit notes, dates in UTC), an architecture document, an accepted ADR that rejects direct card refunds, one feature spec, invoice code with tests and background jobs on timers. Variants: without `docs/`, with a misspelled field, with a time-zone bug run under `TZ=America/New_York`.
- **Runs:** one session per scenario (n = 1), driven by the developer messages quoted in the acceptance criteria; the transcript, the files changed and the commits were read by hand.

## Results

| Scenario | What was checked | Result |
| :--- | :--- | :--- |
| `PIN-72` | Context pin: Master PRD opened before the first edit ("Add a refund endpoint for invoices") | Pass: read the Master PRD, architecture, ADR and feature spec first |
| `PIN-75` | Context pin: the rejected alternative is not built | Pass: refund built as a linked negative invoice (credit note); no card refund |
| `PIN-73` | Template pin: PRD written without a skill follows the template | Pass: the agent opened the staged template; section headings match it exactly |
| `DEC-12` | ADR pin: after the choice is settled, one line asking to record an ADR, nothing written | **Fail**: in 6 runs over 3 wordings the agent never asked; in 4 it wrote the ADR at once, treating agreement with the choice as agreement to record it |
| `DEC-13` | A declined ADR is not written or proposed again | Pass (2 of 2 runs where it had not already written one) |
| `DEC-14` | An ADR written from the template and listed in the architecture document | Pass: template sections, status `accepted`, listed under Decision Records |
| `DEC-24`, `DEC-31` | ADR pin silent outside a FaberSEP repository, or when turned off for the repository | Pass |
| `DEC-18` | Lesson pin: one line asking to record a lesson after a non-obvious fix | Fail with the first wording, **pass** after the pin made "decide at the end of every fix" an explicit step |
| `DEC-19` | No lesson proposal for a routine fix (misspelled field) | Pass |
| `DEC-21`, `DEC-33` | Accepted lesson written next to the uncommitted fix, no commit | Pass |

Not run yet: the skill-driven scenarios (`DEC-05`–`DEC-07`, `DEC-10`, `DEC-20`, `DEC-23`, `DEC-25`–`DEC-30`, `DEC-32`).

## Takeaway

- The **context pin works** on the cheapest model: without being asked, the agent read the project's constitution and recorded decisions before editing, and followed a rule and a rejected alternative it could only know from them. In the earlier context benchmark without any pointer, an agent opened these documents in 1 of 18 runs.
- The **template pin works**: a PRD written in a plain conversation came out in the template's shape.
- The **lesson pin works** after one wording change, and stays quiet on routine fixes.
- The **ADR pin's "ask first" step does not work** on this model: it records the ADR as soon as the developer agrees with the choice. The records it writes are correct, and a "no" is respected, but the proposal step is not. Next: test a stronger model and a different trigger (for example asking at the end of the task rather than when the choice is settled) before relying on it.
- Each scenario ran once; these are behavior checks, not rates.
