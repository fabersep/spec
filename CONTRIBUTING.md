# Contributing to FaberSEP Spec

Thanks for helping. Bug reports, doc fixes and pull requests are all welcome.

## Report a bug

[Open an issue](https://github.com/fabersep/spec/issues) with:

- what you ran and what you expected;
- the output of `npx @fabersep/spec --version` and `npx @fabersep/spec status`;
- which AI coding tool you use, your OS and your Node.js version.

## Make a change

```bash
git clone https://github.com/fabersep/spec.git
cd spec
npm test
node src/cli.mjs init --link   # point your AI tools at this checkout while you work
```

- **Specs come first.** This repository uses its own standard: behavior is defined in `docs/features/<NN>-<slug>/prd.md` and `acceptance_criteria.md`. A change in behavior updates its spec in the same pull request; a new capability gets a new feature folder.
- **Zero runtime dependencies.** The installer uses only Node.js built-ins; the `faber-discuss` helpers use only the Python 3 standard library.
- **Zero idle tokens.** By default, nothing may load into an agent's context until a skill is invoked: no always-on rules, no instruction files written into the user's repositories. The one opt-in is pins (feature 06): short, conditional rules a skill or rule file declares in its frontmatter (`metadata.pin-id`, `pin-condition`, `pin-rule`, at most 300 characters each and 1,500 together). They are off until the user turns them on, and only `faber-spec pins` and `init --pins` write the managed pins block. Most skills declare no pin.
- **Tests:** `npm test` runs the Node installer & coding-standards tests and the Python `faber-discuss` tests. Add a test for every fix or scenario, named after its `AC-XX`.
- **Versions:** `package.json`, `plugin.json`, `.claude-plugin/plugin.json`, the rules' `version`, and `standards/` frontmatter `version` move together; tests check all of them.
- **Docs:** the README is for non-technical users and tells the story; technical detail goes in `docs/guide.md`. Do not edit `CHANGELOG.md` or the version by hand; see Releases.

## Releases

Releases are automatic (`.github/workflows/release.yml`):

- PR titles and commit subjects are [Conventional Commits](https://www.conventionalcommits.org/): `feat:` for a new capability, `fix:` for a bug fix, `docs:`, `test:`, `ci:` or `chore:` for the rest; a breaking change adds `!` (`feat!:`). Only `feat:` and `fix:` lead to a release.
- After a `feat:` or `fix:` lands on `main`, release-please opens or updates a `chore(main): release x.y.z` PR that bumps the version and writes the `CHANGELOG.md` entry. Do not edit the version or `CHANGELOG.md` by hand.
- Merging that PR publishes the version to npm (Trusted Publishing, with provenance) and creates the `vX.Y.Z` tag and GitHub release.
- If the version in `package.json` is ever not on npm, the next push to `main` publishes it.

## License

By contributing you agree that your contribution is licensed under [Apache-2.0](LICENSE).
