# OOPSY — Kids Category, privacy and parental gate readiness (release candidate)

Evidence level: **static source review** (`scripts/rc_preflight.py`, run on every ship). Nothing here was verified on a
device. Apple's current rules must be re-read in App Store Connect before submission; nothing has been submitted.

## What the code shows

| Requirement (App Review Guidelines 1.3, 5.1.4; Kids Category) | Status | Evidence |
|---|---|---|
| No third-party analytics, ads or tracking SDKs | Ready (static) | `project.yml` has no package dependencies; no `ATTrackingManager`, ad IDs, analytics or `URLSession` in app code |
| No data collected; privacy manifest | Ready (static) | `PoopMachine/PrivacyInfo.xcprivacy`: tracking false, no tracking domains, no collected data, UserDefaults reason CA92.1 (on-device settings only). Added in this release candidate; confirm it is inside the archived .app (the Mac RC script checks) |
| No permission prompts | Ready (static) | No microphone, camera, location, contacts, photos, tracking or speech-recognition usage strings; no recording APIs |
| Parental gate before purchases, settings and anything leaving the app | Ready (static) | Grown-ups entry needs a **3-second hold**, then a **random sum** (11–19 + 3–9) on a number pad (`ParentalGateView`, `MathChallengeView`). The paywall (plans, restore, Terms of Use link, privacy-policy link once it exists) and offer-code redemption are only inside it. No share sheets, review prompts or web views |
| Kids personal data | Ready (static) | Child nickname personalisation is opt-in, parent-gated, on-device only, developer preview only |
| Voices | Ready (static) | All speech is the device's own offline voices; no recordings, no Personal Voice, no novelty voices; parents can turn the talking voice and character voices off and preview every character behind the gate |
| Export compliance | Ready (static) | `ITSAppUsesNonExemptEncryption: false` |

## App Store Connect answers (draft, for the owner)
- **App Privacy:** "Data Not Collected".
- **Age rating:** 4+ (no objectionable content, no unrestricted web access, no user-generated content, no chat).
- **Kids Category:** age band "5 and Under".
- **In-app purchases:** OOPSY Premium auto-renewable subscriptions (A$38.99 / 3 months with an eligible 3-day trial, A$6.99 weekly); the earlier one-time unlock is honoured but no longer sold.

## Owner-only items before submission
1. **Privacy policy URL** (required for Kids Category apps) and **support URL**: neither is in the repo. A policy matching the table above (no collection, no tracking, offline) needs hosting at a URL the owner controls.
2. Bundle ID `com.deepaul.poopmachine` and team `J9D6X4NNFA` are set; signing is Codemagic-managed (docs/TESTFLIGHT_CODEMAGIC.md).
3. **Native verification** of every "Ready (static)" row on an iPhone and an iPad (`docs/native-qa/`).
4. Approval of premium games, Oopsy home, art and voices before variant B of the listing is used.
