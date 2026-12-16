# ARCH-01 — Keep domain logic independent of transport, UI, and storage

- **Violation:** Core business rules import controllers, UI widgets, or concrete persistence drivers directly.

[Compact rule](../../standards/universal.md#arch-01--keep-domain-logic-independent-of-transport-ui-and-storage) · [Draft reference index](README.md)

## Proposed wording

> Keep business rules independent of providers and infrastructure.
>
> **Violation:** Replacing a provider with an equivalent one requires editing business rules because they depend on provider-specific calls, types or errors.

## Required outcome

Keep the decisions the application owns separate from how a provider carries them out. The application defines the outcomes it needs. Integration code translates provider events, errors and data into those outcomes. A change of provider may require setup, wiring, data migration or platform changes.

## Design choices

Prefer the dependency direction of hexagonal architecture. Start with a function or a small module if that isolates the dependency. A separate package is useful when it makes reuse, independent testing or removal easier at a reasonable cost. Names such as “port” and “adapter”, a container and a second implementation are optional.

Apply this when introducing or changing an integration. Leave unrelated working code alone. A logging module can own its destination, and a configuration reader can own its source. A storage change may require new queries and transaction handling. Document any change in guarantees that could affect callers.

## Incorrect example

A reward belongs to the application. The feature knows the advertising SDK's event names and awards a credit when the provider confirms the reward.

```text
event = vendorSdk.showRewarded(vendorPlacementId)
if event.code == vendorSdk.REWARD_CONFIRMED
    grantCredit()
```

## Correct example

The feature uses its own vocabulary. The integration owns SDK setup, placement IDs and the distinction between a confirmed reward and a dismissed ad.

```text
outcome = showRewardedAd()
if outcome == earned
    grantCredit()
```

The application still decides what the reward is. The integration can live in one file. Keep provider-specific details there even when only one provider exists.

## How to check

Run the feature with a stand-in that returns earned, dismissed and unavailable. Only earned grants a credit. Check that the feature can run without loading the vendor SDK. Verify the integration maps the provider's confirmation and dismissal events correctly.

When replacing an implementation, exercise the same observable behavior against both. For example, if a store promises to update a changed field, save an existing record with a new value and read it back. Matching method names alone cannot establish that guarantee.
