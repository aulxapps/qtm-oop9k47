# Final consolidated build → internal TestFlight

Run this **once**, and only after every approved game, artwork set and audio track is integrated and
`python3 art/tools/check_assets.py` reports every premium game complete. No intermediate builds are made for
Prabhdeep. Nothing goes to public TestFlight or the App Store, and no step may incur a charge.

## 0. Gate (all must be true)
- [ ] `check_assets.py`: every game in `art/manifest.json` complete; no `inDevelopment` premium game still listed
      for children (remaining work stays behind `-devGames YES`).
- [ ] The original 26 games are still present unless an approved replacement exists (`GameCatalog.replacedBy`).
      (No game is free any more: OOPSY Premium, docs/SUBSCRIPTIONS.md.)
- [ ] Pricing is OOPSY Premium (A$38.99 / 3 months with an eligible 3-day trial, A$6.99 weekly); the parental gate guards every purchase or settings path. The release order and stop conditions are in docs/RELEASE_GATES.md (Codemagic), which supersedes the GitHub-hosted options below.
- [ ] Zero cost is verified **before** any hosted job. Either:
  - (a) a Mac with Xcode 27.1+ is available locally, at no cost; or
  - (b) the owner confirms on github.com → Settings → Billing that this month's remaining Actions minutes cover
    the run at A$0 (private repo: macOS minutes count 10×). Without that, nothing hosted is started.

## 1. Build (local Mac, Xcode 27.1+ — required for the iPhone Duo simulator in Device Hub)
```sh
git fetch && git checkout premium/wonderverse
brew install xcodegen          # free
xcodegen generate
xcodebuild -project PoopMachine.xcodeproj -scheme PoopMachine -destination 'generic/platform=iOS Simulator' build
```

### Automated checks (run on every destination below)
```sh
# unit (catalogue, pricing, phonics, alphabet rooms, vehicle and anchor data) + UI (libraries, exit-to-own-library,
# live rotation keeps the game running, controls reachable, VoiceOver home entry points)
xcodebuild test -project PoopMachine.xcodeproj -scheme PoopMachine \
  -destination 'platform=iOS Simulator,name=iPhone 17 Pro' -resultBundlePath shots/iphone.xcresult
# repeat with: iPhone SE (3rd generation) · iPhone 17 Pro Max · iPad Pro 13-inch · iPad mini · iPhone Duo (Device Hub)
```
Screenshots are attached to each `.xcresult` and saved with `keepAlways`.

`CatalogueByIDUITests` opens every built premium game and all 26 original games by stable ID, touches them, and
checks each returns to its own library; it also checks children see no unfinished or planned tiles. The id lists are
kept in sync with the catalogue by `python3 scripts/inventory.py` (see `docs/INVENTORY.md`).

## 2. Consolidated native review (single pass, the only review given to Prabhdeep)
Run with the release catalogue (no `-devGames`). Then repeat once with `-devGames YES` for internal checks only.

| Window | Checks |
|---|---|
| Compact iPhone (SE / mini width), large iPhone (Pro Max), portrait + landscape | Home art not cut off; characters, title and grown-ups button stay on screen; library 2+ columns; controls clear of notch and home indicator |
| iPad 11" and 13", portrait + landscape | Home shows the whole composition with a blurred extension at the sides; library 3–5 columns |
| iPad Split View 1/3, 1/2, 2/3 and Slide Over; Stage Manager live resize | Layout reflows live; a running game keeps its state and audio during the resize (camera refit, no rebuild) |
| **iPhone Duo outer display** (compact width) | As compact iPhone |
| **iPhone Duo inner display** (regular/regular; ignores supported orientations) | As iPad; asymmetric safe areas respected |
| **iPhone Duo Split View**, plus fold ↔ unfold while a game is running | Live reflow; game and audio state kept |
| All | Dynamic Type up to AX sizes keeps titles readable; Reduce Motion stops parallax and bobbing; VoiceOver labels; offline (Airplane Mode) play; session limit and rest screen; parental gate; no purchase prompt is reachable by a child |

Interactions to exercise: Alphabet A-room (drag, feed the alligator with the mouth opening, tap reactions);
Car Wash family car (soap → brush → water → dryer → polish, paint recolours bodywork only, windows, lights and face
unchanged, mud only on the body, wheels spin on their hubs while driving); plus every other premium game's core loop.

## 3. Internal TestFlight (only after step 2 passes and Prabhdeep explicitly approves the upload)
Either:
- Archive and upload from Xcode on the local Mac (Product → Archive → Distribute → TestFlight Internal Only); or
- Use the existing `ios.yml` → *Run workflow* with `upload_testflight: true`. This is only allowed under gate (b).
  It uses the existing repo secrets and `vars.BUNDLE_ID`. Nothing about account access changes.

Internal testers only. No external group, no beta review submission, no App Store submission.
