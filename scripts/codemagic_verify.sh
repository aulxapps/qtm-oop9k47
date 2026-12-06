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
BLOCKED=""
record() { echo "$1=$2" >> "$RES"; echo "== $1: $2"; }
errors() {   # compiler / test / linker errors from a log, de-duplicated, first 80
  grep -E "error:|: error |\*\* (BUILD|TEST|ARCHIVE) FAILED|Testing failed|failed \(|XCTAssert|Fatal error|linker command failed|Undefined symbol|signal kill|Could not find|is unavailable|no such module" "$1" 2>/dev/null | awk '!seen[$0]++' | head -80
}
run() {      # run NAME command...  → full log, errors to $DIAG/NAME.txt and the console, result line
  local name=$1; shift
  if [ -n "$BLOCKED" ]; then record "$name" skipped_build_failed; return; fi
  echo "### $name: $*"
  "$@" > "$LOGS/$name.log" 2>&1; local rc=$?
  if [ $rc -eq 0 ]; then record "$name" passed
  else
    record "$name" failed
    errors "$LOGS/$name.log" > "$DIAG/$name.txt"
    echo "---- $name: errors (full log: logs/$name.log) ----"; cat "$DIAG/$name.txt"
    echo "---- $name: last 40 lines ----"; tail -40 "$LOGS/$name.log"
  fi
  return $rc
}
XB="xcodebuild -project $XCODE_PROJECT -scheme $XCODE_SCHEME"
run build $XB build-for-testing -destination "id=$OOPSY_IPHONE_ID" -destination "id=$OOPSY_IPAD_ID" -resultBundlePath "$OUT/build.xcresult" CODE_SIGNING_ALLOWED=NO || BLOCKED=build
run release_internal_build $XB build -configuration Release -destination "generic/platform=iOS Simulator" CODE_SIGNING_ALLOWED=NO 'SWIFT_ACTIVE_COMPILATION_CONDITIONS=$(inherited) OOPSY_INTERNAL' || BLOCKED=${BLOCKED:-release_internal_build}
[ -n "$BLOCKED" ] && echo "FAIL-FAST: $BLOCKED failed; every later check is recorded as skipped_build_failed (not passed)."
run unit_tests $XB test-without-building -destination "id=$OOPSY_IPHONE_ID" -only-testing:PoopMachineTests -skip-testing:PoopMachineTests/StoreKitFixtureTests -resultBundlePath "$OUT/unit.xcresult" CODE_SIGNING_ALLOWED=NO
run storekit_fixture_tests $XB test-without-building -destination "id=$OOPSY_IPHONE_ID" -only-testing:PoopMachineTests/StoreKitFixtureTests -resultBundlePath "$OUT/storekit.xcresult" CODE_SIGNING_ALLOWED=NO
run ui_tests_iphone $XB test-without-building -destination "id=$OOPSY_IPHONE_ID" -only-testing:PoopMachineUITests -resultBundlePath "$OUT/ui-iphone.xcresult" CODE_SIGNING_ALLOWED=NO
run ui_tests_ipad $XB test-without-building -destination "id=$OOPSY_IPAD_ID" -only-testing:PoopMachineUITests/PremiumReleaseUITests -only-testing:PoopMachineUITests/CatalogueByIDUITests -only-testing:PoopMachineUITests/WonderverseUITests -resultBundlePath "$OUT/ui-ipad.xcresult" CODE_SIGNING_ALLOWED=NO
if [ -n "$OOPSY_DUO_ID" ]; then
  run ui_tests_iphone_duo $XB test-without-building -destination "id=$OOPSY_DUO_ID" -only-testing:PoopMachineUITests/PremiumReleaseUITests -resultBundlePath "$OUT/ui-duo.xcresult" CODE_SIGNING_ALLOWED=NO
else
  record ui_tests_iphone_duo not_available
fi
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
# Failing tests by name (only when tests ran)
for x in "$OUT"/*.xcresult; do
  [ -d "$x" ] || continue
  xcrun xcresulttool get test-results summary --path "$x" > "$DIAG/$(basename "$x" .xcresult)-summary.json" 2>/dev/null || true
  xcrun xcresulttool export attachments --path "$x" --output-path "$ROOT/screenshots/$(basename "$x" .xcresult)" > /dev/null 2>&1 || true
done
echo "==== results ===="; cat "$RES"
exit 0   # the verification-record step decides pass/fail from $RES
