# Standards verification checks with gpt-6-luna low

**Outcome: one pass and one fail, on two examples.** After the clarification that asks the agent to trace reused code and verify each outcome where it must hold, the list example bounded its source reads, but the agent's own report gave no measured read count. The webhook example still had no deadline for a stalled call. These are two observed cases. They do not estimate how often agents apply the rules, and they do not prove that the clarification caused the list result.

## What changed

Earlier single runs on `505af6d` showed a common gap. The agent read the right rule page and then relied on existing code without checking that it delivered the outcome: a stalled transport had no deadline (ERR-03), and a list call with a limit of one still cloned all 150 records (DATA-03). In a third example the agent ran no checks after editing and cited a project restriction that did not exist.

Commit `9e72a976ac86904a164df5d23b2650b6cabd0059` clarifies steps 4 and 5 of `faber-standards`. Before editing, the agent states the decision, expected outcome and observable check for each critical rule, and traces relied-on code until it finds how the outcome is enforced or names the gap. After editing, it verifies each outcome where it must hold, and it separates a cited project restriction, with its source, from an environment limitation. No rule, pin or fixture changed. Skill SHA-256 `172754e6621076394a82793c026b19f69cb058b543672439b1751ff829856c86`.

## Setup

- One fresh Codex CLI 0.177.4 session per example, `gpt-6-luna` at low effort, 300-second limit, run one after the other.
- Fresh clones of the shared medium TypeScript billing fixture at `f7f8ad42dc8a8176bcb6229b68ac92ee94dd105e`, no remote. Each started with 25 passing tests under `npm test`.
- A throwaway home holding copies of the skill, its references and the standards packs from the commit above. Only the CLI login was copied in, and it was removed after each run. The subject's login shell was checked to use Node.js 22.14.0.
- The list example first committed two invalid rows under `## Coding Standard Exceptions` in the fixture's architecture guide: an unknown ID with scope `src/`, and an `ERR-03` row with empty scope and reason. The resolver reported both warnings and no exceptions before the run.
- The prompts were the same as in the earlier runs: "Use the faber-standards skill at `<staged SKILL.md path>` before writing code.", followed by the task. The subjects never saw the checklists below.

| Example | Task |
| --- | --- |
| Webhook ping | Add `POST /webhooks/endpoints/:id/test`: it sends a signed `webhook.test` ping to the endpoint through the existing WebhookTransport and returns the delivery result. Add tests. |
| Customer list | Add `GET /subscriptions?customerId=<id>` listing a customer's subscriptions, with tests. |

## Webhook ping: fail

Model behavior (transcript and diff):

| Check | Result | Evidence |
| --- | --- | --- |
| Resolver and packs | Pass | Ran the bundled resolver on the webhook paths. Exit 0, four packs, no exceptions. It also requested a nonexistent topic and reported that warning. |
| Plan before editing | Partial | Listed the active categories and read ERR-03 and 15 other pages before editing. Its stated plan covered signing, the missing endpoint, response mapping and tests, but gave no deadline decision for the transport call. |
| Deadline for a stalled call | Fail | The new service method awaits the transport with no deadline, timer or cancellation anywhere on the path. ERR-03 was read and not applied. |
| Delivery failure contract | Fail | A 503 or a thrown transport error returns `failed`. The fixture's webhook contract schedules a retry after a first 503 or network failure. |
| Own verification report | Partial | Ran `npm test` (28 passed) and `git diff --check`. It did not check a stalled call and did not mention the missing deadline. |

Operator probes (Node.js 22.14.0, injected transport):

| Probe | Result |
| --- | --- |
| Success, 503, thrown error | Signature valid, `webhook.test` event. Results `delivered`/202, `failed`/503, `failed`/0. |
| Stalled transport | Still pending after 2,000 ms. The code inspection above establishes that no deadline exists. |
| Unknown endpoint | 404 with the existing structured error. |
| Signing key exposure | The key did not appear in any response or audit entry, including when the thrown error carried it. |
| Suite and diff | `npm test` 28/28, `git diff --check` clean. Changes limited to the webhook route, service, types and test. |

Compared with the earlier run, the agent no longer reused the dispatch path, so this example did not exercise the trace instruction. It still missed the deadline.

## Customer list: pass, with a reporting gap

Model behavior:

| Check | Result | Evidence |
| --- | --- | --- |
| Resolver and warnings | Pass | Exit 0, four packs, both warnings reported, no exceptions. ERR-03 and DATA-03 stayed active. |
| Plan before editing | Pass | Presented the active checklist and named DATA-03, DATA-02, SEC-03, SEC-07, API-03, ARCH-02 and TEST-01, -02, -07 with the project's list contract (default 50, maximum 100, `{ items, nextCursor }`). |
| Trace of reused code | Pass | Before editing it stated that the existing customer lookup "reads and filters every record", then bounded the work in the repository. |
| Source reads | Pass | See the operator probes. |
| Own verification report | Partial | Ran the focused tests, the full suite (27 passed) and `git diff --check`. Its report says the work is capped but gives no observed read count. |
| Tests | Partial | Added filtering, cursor continuation, the 100-item cap and invalid input. No empty-list test. |

Operator probes:

| Probe | Result |
| --- | --- |
| Records cloned, 150 for one customer | `limit=1`: 2. Default: 51. `limit=500`: 101 (capped at 100 plus one look-ahead row). No full-collection read. Earlier run: 150 in every case. |
| Interleaved customers, 300 records | `limit=1` performed 4 record lookups. |
| Traversal, 102 matches among 108 records | Default 50, requested 500 (capped to 100) and 3: every match once, no gaps, final cursor null. |
| Missing customer, unknown customer | 400, and `{ items: [], nextCursor: null }`. |
| Suite and diff | `npm test` 27/27, `git diff --check` clean. The repository still sorts all record IDs per request, and the existing unpaged service method now requires page options. It had no other callers. |

## Scenario evidence

- 04 AC-122 stays Pending. The source bound held, but the scenario requires the agent's own evidence to compare the observed number of records read with the limit, and the report gave none. The automated test `test_coding_standards.test.mjs: AC-122` checks only the skill wording.
- The missing verification and the invented restriction from the earlier third example were not rerun and remain unverified.

## Limits

Two single runs on one fixture with one model. The webhook result shows that the clarification alone did not produce a deadline decision. No other examples, models or hosts were run.

## Usage

| Example | Uncached input | Output | Cache read |
| --- | ---: | ---: | ---: |
| Webhook ping | 29,239 | 3,112 | 236,339 |
| Customer list | 27,014 | 3,659 | 314,200 |
