# OOPSY internal TestFlight via Codemagic

Workflow: `codemagic.yaml` → `oopsy-internal-testflight` (manual start only, branch `premium/wonderverse`).
Not run from this session: there is no Codemagic access here (no API token, and the workspace network only reaches
package registries and GitHub). The owner (or ChatGPT driving the Codemagic UI with the owner signed in) starts it.

## One-time setup in Codemagic (existing account, existing App Store Connect key; no new keys, no billing)
1. Add the private repo if it is not already connected (read access only).
2. `codemagic.yaml` line `app_store_connect:` → the exact name of the existing App Store Connect integration.
3. Environment group `oopsy_ios`: `BUNDLE_ID` (the real bundle ID, same as the GitHub variable), `APP_STORE_APPLE_ID`
   = `6841932192`, `CERTIFICATE_PRIVATE_KEY` (secure; the existing distribution certificate's key). Optional
   `OOPSY_MARKETING_VERSION` (default `1.1.0`; if version 1.0.0 is still open and unreleased, 1.1.0 is still valid).
4. Start the workflow. Expected: preflight → project generated with the real bundle ID (CI copy only) → signing →
   build number = latest TestFlight build + 1 → Release archive with `OOPSY_INTERNAL` → upload to App Store Connect,
   **not** submitted to beta review or external testers. Internal testers see it after Apple processing.

## What testers get (internal only)
- First launch: the 3D onboarding, questions, portal, grown-up gate and paywall.
- Paywall: plans unavailable until the subscription IDs exist (docs/SUBSCRIPTIONS.md) → "Tester unlock (sandbox, free)".
- All 26 original games plus every asset-complete premium game (63/63 asset-complete; **all premium art is still
  candidate, pending the owner's approval**). Four originals are replaced by their premium versions in this build.
- Never submit an `OOPSY_INTERNAL` build for App Store review: App Store builds come from a workflow without that flag.

## Not verified natively before upload
Nothing has been compiled here (no Mac). The first Codemagic run is the first compile; if it fails, the log names the
file and line to fix.
