# Frequently asked questions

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
