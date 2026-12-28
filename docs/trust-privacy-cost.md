# Trust, privacy and cost

Read this before you install FaberSEP Spec or point it at a private repository. It answers seven questions: who can see your work, what changes on your machine, what it costs, and what stays behind. It describes version 0.10.0.

**Short answer.** You can use FaberSEP Spec with one AI assistant and no second model. In that case your code goes only where your assistant already sends it, under the model, account and permissions you have set up. A second model reads your work only when you ask for a cross-model review or a design discussion (`faber-discuss`). Setup changes settings in the AI tools you select, for every project. Check your organization's rules before you share code with any provider.

## The modes at a glance

| What you do | Who reads your work | What it can change | Asks you first | What stays afterwards |
| :--- | :--- | :--- | :--- | :--- |
| **Install the package** (`npm install -g`) | npm downloads the package from its registry; none of your project is sent | Adds the `faber-spec` command | — | The global npm package |
| **Set up your tools** (`faber-spec init`) | Runs only on your machine; no network calls | `~/.faber/spec/`, a link or copy in each selected tool, a pins block in their global instruction files | Two checklists (tools, pins) before any change; preview with `--preview` | Everything until you run `uninstall` |
| **Write specs** (`faber-new-feature`, `faber-init-*`, `faber-extract-features`) | Your current assistant | Files under `docs/` in your project | `faber-new-feature` shows a short outline and waits for your yes | The documents in your project |
| **Standalone PR review** (`faber-pr-review`, default) | Your current assistant only | Project code is not changed; a review record is written outside the project | Before running any project check, and before posting any comment | Review record in `~/.faber/reviews/` |
| **Cross-model PR review** (`faber-pr-review`, `cross-model`) | Your assistant, plus a second model through its command-line tool (`claude`, `agy` or `codex`) | Same as standalone; the second model is read-only | Same as standalone, plus a pause when a known secret pattern is found in the change | Review record in `~/.faber/reviews/`; the provider's own history |
| **Design discussion** (`faber-discuss`) | Your assistant, plus a second model | Spec drafts under `docs/features/`; a discussion record outside the project | Only on critical open decisions | Discussion record in `~/.faber/discuss/`; the provider's own history |
| **Review and fix** (`faber-pr-review-and-fix`, or `faber-pr-review` with `action=fix`) | Your assistant; plus a second model in `cross-model` | Uncommitted edits in your working tree; never commits, pushes or merges | Before running checks, on a dirty working tree, and before editing a file you already changed | Your working-tree edits; review record in `~/.faber/reviews/` |

## 1. Can my code reach another provider?

Only in two cases: a `cross-model` review (`faber-pr-review`, `faber-pr-review-and-fix`) and a design discussion (`faber-discuss`). There the skill starts a second assistant's command-line tool on your machine (`claude`, `agy` or `codex`), signed in with **that tool's** account. That provider receives the review brief and the files it reads.

Everything else runs in the assistant you are already using. FaberSEP Spec itself sends nothing anywhere: no telemetry, no server, no account. That does not make the work offline. Your assistant still sends what it reads to its own provider, as it does without FaberSEP Spec.

If a repository must stay in an approved environment, use standalone mode in an approved assistant and account, and skip `faber-discuss`. Choosing a local branch as the review target does not decide where a model runs. Use made-up data to try the workflow first.

## 2. What can a reviewer read, even after masking?

The second model runs with read-only tools: it can read and search files but cannot edit them or run commands. Read-only still means it can **read** sensitive material:

- **What it is sent.** In a PR review, a brief with the change, the relevant base-commit rules and spec excerpts. In a discussion, your proposal, your constraints in your own words, and whole spec documents.
- **What it can open by itself.** Files in the project or review folder. Its tool settings may also let it read outside that folder: the `codex` read-only sandbox can read any folder your user account can read.
- **What `agy` cannot block.** The skill denies file writes, shell commands, MCP tools and URL access for `agy`. It has no working rule for web search, subagents, workflows, schedules and MCP resources: the prompt forbids them, but nothing blocks them. A tool that `agy` adds later can also run until FaberSEP Spec denies it. If that matters for your repository, use `claude` as the reviewer: it gets only `Read`, `Glob` and `Grep`.
- **Masking.** Before a PR review brief is sent, known secret patterns (API keys, tokens, passwords, private keys) are masked in the brief, and saved records and reports are masked too. One exception: a `claude` transcript kept in a `faber-discuss` ledger (see section 3) is saved unmasked. Masking does not change the files the reviewer can open, and a pattern scan can miss values. In a cross-model PR review, a detected secret makes the skill warn you and wait for your confirmation before any external call. `faber-discuss` has no such pause.

Do not rely on masking as your only protection. Keep secrets out of the repository, or use standalone mode.

## 3. Which files change on my computer?

| Step | What changes |
| :--- | :--- |
| `npm install -g @fabersep/spec` | The global npm package and the `faber-spec` command |
| `faber-spec init` | `~/.faber/spec/` (one shared copy); a link (or, where links are not allowed, a copy) in each selected tool: `~/.gemini`, `~/.claude`, `~/.codex`, `~/.cursor`; a managed pins block in `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md` |
| Using a skill | Spec documents under your project's `docs/`; review and discussion records under `~/.faber/` (with the `claude` reviewer's transcript when a sandbox blocks Claude Code's own folder); with a fix mode, edits in your working tree |
| `faber-spec pins … --repo <path>` | That repository's `AGENTS.md` (only when you run it) |

Before you set up:

- Run `faber-spec init --preview` to see what would change without writing anything.
- `init` asks two questions (tools, pins) and changes nothing until both are answered; cancelling either leaves everything as it was.
- Anything at a target path that FaberSEP Spec did not create is moved to `<path>.bak.<timestamp>`, not deleted. Back up your own customizations anyway.
- **Unticking a tool that is already installed removes FaberSEP Spec from it.**
- The pins block applies to **every project** opened in those tools. Each line states where it applies, so it stays quiet in other repositories.

Check the result with `faber-spec status`, then start a new chat in your assistant. Tool-by-tool paths are in the [user guide](guide.md#what-gets-installed).

## 4. Can I use one assistant?

Yes. Install into one tool (`faber-spec init --engine claude-code`, or untick the others) and use standalone mode. Seven of the eight skills work with your assistant alone. `faber-discuss` always calls a second assistant's command-line tool (it can be the same provider in a fresh conversation), and so does `cross-model` review; both need Python 3 and that tool signed in.

**A low-commitment first try.** On a branch with a committed change, ask your assistant:

> *"Run faber-pr-review on this branch in standalone mode. Do not run project checks, edit project files or post comments. Show what you could verify."*

You get the reviewed range, a verdict, the findings and a review record in `~/.faber/reviews/`. A remote pull request needs your Git host's command-line tool (for example `gh`) signed in. Running project checks can execute repository scripts, so the skill shows the exact command and waits for your yes. Posting a comment and applying fixes are separate requests.

## 5. How is usage counted?

There are three separate kinds of usage. None of them is your bill.

**Background instructions (pins).** The default-on pins add an estimated **778 tokens** to each session. `--pins none` makes it 0. Run `faber-spec pins` to see the size of your own block. The estimate is the text length divided by four, rounded up; the real count depends on the model. Your assistant's own instructions and project files add to this.

**Active work.** When a skill runs, your assistant uses tokens to read, reason and reply, on its own account. Larger changes, retries, discussion rounds and repeated verification use more. In our [six-branch benchmark](../bench/results/2026-12-03-hydrogen-sonnet/SUMMARY.md), standalone review used about 2.2× the tokens of a plain review prompt on a tiny repository; your numbers will differ.

**Second-model allowance.** Cross-model work has a token allowance for the **second model only**:

| Workflow | Default allowance (uncached tokens) | What it covers | Round limits |
| :--- | ---: | :--- | :--- |
| Standalone review or fix | — | No second model | `faber-pr-review-and-fix`: up to 5 fix-and-verify cycles |
| Cross-model PR review | 300,000 | The review | — |
| Design discussion | 500,000 | Both phases and every attempt, including retries | **No default cap.** Ask for one: *"3 rounds"* caps attempts per phase |
| Cross-model review and fix | 500,000 | Review, debate and verification together | Up to 5 debate rounds and 5 fix cycles |

Uncached tokens are input plus output, including cache writes; cache reads are counted separately. Your assistant's own usage is outside this allowance.

These allowances are planning limits, not a forecast and not a spending cap. Before each call the skill estimates its cost and stops when the remaining allowance cannot cover it, but the estimate can be wrong, and the provider bills what it actually used. A call that times out or is interrupted may still be charged, and when the tool reports no usage, the charge is unknown, not zero. Reaching a limit is a stop, not an approval: open findings stay open and are listed in the report. Check the usage pages of every account involved.

To keep a first trial small, review one committed change in standalone mode. For a second opinion, name the reviewer, the topic and a smaller allowance (*"claude sonnet, 2 rounds, 150K"*).

## 6. What remains after removal?

| Item | After `faber-spec uninstall` |
| :--- | :--- |
| Links in your AI tools and the global pins blocks | Removed. `~/.faber/spec-skills/` is removed with the last Codex or Cursor install and `~/.faber/spec/` once no tool uses it. If a pins block has broken markers, it is reported and kept, and so is `~/.faber/spec/`. Read the output. |
| The `faber-spec` command | Stays. Remove it with `npm uninstall -g @fabersep/spec`. |
| Timestamped backups | Stay. Independent Codex and Cursor skill backups are under `~/.faber/spec-skill-backups/`. See [manual recovery](guide.md#recovering-a-skill-backup). |
| Specs, code edits and repository pins in your projects | Stay with the project. Remove a repository's pins with `faber-spec pins reset all --repo <path>`. |
| Review records (`~/.faber/reviews/`) and discussion records (`~/.faber/discuss/`) | Stay. They are kept apart from the installation on purpose. |
| History at the AI providers | Governed by each provider and account. |

Review and discussion records can hold prompts, your constraints, spec snapshots, source excerpts, reviewer replies, decisions and a `result.json`. Treat them as sensitive. Review and discussion folders are created readable only by you (`0700`) on macOS and Linux. Windows and some network or synced folders do not enforce these permissions, so check who can read them there. On Windows two discussion rounds started at the same moment are also not locked against each other, so both may start although the allowance covers only one; run one at a time. To remove a record, delete that run's folder; a deleted run cannot be continued later. Do not delete the whole `~/.faber/` folder: other FaberSEP tools may keep their data there.

## 7. What do teammates get without installing it?

The committed Markdown: `docs/master-prd.md`, `docs/architecture.md` and the feature specs, readable with ordinary Git tools. For example, one developer records in a spec that an invitation link expires after exactly five seconds. A colleague without FaberSEP Spec reviews a pull request whose test now checks one millisecond later, sees the mismatch against the spec, and the team decides whether to restore the check or change the rule.

Installing the skills on your machine does not install them for colleagues. Repository pins in `AGENTS.md` are shared through Git and are read by every assistant that reads that file; Claude Code reads it only when `CLAUDE.md` contains `@AGENTS.md`. Your review records, discussion records and personal settings stay on your machine unless you share them. A review finding does not block a merge; your team's branch rules do.

## Reporting a problem

Open a [public issue](https://github.com/fabersep/spec/issues) for ordinary bugs. Use a small made-up example and remove secrets, private code, real paths, account names and full records before posting; [Contributing](../CONTRIBUTING.md#report-a-bug) has a short template. Report security problems and anything sensitive [privately](https://github.com/fabersep/spec/security/advisories/new), never in a public issue; see the [security policy](../SECURITY.md).

## More detail

- [User guide](guide.md): what gets installed where, every command, updating and removing.
- [`faber-pr-review`](skills/faber-pr-review.md), [`faber-pr-review-and-fix`](skills/faber-pr-review-and-fix.md) and [`faber-discuss`](skills/faber-discuss.md): every option and default.
