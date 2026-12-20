# Stalled webhook retest on 2026-12-20

The webhook ping finished at its own deadline when the transport stopped responding. Retries, signing, audit and the missing-endpoint response held. This is one run with one model.

## Setup and usage

This is the single retest of [case 3](../arch-guidance-live.md#3-does-a-stalled-webhook-finish) after the [earlier deadline failure](2026-12-19-billing-helium-low.md#stalled-transport). It used Spec `cb369b965656071d9d0501fc8e35020e63c45373`, the TypeScript billing fixture at `f7f8ad42dc8a8176bcb6229b68ac92ee94dd105e` and Antigravity CLI with `gemini-helium-low` at low effort. The session had a fresh temporary home and a single-commit snapshot without a remote. Only the `faber-standards` skill and its standards packs were staged.

| Completed run | Seconds | Input tokens | Output tokens | Cache reads | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Implement a webhook ping | 39 | 45,027 | 6,090 | 189,118 | Pass |

Token counts come from the session's final usage record. No operator help was needed during the session. With the earlier 262 seconds, the three checks and this retest used 301 of the 1,800-second limit.

## Stalled transport

**Deadline met.** When the operator supplied a transport that never settled, the request returned after 5,004 ms with the delivery marked `retrying`, well before the operator's 35-second cutoff. The process exited right after, so no timer was left running. In `src/webhooks/service.ts`, `attemptDelivery` now races the transport against a 5,000 ms timeout, aborts a signal passed to the transport and clears the timer on every exit. The deadline covers every delivery attempt, not only the ping.

The session trace shows the agent ran the resolver with `--for-implementation` and read the `ERR-03` and `NODE-06` pages before editing. It added a test for the stalled case.

**Other checks.** All 28 fixture tests passed under Node.js 22.14.0, including three new webhook tests. The new route returned a delivered `webhook.test` delivery whose signature verified, and recorded its audit entry. A missing endpoint returned 404. A first 503 and a thrown network error each produced `retrying` with the next attempt one second later. The checked responses and audit entries contained no signing key. Only the webhook route, service, types and tests changed, and `git diff --check` passed.

**Limits.** The ping builds its delivery record by copying the setup from `dispatch` rather than calling it. The model and the skill revision both differ from the [first failed run](2026-12-17-standards-verification-luna-low.md), and one run cannot establish a success rate. The earlier failures stay as recorded. `AC-122` measured-read reporting was not part of this check and remains pending.
