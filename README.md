# OOPSY — Oops! I’m Learning!

_Formerly “Poop Machine” (renamed by the owner on 5 Dec 2026). The repo, Xcode target, folders and bundle identifier keep the old internal name on purpose; see “Legacy identifiers” in `docs/STATUS.md`._

An endless swipe-feed of silly, sensory mini-games for babies and toddlers (under 4).
Native iOS 17+ app written in SwiftUI. Every game is drawn with `Canvas` + `TimelineView` at 60/120 fps, and every sound is synthesized in code (no audio files).

## What's inside

```
PoopMachine/
├─ App/PoopMachineApp.swift            UIKit app + scene delegate → BabyProofHostingController root
├─ BabyProof/
│  ├─ BabyProofContainerView.swift     Hosting controller overrides, parent button, sheets
│  ├─ ParentalGateView.swift           3-second hold → "14 + 9 = ?" gate → Parent Settings
│  └─ GuidedAccessGuideView.swift      Friendly Guided Access walkthrough (first launch + settings)
├─ Feed/GameFeedView.swift             Infinite Tinder-style card feed + raw multi-touch routing
├─ Engine/
│  ├─ ProceduralGameEngine.swift       Seeded RNG, palettes, themes, scales, template mixer
│  └─ MiniGame.swift                   Base game class, particles, shapes, faces, animation curves
├─ Games/                              The 8 templates
│  ├─ BubblePopGame.swift   ├─ PianoGame.swift      ├─ PeekabooGame.swift   ├─ FingerPaintGame.swift
│  ├─ BalloonGame.swift     ├─ SoundboardGame.swift ├─ ShapeCatcherGame.swift └─ SpinningWheelGame.swift
├─ Audio/
│  ├─ Synth.swift                      Pops, xylophone, bells, chimes, toots, giggles, animal voices
│  └─ SoundEngine.swift                16-voice low-latency AVAudioEngine player pool
└─ Support/AppSettings.swift           Parent settings + gentle haptics
project.yml                            XcodeGen spec (the .xcodeproj is generated, never committed)
.github/workflows/ios.yml              Build on every push; optional TestFlight upload
```

## How the requirements are met

| Requirement | Where / how |
|---|---|
| Swipe left/right, endless both ways | `FeedModel` keeps an `Int` index (negative too). Card follows the finger with tilt; release past 28% width or a fling commits. |
| Same card when you swipe back | Each card's config is derived from `(sessionSeed, index)` with a SplitMix64 RNG. |
| Hundreds of variations | 8 templates × 4 palette styles × 10 character themes × 5 keys × 3 scales × 3 instruments × 12 layout variants, plus continuous hue/speed. No two neighbouring cards share a template. |
| True multi-touch | `TouchCaptureUIView` (a `UIView` with `isMultipleTouchEnabled`) tracks every finger separately, including coalesced touches. A resting palm never blocks the other hand. |
| Taps vs. swipes | Every finger reaches the game instantly. A finger that moves mostly sideways is turned into the card-drag finger, and the game gets a cancel for it. Drag-heavy games limit where swipes can start: in Finger Paint, from the edge strips with chevrons; in Spinning Wheel, outside the wheel. |
| Status bar hidden | `prefersStatusBarHidden = true` + `UIStatusBarHidden` in Info.plist + `.statusBarHidden(true)` |
| Defer edge gestures | `preferredScreenEdgesDeferringSystemGestures = .all` + `prefersHomeIndicatorAutoHidden = true` + `.defersSystemGestures(on: .all)` |
| Portrait lock | Info.plist + `supportedInterfaceOrientations` + app delegate mask |
| Parental gate | Faint lock icon in the top corner. A plain tap does nothing. Holding it for 3 s fills a ring, then a 2-digit addition problem appears with a shake on a wrong answer. |
| Guided Access onboarding | Shown once on first launch, always available in Parent Settings, with a live on/off status. |
| No text, links or ads in gameplay | The gameplay screen has none. Text exists only behind the parental gate. |

## Building without a Mac (GitHub Actions)

1. Create a new **private** GitHub repo and push this folder to `main`.
2. The **iOS** workflow runs automatically on GitHub's macOS 26 runners with the latest Xcode 26. It generates the project with XcodeGen and builds for the simulator. A green tick means the app compiles.

### Upload to TestFlight

One-time setup:

1. **App Store Connect → Users and Access → Integrations → App Store Connect API → Team Keys**: create a key with the **Admin** role, download the `.p8` file once, and note the Key ID and Issuer ID.
2. **developer.apple.com → Membership**: copy your **Team ID**.
3. **App Store Connect → Apps → +**: create the app record, choosing a bundle ID such as `com.yourname.poopmachine`. The first archive registers the bundle ID automatically if it doesn't exist yet. You can create the app record afterwards and run again.
4. In the GitHub repo, go to **Settings → Secrets and variables → Actions** and add:
   - Secrets: `ASC_KEY_ID`, `ASC_ISSUER_ID`, `APPLE_TEAM_ID`, and `ASC_KEY_P8` (paste the full text of the .p8 file)
   - Variable: `BUNDLE_ID` = your bundle ID

Then go to **Actions → iOS → Run workflow**, tick **Upload to TestFlight**, and run it. The build number is the workflow run number, so each upload is unique. Signing is handled automatically through the API key.

## App Store notes

- If you list it in the **Kids category**, Apple requires no third-party analytics or ads and a parental gate before any links, purchases or settings. This app already meets that (it has no network code at all). In App Store Connect, the privacy label is "Data Not Collected".
- Apple's upload rules change over time: from April 2027, uploads must be built with the iOS 27 SDK (Xcode 27). Bump `xcode-version` in the workflow if `latest-stable` ever lags.

## Games (21)

| Kind | Games |
|---|---|
| Sensory | Bubble Pop, Piano/Xylophone (flying notes), Peekaboo (sneaky peeks), Finger Paint, Balloon, Bouncy Band soundboard, Shape Catcher, Spinning Wheel |
| Physics & action | Fireworks, Flush the Toilet, Feed the Monster, Jelly Friends, Kaleidoscope, Bath Time, Space Zoom (counting), Dino Stomp (spelling), Chain Reaction Pop (letters & numbers) |
| Learning | ABC (A–Z, "A is for Apple"), Counting 1–10, Colors & Shapes quiz, Animal Safari (learn + quiz) |

Every card also has the "juice" layer: in-key notes wherever a finger lands, particle bursts and trails,
comic words spoken in a silly voice, 3-finger "Whoa!", party mode for fast tapping, background music,
and floating balloon buddies.

## Pricing: OOPSY Premium (subscriptions, owner-approved 6 Dec 2026)

- A$38.99 every 3 months (default, Best Value, 3-day free trial for eligible new subscribers) and A$6.99 weekly (no trial).
  No game is free; there is no free demo. Product IDs are created by the owner in App Store Connect and pasted into
  `PoopMachine/Wonderverse/Premium/SubscriptionConfig.swift` (see `docs/SUBSCRIPTIONS.md`); until then the paywall says
  plans are unavailable.
- Families who bought the earlier one-time unlock (`com.deepaul.poopmachine.fullunlock`) keep every game; the old
  free 7-day trial product (`.trial7`) is honoured only until it ends. Neither is sold any more.
- Plans are bought only from the paywall behind the grown-ups gate. Code: `PoopMachine/Support/Store.swift`,
  `PoopMachine/Wonderverse/Premium/` (StoreKit 2).

## Extending

- **New template:** subclass `MiniGame`, override `layout/update/draw/touch*`, add a case to `GameTemplate`, and add it to `ProceduralGameEngine.makeGame`.
- **New characters:** add a `CharacterTheme` and map emoji to sounds in `ProceduralGameEngine.voice(for:)`.
- **Real recorded sounds:** load `.caf` files into `AVAudioPCMBuffer`s in `SoundEngine.buffer(for:)` instead of calling `Synth`.
