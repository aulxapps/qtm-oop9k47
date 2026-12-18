#!/bin/bash
# Build-only native verification (called by codemagic.yaml → oopsy-native-verification). Never signs or uploads.
# Records one line per check in $RES (passed | failed | skipped_build_failed | not_available) and keeps a full log per
# step in $LOGS plus extracted compiler/test errors in $DIAG, so a failure is readable without the browser log.
# FAIL-FAST: if the compile (build) or the Release OOPSY_INTERNAL compile fails, every later check is recorded as
# skipped_build_failed (which counts as NOT passed) instead of spending minutes on tests that cannot run.
# Inputs (env): XCODE_PROJECT XCODE_SCHEME OOPSY_IPHONE_ID OOPSY_IPAD_ID [OOPSY_DUO_ID] [OOPSY_*_NAME] CM_BUILD_DIR
set +e
ROOT=${CM_BUILD_DIR:-$(pwd)}
RES=$ROOT/oopsy_results.txt; OUT=$ROOT/xcresults; LOGS=$ROOT/logs; DIAG=$ROOT/diagnostics
: > "$RES"; mkdir -p "$OUT" "$LOGS" "$DIAG" "$ROOT/screenshots"
echo "devices=${OOPSY_IPHONE_NAME:-?} | ${OOPSY_IPAD_NAME:-?} | ${OOPSY_DUO_NAME:-none}" >> "$RES"
# Scope: "quick" (default) is a DIAGNOSTIC run: it skips the two whole-catalogue tests and can never produce a record the
# TestFlight gate accepts. "full" (OOPSY_UI_SCOPE=full) is the final verification.
if [ "${OOPSY_UI_SCOPE:-release}" = full ]; then UI_SCOPE=full; else UI_SCOPE=quick; fi
echo "ui_scope=$UI_SCOPE" >> "$RES"
# Part (GitHub-hosted runs split the work into parallel jobs, scripts/ui_shards.py): unset/"all" = everything in one job
# (Codemagic, unchanged). "core" = builds, unit, StoreKit, Duo and Release smoke; a UI part (iphone-1, ipad-main,
# iphone-catalogue-premium, ...) = the build plus its share of the UI tests. merge_verification_parts.py then requires
# every part, on the same commit, before anything counts as passed.
PART=${OOPSY_PART:-all}
echo "part=$PART" >> "$RES"; echo "commit=$(git -C "$ROOT" rev-parse HEAD 2>/dev/null)" >> "$RES"
echo "xcode=$(xcodebuild -version 2>/dev/null | tr '\n' ' ')" >> "$RES"
in_core() { [ "$PART" = all ] || [ "$PART" = core ]; }
UI_PART_DEV=""; if ! in_core; then UI_PART_DEV=$(python3 "$ROOT/scripts/ui_shards.py" device "$PART"); fi
BLOCKED=""
record() { echo "$1=$2" >> "$RES"; echo "== $1: $2"; }
errors() {   # compiler / test / linker errors from a log, de-duplicated, first 80
  grep -E "error:|: error |\*\* (BUILD|TEST|ARCHIVE) FAILED|Testing failed|failed \(|XCTAssert|Fatal error|linker command failed|Undefined symbol|signal kill|Could not find|is unavailable|no such module" "$1" 2>/dev/null | awk '!seen[$0]++' | head -80
}
crash_reports() {   # diagnostics only: the app's newest crash reports (reason + crashing stack) and failing tests
  local name=$1 f
  for f in $(ls -t "$HOME"/Library/Logs/DiagnosticReports/PoopMachine*.ips "$HOME"/Library/Logs/DiagnosticReports/xctest*.ips 2>/dev/null | head -2); do
    echo "---- $name: crash report $(basename "$f") ----"
    python3 - "$f" <<'PY' 2>/dev/null || head -60 "$f"
import json, sys
raw = open(sys.argv[1]).read().split('\n', 1)
d = json.loads(raw[1]) if len(raw) > 1 else {}
print('exception:', json.dumps(d.get('exception', {})), '| termination:', json.dumps(d.get('termination', {}))[:600])
for k in ('asi', 'lastExceptionBacktrace'):
    if d.get(k): print(k, json.dumps(d[k])[:1500])
imgs = d.get('usedImages', []); th = d.get('threads', [])
ft = d.get('faultingThread', 0)
if th and ft < len(th):
    for fr in th[ft].get('frames', [])[:40]:
        img = imgs[fr.get('imageIndex', 0)].get('name', '?') if imgs else '?'
        print(' ', img, fr.get('symbol', ''), fr.get('sourceFile', ''), fr.get('sourceLine', ''))
PY
  done
  local x; x=$(ls -td "$OUT"/*.xcresult 2>/dev/null | head -1)          # the bundle this run just wrote
  if [ -n "$x" ] && [ -d "$x" ]; then
    for x in "$x"; do
      xcrun xcresulttool get test-results summary --path "$x" 2>/dev/null | python3 -c 'import json,sys
try: d=json.load(sys.stdin)
except Exception: sys.exit(0)
for t in d.get("testFailures", [])[:25]: print("  FAILED", t.get("testIdentifierString", t.get("testName","")), "-", (t.get("failureText","") or "")[:300])' 2>/dev/null || true
    done
  fi
}
run() {      # run NAME command...  → full log, errors to $DIAG/NAME.txt and the console, result line
  local name=$1; shift
  if [ -n "$BLOCKED" ]; then record "$name" skipped_build_failed; return; fi
  echo "### $name: $*"
  # Full log to a file; test results also stream to the console so a long UI run shows its progress live.
  "$@" 2>&1 | tee "$LOGS/$name.log" | grep --line-buffered -E "^Test Case .*(passed|failed|skipped)|Restarting after unexpected exit|exceeded execution time|ACCESSIBILITY AUDIT" ; local rc=${PIPESTATUS[0]}
  if [ $rc -eq 0 ]; then record "$name" passed
  else
    record "$name" failed
    errors "$LOGS/$name.log" > "$DIAG/$name.txt"
    echo "---- $name: errors (full log: logs/$name.log) ----"; cat "$DIAG/$name.txt"
    echo "---- $name: last 40 lines ----"; tail -40 "$LOGS/$name.log"
    crash_reports "$name"
  fi
  return $rc
}
XB="xcodebuild -project $XCODE_PROJECT -scheme $XCODE_SCHEME"
run build $XB build-for-testing -destination "id=$OOPSY_IPHONE_ID" -destination "id=$OOPSY_IPAD_ID" -resultBundlePath "$OUT/build.xcresult" CODE_SIGNING_ALLOWED=NO || BLOCKED=build
# The internal product itself: Release + OOPSY_INTERNAL (the internal TestFlight build's flags), no signing. Built with the
# PoopMachineReleaseSmoke scheme (app + UI-test runner only, in its own DerivedData) so the SAME product is launched by
# ReleaseSmokeUITests below; the Debug runs above/below never use these products.
RDD="$OUT/DerivedData-release"
XR="xcodebuild -project $XCODE_PROJECT -scheme PoopMachineReleaseSmoke"
if in_core; then run release_internal_build $XR build-for-testing -configuration Release -destination "generic/platform=iOS Simulator" -derivedDataPath "$RDD" CODE_SIGNING_ALLOWED=NO 'SWIFT_ACTIVE_COMPILATION_CONDITIONS=$(inherited) OOPSY_INTERNAL' || BLOCKED=${BLOCKED:-release_internal_build}; fi
[ -n "$BLOCKED" ] && echo "FAIL-FAST: $BLOCKED failed; every later check is recorded as skipped_build_failed (not passed)."
in_core && run unit_tests $XB test-without-building -destination "id=$OOPSY_IPHONE_ID" -only-testing:PoopMachineTests -skip-testing:PoopMachineTests/StoreKitFixtureTests -resultBundlePath "$OUT/unit.xcresult" CODE_SIGNING_ALLOWED=NO
if in_core; then
# StoreKit fixture: Apple's xcodebuild CLI stopped syncing .storekit files to storekitd on newer simulator runtimes
# (FB22237318, iOS 26.5+; iOS 26.1 and earlier work). Run these tests on the newest installed iOS runtime that is
# >= the deployment target (17) and below the affected range, creating an iPhone there if needed; fall back to the main
# iPhone. Still must PASS.
# Codemagic's Xcode 27 image ships only iOS 27.x runtimes (build 6b15802d), all affected. Download iOS 26.1 (the last
# runtime reported unaffected, Apple forums thread 826971) when no unaffected runtime is installed; capped at 20 min.
# GitHub-hosted macos-26 (Xcode 26.6, run 50218380157): the products were missing on iOS 26.4 too. There the workflow sets
# OOPSY_STOREKIT_XCODE (an older Xcode's Developer folder) and OOPSY_STOREKIT_MAX_RUNTIME (runtimes BELOW it qualify):
# this step then builds and runs the fixture tests with that Xcode on such a simulator. iOS 26.1 is no longer offered
# by xcodebuild -downloadPlatform (run 50228649828), so the workflow uses Xcode 26.2 with the installed iOS 26.2.
SKX=""; SK_MAX="26.5"
if [ -n "${OOPSY_STOREKIT_XCODE:-}" ] && [ -d "$OOPSY_STOREKIT_XCODE" ]; then
  SKX="env DEVELOPER_DIR=$OOPSY_STOREKIT_XCODE"; SK_MAX="${OOPSY_STOREKIT_MAX_RUNTIME:-26.2}"
  echo "-- StoreKit fixture tests use $($SKX xcodebuild -version 2>/dev/null | sed -n 1p) ($OOPSY_STOREKIT_XCODE), runtimes below iOS $SK_MAX"
fi
SK_HAVE=$(SK_MAX="$SK_MAX" python3 -c "
import json, os, subprocess
mx = tuple(map(int, os.environ['SK_MAX'].split('.')))
rt = json.loads(subprocess.run(['xcrun', 'simctl', 'list', '-j', 'runtimes'], capture_output=True, text=True).stdout)['runtimes']
print(sum(1 for r in rt if r.get('platform', 'iOS') == 'iOS' and r.get('isAvailable') and (17, 0) <= tuple(map(int, r['version'].split('.')[:2])) < mx))
" 2>/dev/null || echo 0)
if [ "${SK_HAVE:-0}" = 0 ]; then
  echo "-- no unaffected iOS runtime: downloading iOS ${OOPSY_STOREKIT_RUNTIME:-26.1} for the StoreKit fixture tests"
  perl -e 'alarm shift; exec @ARGV' 1200 $SKX xcodebuild -downloadPlatform iOS -buildVersion "${OOPSY_STOREKIT_RUNTIME:-26.1}" > "$LOGS/runtime_download.log" 2>&1 \
    || { echo "-- runtime download did not finish:"; tail -15 "$LOGS/runtime_download.log"; }
fi
echo "-- installed iOS simulator runtimes:"; xcrun simctl list runtimes ios 2>/dev/null | grep -i ios
SK_ID=$(SK_MAX="$SK_MAX" python3 - <<'PY' 2>/dev/null
import json, os, subprocess
mx = tuple(map(int, os.environ['SK_MAX'].split('.')))
rt = json.loads(subprocess.run(['xcrun', 'simctl', 'list', '-j', 'runtimes'], capture_output=True, text=True).stdout)['runtimes']
ok = [r for r in rt if r.get('platform', 'iOS') == 'iOS' and r.get('isAvailable') and tuple(map(int, r['version'].split('.')[:2])) >= (17, 0)
      and tuple(map(int, r['version'].split('.')[:2])) < mx]
if ok:
    r = sorted(ok, key=lambda r: tuple(map(int, r['version'].split('.'))))[-1]   # newest runtime BEFORE the regression
    devs = json.loads(subprocess.run(['xcrun', 'simctl', 'list', '-j', 'devices'], capture_output=True, text=True).stdout)['devices'].get(r['identifier'], [])
    ph = [d for d in devs if d.get('isAvailable') and 'iPhone' in d['name']]
    if ph: print(ph[0]['udid'])
    else:
        types = [t for t in r.get('supportedDeviceTypes', []) if 'iPhone' in t['name']]
        if types: print(subprocess.run(['xcrun', 'simctl', 'create', 'OOPSY StoreKit', types[-1]['identifier'], r['identifier']], capture_output=True, text=True).stdout.strip())
PY
)
SK_ID=${SK_ID:-$OOPSY_IPHONE_ID}; echo "-- StoreKit fixture tests on simulator $SK_ID"
if [ -n "$SKX" ]; then
  run storekit_fixture_tests $SKX $XB test -destination "id=$SK_ID" -only-testing:PoopMachineTests/StoreKitFixtureTests -derivedDataPath "$OUT/DerivedData-storekit" -resultBundlePath "$OUT/storekit.xcresult" CODE_SIGNING_ALLOWED=NO
else
  run storekit_fixture_tests $XB test-without-building -destination "id=$SK_ID" -only-testing:PoopMachineTests/StoreKitFixtureTests -resultBundlePath "$OUT/storekit.xcresult" CODE_SIGNING_ALLOWED=NO
fi
fi
# iPhone UI scope (default): the shell (Oopsy home, both libraries, catalogue, premium/paywall, narration, audits) plus the
# dedicated game UI tests below. OOPSY_UI_SCOPE=full runs every UI test, including the two whole-catalogue tests that open
# all 89 games one after another (up to 30 min each, allowance 1800 s); start it as its own build, it needs most of the
# 120-minute limit.
UI_ONLY=""
if [ "$UI_SCOPE" != full ]; then
  for c in PremiumReleaseUITests CatalogueByIDUITests WonderverseUITests OopsyHomeUITests LearningNarrationUITests \
           UltimatePoopMachineUITests CarWashUITests AlphabetRoomUITests IceCreamFactoryUITests SurpriseEggKingdomUITests AnimalSpaUITests \
           KineticSandUITests PaintStudioUITests MusicalWaterParkUITests LittleBakeryUITests PatternRailwayUITests \
           LittleSupermarketUITests WeatherScientistUITests OceanLabUITests AroundTheWorldUITests RoadSafetyTownUITests; do
    UI_ONLY="$UI_ONLY -only-testing:PoopMachineUITests/$c"
  done
  # These two open ALL 89 games one after another: tens of minutes per device. Full scope keeps them.
  UI_SKIP="-skip-testing:PoopMachineUITests/CatalogueByIDUITests/testEveryBuiltPremiumGameOpensPlaysAndReturnsToItsOwnLibrary -skip-testing:PoopMachineUITests/CatalogueByIDUITests/testEveryLegacyGameStillOpensPlaysAndReturns"
  UI_ONLY="$UI_ONLY $UI_SKIP"
else UI_ONLY="-only-testing:PoopMachineUITests"; UI_SKIP=""; fi
# The Release smoke test belongs to the Release product only (it also skips itself without OOPSY_RELEASE_SMOKE=1).
SMOKE_SKIP="-skip-testing:PoopMachineUITests/ReleaseSmokeUITests"
UI_ONLY="$UI_ONLY $SMOKE_SKIP"; UI_SKIP="$UI_SKIP $SMOKE_SKIP"
# Per-test time limits: 180 s (whole-catalogue tests 1800 s) on Apple-silicon Macs. OOPSY_UI_TIME_SCALE multiplies both
# on slower hosts (GitHub macos-26-intel sets 3: its simulator took over 3 min for game tests that pass in ~1 min on arm64).
UI_SCALE=${OOPSY_UI_TIME_SCALE:-1}; UI_ALLOW=$((180 * UI_SCALE)); UI_ALLOW_MAX=$((1800 * UI_SCALE))
echo "-- UI test time allowance ${UI_ALLOW}s (max ${UI_ALLOW_MAX}s)"
if [ "$PART" = all ]; then
run ui_tests_iphone $XB test-without-building -test-timeouts-enabled YES -default-test-execution-time-allowance $UI_ALLOW -maximum-test-execution-time-allowance $UI_ALLOW_MAX -destination "id=$OOPSY_IPHONE_ID" $UI_ONLY -resultBundlePath "$OUT/ui-iphone.xcresult" CODE_SIGNING_ALLOWED=NO
run ui_tests_ipad $XB test-without-building -test-timeouts-enabled YES -default-test-execution-time-allowance $UI_ALLOW -maximum-test-execution-time-allowance $UI_ALLOW_MAX -destination "id=$OOPSY_IPAD_ID" -only-testing:PoopMachineUITests/PremiumReleaseUITests -only-testing:PoopMachineUITests/CatalogueByIDUITests -only-testing:PoopMachineUITests/WonderverseUITests -only-testing:PoopMachineUITests/OopsyHomeUITests $UI_SKIP -resultBundlePath "$OUT/ui-ipad.xcresult" CODE_SIGNING_ALLOWED=NO
elif [ -n "$UI_PART_DEV" ]; then
  [ "$UI_PART_DEV" = iphone ] && PDID=$OOPSY_IPHONE_ID || PDID=$OOPSY_IPAD_ID
  PFLAGS=$(python3 "$ROOT/scripts/ui_shards.py" flags "$PART")
  run ui_part_$PART $XB test-without-building -test-timeouts-enabled YES -default-test-execution-time-allowance $UI_ALLOW -maximum-test-execution-time-allowance $UI_ALLOW_MAX -destination "id=$PDID" $PFLAGS -resultBundlePath "$OUT/ui-$PART.xcresult" CODE_SIGNING_ALLOWED=NO
  xcrun xcresulttool get test-results tests --path "$OUT/ui-$PART.xcresult" > "$OUT/ui-$PART-tests.json" 2>"$LOGS/ui-$PART-results.err" || true
fi
# iPhone Duo: when pick_simulators.py found a supported Duo/Fold simulator, its run must PASS (a failure or a build-blocked
# skip is never "not available"). Only when this Xcode has no such simulator is it recorded as not_available, with the
# explicit reason duo_availability=no_supported_simulator.
if in_core; then
if [ -n "$OOPSY_DUO_ID" ]; then
  echo "duo_availability=present" >> "$RES"
  run ui_tests_iphone_duo $XB test-without-building -destination "id=$OOPSY_DUO_ID" -only-testing:PoopMachineUITests/PremiumReleaseUITests -resultBundlePath "$OUT/ui-duo.xcresult" CODE_SIGNING_ALLOWED=NO
else
  echo "duo_availability=no_supported_simulator" >> "$RES"
  record ui_tests_iphone_duo not_available
fi
# Release smoke, iPhone and iPad: the Release + OOPSY_INTERNAL product built by release_internal_build, launched with no
# DEBUG switch: approved Oopsy home by default, LOCKED by default (DEBUG unlock compiled out), catalogue exactly 42 LEARN +
# 47 FUN by identifier. Counted only if all three tests PASSED in that run's xcresult (a skip is not a pass).
SMOKE_TESTS=testApprovedHomeIsTheDefault,testLockedByDefaultAndDebugSwitchesHaveNoEffect,testCatalogueIs42LearnAnd47Fun
for dev in iphone ipad; do
  if [ -n "$BLOCKED" ]; then record release_smoke_$dev skipped_build_failed; continue; fi
  [ $dev = iphone ] && DID=$OOPSY_IPHONE_ID || DID=$OOPSY_IPAD_ID
  export TEST_RUNNER_OOPSY_RELEASE_SMOKE=1                # xcodebuild hands TEST_RUNNER_* to the test runner (without the prefix)
  S=passed
  run release_smoke_${dev}_run $XR test-without-building -configuration Release -derivedDataPath "$RDD" -test-timeouts-enabled YES -default-test-execution-time-allowance 600 -maximum-test-execution-time-allowance 900 -destination "id=$DID" -only-testing:PoopMachineUITests/ReleaseSmokeUITests -resultBundlePath "$OUT/release-smoke-$dev.xcresult" CODE_SIGNING_ALLOWED=NO || S=failed
  unset TEST_RUNNER_OOPSY_RELEASE_SMOKE
  xcrun xcresulttool get test-results tests --path "$OUT/release-smoke-$dev.xcresult" > "$OUT/release-smoke-$dev-tests.json" 2>"$LOGS/release-smoke-$dev-results.err" || S=failed
  python3 scripts/audit_result.py --need "$SMOKE_TESTS" "$OUT/release-smoke-$dev-tests.json" > "$DIAG/release-smoke-$dev.txt" 2>&1 || S=failed
  cat "$DIAG/release-smoke-$dev.txt"; record release_smoke_$dev $S
done
fi
if [ "$PART" = all ]; then
# Accessibility audits live inside PremiumReleaseUITests; they count only if they PASSED on iPhone AND iPad.
if [ -n "$BLOCKED" ]; then record accessibility_audits skipped_build_failed
else
  A=passed
  for b in ui-iphone ui-ipad; do
    xcrun xcresulttool get test-results tests --path "$OUT/$b.xcresult" > "$OUT/$b-tests.json" 2>"$LOGS/$b-results.err" || A=failed
  done
  python3 scripts/audit_result.py "$OUT/ui-iphone-tests.json" "$OUT/ui-ipad-tests.json" > "$DIAG/accessibility.txt" 2>&1 || A=failed
  cat "$DIAG/accessibility.txt"; record accessibility_audits $A
fi
# Whole-catalogue evidence, per device, from the xcresult data itself (not from the exit code): both catalogue tests must
# be present and PASSED. Quick scope never runs them, so it records skipped_quick_scope (which is NOT passed).
CATALOGUE_TESTS=testEveryBuiltPremiumGameOpensPlaysAndReturnsToItsOwnLibrary,testEveryLegacyGameStillOpensPlaysAndReturns
for dev in iphone ipad; do
  if [ -n "$BLOCKED" ]; then record catalogue_tests_$dev skipped_build_failed
  elif [ "$UI_SCOPE" != full ]; then record catalogue_tests_$dev skipped_quick_scope
  else
    C=passed
    [ -s "$OUT/ui-$dev-tests.json" ] || C=failed
    python3 scripts/audit_result.py --need "$CATALOGUE_TESTS" "$OUT/ui-$dev-tests.json" > "$DIAG/catalogue-$dev.txt" 2>&1 || C=failed
    cat "$DIAG/catalogue-$dev.txt"; record catalogue_tests_$dev $C
  fi
done
fi
# Failing tests by name (only when tests ran)
for x in "$OUT"/*.xcresult; do
  [ -d "$x" ] || continue
  xcrun xcresulttool get test-results summary --path "$x" > "$DIAG/$(basename "$x" .xcresult)-summary.json" 2>/dev/null || true
  xcrun xcresulttool export attachments --path "$x" --output-path "$ROOT/screenshots/$(basename "$x" .xcresult)" > /dev/null 2>&1 || true
done
echo "==== results ===="; cat "$RES"
exit 0   # the verification-record step decides pass/fail from $RES
