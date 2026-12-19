# Stack pack split

The former `standards/stacks/node-typescript.md` (`standard.stack.node-typescript`) has three replacements. Use `standard.stack.javascript`, `standard.stack.typescript` and `standard.stack.node` in consumers of the resolver. The JSON fields and ten rule IDs are unchanged.

| Layer | Pack | Existing IDs | Scope |
| --- | --- | --- | --- |
| Core | [Universal](../../../standards/universal.md) | All core IDs | Every project |
| Shared language behavior | [JavaScript](../../../standards/stacks/javascript.md) | NODE-04, NODE-06, NODE-10 | JavaScript and TypeScript across runtimes |
| Type system | [TypeScript](../../../standards/stacks/typescript.md) | NODE-01, NODE-02, NODE-03, NODE-07 | TypeScript, including browser projects |
| Runtime | [Node.js](../../../standards/stacks/node.md) | NODE-05, NODE-08, NODE-09 | Code that runs in Node.js, including a tooling script inside a web project |

Keep the original IDs so that scoped exceptions and existing references still work. Use JS, TS and NODE respectively for new rules. Give each ID one home. NODE-03 addresses treating unverified input as a typed value. General input validation remains covered by ERR-05 and SEC-04.

## Selection

Use the nearest matching directory for each target. Combine matches there. The filename checks use a package manifest or TypeScript configuration for shared rules and a TypeScript configuration for type rules. Resolve the runtime separately from the language.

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

## Upgrading

Run `faber-spec init` to refresh the staged catalog. It replaces the old combined file and retains additional regular files in the stack and topic folders. Shipped filenames are reserved. During the split, a pre-existing local file with a new pack name is saved beside it with a `.bak.<time>` suffix. Review and rename that copy to a distinct pack name before using it again. With `--link`, update the checkout and run `faber-spec init --link`. A browser client and a build script may have different obligations even if the resolver returns the same candidates.
