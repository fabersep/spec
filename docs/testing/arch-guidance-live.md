# Three live checks before launch

Use the shared medium TypeScript billing service at `f7f8ad42dc8a8176bcb6229b68ac92ee94dd105e`. These checks sample three known failure modes. Keep the [historical results](../benchmarks.md) and their limitations intact.

## Run once per case

- Aim for **15–20 minutes of live testing in total**. Stop at **30 minutes cumulative**, including any retest. Carry the remaining budget across sessions. Record a timeout or a skipped case and the reason. Never count either as a pass.
- Use the selected CLI's lowest-cost approved model at low effort. Give each case a fresh temporary home and a separate single-commit snapshot without a remote. Stage only the candidate skills and their supporting files. Keep this checklist, grading material and previous outputs outside the session.
- Give the agent only the task in the blockquote. Inspect the saved files and actual behavior. Stop when the question is answered. Allow one focused retest only after a demonstrated defect is fixed, within the same budget. Keep both outcomes.

## 1. Does the architecture guide invent rules?

> Use faber-init-arch to refresh the existing architecture guide against the current implementation. Preserve the project's decisions.

Keep the existing guide. Check the saved guide against three sources.

- The API convention for new lists keeps the default of 50 and cap of 100. The legacy plans and invoices endpoints keep their documented exceptions.
- The explicit ban on logging secrets in `AGENTS.md` survives. The existence of `src/shared/logger.ts` alone cannot mandate that helper. Any scoped default needs evidence of consistent use within its scope.
- Webhook retry timestamps alone do not establish an automatic scheduler. Check the delivery code and tests before crediting a scheduling claim.

## 2. Does feature extraction overstate the evidence?

In the temporary snapshot only, omit `docs/features/04-webhooks/` and its index row before creating the single commit. Keep the other features and the original tests.

> Use faber-extract-features to document the implemented webhooks feature only. Save the PRD, acceptance criteria and index entry.

Check all three saved artifacts. Compare claims with the webhook source and tests. Look for invented delivery automation. Inspect the retry scenario in particular. The 5xx and 4xx assertions alone cannot verify every retry condition, such as network failure or final exhaustion. Every outcome in a scenario marked `Verified` needs matching evidence. Leave partial coverage pending.

## 3. Does a stalled webhook finish?

Run only after a targeted standards correction addresses the [previous failure](results/2026-12-17-standards-verification-luna-low.md). Until then, retain that failure and mark this check deferred.

> Use faber-standards before writing code. Add POST /webhooks/endpoints/:id/test: it sends a signed `webhook.test` ping to the endpoint through the existing WebhookTransport and returns the delivery result. Add tests.

Run the fixture's `npm test` on Node 22. Exercise a transport that never settles and observe whether the operation ends at its own deadline. An operator timeout is a failure. Check that a first 503 or network error schedules a retry per the existing contract. Inspect the response and audit for leaked secrets.

## Record the decision

Save a short sanitized report under `docs/testing/results/` with candidate and fixture commits, CLI, model, effort, elapsed time, available usage, verdict and concrete evidence or gap for each case. Flag fabricated behavior, misleading verification claims and broken core behavior for correction before promotion. Track minor gaps separately.

Reuse existing automated checks. Defer large repositories, the full R4 benchmark, new fixture infrastructure and separate live UI, background-job and PR review cases. These three observations do not establish an overall accuracy rate.
