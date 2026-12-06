# Oopsy internal TestFlight via Codemagic

- App Store Connect app: **6841932192**, bundle ID **com.deepaul.poopmachine** (unchanged), name **Oopsy: Kids Learning
  Games**, subtitle **Little Games, Big Discoveries**. Home-screen name: **Oopsy**.
- Release order and stop conditions: **docs/RELEASE_GATES.md** (build-only `oopsy-native-verification` first; the TestFlight workflow refuses to sign or upload until its gate passes).
- Workflow: `codemagic.yaml` → **`oopsy-internal-testflight`** ("OOPSY internal TestFlight"), manual start only, branch
  `premium/wonderverse`. Upload only: available to INTERNAL testers after Apple processing; never submitted to beta
  review, external testers or the App Store. Nothing secret is in the repo.

## Expected Codemagic setup (no secret values here)
1. **App Store Connect integration named exactly `Oopsy Apple`** (personal account → Integrations → Developer Portal).
   Needs an App Store Connect API key created by the account holder in App Store Connect → Users and Access →
   Integrations → App Store Connect API: Issuer ID, Key ID, and the one-time-download `.p8` file, entered only in
   Codemagic. Role: **App Manager** (enough to manage certificates/profiles for automatic signing and to upload builds;
   Admin is not needed). The YAML's `integrations.app_store_connect: Oopsy Apple` must match the name character for
   character.
2. **Signing identity (Codemagic → Code signing identities):**
   - **Preferred: reuse what exists.** If you have the existing *Apple Distribution* certificate as a `.p12` (with its
     password) from the earlier builds, upload it there. No new certificate is created.
   - **Only if no `.p12` exists:** use Codemagic's "Generate certificate" with the `Oopsy Apple` key **once**. Codemagic
     keeps that private key securely and reuses it for every build. Apple allows only a few distribution certificates
     per account, so do not generate one per build, and do not use a freshly generated `CERTIFICATE_PRIVATE_KEY` per
     build (that is what creates unnecessary certificates). The earlier `CERTIFICATE_PRIVATE_KEY` approach has been
     removed from the YAML for this reason.
   - **Provisioning profile:** "Fetch profiles" for `com.deepaul.poopmachine` (App Store type), or let the YAML's
     `ios_signing` (app_store, com.deepaul.poopmachine) fetch it automatically through the integration.
3. Nothing else: bundle ID, App Store app ID and version are plain (non-secret) variables already in the YAML.
   `OOPSY_MARKETING_VERSION` defaults to 1.1.0; if App Store Connect rejects it (for example a 1.0.0 version still open
   and expected), change that one variable in the YAML or the build's environment.
4. Start the workflow. Steps: static checks → XcodeGen project → signing profiles → build number (latest TestFlight
   build + 1) → Release archive with `OOPSY_INTERNAL` → upload.

## What internal testers get
- First launch: 3D onboarding, questions, portal, grown-up gate, paywall. Subscriptions are not created in App Store
  Connect yet (docs/SUBSCRIPTIONS.md), so the paywall offers **"Tester unlock (sandbox, free)"**, which buys the existing
  one-time unlock product `com.deepaul.poopmachine.fullunlock` in the TestFlight sandbox (must exist and be "Ready to
  Submit" or approved in App Store Connect for sandbox purchase).
- All 26 original games plus every asset-complete premium game (63/63); **all premium and Oopsy art is still candidate
  art pending the owner's approval**. Four originals are replaced by their premium versions in this build.
- Never submit an `OOPSY_INTERNAL` build for App Store review.

## Not yet available
- **App icon:** the approved 3D OOPSY app icon is not in the repo or the art folders available to this session (the
  current icon is the earlier Poop Machine logo). Supply the 1024×1024 PNG (no transparency) and run
  `python3 scripts/install_app_icon.py <file>`; it refuses wrong sizes or alpha and never redraws the art.
- Nothing has been compiled yet; the first Codemagic run is the first compile.
