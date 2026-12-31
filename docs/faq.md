# Frequently asked questions

## There are already plenty of PR review skills and spec-driven tools — what makes FaberSEP Spec different?

Four things that work together rather than in isolation:

- **A second AI model in read-only mode:** Instead of asking one model to grade its own homework, `faber-discuss`, and `faber-pr-review` when you ask for it, bring in a second model (for example Claude Code paired with Codex or Antigravity) to challenge designs and pull requests against real files on disk.
- **Base-commit trust boundary:** `faber-pr-review` reads governance rules and feature specs from the **base commit**, so a PR cannot quietly relax its own tests, specs, or `AGENTS.md` rules to pass.
- **Sourced coding standards built in:** Rather than stopping at Markdown templates, `faber-standards` loads 59 stack-aware engineering rules grounded in established references right before coding — and respects project exceptions.
- **No repo boilerplate and no tool lock-in:** Installed once globally (`~/.faber/spec/`), works across Claude Code, Antigravity, OpenAI Codex, and Cursor with the same `docs/`, and adds **778 tokens** idle (or **0** with `--pins none`). Setup updates only your selected AI tools' global settings (with backups).

See [Why FaberSEP Spec?](why-faber-spec.md) for the full design trade-offs.

## Why use a second AI model instead of asking my current model to review itself?

When the same model writes a design or patch and then reviews it, it tends to share the same blind spots and rationalize its own assumptions. A read-only second model (for example Claude Code paired with Codex or Antigravity) inspects the actual files on disk, challenges missing edge cases, and turns genuine product ambiguities into numbered owner questions (`OQ-n`) instead of silent guesses. Note that on small fixtures, a single model can already catch obvious defects; cross-model review is designed for larger changes where design assumptions and product decisions matter most ([see measured limits](benchmarks.md#faber-pr-review)).

## Do I need to know how to write specs?

No. Talk through your idea with your assistant in plain language. Once you've agreed on the details, ask it to use [`faber-new-feature`](skills/faber-new-feature.md). It confirms a short outline with you, writes the spec and gives you a summary to approve.

## Does my team need to install Spec?

No. The specs are plain Markdown in your repository. Anyone can read them, suggest edits and check a change against the agreed examples. [What teammates get without installing Spec](trust-privacy-cost.md#7-what-do-teammates-get-without-installing-it)

## Can I run Spec without installing it globally?

Yes. Run `npx @fabersep/spec init` to skip the global npm install. Setup still connects Spec to the AI tools you select across projects. Run `npx @fabersep/spec init --preview` first to see what would change. [Commands and flags](guide.md#commands-and-flags)

## When is Spec more than I need?

For a throwaway script or a small project, a short `AGENTS.md` or `CLAUDE.md` may already give your assistant enough context. [Compare Spec with instruction files and other tools](why-faber-spec.md)

## What should I do if something goes wrong?

Run `faber-spec status` (or `npx @fabersep/spec status`) to see which tools are connected. Check [Troubleshooting](guide.md#troubleshooting) for the reported state. If you're still stuck, [open an issue](https://github.com/fabersep/spec/issues) with [a short, sanitized report](../CONTRIBUTING.md#report-a-bug).

[Back to the README](../README.md) · [Explore the eight skills](skills/README.md)
