# Coding standards in practice

The [source guide](SOURCES.md) connects all 59 reviewed rules to published principles and shows where project choices begin.

These draft pages illustrate the proposed format. Existing rules open with their current compact text. New proposals are marked for review. The examples show how to apply it in one context. Project-specific choices such as page sizes remain local to the example.

| Rule | Decision | What to verify |
| --- | --- | --- |
| [DATA-02](DATA-02.md) | Does the caller need a total? | Previous and next navigation works without a count. |
| [DATA-03](DATA-03.md) | How much history should one request read? | Ordinary pages stay bounded. An explicit export can deliver all matches. |
| [DATA-07](DATA-07.md) (proposed) | Can older clients still read and write? | A rolling migration preserves current values. |
| [ERR-02](ERR-02.md) | Did the directory return no contacts or fail to respond? | A failed sync preserves existing contacts. |
| [ERR-03](ERR-03.md) | Is another attempt safe? | A lost reply cannot cause a second submission. |
| [ERR-04](ERR-04.md) | Does the user need to act? | An uncertain submission offers a safe way to check its status. |
| [ERR-07](ERR-07.md) (proposed) | Who records a failed operation? | One failed import produces one diagnostic event. |
| [ARCH-01](ARCH-01.md) | Can the provider change without rewriting business rules? | Only a confirmed reward earns a credit with either implementation. |
| [CODE-01](CODE-01.md) | Can short cases finish early? | The main path stays clear and all outcomes are preserved. |
| [TEST-07](TEST-07.md) (proposed) | Which check proves the scenario? | The test and feature scenario point back to each other. |
| [NODE-10](NODE-10.md) | Does zero mean the setting is missing? | A caller can explicitly disable retries. |

The [universal rules](../../standards/universal.md) and [Node.js and TypeScript rules](../../standards/stacks/node-typescript.md) remain the source for the compact text.

See the [proposed stack pack layout](packs/README.md) for rule ownership, selection and migration checks.
