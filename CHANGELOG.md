# Changelog

All notable changes to `@fabersep/spec`. Versions follow [Semantic Versioning](https://semver.org/).

## [0.18.1](https://github.com/fabersep/spec/compare/v0.18.0...v0.18.1) (2027-01-02)


### Performance Improvements

* **skills:** shorten what faber-init-arch reads ([#124](https://github.com/fabersep/spec/issues/124)) ([c01ee4b](https://github.com/fabersep/spec/commit/c01ee4bb28dc3faeedec2008be70aa4f5526bf07))

## [0.18.0](https://github.com/fabersep/spec/compare/v0.17.0...v0.18.0) (2027-01-02)


### Features

* **skills:** tell the reviewer what must not happen to the user ([#121](https://github.com/fabersep/spec/issues/121)) ([9d1b977](https://github.com/fabersep/spec/commit/9d1b977b006364caf05a30fd878ccdb88edccc28))

## [0.17.0](https://github.com/fabersep/spec/compare/v0.16.0...v0.17.0) (2026-12-31)


### ⚠ BREAKING CHANGES

* **skills:** faber-pr-review-and-fix, the review options action=fix, output=compact, confidence and budget, result.json and the review helper scripts are removed. Ask the assistant to fix the problems you choose after a review.

### Features

* **skills:** short skills, one review skill and no fix skill ([#119](https://github.com/fabersep/spec/issues/119)) ([3716c9d](https://github.com/fabersep/spec/commit/3716c9dd0547b8cbe81c86959fac48d4a03b4266))

## [0.16.0](https://github.com/fabersep/spec/compare/v0.15.1...v0.16.0) (2026-12-26)


### Features

* scaffold AGENTS.md and add the faber-init-agents skill ([#108](https://github.com/fabersep/spec/issues/108)) ([7c1ab06](https://github.com/fabersep/spec/commit/7c1ab061ca6b053f0bbad7179ed92aa3bfbb1768))


### Bug Fixes

* deny MCP and URL tools for the Antigravity reviewer ([#110](https://github.com/fabersep/spec/issues/110)) ([913dca5](https://github.com/fabersep/spec/commit/913dca52f30dc9e71a7049736c32f608ac962df1))
* ignore home paths written as text in the bench access check ([#107](https://github.com/fabersep/spec/issues/107)) ([7e309f0](https://github.com/fabersep/spec/commit/7e309f038234cf9093d713b672c399c050edac13))

## [0.15.1](https://github.com/fabersep/spec/compare/v0.15.0...v0.15.1) (2026-12-24)


### Bug Fixes

* do not load hooks, settings or MCP servers of the reviewed folder ([#111](https://github.com/fabersep/spec/issues/111)) ([d6042c9](https://github.com/fabersep/spec/commit/d6042c98df07bfc98721951426962ebb77197ca6))

## [0.15.0](https://github.com/fabersep/spec/compare/v0.14.0...v0.15.0) (2026-12-23)


### Features

* **review:** offer a fix choice after a review and allow 30-minute reviewer rounds ([#105](https://github.com/fabersep/spec/issues/105)) ([3e4ed71](https://github.com/fabersep/spec/commit/3e4ed7129cc0a13789e6410d65848fc6b654b704))

## [0.14.0](https://github.com/fabersep/spec/compare/v0.13.3...v0.14.0) (2026-12-22)


### Features

* **review:** decide whether each finding is worth fixing ([#103](https://github.com/fabersep/spec/issues/103)) ([84a550a](https://github.com/fabersep/spec/commit/84a550a8a99e82e5f2cb12a875818ec2e0e56f6c))

## [0.13.3](https://github.com/fabersep/spec/compare/v0.13.2...v0.13.3) (2026-12-21)


### Bug Fixes

* **discuss:** keep Claude reviewer sessions resumable inside a host sandbox ([#101](https://github.com/fabersep/spec/issues/101)) ([10297e4](https://github.com/fabersep/spec/commit/10297e433ba53d19eb4c986d5bbd079ce5de5769))

## [0.13.2](https://github.com/fabersep/spec/compare/v0.13.1...v0.13.2) (2026-12-21)


### Bug Fixes

* **pr-review:** verify the handoff head against the original checkout ([#96](https://github.com/fabersep/spec/issues/96)) ([9844616](https://github.com/fabersep/spec/commit/9844616b87bb74a94b70ff1b04bae5ba7923775e))

## [0.13.1](https://github.com/fabersep/spec/compare/v0.13.0...v0.13.1) (2026-12-20)


### Bug Fixes

* **installer:** give Codex and Cursor plain skill names through a manifest-free skill tree ([#93](https://github.com/fabersep/spec/issues/93)) ([ac6fd4e](https://github.com/fabersep/spec/commit/ac6fd4e373c5e135a79fd94ad95ca0c6c4f2eb71))
* **installer:** keep independent skill backups out of discovery ([#95](https://github.com/fabersep/spec/issues/95)) ([56d6570](https://github.com/fabersep/spec/commit/56d657061dedee49e960a5bbed28402c1cb76d9b))

## [0.13.0](https://github.com/fabersep/spec/compare/v0.12.0...v0.13.0) (2026-12-20)


### Features

* **arch:** implement authority tiers, verification guidance, consumer alignment, and R4 scoring ([#89](https://github.com/fabersep/spec/issues/89)) ([443f666](https://github.com/fabersep/spec/commit/443f666b76f7e22d42a5530867c112e69e012319))
* **standards:** add optional --for-implementation critical-check guidance to resolver ([#92](https://github.com/fabersep/spec/issues/92)) ([cf3a952](https://github.com/fabersep/spec/commit/cf3a952f5c5fa1ce745cd50f77cef1de830a8883))


### Bug Fixes

* **standards:** check outbound transport deadlines, retry contracts, and timer cleanup ([#90](https://github.com/fabersep/spec/issues/90)) ([8885d3d](https://github.com/fabersep/spec/commit/8885d3d9273eb295bdd8d129011f26c48662765e))

## [0.12.0](https://github.com/fabersep/spec/compare/v0.11.1...v0.12.0) (2026-12-19)


### Features

* **standards:** apply task-specific coding standards with scoped packs and outcome checks ([#84](https://github.com/fabersep/spec/issues/84)) ([2b417c5](https://github.com/fabersep/spec/commit/2b417c5adbd09eded018929b60b0965ff4992938))

## [0.11.1](https://github.com/fabersep/spec/compare/v0.11.0...v0.11.1) (2026-12-15)


### Bug Fixes

* **standards:** match a directory exception scope against the directory itself ([#82](https://github.com/fabersep/spec/issues/82)) ([02e3a39](https://github.com/fabersep/spec/commit/02e3a395dc08c9e6ceffa6e921dbc11b9d5a4c50))

## [0.11.0](https://github.com/fabersep/spec/compare/v0.10.0...v0.11.0) (2026-12-15)


### Features

* **discuss:** private run records from the first write and reserved unknown reviewer usage ([#77](https://github.com/fabersep/spec/issues/77)) ([61ecd86](https://github.com/fabersep/spec/commit/61ecd86b15cb3786e32b812a26fa61d3d8c0ec77))


### Bug Fixes

* **pr-review:** derive the handoff from a verified record and refuse omissions ([#75](https://github.com/fabersep/spec/issues/75)) ([13a283a](https://github.com/fabersep/spec/commit/13a283a96a50c85a1d7467dc38d4b8b8b123277a))

## [0.10.0](https://github.com/fabersep/spec/compare/v0.9.0...v0.10.0) (2026-12-14)


### Features

* add evidence-grounded feature spec refresh ([18c6f45](https://github.com/fabersep/spec/commit/18c6f453d29b5bb274eea892eb49c2b27b6a757b))
* add evidence-grounded feature spec refresh ([18c6f45](https://github.com/fabersep/spec/commit/18c6f453d29b5bb274eea892eb49c2b27b6a757b))
* add evidence-grounded feature spec refresh ([4d9deac](https://github.com/fabersep/spec/commit/4d9deac040a144c50dd85dc56cd84d19c57445c8))
* align and rename the Master PRD skill ([dc20b0d](https://github.com/fabersep/spec/commit/dc20b0def8a614bee2c888b03c04f22cf97f75dd))
* align and rename the Master PRD skill ([dc20b0d](https://github.com/fabersep/spec/commit/dc20b0def8a614bee2c888b03c04f22cf97f75dd))
* align and rename the Master PRD skill ([8bff9d7](https://github.com/fabersep/spec/commit/8bff9d7c0d7be9e20da3c28e0ee396ece7239564))
* align discussion and PR review workflows ([fbdeac9](https://github.com/fabersep/spec/commit/fbdeac973f07a3a22d84d6b2edf586547d40683b))
* align discussion and PR review workflows ([fbdeac9](https://github.com/fabersep/spec/commit/fbdeac973f07a3a22d84d6b2edf586547d40683b))
* align discussion and PR review workflows ([13e31a1](https://github.com/fabersep/spec/commit/13e31a163ccef169df3a23e9d2eb73368868562f))
* harden standards resolution and review continuation ([9316fd0](https://github.com/fabersep/spec/commit/9316fd01f0c9199d76580b2821d16462c291ba8c))
* harden standards resolution and review continuation ([9316fd0](https://github.com/fabersep/spec/commit/9316fd01f0c9199d76580b2821d16462c291ba8c))
* harden standards resolution and review continuation ([36aea8d](https://github.com/fabersep/spec/commit/36aea8d06010b43ffd16028b96c5c1d82431552f))
* **skill:** add faber-project-review skill for comprehensive project evaluations ([19d63bd](https://github.com/fabersep/spec/commit/19d63bd5bffc5eeca3d2a062c76073eefede97f0))
* use a shared reviewer budget for discussions ([ca89d8c](https://github.com/fabersep/spec/commit/ca89d8ce044fa51f7325dbdcaeddeebb7c949d88))


### Bug Fixes

* **installer:** protect first-time setup, cancellation and removal ([#70](https://github.com/fabersep/spec/issues/70)) ([ddfbd54](https://github.com/fabersep/spec/commit/ddfbd5495d1689785cf9291734c7e340129224cd))
* keep extraction preflight and scope prompts read-only ([84730bb](https://github.com/fabersep/spec/commit/84730bbde4b1515adacbf1bb2838efde916cc7b9))
* preserve Phase 2 discussion review snapshots ([f13ab67](https://github.com/fabersep/spec/commit/f13ab67f346ab167ad556e47755cbdcaaefefe66))
* preserve the existing Master PRD refresh layout ([8e8973c](https://github.com/fabersep/spec/commit/8e8973cca3202652e076a48f73eca9db9832f19f))
* record capped discussion outcomes after spec review ([c0c5f33](https://github.com/fabersep/spec/commit/c0c5f33aacabb429c5c5d23af9fd1e353cd300b8))

## [0.9.0](https://github.com/fabersep/spec/compare/v0.8.0...v0.9.0) (2026-12-12)


### Features

* **bench:** add 1a init-arch harness with uncached token budget ([a292013](https://github.com/fabersep/spec/commit/a292013ee1f2ade1553395f4b0495ef0a266fc9e))
* **bench:** add docs-only comprehension harness for R3 ([99559ba](https://github.com/fabersep/spec/commit/99559ba028efe5df18e82a81eed04a8483b8bb09))
* **bench:** add docs-only comprehension harness for R3 ([adea3af](https://github.com/fabersep/spec/commit/adea3aff43c0ace15d2b5ca0c5de4c068bc6bab6))
* **bench:** check copied template example values, repository-local templates and updated-document structure ([2d7487f](https://github.com/fabersep/spec/commit/2d7487f0ee283b81d23e79c644bb1117c49a8a7c))
* **bench:** measure large-repository architecture context ([ce34a79](https://github.com/fabersep/spec/commit/ce34a79855b32b8ddf2f6c8b81e9299498d6abea))
* **bench:** measure large-repository architecture context ([7c34438](https://github.com/fabersep/spec/commit/7c34438a414503a616c62ec0d47f0b8b4ff1773a))
* **bench:** run doc benchmarks on Codex by named model and effort ([235a98c](https://github.com/fabersep/spec/commit/235a98ceb86f197a70a7d9946a4f30275d2f01d7))
* **bench:** run doc benchmarks on Codex by named model and effort ([cdb8698](https://github.com/fabersep/spec/commit/cdb869805917d78fd6cb03d4751294ac4cd89b7b))
* **bench:** score R2 commands per working directory, absence markers and fixed fact keys ([dc80cd6](https://github.com/fabersep/spec/commit/dc80cd6b504f2c59b8ccb3abe1cb08b2e9ce26b6))
* **new-feature:** scale discovery depth and gap check to feature size ([45e792d](https://github.com/fabersep/spec/commit/45e792d159008b1ad54ca0359256e2789b1f15b7))
* **new-feature:** scale discovery depth and gap check to feature size ([e535e2f](https://github.com/fabersep/spec/commit/e535e2f171a3e2270224b42af3d0ec2d3f649eb9))
* **spec:** improve architecture depth, absence checklist and bench scorers ([eb20562](https://github.com/fabersep/spec/commit/eb2056228fc1f2fd7a5a558722e72e07a9553351))
* **spec:** improve architecture depth, absence checklist and bench scorers ([6e05b08](https://github.com/fabersep/spec/commit/6e05b080c569392afe932b3a76155ab05043ab65))
* **spec:** ship the reader-ordered architecture template, concern catalog and faber-init-arch stages ([5b9c476](https://github.com/fabersep/spec/commit/5b9c47659fbaedda34781a72f4de00f8040688b2))
* **spec:** ship the reader-ordered architecture template, concern catalog and faber-init-arch stages ([bfb7ce3](https://github.com/fabersep/spec/commit/bfb7ce383cb8ef501de118586f6b9f4e10e7cc67))


### Bug Fixes

* **bench:** add two-pass blinded semantic grading for R3 ([a633926](https://github.com/fabersep/spec/commit/a633926280cc5e0e17dc335fe2e96bb56e85d9cd))
* **bench:** close PR review findings in doc scoring and record waivers ([4b23646](https://github.com/fabersep/spec/commit/4b23646282a64263d4c9b1cd60e7061e45eb6127))
* **bench:** do not classify finished runs as quota stops ([767fbb2](https://github.com/fabersep/spec/commit/767fbb21ddbca3c5a8e8bdf10a052c738c473320))
* **bench:** do not classify finished runs as quota stops ([38e53be](https://github.com/fabersep/spec/commit/38e53beb385cab4dac25f9bb4e362da71be38d15))
* **bench:** make extraction checks report incomplete evidence ([8392fd4](https://github.com/fabersep/spec/commit/8392fd4062aff089ff48b5014d62c8d23b5dca3d))
* **bench:** tighten scorer edge cases and PRD formatting from PR review ([e5d2d7d](https://github.com/fabersep/spec/commit/e5d2d7d43b8184b4c56c3daa990f75666d076f3a))
* **discuss:** count resumed Codex rounds as per-round deltas ([9a8725c](https://github.com/fabersep/spec/commit/9a8725c0bd71ffb8143832d0641eec0a7f43d353))
* **discuss:** count resumed Codex rounds as per-round deltas ([6720686](https://github.com/fabersep/spec/commit/67206866a883326d6a28595446c74650257714fa))
* **new-feature:** apply cross-model review refinements, spec update, and regression tests ([b6ab7af](https://github.com/fabersep/spec/commit/b6ab7af7a9cff7924ee78f4be714b028c2c156f6))
* **skills:** cover every runtime component and absent concern in architecture and Master PRD ([9edd569](https://github.com/fabersep/spec/commit/9edd56970a8d27864b94029e2e1dc5f55efe6758))
* **skills:** cover runtime components and absent concerns, tighten Verified and release rules, score benchmark re-runs ([9ac6f57](https://github.com/fabersep/spec/commit/9ac6f57257cda7e6eee5568840963f64ffd02e5f))
* **skills:** one absent-concern notation, evidence-backed release and Verified rules, BDD template without guidance ([b0a304a](https://github.com/fabersep/spec/commit/b0a304aa8b1df927930f24aaf187cc8c178550dc))

## [0.8.0](https://github.com/fabersep/spec/compare/v0.7.0...v0.8.0) (2026-12-07)


### Features

* **bench:** add context benchmark harness (feature 08 FR-04) ([cf02c35](https://github.com/fabersep/spec/commit/cf02c354d5e8819e92ca204345251875a38e13b0))
* **bench:** add context benchmark harness (feature 08 FR-04) ([495ce0c](https://github.com/fabersep/spec/commit/495ce0cad0e8dec4ae86d4b59f366a7d2e60149c))
* **bench:** run the context suite on Codex inside its sandbox ([f3efb1f](https://github.com/fabersep/spec/commit/f3efb1f16a000be3c369013ccb2b11dcc4869164))
* **pins:** default-on context and template pins, ADR and lesson records ([84cfa5c](https://github.com/fabersep/spec/commit/84cfa5cf97285ec84a659841e8c6293b21428bf5))
* **pins:** default-on context and template pins, ADR and lesson records ([5fcb3c9](https://github.com/fabersep/spec/commit/5fcb3c9b1548eb91332cf3b2781e432d0a9ae039))
* **skills:** apply audit behavior fixes and default-on docs/standards pins ([63c630d](https://github.com/fabersep/spec/commit/63c630d0340200594ec518f74750e65cd387c877))
* **skills:** apply audit behavior fixes and default-on docs/standards pins ([721af23](https://github.com/fabersep/spec/commit/721af23464c102946b65c652dd913cdb3c75a012))
* **skills:** require free conversation and outline confirmation before writing specs ([a72bb5d](https://github.com/fabersep/spec/commit/a72bb5d971c40c3c1bf5800340edb3ab819e42a8))
* **skills:** require free conversation and outline confirmation before writing specs ([ec1d467](https://github.com/fabersep/spec/commit/ec1d467788adfe4370af3c3d6c1e2fc8aeab7978))


### Bug Fixes

* **bench:** address context harness review findings ([2d28712](https://github.com/fabersep/spec/commit/2d28712b9b0a8f7a544cd1f9bb46317e21268c8f))
* **bench:** address the Codex adapter review ([ff17b92](https://github.com/fabersep/spec/commit/ff17b92c32f96566a14dce0e2c876a330a1e4577))
* **bench:** hide per-case trap flags, repair a stale key lock, treat background tools as unfinished ([e95f0aa](https://github.com/fabersep/spec/commit/e95f0aa25927dd46ae5c87c82f0c39e3684d082d))
* **docs:** align skill guides, template references, token counts, and tests with PR review ([5911059](https://github.com/fabersep/spec/commit/59110598876f42442111a05bc13e978644bd7b45))
* **docs:** split AC-08 into atomic scenarios and tighten talk-first test checks ([4c96133](https://github.com/fabersep/spec/commit/4c961331652c0d845472441c7bf510cc7de8a362))
* **pins:** choose the previous pins version per tool ([2007dc4](https://github.com/fabersep/spec/commit/2007dc44a48be4e880c697154d11cfb69ebb4299))
* **pins:** keep turned-off default pins off across unreleased builds and linked installs ([71247a2](https://github.com/fabersep/spec/commit/71247a2bab9d716dbd243bfe445ff418dedf3a23))
* **pins:** sharpen the adr and lesson pins after agent checks ([c56e6fd](https://github.com/fabersep/spec/commit/c56e6fdaf2ce06ef15c1d8843f5a116e3d2d23aa))
* **pins:** ship the adr pin off by default until its ask-first step works ([cb50568](https://github.com/fabersep/spec/commit/cb50568795bf62e2db8196c7b48ad11c6ea30a1f))
* **pins:** ship the adr pin off by default until its ask-first step works ([3ad78b6](https://github.com/fabersep/spec/commit/3ad78b61ad51aacb46131d9793f5de10f07f174e))

## [0.7.0](https://github.com/fabersep/spec/compare/v0.6.0...v0.7.0) (2026-12-06)


### Features

* **discuss:** Codex as a read-only reviewer CLI ([fd19859](https://github.com/fabersep/spec/commit/fd19859f330aa35b4449d9ff0538da981a4b1f99))
* **discuss:** Codex as a read-only reviewer CLI ([6aa0233](https://github.com/fabersep/spec/commit/6aa02338e88ac34df124eaf5b832756218da34c3))


### Bug Fixes

* **discuss:** use Gemini 4 Hydrogen as the agy test models ([aeeb5ed](https://github.com/fabersep/spec/commit/aeeb5ed7231d0b1b3d96699289cdcf10b128916e))
* **discuss:** use Gemini 4 Hydrogen as the agy test models ([4654c0c](https://github.com/fabersep/spec/commit/4654c0c94f182ce33cf2b3978d279c0c3c61789d))

## [0.6.0](https://github.com/fabersep/spec/compare/v0.5.2...v0.6.0) (2026-12-06)


### Features

* review record and discussion gate for feature specs ([722d85c](https://github.com/fabersep/spec/commit/722d85cc5ea664511eb2ad191633e260ab1dff95))
* review record and discussion gate for feature specs ([e6e7fca](https://github.com/fabersep/spec/commit/e6e7fca961a4b73dbfc98308c0af551570719e4d))
* the implementing pull request sets the spec to verified ([835182e](https://github.com/fabersep/spec/commit/835182e0cf9631f92242c00b40f9a44cdf4e66d4))
* the implementing pull request sets the spec to verified ([22087ae](https://github.com/fabersep/spec/commit/22087aecb97ac08b95c7ed8a3b1520e3fc924e91))


### Bug Fixes

* discuss reviewer reads round snapshots; row scope leaves out later edits ([e6da7fa](https://github.com/fabersep/spec/commit/e6da7fa834025ee3267ea35163f826cc677bc6f5))

## [0.5.2](https://github.com/fabersep/spec/compare/v0.5.1...v0.5.2) (2026-12-03)


### Documentation

* show a real review run in the README and report verdict accuracy ([#18](https://github.com/fabersep/spec/issues/18)) ([cc87ba7](https://github.com/fabersep/spec/commit/cc87ba7ec27b706fecda6aa45ae28e4e20c47c4d))

## [0.5.1](https://github.com/fabersep/spec/compare/v0.5.0...v0.5.1) (2026-12-02)


### Bug Fixes

* keep the init pins step short and link to the guide ([#14](https://github.com/fabersep/spec/issues/14)) ([6857eb8](https://github.com/fabersep/spec/commit/6857eb8ca1a995b230c5474e3cb57a93c79e20f0))

## [0.5.0](https://github.com/fabersep/spec/compare/v0.4.0...v0.5.0) (2026-12-02)


### Features

* pins, opt-in always-on rules from skills (feature 06) ([#12](https://github.com/fabersep/spec/issues/12)) ([ecfd5c8](https://github.com/fabersep/spec/commit/ecfd5c81632ef6226e11c938dffb0acd19738d8d))

## 0.4.0 (2026-12-02)

### Added
- `faber-pr-review-and-fix`: reviews a PR, branch, or working tree with the `faber-pr-review` steps (`output=compact`), exits at once on `APPROVE` or `NEEDS_DECISION`, settles disputed findings with the cross-model reviewer on the same warm conversation (`debate_rounds`, default `5`; second rejection becomes `STALEMATE` and an owner question), then fixes and verifies in bounded cycles (`max_fix_cycles`, default `5`) with a strict-progress guard and one shared `budget` (default `500000` uncached tokens). Edits stay uncommitted.
- `faber-pr-review`: `output=compact` (verdict, verified `BLOCKER`/`MAJOR`, unconfirmed items, owner questions, uncovered files, ledger path) and a secret-masked, schema-versioned `result.json` handoff in every ledger, written and checked by `skills/faber-pr-review/review_result.py`; an optional caller-owned `worktree`.
- `discuss_log.py`: `budget` (shared-budget check before a reviewer round), `cycle` (fix-loop decision: `continue`, `clean`, `zero-progress`, `cap`), and `redact` (mask secrets in every ledger file); `review-fix` run phase, `zero-progress` end reason, and `STALEMATE` ruling.

### Changed
- `discuss_round.py` masks known secret patterns in reviewer replies before saving them; `discuss_log.py stats` masks `stats.md` and `transcript.md`.

## 0.3.0

### Added
- Tiered coding standards catalog under `standards/` (`universal.md` with 40 stack-agnostic rules <= 8 KB across `DATA`, `ERR`, `SEC`, `ARCH`, `CODE`, `API`, `TEST`, plus pilot `stacks/node-typescript.md` pack), packaged in npm and staged to `~/.faber/spec/standards/`.
- `faber-standards` on-demand skill (zero idle token cost by default) with 3-step standards lookup, advisory archetype `N/A` filtering, and no-shell manual fallback.
- Zero-dependency deterministic resolver (`skills/faber-standards/resolve.mjs`) supporting nearest-ancestor monorepo stack detection, explicit topic packs, deprecated rule exclusion, and normative `## Coding Standard Exceptions` tables in repo-root `docs/architecture.md`.
- Optional `## Coding Standard Exceptions` table in `templates/architecture.md` and a closing `faber-standards` handoff reminder in `skills/faber-new-feature/SKILL.md`.

## 0.2.1 (unreleased)

### Fixed
- `uninstall` could delete a link you made yourself at a `faber-*` skill path; it now removes only links and folders that FaberSEP Spec created.
- `status` reported any folder at a tool's plugin path as installed; folders FaberSEP Spec did not create now show as `not managed`.
- Updating left broken links behind in Codex and Cursor for skills a newer version no longer ships; `init` now removes them (only its own links, never another package's `faber-*` skills).
- `init --engine=` with an empty list printed "Installed" without wiring any tool; it is now rejected with the list of supported tools.
- After `init --link`, `status` said "not installed"; it now shows the linked checkout and its version.
- Antigravity's `agy plugin validate` rejected the plugin: the documentation rules had no `trigger` (now `manual`, so they still cost zero idle tokens) and the manifest had four suggested prompts where only three are shown.

### Added
- `init --preview` (same as `--dry-run`) shows what would change without writing anything; `--apply` is accepted as an alias of plain `init`, matching `@fabersep/memory` and `@fabersep/atlas`.
- `docs/guide.md` (technical guide and full command reference), `CHANGELOG.md`, `CONTRIBUTING.md` and a CI test workflow.

### Changed
- The README is now a plain-language, story-first introduction; technical detail moved to `docs/guide.md`.

## 0.2.0 (2026-11-27)

- One-command interactive installer (`npx @fabersep/spec init`) for Antigravity, Claude Code, OpenAI Codex and Cursor, with `status` and `uninstall`.
- `faber-discuss`: a read-only, cross-model design and spec review loop (`agy` or `claude` as reviewer).

## 0.1.0 (2026-11-26)

- First release: Antigravity plugin with the documentation rules, four templates and the `faber-init-arch`, `faber-init-prd`, `faber-extract-features` and `faber-new-feature` skills.
