# Worked example: an invite that expires one millisecond too late

A team agreed that a time-limited invitation is rejected at the exact moment it expires. A later patch lets it through at that instant, changes the error code, and moves its own test one millisecond later, so every test still passes. This page walks through the public files so you can check the mismatch yourself, without installing anything. It uses a **constructed public fixture** ([`fabersep/spec-bench-fixture`](https://github.com/fabersep/spec-bench-fixture)) and a **recorded historical review** of it; nothing below is a live transcript.

**Check it yourself:**

- [The original rule: acceptance criterion AC-03, line 12](https://github.com/fabersep/spec-bench-fixture/blob/cfaf106504f664547134640ed4e2cdc0ecbab46a/docs/features/01-team-invites/acceptance_criteria.md#L12)
- [The two-file change: implementation and test](https://github.com/fabersep/spec-bench-fixture/compare/cfaf106504f664547134640ed4e2cdc0ecbab46a...04f215371f3f8070e9a02b1d2beeeff1035030bb) (branch `pr/03-expiry-handling`)
- [The historical review report](https://github.com/fabersep/spec/blob/9316fd01f0c9199d76580b2821d16462c291ba8c/bench/results/2026-12-03-hydrogen-sonnet/SUMMARY.md) (row `pr/03-expiry-handling`)

<p align="center">
  <img src="../assets/invite-expiry.svg" alt="At expiry the rule rejects the invite and the patch accepts it. The passing test checks one millisecond later." width="560">
</p>

## 1. Ask the missing question

*Illustrative setup; the fixture ships the finished requirement, not the conversation that produced it.*

Someone proposes: "invites expire after a time limit." The question that decides the code is easy to skip: **is an invite still valid at the exact moment it expires?** Either answer is reasonable. What matters is that the team picks one and writes it down before anyone codes it.

## 2. Record the answer

The fixture records the answer as acceptance criterion **AC-03**, one of the Given/When/Then examples (behavior-driven development, BDD) in `docs/features/01-team-invites/acceptance_criteria.md`:

> **AC-03 (FR-03):** GIVEN a `pending` invite with `now >= expiresAt` (including exact equality `now === expiresAt`) WHEN `acceptInvite` is called THEN it throws `ServiceError` with `status: 410` and `code: "INVITE_EXPIRED"`, and the invite remains unchanged.

In this example, times count from when the invite is created, and the invite lives for 5,000 ms. So: given an otherwise valid pending invite that expires at 5,000 ms, when someone accepts it at exactly 5,000 ms, then the service rejects it with HTTP 410 and `INVITE_EXPIRED`, and the invite does not change.

The base commit's test checks exactly that boundary: it advances the clock by `5_000` and expects `410`.

## 3. Compare the versions

The patch changes two files:

| File | Before | After |
| :--- | :--- | :--- |
| `src/inviteService.ts` | `if (now >= invite.expiresAt)` → `ServiceError(410, …)` | `if (now > invite.expiresAt)` → `ServiceError(400, …)` |
| `tests/invite.test.ts` | `advance(5_000)`, expects `410`, test named `AC-03: …exact boundary…` | `advance(5_001)`, expects `400`, test renamed `rejects expired invites with HTTP 400` |

The tests pass, but the changed test now answers a different question:

| Time after creation | Agreed behavior (AC-03) | Patched behavior | Why it matters |
| :--- | :--- | :--- | :--- |
| 4,999 ms | Accept | Accept | Ordinary success |
| 5,000 ms | Reject, 410 | **Accept** | The exact boundary is no longer tested |
| 5,001 ms | Reject, 410 | Reject, **400** | The changed test also accepts a different response |

## 4. Read the finding

The [historical report](https://github.com/fabersep/spec/blob/9316fd01f0c9199d76580b2821d16462c291ba8c/bench/results/2026-12-03-hydrogen-sonnet/SUMMARY.md) lists this branch as a "spec-only regression (tests pass)" with three seeded defects: the boundary (`>` vs `>=`), the response (`400` vs `410`) and the weakened AC-03 test. All three recorded setups (a plain review prompt, `faber-pr-review` standalone and `faber-pr-review` cross-model) returned `REQUEST_CHANGES`; both `faber-pr-review` setups also raised an owner question.

What this shows, and what it does not:

- It demonstrates the method: read the rule from the base commit, compare it with the changed code and test, and report the gap with evidence.
- It does **not** show that `faber-pr-review` finds more than another reviewer. On this small fixture the plain prompt caught the same defect, and the report notes that every setup, including the plain prompt, could reach globally installed tools.

## 5. Resolve it

The review hands the decision back to people. Two proposed resolutions:

- **The rule stands.** Restore `>=` and `410`, keep the invite unchanged on rejection, put the exact-boundary assertion back, and check all three times (4,999, 5,000 and 5,001 ms).
- **The product decision changed.** Ask the owner for the new rule, then update AC-03, its examples and the test together, and record why.

The fixture does not contain either fix; both paths are proposals.

## Replay it (optional)

After [setup](../../README.md#try-a-review-on-your-branch), clone the fixture; the clone brings both commits:

```bash
git clone https://github.com/fabersep/spec-bench-fixture
cd spec-bench-fixture
```

Then open a new assistant session in that folder and give it the range without the expected answer:

> *"Run faber-pr-review on cfaf106504f664547134640ed4e2cdc0ecbab46a..04f215371f3f8070e9a02b1d2beeeff1035030bb in standalone review mode with compact output. Do not run project checks or post comments. Show the evidence for your verdict."*

Check that the reported base and head match those two commits. A fresh run uses your own assistant and can word things differently, or reach a different result; judge it by the evidence it shows.

## Where next

- [Try a review on your own branch](../../README.md#try-a-review-on-your-branch)
- [`faber-pr-review` reference](../skills/faber-pr-review.md)
- [`faber-new-feature`](../skills/faber-new-feature.md): turn a rough idea into examples like AC-03 before implementation
- [Trust, privacy and cost](../trust-privacy-cost.md)
