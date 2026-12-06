#!/bin/bash
# OOPSY release candidate on a Mac (local only): generate the project, build + test on an iPhone and an iPad simulator,
# archive Release for generic iOS, and (only if a team and bundle ID are given) export a signed .ipa to a LOCAL folder.
# It never uploads, never touches App Store Connect or TestFlight, never changes project settings, and needs no paid
# service: Xcode and XcodeGen (brew install xcodegen) are free.
#
# Usage (from a clean checkout of the private branch):
#   OOPSY_IPHONE="<iPhone simulator name>" OOPSY_IPAD="<iPad simulator name>" bash scripts/release_candidate_mac.sh
#   optional signed export:  OOPSY_TEAM_ID=XXXXXXXXXX OOPSY_BUNDLE_ID=<the owner's registered ID> (same command)
# Evidence (logs, xcresult bundles, archive, sha256s) goes to ~/OOPSY-RC/<sha>-<time>/.
set -euo pipefail
[[ "$(uname -s)" == Darwin ]] || { echo "BLOCKED: requires macOS + Xcode (this machine: $(uname -s))."; exit 2; }
command -v xcodebuild >/dev/null || { echo "BLOCKED: Xcode not installed."; exit 2; }
command -v xcodegen  >/dev/null || { echo "BLOCKED: XcodeGen missing: brew install xcodegen"; exit 2; }
root="$(git rev-parse --show-toplevel)"; cd "$root"
[[ -z "$(git status --porcelain)" ]] || { echo "Working tree not clean."; exit 2; }
sha="$(git rev-parse HEAD)"; out="${OOPSY_RC_OUT:-$HOME/OOPSY-RC/$sha-$(date +%Y%m%d-%H%M%S)}"; mkdir -p "$out"
if [[ -z "${OOPSY_IPHONE:-}" || -z "${OOPSY_IPAD:-}" ]]; then
  xcrun simctl list devices available; echo "Set OOPSY_IPHONE and OOPSY_IPAD to an iPhone and an iPad name from the list above."; exit 2
fi
iphone="$OOPSY_IPHONE"; ipad="$OOPSY_IPAD"
echo "$sha" > "$out/commit.txt"; xcodebuild -version | tee "$out/xcode-version.txt"
python3 scripts/rc_preflight.py | tee "$out/preflight.txt"
xcodegen generate | tee "$out/xcodegen.log"
grep -q "PrivacyInfo.xcprivacy" PoopMachine.xcodeproj/project.pbxproj || { echo "FAIL: privacy manifest not in the project"; exit 1; }
status=0
for dev in "$iphone" "$ipad"; do
  tag="$(echo "$dev" | tr -cd '[:alnum:]')"
  xcodebuild test -project PoopMachine.xcodeproj -scheme PoopMachine -destination "platform=iOS Simulator,name=$dev" \
    -resultBundlePath "$out/tests-$tag.xcresult" CODE_SIGNING_ALLOWED=NO 2>&1 | tee "$out/tests-$tag.log" | tail -25 || status=1
done
xcodebuild archive -project PoopMachine.xcodeproj -scheme PoopMachine -configuration Release -destination "generic/platform=iOS" \
  -archivePath "$out/OOPSY.xcarchive" CODE_SIGNING_ALLOWED=NO 2>&1 | tee "$out/archive.log" | tail -15 || status=1
if [[ -d "$out/OOPSY.xcarchive" ]]; then
  plutil -p "$out/OOPSY.xcarchive/Products/Applications/PoopMachine.app/Info.plist" > "$out/archived-info-plist.txt" || true
  ls "$out/OOPSY.xcarchive/Products/Applications/PoopMachine.app/PrivacyInfo.xcprivacy" >> "$out/archived-info-plist.txt" || { echo "FAIL: privacy manifest not in the app"; status=1; }
fi
if [[ -n "${OOPSY_TEAM_ID:-}" && -n "${OOPSY_BUNDLE_ID:-}" && $status -eq 0 ]]; then
  xcodebuild archive -project PoopMachine.xcodeproj -scheme PoopMachine -configuration Release -destination "generic/platform=iOS" \
    -archivePath "$out/OOPSY-signed.xcarchive" DEVELOPMENT_TEAM="$OOPSY_TEAM_ID" PRODUCT_BUNDLE_IDENTIFIER="$OOPSY_BUNDLE_ID" \
    -allowProvisioningUpdates 2>&1 | tee "$out/archive-signed.log" | tail -15 || status=1
  sed -e "s/TEAM_ID_PLACEHOLDER/$OOPSY_TEAM_ID/" -e "s#<string>upload</string>#<string>export</string>#" ExportOptions.plist > "$out/ExportOptions-local.plist"
  grep -q "<string>export</string>" "$out/ExportOptions-local.plist" || { echo "FAIL: export options would upload"; exit 1; }
  xcodebuild -exportArchive -archivePath "$out/OOPSY-signed.xcarchive" -exportOptionsPlist "$out/ExportOptions-local.plist" \
    -exportPath "$out/export" 2>&1 | tee "$out/export.log" | tail -10 || status=1
fi
( cd "$out" && find . -maxdepth 2 \( -name "*.ipa" -o -name "*.log" -o -name "*.txt" \) -type f -exec shasum -a 256 {} \; ) > "$out/SHA256SUMS.txt"
echo "RC evidence: $out  (exit $status). Nothing was uploaded."
exit $status
