# Security policy

## Reporting a vulnerability

Please report security problems privately through [GitHub private vulnerability reporting](https://github.com/fabersep/spec/security/advisories/new) (the **Report a vulnerability** button on the repository's Security tab). Do not open a public issue for them.

Include the version (`faber-spec --version`), your AI tool and operating system, and the smallest steps that show the problem. Use made-up data: leave out real secrets, private code, file paths, account names and full review or discussion records.

## Supported versions

Fixes go into the latest release on npm. Update with `npm install -g @fabersep/spec@latest` and `faber-spec init --yes`.

## What is in scope

The `faber-spec` installer, the shipped skills and their helper scripts, and the documents in this repository. Problems in the AI tools or model providers that the skills call belong with those projects. What each mode shares with which provider is described in [Trust, privacy and cost](docs/trust-privacy-cost.md).
