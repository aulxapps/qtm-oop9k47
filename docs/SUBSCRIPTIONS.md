# OOPSY Premium — subscriptions (owner-approved 6 Dec 2026)

**Status: code ready; App Store Connect products NOT created yet.** No subscription product exists in this repo's
history, so no identifier was guessed. Until the owner creates them and pastes the exact IDs into
`PoopMachine/Wonderverse/Premium/SubscriptionConfig.swift` (`quarterlyProductID`, `weeklyProductID`), the paywall says plans are
unavailable and every game stays locked. Nothing is faked.

## Create in App Store Connect (owner; no cost to create)
| Setting | 3-month plan (default, Best Value) | Weekly plan |
|---|---|---|
| Type | Auto-renewable subscription | Auto-renewable subscription |
| Subscription group | OOPSY Premium (both plans in the SAME group) | same |
| Duration | 3 months | 1 week |
| Price (Australia) | A$38.99 | A$6.99 |
| Introductory offer | Free trial, 3 days, new subscribers | none |
| Product ID | owner chooses, e.g. `com.deepaul.poopmachine.premium.quarterly`; paste the exact value | e.g. `com.deepaul.poopmachine.premium.weekly` |
Also: subscription group display name, localisations, review screenshot of the paywall, and the privacy policy URL
(`SubscriptionConfig.privacyPolicyURL`, required for auto-renewable subscriptions and Kids apps).

## What the app does (StoreKit 2)
- Loads both products with localised prices; checks `isEligibleForIntroOffer`. The trial line and the
  "Start 3-day free trial" button appear **only** when StoreKit confirms eligibility; otherwise the paid button.
- "Save N%" is computed from the two live prices (3-month vs 13 weeks of weekly, rounded down; A$38.99 vs A$6.99 → 57%).
  No struck-through or invented prices. "Best Value" is used (no "Most Popular": there is no data for it).
- Full renewal terms under the plans; Restore purchases; Terms of Use (Apple standard EULA); Privacy Policy once its URL
  exists; Manage subscription in grown-up settings.
- Access = verified, unexpired, unrevoked, not-upgraded-away subscription to one of the two IDs; families who bought the
  earlier one-time unlock keep every game; the old free 7-day trial product is honoured only until it ends.
  `Transaction.updates`, an expiry timer and a re-check on every return to the app lock the games again on expiry,
  refund or revocation.
- Pending (Ask to Buy), cancel and errors are recoverable; the celebration plays only for a new verified activation.
- No free games, no free demo, no Release override (`-unlockAll` is DEBUG-only). Every game route (library, deep link
  `-startScreen game:<id>`) passes one gate in `WonderverseRootView`.

## Internal TestFlight while the IDs are missing
Builds from the Codemagic internal workflow (`OOPSY_INTERNAL`) offer **"Tester unlock (sandbox, free)"**, which buys the
EXISTING one-time unlock product (`com.deepaul.poopmachine.fullunlock`) in the TestFlight sandbox: a real, verified entitlement,
free for testers. App Store builds never contain it.
