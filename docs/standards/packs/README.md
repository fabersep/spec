# Stack pack split

Review copies of the ten [existing rules](../../../standards/stacks/node-typescript.md). The installed catalog still uses the combined pack. This layout separates language, runtime and framework concerns so a new framework can reuse existing rules.

| Layer | Pack | Existing IDs | Scope |
| --- | --- | --- | --- |
| Core | [Universal](../../../standards/universal.md) | All core IDs | Every project |
| Shared language behavior | [JavaScript](stacks/javascript.md) | NODE-04, NODE-06, NODE-10 | JavaScript and TypeScript across runtimes |
| Type system | [TypeScript](stacks/typescript.md) | NODE-01, NODE-02, NODE-03, NODE-07 | TypeScript, including browser projects |
| Runtime | [Node.js](stacks/node.md) | NODE-05, NODE-08, NODE-09 | Code that runs in Node.js, including a tooling script inside a web project |

Keep the original IDs so that scoped exceptions and existing references still work. Use JS, TS and NODE respectively for new rules. Give each ID one home. NODE-03 addresses treating unverified input as a typed value. General input validation remains covered by ERR-05 and SEC-04.

## Selection

Use the nearest matching directory for each target. Combine matches there. The proposed filename checks use a package manifest or TypeScript configuration for shared rules and a TypeScript configuration for type rules. Resolve the runtime separately from the language.

A package manifest can belong to a browser app. With the current filename-only resolver it produces a Node.js candidate, even in a browser app. During task selection, check the target's runtime against its entry points, build settings and architecture. Exclude Node.js guidance from browser code. A build script in the same project may still need it. If the runtime is unclear, state the uncertainty and avoid assuming Node.js. This applies to manual selection too.

| Target | Expected guidance after applicability checks, in addition to Universal |
| --- | --- |
| Browser JavaScript with a package manifest | JavaScript |
| Browser TypeScript with a TypeScript configuration | JavaScript, TypeScript |
| Node.js JavaScript with a package manifest | JavaScript, Node.js |
| Node.js TypeScript with both manifests | JavaScript, TypeScript, Node.js |
| No matching stack | None |

## Adding a pack later

React, Flutter and .NET are candidates for future work. Add each when there is a verified first rule, a reliable selection signal and a positive and negative example. Keep empty packs out of discovery. Check that framework rules add behavior beyond the existing language and runtime guidance.

## Migration checks

Replace the combined pack in one change when approved. Cover fresh, upgrade and linked installs, version tracking, scoped exceptions, monorepos and reference links. Remove stale managed copies of the combined pack during upgrades without touching custom files. The resolver output shape stays the same. Pack IDs and paths change, so document their replacement for consumers. Update the plain JavaScript expectation in AC-27 before activating these packs.
