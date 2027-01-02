# `faber-discuss` — Discussion with a Second Model

A second AI model reads your design or spec and looks for what is wrong or missing, before code is written. Your assistant checks each finding, improves the text and brings you what only you can decide.

It runs only when you ask for it. It needs Python 3 and the other model's command-line tool (`claude`, `agy` or `codex`) signed in. That model reads your proposal, your constraints and project files; see [Trust, privacy and cost](../trust-privacy-cost.md).

## How to use it

> *"Run `faber-discuss` on this design."*
> *"Run `faber-discuss` on docs/features/07-export with claude opus."*
> *"Run `faber-discuss` with codex, at most 3 rounds, 300K tokens."*
> *"Continue `faber-discuss`: OQ-1 yes, OQ-2 no. You may use another 200K."*

| You can say | Default |
| :--- | :--- |
| Which model reviews | One from another vendor: `gemini-4-neon-medium` (`agy`), `opus` (`claude`) or `gpt-6-sol` (`codex`) |
| How many reviewer tokens | 500,000 uncached (input and output, without cache reads) |
| How many rounds | No limit |
| Where the record is kept | `~/.faber/discuss/<repo-slug>/YYYY-MM-DD-<reviewer>-<topic>/` |

## What happens

<p align="center">
  <img src="../assets/faber-discuss.svg" alt="faber-discuss: your assistant briefs a read-only second model, works through its numbered findings, writes the spec and gives you a short summary with the questions only you can answer." width="920">
</p>

1. **Brief.** Your assistant writes down the goal, what is decided and by whom, your constraints and the files to read.
2. **Findings.** The other model gives its own options for the decisions that are hard to reverse, then numbered findings (`F-1`, `F-2`, …) and owner questions (`OQ-1`, …).
3. **Work.** Your assistant checks each finding against the files, rejects wrong ones with evidence and makes the smallest change for right ones. Then the other model looks again, until nothing important is open, a round brings nothing new, or the allowance ends.
4. **Spec.** A discussed design becomes a PRD and acceptance criteria, which the other model checks too. It is asked which implementation could pass every scenario and still lose a user's data, publish something by accident, or report success after a failure, and proposes the missing scenario. In a [small trial](../../bench/results/2027-01-02-spec-purpose-question/SUMMARY.md) one model found more with this question.
5. **Summary.** You get your decisions first, each with its effect, the rejected options and a recommendation. Then what was settled, every default your assistant chose, what is still open and the tokens used.

You are asked about money, data loss, access and security, outside settings and a larger scope. Small, reversible choices are made for you and listed.

When spec text was reviewed, one `discussion` row goes into the PRD's Review & Approval Record. Code may start after your approval; the skill never writes that row.

## Limits

- The reviewer cannot edit files. `claude` gets only `Read`, `Glob` and `Grep`. `codex` runs in a read-only sandbox. `agy` denies file writes, shell, MCP tools and URLs; web search and subagents are only forbidden by the prompt.
- Before each call the runner compares an estimate with the allowance and does not start a call that does not fit. A call may still cost more than estimated, and your own assistant's tokens are not counted.
- A failed or stopped run approves nothing; open findings stay open.

## What is saved

The ledger holds the brief, every prompt and reply, the decisions, your comments in your own words, the copies of the spec that were reviewed, and the token counts. `discuss_log.py stats <ledger>` prints the numbers.

### Private records

Records hold prompts, your constraints verbatim, spec snapshots, file excerpts and reviewer replies, so the ledger is private from its first write: `discuss_log.py init` creates the folder readable only by you (`0700`, files `0600`) before any other record, and every helper call removes group and other access from files written later. It refuses, without writing anything, a path that is a link or a file, belongs to another user, sits under a folder other users can change (unless it has the sticky bit, like `/tmp`), or already holds other content. Links, hard links or special files inside a ledger stop the helpers. Continuing an older ledger tightens its permissions without changing its records.

Limits: only POSIX permission bits are checked, so access control lists that grant more access are not detected; Windows and some network or synced folders do not enforce these permissions (on Windows the helper continues with a note; elsewhere it stops when owner-only access cannot be confirmed); administrators can still read the files; backup and sync tools keep their own copies; and an in-repo ledger can be committed unless the repository ignores it. To remove a record, delete that run's folder.

To test the skill itself, ask for `--test`: only the cheapest models are allowed. The [live check](../testing/faber-discuss-live.md) describes a full trial.
