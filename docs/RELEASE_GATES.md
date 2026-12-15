# OOPSY release gates (internal TestFlight)

Before this change the TestFlight workflow went straight to signing, archiving and uploading; nothing stopped an
unverified commit, the legacy icon or candidate art. Now there are two manual Codemagic workflows and an offline gate.

## 1. `oopsy-native-verification` — build-only (no signing, no Apple integration, no upload)
Runs on the exact commit chosen in Codemagic and records every result (it does not stop at the first failure):
| Check | How | Required |
|---|---|---|
| build | `xcodebuild build-for-testing` for iPhone + iPad simulators, `CODE_SIGNING_ALLOWED=NO` | yes |
| release_internal_build | Release build for the iOS Simulator with `OOPSY_INTERNAL` (the exact flag the TestFlight archive uses), no signing; built with the `PoopMachineReleaseSmoke` scheme (`build-for-testing`: the app plus only the UI-test runner, own DerivedData) so the same product can be launched | yes |
| release_smoke_iphone / release_smoke_ipad | `ReleaseSmokeUITests` launches **that Release + OOPSY_INTERNAL product** (no DEBUG switches): approved Oopsy home by default; locked by default (`-unlockAll`/`-devGames` have no effect); catalogue exactly 42 LEARN + 47 FUN by identifier. Counted only if all three tests **Passed** in that run's xcresult. The Debug UI runs skip this test. The unlocked path is a native TestFlight check (`docs/native-qa/RELEASE_SMOKE.md`) | yes (quick and full) |
| unit_tests | `PoopMachineTests` (entitlement rules, catalogue, route audio, voices, play rules…) | yes |
| storekit_fixture_tests | `StoreKitFixtureTests` with the local `OOPSYPremium.storekit` (test IDs only): prices, trial eligibility, 57 % saving, trial → expiry locks, refund locks, Ask to Buy pending unlocks nothing, earlier unlock keeps playing | yes |
| ui_tests_iphone | full scope: all `PoopMachineUITests` on the newest iPhone simulator (quick scope: the shell and the dedicated game tests) | yes |
| ui_tests_ipad | `PremiumReleaseUITests`, `CatalogueByIDUITests`, `WonderverseUITests`, `OopsyHomeUITests` on the newest iPad simulator | yes |
| catalogue_tests_iphone / catalogue_tests_ipad | both whole-catalogue tests (`testEveryBuiltPremiumGameOpensPlaysAndReturnsToItsOwnLibrary`, `testEveryLegacyGameStillOpensPlaysAndReturns`) read from that device's xcresult data: present and **Passed** (Skipped, Failed or missing = failed). Quick scope records `skipped_quick_scope` | yes (full scope) |
| ui_tests_iphone_duo | `PremiumReleaseUITests` on an iPhone Duo / foldable simulator. When `pick_simulators.py` finds one (`duo_availability=present`) it **must pass**; only when the installed SDK has none is it `not_available` with `duo_availability=no_supported_simulator` | when available (then yes) |
| accessibility_audits | `performAccessibilityAudit` (element descriptions, hit regions) on first launch and both libraries; must pass on iPhone AND iPad | yes |
| screenshots | genuine simulator captures exported from the .xcresult attachments (`release-*`), hashed in the record | yes |
| entitlement at the UI | `testDeepLinkWithoutPlanIsLocked`: a `game:` deep link with no plan shows "This game is locked" | part of UI tests |
**Fail-fast and diagnostics:** the steps run from `scripts/codemagic_verify.sh`. If `build` or `release_internal_build` fails, every later check is recorded `skipped_build_failed` (not passed) instead of spending minutes on tests that cannot run. Each step keeps a full log (`logs/<step>.log`) and the extracted compiler/test errors (`diagnostics/<step>.txt`, also printed in the step log), all saved as artifacts.

**Two scopes.** The default **quick** run (no `OOPSY_UI_SCOPE`) is a *diagnostic*: it skips the two whole-catalogue tests, records `ui_scope=quick` and, if its own checks passed, result `diagnostic_passed` (green build, but **never** accepted by the TestFlight gate). The **final** verification is the **full** run: start the build with `OOPSY_UI_SCOPE=full` on the exact final commit; only that can record result `passed`.

Output: `release/verification.json` (artifact) with the verified commit, tree, Xcode, devices, `ui_scope`, `duo_availability`, every check and the
screenshot hashes. The build is red if any check of its scope failed.

## 2. Recording the result (owner or Claude, after a green verification)
Commit the downloaded `release/verification.json` as the **only** change on top of the verified commit.

## 3. `oopsy-internal-testflight` — first step `scripts/release_gate.py --commit "$CM_COMMIT"`
The build **stops before signing, archiving or uploading** if any of these is true:
1. the commit being built is not the checked-out HEAD, or the tree is not clean;
2. there is no `release/verification.json`, its result is not `passed`, its `ui_scope` is not `full`, a required check
   (including `catalogue_tests_iphone` and `catalogue_tests_ipad`) is not `passed`, the iPhone Duo run is not `passed`
   (unless recorded `not_available` with `duo_availability=no_supported_simulator`), there are no screenshots, its verified commit is not an ancestor of HEAD, or HEAD differs from the verified commit by anything other
   than `release/verification.json` (so the shipped tree is byte-for-byte the verified tree);
3. the installed `AppIcon-1024.png` is not 1024×1024, has transparency, is the legacy Poop Machine logo
   (`2bf3ce34…a828`), or does not match the owner-approved sha256 recorded in `release/gates.json`;
4. any required gate in `release/gates.json` is not `done` with evidence: premium_and_oopsy_art_approved (no placeholder/candidate art in TestFlight), subscription_products, voices_chosen;
5. `project.yml` carries `OOPSY_INTERNAL`/`unlockAll`, the bundle ID is not `com.deepaul.poopmachine`, or a StoreKit
   test ID is in the release configuration.
Order therefore: owner approvals + approved icon committed → verification on that commit → record committed → TestFlight.

Native verification is enforced by the record itself (bound to the exact tree), not by a gate entry: editing a gate after verification would change the tree, so such an entry could never be closed honestly. It was removed on 6 Dec.

## Proof run here (static, offline)
- `python3 scripts/release_gate.py --report` on the current branch: 8 stop conditions (legacy icon, icon gate open, no
  verification, four owner gates open, and an uncommitted tree during development).
- In a throwaway clone with TEST approvals and a TEST icon: the gate PASSED only for the verified commit plus its
  record; it STOPPED for a different commit id, for a source change after verification, and for a record with a failed
  iPad check. Nothing was signed, built or uploaded.
- `scripts/check_release_workflow.py` (part of the static suite) asserts the workflow shape above and that the gate
  currently stops.

## Signing strategy (unchanged)
Codemagic-managed identity: the existing Apple Distribution certificate imported once (or generated once only if none
exists), App Store profile for `com.deepaul.poopmachine`, integration "Oopsy". No keys, passwords or per-build
certificates in the repo.

## Store listing source of truth
App Store Connect holds the current listing (name **Oopsy: Kids Learning Games**, subtitle **Little Games, Big
Discoveries**, description and keywords saved by the owner/ChatGPT). `appstore/metadata.json` and
`appstore/drafts/store_listing_rc.json` predate OOPSY Premium (they still mention free games and the one-time unlock):
do not run the GitHub `appstore-metadata` workflow, which would overwrite App Store Connect with that stale copy.
