---
name: faber-standards
description: Load compact universal and stack-specific coding standards (with stable Rule IDs and repo exceptions) before writing or modifying code. Use at the start of implementation tasks or when the user asks for coding standards.
metadata:
  pin-id: standards
  pin-default: on
  pin-since: 0.8.0
  pin-condition: "If the faber-standards skill is available:"
  pin-rule: "run faber-standards once per task before writing or changing non-trivial code. Follow project standards first and apply compatible rules to remaining concerns."
---

# Coding standards for the current change

For one rule, open its page through the [index](references/README.md) and stop there. For a checklist, do steps 1 and 2. Before you write code, do all four.

## 1. Resolve

```bash
node <this-skill>/resolve.mjs --root <repo-root> [--for-implementation] [--topic <slug>] <paths you will change>
```

Pass `--for-implementation` when you will write code. The output names the matching packs, the active rules, the project's exceptions and warnings. When it fails, show the command and the message, and do not claim a resolved checklist.

Without a shell or Node.js, read `../../standards/` (fallback `~/.faber/spec/standards/`) yourself: `universal.md`, the packs in `stacks/` whose `detect:` matches the nearest folder above each path, and the table `## Coding Standard Exceptions` in `docs/architecture.md`. Label the result `resolved manually (not verified)`. When the standards are missing, stop and point to `npx @fabersep/spec init`; never make up rules.

## 2. Read and show

Read `universal.md` and the matching packs. Leave out deprecated rules and those that cannot apply, such as Node.js rules for browser code (`N/A` with a reason). Do not enforce an excepted rule in its scope. Show a short checklist: packs with their paths, active rule IDs, exceptions and warnings.

## 3. Plan before the first edit

- Project rules come first: repository instructions and configuration, the feature spec and published contracts, accepted decisions and `Explicit requirement` rows of `docs/architecture.md`, then its `Scoped default` rows. `Local info` binds nobody. Ask when two of them conflict, or when the change needs a new architectural direction.
- Find your task in the [index](references/README.md) and read the page of each rule whose behavior you add or change.
- For each of these rules say what must hold and how you will see it. **A helper you reuse proves nothing until you read it:** follow the call to the place that really reads, sends or writes.
- Two rules are missed most often. A list has a default and a maximum size, where the data is read as well as in the answer ([DATA-03](references/DATA-03.md)). A call to another service ends at a deadline ([ERR-03](references/ERR-03.md), for Node.js also [NODE-06](references/NODE-06.md)).
- Write down what can go wrong for a user: their existing files and settings, unexpected folders, interrupted or repeated commands, missing or wrong arguments. Then handle each case.

## 4. Check the change

Look at your diff for new risks. Try each case you wrote down. Check each planned outcome where it must hold; a passing test suite that does not touch it is no proof. Run the project's tests and gates. When the project has a spec for this feature, bring its requirement and scenario up to date in the same change. Report the evidence per rule, and name every check that failed or that you could not run.
