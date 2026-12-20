# Coding standards in practice

Start with the [task index and all 59 rule pages](../../skills/faber-standards/references/README.md). Each entry links to a local page with the compact rule, a failure to watch for, examples and a way to check the result. The same pages ship with the skill.

Use the [source guide](SOURCES.md) to see which ideas come from published sources and which decisions depend on the project. The [stack guide](packs/README.md) explains how language and runtime rules combine.

## Worked decisions

| Rule | Decision | What to verify |
| --- | --- | --- |
| [DATA-02](../../skills/faber-standards/references/DATA-02.md) | Does the caller need a total? | Previous and next navigation works without a count. |
| [DATA-03](../../skills/faber-standards/references/DATA-03.md) | How much history should one request read? | Ordinary pages stay bounded. An explicit export can deliver all matches. |
| [DATA-07](../../skills/faber-standards/references/DATA-07.md) | Can older clients still read and write? | A rolling migration preserves current values. |
| [ERR-02](../../skills/faber-standards/references/ERR-02.md) | Did the directory return no contacts or fail to respond? | A failed sync preserves existing contacts. |
| [ERR-03](../../skills/faber-standards/references/ERR-03.md) | Does the call have a deadline, and is another attempt safe? | A stalled call finishes at its deadline, and a lost reply cannot cause an unsafe second submission. |
| [ERR-04](../../skills/faber-standards/references/ERR-04.md) | Does the user need to act? | An uncertain submission offers a safe way to check its status. |
| [ERR-07](../../skills/faber-standards/references/ERR-07.md) | Who records a failed operation? | One failed import produces one diagnostic event. |
| [ARCH-01](../../skills/faber-standards/references/ARCH-01.md) | Can the provider change without rewriting business rules? | Only a confirmed reward earns a credit with either implementation. |
| [CODE-01](../../skills/faber-standards/references/CODE-01.md) | Can short cases finish early? | The main path stays clear and all outcomes are preserved. |
| [TEST-07](../../skills/faber-standards/references/TEST-07.md) | Which check proves the scenario? | The test and feature scenario point back to each other. |
| [NODE-10](../../skills/faber-standards/references/NODE-10.md) | Does zero mean the setting is missing? | A caller can explicitly disable retries. |
