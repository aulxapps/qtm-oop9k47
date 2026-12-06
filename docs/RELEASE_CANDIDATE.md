> **Superseded (6 Dec 2026):** native builds now run on Codemagic (`codemagic.yaml`): build-only
> `oopsy-native-verification`, then the fail-closed `oopsy-internal-testflight`. See docs/RELEASE_GATES.md and
> docs/TESTFLIGHT_CODEMAGIC.md. The notes below are kept for history; `scripts/release_candidate_mac.sh` still works
> on any Mac for a local check.

# OOPSY native release candidate (iPhone + iPad) — status

**Not built.** No macOS/Xcode host was reachable from this session and hosted CI cannot start, so nothing has been
compiled, tested on a simulator, archived, signed or uploaded. Everything below "static" is source review only.

## Blocker evidence (2026-12-06)
- The only computer ever linked to this session is a Windows PC; the device bridge reported "not connected" today.
  No Mac is available, and there is no free hosted macOS option that does not need a billing change.
- GitHub Actions: the last three `iOS` workflow runs (47459614003, 47459540382, 47459371915, 5 Dec 2026) ended in
  `startup_failure` before any step ran (consistent with exhausted/blocked hosted minutes; the session token cannot read
  billing). No new run was started: no CI dispatch, no workflow or billing change.

## Ready to run on any Mac with Xcode (free)
1. `git clone` the private repo, `git checkout premium/wonderverse`, `brew install xcodegen`.
2. `OOPSY_IPHONE="<iPhone simulator>" OOPSY_IPAD="<iPad simulator>" bash scripts/release_candidate_mac.sh`
   - generates the project, runs the unit + UI tests on both simulators (xcresult bundles kept),
   - archives Release for generic iOS (unsigned), confirms `PrivacyInfo.xcprivacy` is inside the .app,
   - with `OOPSY_TEAM_ID` and `OOPSY_BUNDLE_ID` set, also archives signed and exports an .ipa **to a local folder**
     (`ExportOptions` rewritten to `destination=export`; the script refuses to continue if it would upload),
   - writes logs and SHA-256s to `~/OOPSY-RC/<sha>-<time>/`. Nothing is uploaded.
3. Then the listening/route passes: `scripts/native_qa_mac.sh`, `docs/native-qa/route_checklist.csv`,
   `docs/native-qa/route_audio_checklist.csv`.

## Static preflight (`python3 scripts/rc_preflight.py`, also run by the Mac script)
Universal 1,2; display name OOPSY; kids-games category; no non-exempt encryption; resizable iPad with all four
orientations; launch screen; iOS 17.0; no permission prompts; privacy manifest (no tracking/collection, UserDefaults
CA92.1); no network/web/tracking/recording APIs; no entitlements; 1024 icon without alpha; parental gate; 89 routes.
Owner items: real bundle ID and team at archive time.

## Compile risk to watch on the first Mac build (new code not yet compiled)
`PoopMachine/Audio/CharacterVoice.swift` (AVSpeechSynthesisVoice `voiceTraits` / `.isPersonalVoice` / `.isNoveltyVoice`,
iOS 17 APIs), `PoopMachine/BabyProof/CharacterVoicesSection.swift`, `RouteAudio` lifecycle changes, `PlayRules.breath`.
`PrivacyInfo.xcprivacy` relies on XcodeGen adding unknown file types as resources (the script fails if it does not).
