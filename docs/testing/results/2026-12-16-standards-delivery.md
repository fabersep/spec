# Standards delivery checks

These checks cover the packaged files, installer and specific examples. They do not measure how often an agent applies the rules.

## Package and upgrade

Packed the branch with `npm pack --ignore-scripts`, extracted the archive and ran its CLI with a temporary `FABER_USER_HOME`. Compared the installed standards and skill directories with the checkout. All 59 rule pages and the index were present. On a component with both manifests, the installed resolver returned four packs. A DATA-04 exception for `src/` matched the directory target `src` and left the ID active for the separate test target.

Installed the previous package from commit `165936f` in another temporary home, added a local file beside the combined stack pack, then upgraded with the extracted CLI. The combined file disappeared, three replacement packs were present and the local file matched byte for byte (04 AC-73, AC-76). The global block gained one coding reminder. Turning it off and repeating installation left it off (06 PIN-91, PIN-92). No package was published.

## Manual checks

The following are worked checks of the shipped instructions. The selection examples use the manifest declarations and the skill's manual steps without invoking the resolver. They do not exercise an independent model session or a shell-less host.

| Scenario | Setup and action | Result |
| --- | --- | --- |
| 04 AC-54 | Open [ERR-02](../../../skills/faber-standards/references/ERR-02.md) and compare both outcomes in the contact sync. | The failure path keeps the three contacts. Only a successful empty read can clear them. The example explains the data loss risk and supplies a reproducer. |
| 04 AC-71 | Select rules for a documented browser client and a Node.js build script sharing a package manifest. | Both get core and JavaScript. Only the build script gets NODE-05, NODE-08 and NODE-09. |
| 04 AC-74 | Repeat for a package with no runtime evidence. | The Node.js candidate remains uncertain. No Node.js runtime obligation follows from the manifest alone. |
| 04 AC-75 | Manually resolve a documented browser component with both package and TypeScript manifests. | Resolved manually (not verified). Core, JavaScript and TypeScript apply. The Node.js candidate is excluded. |
| 04 AC-80 | Trace the missing-report and empty-report paths through both [CODE-01](../../../skills/faber-standards/references/CODE-01.md) examples. | Both return the same result and release the lock exactly once without publishing. |
| 04 AC-81 | Compare bare and prefixed path imports under Node.js 22.14.0 with a bare-import convention. | Both joined the same segments identically. [NODE-08](../../../skills/faber-standards/references/NODE-08.md) permits the local spelling. |

## Reproduction

Run `npm test` for the catalog, link, exception, installer and pin checks. The default pins block at reference version `0.00.0` measures 3,075 characters, about 769 tokens. The 49-rule core occupies 6,852 bytes. The task guide and individual pages load on demand.
