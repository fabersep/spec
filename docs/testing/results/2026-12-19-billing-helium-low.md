# Billing service checks on 2026-12-19

The architecture refresh preserved the decisions we sampled, but three defaults lacked evidence. The Webhooks extraction supported every scenario it marked verified. The transport deadline check is pending.

## Setup and usage

The first two [planned checks](../arch-guidance-live.md) used Spec `506f888f0d5f846ddfcb763af9df03c61f0c799c` and the TypeScript billing fixture at `f7f8ad42dc8a8176bcb6229b68ac92ee94dd105e`. Each ran in Antigravity CLI with `gemini-helium-low` at low effort, a temporary home and a separate snapshot. Extraction started without the Webhooks documents or index row and kept the original guide and tests.

| Completed run | Seconds | Input tokens | Output tokens | Cache reads | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Refresh the architecture guide | 52 | 54,941 | 11,695 | 230,885 | Partial |
| Extract Webhooks | 39 | 38,982 | 6,712 | 180,325 | Pass |

Token counts come from each completed session's final usage record. The operator had to recover from authentication timeouts and denied writes on both tasks. The run records counted 98 seconds for the refresh and 131 for extraction including interrupted attempts. The first refresh login wait of 61 seconds had no model turns and was excluded. Each task produced one completed output. These observations give no overall accuracy estimate or comparison with a plain prompt.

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

The [earlier run](2026-12-17-standards-verification-luna-low.md) missed the deadline and retry contract. [The subsequent standards correction](https://github.com/fabersep/spec/pull/90) landed at `8885d3d`. The two documentation checks above do not exercise that correction.
