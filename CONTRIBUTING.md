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

**Security problems and anything sensitive:** do not post them in a public issue. [Report them privately](https://github.com/fabersep/spec/security/advisories/new) instead; see the [security policy](SECURITY.md).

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
- **Small, measured idle footprint.** Nothing loads into an agent's context until a skill is invoked, except pins (feature 06): short, conditional rules a skill or rule file declares in its frontmatter, or a template declares in its companion `templates/<name>.pin.md` (`metadata.pin-id`, `pin-condition`, `pin-rule`, at most 500 characters each; a rule is never cut to fit). A few pins are default-on (`pin-default: on`, with `pin-since: <version>`); the rest are off until the user turns them on. A package test measures the default-on block, and the README, user guide and Master PRD state that number. No instruction files are written into the user's repositories except by an explicit `faber-spec pins … --repo` or the opt-in `faber-spec init --scaffold-agents` (creates a missing `AGENTS.md` and `CLAUDE.md`, never overwrites). Most skills declare no pin.
- **Tests:** `npm test` runs the Node installer & coding-standards tests and the Python `faber-discuss` tests. Add a test for every fix or scenario, named after its `AC-XX`. See the [skill rollout verification](docs/testing/results/2026-12-13-skill-rollout-verification.md) for live checks and their limits.
- **Coding rules:** Keep the compact packs, [local index and pages](skills/faber-standards/references/README.md) and [source guide](docs/standards/SOURCES.md) aligned. A rule page opens with the exact rule and violation. Keep examples and project choices out of the 8192-byte core.
- **Versions:** `package.json`, `plugin.json`, `.claude-plugin/plugin.json`, the rules' `version`, and `standards/` frontmatter `version` move together; tests check all of them.
- **Docs:** the README is for non-technical users and tells the story; technical detail goes in `docs/guide.md`. Do not edit `CHANGELOG.md` or the version by hand; see Releases.
- **Skill naming:** every skill in `fabersep/spec` **must** use the `faber-` prefix (e.g. `faber-init-arch`, `faber-new-feature`, `faber-discuss`) to prevent naming collisions across global agent plugins.
- **Skill design methodology:** when authoring a new skill or aligning an existing one, follow [docs/skill-design-methodology.md](docs/skill-design-methodology.md) (contributor-only guide; never loaded by skills at runtime).

## Releases

Releases are automatic (`.github/workflows/release.yml`):

- PR titles and commit subjects are [Conventional Commits](https://www.conventionalcommits.org/): `feat:` for a new capability, `fix:` for a bug fix, `perf:` for a performance improvement, `docs:`, `test:`, `ci:` or `chore:` for the rest; a breaking change adds `!` (`feat!:`). Only `feat:`, `fix:`, and `perf:` lead to a release.
- After a `feat:`, `fix:`, or `perf:` lands on `main`, release-please opens or updates a `chore(main): release x.y.z` PR that bumps the version and writes the `CHANGELOG.md` entry. Do not edit the version or `CHANGELOG.md` by hand.
- Merging that PR is the release. release-please creates the `vX.Y.Z` tag and GitHub release on the merge commit (the *release commit*), and the publish job runs the tests and publishes that commit to npm (Trusted Publishing, with provenance).
- Merge pull requests with **squash**. release-please reads every Conventional Commits line in a commit body as a separate change, and a merge commit also brings in its branch commits, so a merge commit that repeats its subject in the body lists the same change two or three times in the changelog.

### When a release is incomplete

The publish job (`.github/scripts/release-state.mjs`) reads npm, the tag and the GitHub release on every push to `main`. A lookup that fails (timeout, rate limit, access error, server error, unexpected answer) stops the job and changes nothing; it is never read as "not published". The job publishes only from the release commit, never republishes a version, never moves a tag and never rewrites release notes. Its error message names what is missing.

- **Lookup failed:** re-run the failed job once the registry or GitHub answers again.
- **Version not on npm** (for example the tests failed in the release run): if the cause was temporary, re-run that release run (**Actions → release → the run for the release commit → Re-run jobs**); it runs at the release commit. If the release commit itself is broken, land a `fix:` and release the next version; the broken version stays unpublished. Until then, pushes to `main` fail the publish job with this message.
- **On npm, but the tag or GitHub release is missing:** when npm records the release commit as its source, the next push to `main` (or **Re-run jobs** on the latest release run) creates only what is missing, at the release commit, with that version's `CHANGELOG.md` section as notes.
- **Tag on another commit, release without a tag, or npm built from another commit with something missing:** the job stops for a person to decide. Compare `npm view <package>@<version> gitHead`, `git rev-parse v<version>^{commit}` and the commit of `chore(main): release <version>`; do not move or delete a published tag without agreeing on it first.

## License

By contributing you agree that your contribution is licensed under [Apache-2.0](LICENSE).
