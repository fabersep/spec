# Contributing to FaberSEP Spec

Thanks for helping. Bug reports, doc fixes and pull requests are all welcome.

## Report a bug

Issues are public. Before you post, remove secrets, private code, real file paths, user and account names, and full review or discussion records. Reproduce the problem with a small made-up example where you can.

[Open an issue](https://github.com/fabersep/spec/issues) with:

```text
Version:        (output of `faber-spec --version`)
AI tool and OS: (for example: Claude Code on macOS 15, Node.js 22)
What I ran:     (the command or prompt, with private details replaced)
Expected:
What happened:  (the relevant lines only, with paths and names replaced)
```

Paste only the lines of `faber-spec status` that show the problem, not the whole output.

**Security problems and anything sensitive:** do not post them in a public issue. This repository has no private reporting channel configured yet; open an issue that only asks for a private contact, without details.

## Make a change

```bash
git clone https://github.com/fabersep/spec.git
cd spec
npm test
```

To try the installer, run it against a throwaway home folder so your real AI tools are not touched:

```bash
FABER_USER_HOME="$(mktemp -d)" node src/cli.mjs init --link --engine claude-code --pins none
```

`node src/cli.mjs init --link` without `FABER_USER_HOME` changes your real setup: it points every selected AI tool at this checkout and writes the pins block into their global instruction files (for example `~/.claude/CLAUDE.md`), for all projects. Preview it first with `--preview`, and undo it with `node src/cli.mjs uninstall`.

- **Specs come first.** This repository uses its own standard: behavior is defined in `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md`. A change in behavior updates its spec in the same pull request; a new capability gets a new feature folder.
- **Zero runtime dependencies.** The installer uses only Node.js built-ins; the `faber-discuss` helpers use only the Python 3 standard library.
- **Small, measured idle footprint.** Nothing loads into an agent's context until a skill is invoked, except pins (feature 06): short, conditional rules a skill or rule file declares in its frontmatter, or a template declares in its companion `templates/<name>.pin.md` (`metadata.pin-id`, `pin-condition`, `pin-rule`, at most 500 characters each; a rule is never cut to fit). A few pins are default-on (`pin-default: on`, with `pin-since: <version>`); the rest are off until the user turns them on. A package test measures the default-on block, and the README, user guide and Master PRD state that number. No instruction files are written into the user's repositories except by an explicit `faber-spec pins … --repo`. Most skills declare no pin.
- **Tests:** `npm test` runs the Node installer & coding-standards tests and the Python `faber-discuss` tests. Add a test for every fix or scenario, named after its `AC-XX`. See the [skill rollout verification](docs/testing/results/2026-12-13-skill-rollout-verification.md) for live checks and their limits.
- **Versions:** `package.json`, `plugin.json`, `.claude-plugin/plugin.json`, the rules' `version`, and `standards/` frontmatter `version` move together; tests check all of them.
- **Docs:** the README is for non-technical users and tells the story; technical detail goes in `docs/guide.md`. Do not edit `CHANGELOG.md` or the version by hand; see Releases.
- **Skill naming:** every skill in `fabersep/spec` **must** use the `faber-` prefix (e.g. `faber-init-arch`, `faber-new-feature`, `faber-discuss`) to prevent naming collisions across global agent plugins.
- **Skill design methodology:** when authoring a new skill or aligning an existing one, follow [docs/skill-design-methodology.md](docs/skill-design-methodology.md) (contributor-only guide; never loaded by skills at runtime).

## Releases

Releases are automatic (`.github/workflows/release.yml`):

- PR titles and commit subjects are [Conventional Commits](https://www.conventionalcommits.org/): `feat:` for a new capability, `fix:` for a bug fix, `perf:` for a performance improvement, `docs:`, `test:`, `ci:` or `chore:` for the rest; a breaking change adds `!` (`feat!:`). Only `feat:`, `fix:`, and `perf:` lead to a release.
- After a `feat:`, `fix:`, or `perf:` lands on `main`, release-please opens or updates a `chore(main): release x.y.z` PR that bumps the version and writes the `CHANGELOG.md` entry. Do not edit the version or `CHANGELOG.md` by hand.
- Merging that PR publishes the version to npm (Trusted Publishing, with provenance) and creates the `vX.Y.Z` tag and GitHub release.
- If the version in `package.json` is ever not on npm, the next push to `main` publishes it.

## License

By contributing you agree that your contribution is licensed under [Apache-2.0](LICENSE).
