# Why FaberSEP Spec? (FAQ & Comparisons)

When developers first see `@fabersep/spec`, the most common questions are *"Why not just write instructions in `CLAUDE.md` / `AGENTS.md`?"*, *"How is this different from other spec frameworks or skill packs?"*, and *"Doesn't writing specs slow AI coding down?"*

Here are direct, honest answers to each question.

---

## 1. Why not just put everything in `CLAUDE.md` or `AGENTS.md`?

A short `AGENTS.md` or `CLAUDE.md` is great for repo-level orientation: how to run tests, where key folders live, and a few non-negotiable rules. It stops working once you try to cram full workflows into it:

- **Every chat pays for idle instructions.** Putting PRD templates, BDD conventions, coding standards, and PR review checklists in a root instruction file burns input tokens on every simple question and dilutes the rules that actually matter right now.
- **No structured verification.** A bullet point saying *"review PRs carefully"* does not force the agent to read governance rules from the **base commit**, isolate remote diffs in a temporary worktree, check callers on disk, or redact secrets before printing a report.
- **Drift across repositories.** Copy-pasting workflow instructions into five repositories means maintaining five diverging copies.

`@fabersep/spec` installs **once globally** (`~/.faber/spec/`), loads full skills and rulebooks **only on demand**, and keeps the default-on always-on reminders (`pins`) tiny (**778 tokens** per session for the default-on pins; **0** with `--pins none`).

---

## 2. How is this different from other spec frameworks and skill packs?

Most tools in this space fall into two camps:
1. **Heavy spec frameworks** that scaffold dozens of template/config files into every repository, require a custom CLI loop or web dashboard, or lock you into one AI coding tool.
2. **General prompt / skill collections** that give you helpful checklists, but run everything inside the same model with no trust boundary, no second-model critique, and no budget or loop caps.

| Dimension | Plain `AGENTS.md` / generic skill packs | Heavy spec frameworks | **FaberSEP Spec** |
| :--- | :--- | :--- | :--- |
| **Target repo footprint** | Copy-pasted files per repo | Many generated templates/configs in repo | **Zero boilerplate** — installed once in `~/.faber/spec/`; only the `docs/` you ask for enter the repo |
| **Idle token overhead** | Grows with every rule added | Often heavy always-on prompts | **778 tokens** per session for the default-on pins (**0** with `--pins none`) |
| **Multi-tool support** | Usually one tool's format | Often single-tool or custom wrapper | **Claude Code, Antigravity, OpenAI Codex, Cursor** — same `docs/` and same 8 skills |
| **Second-model critique** | None (single model reviews its own assumptions) | Rarely built in | **Read-only cross-model loops** (`faber-discuss`, `faber-pr-review`, `faber-pr-review-and-fix`) |
| **PR review trust boundary** | Diff-only; PR can edit its own rules | Usually no deep PR review | **Reads rules & specs from base commit**, verifies every finding on disk, redacts secrets |
| **Loop & cost discipline** | Unbounded chat loops | Varies | **Explicit round/cycle caps, shared uncached-token budget, strict-progress guard** |
| **Runtime dependencies** | None | Often heavy CLI / server / accounts | **Zero npm runtime dependencies** (Node >= 20; Python 3 stdlib for review and discussion helpers) |

---

## 3. Why cross-model review (`faber-discuss` & `faber-pr-review`)?

When the same model writes a design or a pull request and then reviews its own output, it tends to share the same blind spots and rationalize its own assumptions.

FaberSEP Spec lets your active agent (for example Claude Code) brief a **strictly read-only** external reviewer CLI (for example Gemini via `agy`, or vice versa):

- The external reviewer cannot edit your files — it inspects the real repository on disk and raises numbered findings (`F-1`, `F-2`, …).
- Disputed findings are resolved against evidence on disk, not vibes; anything that genuinely requires a product or business decision becomes a numbered owner question (`OQ-n`) with a recommended default.
- Token budgets and warm prompt-cache windows are tracked explicitly so a design or PR debate never spirals into an expensive runaway loop.

---

## 4. Why does base-commit trust matter in PR reviews?

In automated or agent-assisted workflows, a pull request can modify `AGENTS.md`, `docs/architecture.md`, or a feature's `acceptance_criteria.md` at the same time it modifies code. A reviewer that only reads the PR branch can be tricked — accidentally or intentionally — into approving a PR that relaxed its own rules.

`faber-pr-review` reads governance files, coding standards exceptions, and linked feature specs from the **base commit** first, treats any spec/rule edit in the PR diff as an explicit review signal, and checks every reported defect against real files on disk before reporting it.

---

## 5. Doesn't writing specs slow AI coding down?

Writing a 20-page enterprise specification slows everything down. Writing a **one-page feature PRD (`FR-XX`) + atomic BDD checklist (`AC-XX`)** before touching code usually makes the total cycle **faster**:

- You talk through the idea freely in plain chat, confirm a short outline, and let `faber-new-feature` write the one-page spec instead of letting the agent guess across 15 files.
- You review a short summary and approve or adjust before a single line of code is written.
- During implementation and PR review, both you and the agent have an objective checklist instead of re-explaining intent in chat.

---

## 6. When do you *not* need FaberSEP Spec?

Be pragmatic — skip it if:
- You are writing throwaway scripts, one-off prototypes, or quick experiments where specs would be pure overhead.
- You work in a single small repo with one AI tool and a 30-line `CLAUDE.md` already keeps everything on track.

FaberSEP Spec pays off once your projects have real users, multiple features, brownfield codebases, or more than one AI coding tool in the loop.

---

## 7. How does it fit with FaberSEP Atlas and FaberSEP Memory?

Each tool in [FaberSEP](https://github.com/fabersep) solves one distinct layer and works completely on its own:

- **[FaberSEP Spec](https://github.com/fabersep/spec)** — **Define & verify:** one-page specs, cross-model design review, coding standards, and spec-aware PR review.
- **[FaberSEP Atlas](https://github.com/fabersep/atlas)** — **See the code:** a local structural map (symbols, call chains, events, jobs, impact) so your assistant reads far fewer files.
- **[FaberSEP Memory](https://github.com/fabersep/memory)** — **Remember rules:** one human-approved, Git-backed memory shared across all your AI tools and machines.
