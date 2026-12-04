#!/usr/bin/env bash
# Poop Machine — local iPhone + iPad review on a Mac (no GitHub minutes, A$0).
# Same steps as .github/workflows/wonder-shots.yml.
#
# Requirements: macOS with Xcode 26+ (free from the Mac App Store) and Homebrew.
# Usage (from the repo root, on the premium/wonderverse branch):
#   git checkout premium/wonderverse && bash scripts/local_wonder_shots.sh
# Screenshots are written to ./shots/  (phone-01-home.png … ipad-16-bubblePop.png)
set -euo pipefail

command -v xcodegen >/dev/null || brew install xcodegen
xcodegen generate
xcodebuild build -project PoopMachine.xcodeproj -scheme PoopMachine -configuration Debug \
  -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' \
  -derivedDataPath build CODE_SIGNING_ALLOWED=NO | tail -5

APP=build/Build/Products/Debug-iphonesimulator/PoopMachine.app
BID=$(/usr/libexec/PlistBuddy -c "Print CFBundleIdentifier" "$APP/Info.plist")
pick() { xcrun simctl list devices available -j | python3 -c "
import json, sys
devs = json.load(sys.stdin)['devices']
ds = [d for rt, l in devs.items() if 'iOS' in rt for d in l if d['name'].startswith('$1')]
pref = [d for d in ds if '$2' in d['name']]
print((pref or ds)[-1]['udid'])"; }

mkdir -p shots
for dev in phone ipad; do
  if [ $dev = phone ]; then UDID=$(pick iPhone Pro); else UDID=$(pick iPad 13); fi
  xcrun simctl boot "$UDID" 2>/dev/null || true; xcrun simctl bootstatus "$UDID" -b
  xcrun simctl install "$UDID" "$APP"
  shot() {
    name=$1; wait=$2; shift 2
    xcrun simctl terminate "$UDID" "$BID" 2>/dev/null || true
    # -devGames YES shows the in-development premium games (developer switch); children never see them.
    xcrun simctl launch "$UDID" "$BID" -skipWelcome YES -hasSeenGuidedAccessGuide YES -devGames YES -unlockAll YES "$@"
    sleep "$wait"
    xcrun simctl io "$UDID" screenshot "shots/$dev-$name.png"
  }
  shot 01-home 6 -startScreen home
  shot 02-learn 6 -startScreen learn
  shot 03-fun 6 -startScreen fun
  n=4
  for g in alphabetVillage numberIsland colourLab phonicsExpress shapeFactory writingGarden carWash wonderMachine animalKingdom dinoNursery oceanParadise trainJourney bubblePop; do
    shot "$(printf '%02d' $n)-$g" 5 -startScreen "game:$g"; n=$((n+1))
  done
  xcrun simctl shutdown "$UDID"
done
echo "Done: $(ls shots | wc -l) screenshots in ./shots"
