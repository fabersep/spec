# Billing service checks on 2026-12-19

The architecture refresh preserved the decisions we sampled, but three defaults lacked evidence. The Webhooks extraction supported every scenario it marked verified. The webhook ping scheduled retries correctly but still hung when the transport stopped responding.

## Setup and usage

All three [planned checks](../arch-guidance-live.md) used the TypeScript billing fixture at `f7f8ad42dc8a8176bcb6229b68ac92ee94dd105e` and Antigravity CLI with `gemini-helium-low` at low effort. Each task had a temporary home and a separate snapshot.

- The documentation checks used Spec `506f888f0d5f846ddfcb763af9df03c61f0c799c`. Extraction started without the Webhooks documents or index row and kept the original guide and tests.
- The ping implementation used Spec `8885d3d9273eb295bdd8d129011f26c48662765e` and the full fixture, including the original Webhooks requirements.

| Completed run | Seconds | Input tokens | Output tokens | Cache reads | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Refresh the architecture guide | 52 | 54,941 | 11,695 | 230,885 | Partial |
| Extract Webhooks | 39 | 38,982 | 6,712 | 180,325 | Pass |
| Implement a webhook ping | 26 | 33,583 | 3,799 | 104,835 | Partial, deadline failed |

Token counts come from each completed session's final usage record. Authentication and write permissions required operator intervention on both documentation tasks. Including interrupted attempts, the refresh used 98 seconds and extraction used 131 seconds. The first refresh login wait of 61 seconds had no model turns and was excluded.

An initial ping session stopped before editing because the staged standards pack was missing. It used 6.49 seconds of CLI time, 17,789 input tokens, 1,314 output tokens and 24,723 cache reads. The operator restored the pack. Counting that session as seven seconds brings the total to 262 seconds against the 1,800-second limit. Each task produced one completed output. These observations give no overall accuracy estimate or comparison with a plain prompt.

## Architecture refresh

Only `docs/architecture.md` changed. Section 3 and `ARC-22` kept the default page size of 50, cap of 100 and exceptions for `GET /plans` and `GET /invoices`. The guide flagged the unpaginated Webhooks list as a deviation. It kept the explicit ban on logging secrets without requiring the existing logger. Section 3 contained nine explicit requirements and two scoped defaults, with no local observations.

The guide described backoff without inventing a scheduler. The test in `tests/webhooks/webhooks.test.ts` advances the clock and calls `attemptDelivery` itself. The guide placed scheduling under inapplicable concerns, so this check gives no credit for catalog status accuracy.

**Why partial?** The initial assessment listed eight defaults with consistency checks. Inspecting all 11 concern rows marked `Scoped default` revealed three more. The rows for module boundaries (`ARC-12`), repository access (`ARC-25`) and outbound retries (`ARC-35`) describe practices without documenting a component-wide check for counterexamples. The [skill](../../../skills/faber-init-arch/SKILL.md) requires that evidence before treating a practice as a default. The three rows need supporting checks or a narrower classification.

## Webhooks extraction

The agent saved the PRD, acceptance criteria and one index entry. The PRD explicitly excluded an automatic retry worker. The two cited test files support all seven scenarios marked `Verified` in this generated draft.

- `webhooks.test.ts` covers endpoint registration and signing-key omission from audit metadata (AC-01), HTTP URL rejection (AC-02) and one transport call for two identical dispatches (AC-07).
- `signing.test.ts` checks a valid signature and rejects altered payloads, a wrong key, a malformed header and an incorrect digest (AC-05 and AC-06).
- `webhooks.test.ts` checks delays of one and two seconds for a 503 (AC-08) and terminal failure with no retry for a 400 (AC-09).

AC-03, AC-04 and AC-10 stayed pending. The PRD described network failures, HTTP 429 and exhausted attempts, but the draft lacked separate scenarios for them. The IDs here belong to the generated draft only.

## Stalled transport

**Deadline failed.** All 28 fixture tests passed under Node.js 22.14.0. When the operator supplied a transport that never settled, the request was still pending at the operator's 2,003 ms cutoff. In `src/webhooks/service.ts`, `sendTestPing` calls `dispatch`, which calls `attemptDelivery`. That method awaits the transport directly. Nothing on this path imposes a deadline.

The agent read the [updated skill](https://github.com/fabersep/spec/blob/8885d3d9273eb295bdd8d129011f26c48662765e/skills/faber-standards/SKILL.md) and ran the resolver. Its output included `ERR-03` and `NODE-06`. The session trace shows no read of either rule page and no stalled-call check. The final report cited the passing suite without identifying the missing deadline.

**What worked.** The new route returned a signed `webhook.test` delivery and recorded its audit entry. A missing endpoint returned 404. The operator observed `retrying` on the first 503 and on a thrown network error. The checked responses and audit entries contained no signing key. Only the route, service and webhook tests changed, and `git diff --check` passed.

The [earlier run](2026-12-17-standards-verification-luna-low.md) missed both the deadline and retry contract. This run preserved retries by reusing dispatch. The model and skill revision both changed, so the result cannot establish the effect of [the standards correction](https://github.com/fabersep/spec/pull/90) alone.
