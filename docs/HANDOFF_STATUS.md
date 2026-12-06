# OOPSY shared handoff and status (Claude ⇄ ChatGPT)

Private repo `deepaul781-svg/poop-machine`. **Integration branch: `premium/wonderverse`** (Claude owns native integration).
ChatGPT delivers assets on its own branches. Claude cherry-picks them and never regenerates or overwrites delivered files.
All commits use `[skip ci]`. No hosted build until integration is complete, then **one** `oopsy-native-verification` run
(started by the owner/user in Codemagic). Nothing goes to Apple without the owner's explicit approval.

## Who does what
| Owner | Work |
|---|---|
| Claude | Native integration on `premium/wonderverse`: mascot rig, FUN/LEARN worlds, audio routing (VoiceLibrary, FeedbackVoice, SampleFX), ingest of delivered batches, checks and tests, release gate |
| ChatGPT | Asset preparation and the remaining recorded audio, on `chatgpt/*` branches with a manifest (key, text, voice ID, sha256, licence) |
| Owner | Art approval, the two subscription IDs (none exist yet: App Store Connect has 0 subscription groups), starting the single native verification, and any Apple submission |

## Integrated so far (on `premium/wonderverse`)
| What | Commit | Source |
|---|---|---|
| Voice batch 1: 26 letter names, 10 fruit, 9 invitations | 95d4f02 | `chatgpt/elevenlabs-voice-batch-1` @ 216f16f |
| Voice batch 2: numbers 0–20, colours, 8 shapes | 326d4ce | @ c42c8b7 |
| Voice batch 3: 38 words, 3 retries (Kiwi, Bunny not installed: no matching key) | e8e1167 | @ 254a28d |
| Batch 4: 22 Oopsy praise/reactions + 21 effects | a396e5d | @ 5ee9c0e |
| Batch 5: 48 Oopsy invitations (57/89 games) | 5b74daa | @ 3d242c2 |
| FeedbackVoice (28 win/try-again phrases, wired to real events) | 8eb7317 | Claude |
| CC0 placement effect | d2a9c67 | `chatgpt/cc0-audio-sourcing` @ c608342 |
| PR #1 voice lookup + mutual exclusion (6 commits) | c9a274f..f874d97 | `chatgpt/voice-lookup-hardening` @ e6d1bdb |
| Voice batch 6: 31 teacher invitations + 25 Oopsy feedback, verified offline (3 held) | 4df8932 | ZIP from ChatGPT (59 MP3s, staged in `audio/review/oopsy-elevenlabs-batch-6/`) |
| 3D mascot rig + premium FUN/LEARN worlds | 64aa37b | Claude |

Live now: **251 voice recordings, 21 ElevenLabs effects, 1 CC0 effect, 37 original clips** (310 of the 500 cap; plan 495).

### Batch 6 acceptance (6 Dec 2026 17:25)
The keys were mapped from download order, so I checked them independently and offline. The full report is in `audio/review/oopsy-elevenlabs-batch-6/verification.json`.
- **Method:** a speech recogniser (pocketsphinx, using its bundled English model) checked each clip against the closed list of 59 phrases; Oopsy clips were re-checked at three pitch shifts. I also checked duration per syllable, and compared each clip's voice fingerprint and pitch with accepted Emily and Oopsy clips.
- **Results:**
  - **Content:** 57/59 phrases confirmed and 0 mismatches.
  - **Duration:** 0 outliers.
  - **Voice:** teacher clips sound like Emily and mascot clips like Oopsy, with one uncertain.
- **Accepted and live (56):** 31 teacher route invitations and 25 Oopsy feedback phrases.
- **Held (3), on device speech until someone listens:**
  - `feedback.correct.2` "Woohoo! You got it right!" and `feedback.retry.0` "Oopsy daisy! Let's try another one!": the recogniser could not confirm the words.
  - `route.shadowTheatre.invite`: the voice is uncertain (Emily-range fingerprint at the edge, Oopsy-like 320 Hz pitch). It's not a release game.
  - Once a person confirms by listening, Claude ingests them as they are, or ChatGPT regenerates them with the same keys.
- **Oopsy expression sheet:** saved as concept reference only, at `art/review/oopsy/reference/OOPSY-mascot-expression-reference.png`. It's not bundled and not approved art.

## First release: exactly 25 games (owner, 6 Dec 2026 17:10)
- **The list:** `PoopMachine/Wonderverse/ReleaseScope.swift` holds 15 LEARN + 10 FUN, enforced in Release builds. A game outside the list is never shown, suggested, navigated to, or opened by a direct link.
- **No hidden switch:** the developer switch and the old feed compile only into DEBUG builds. Adding a game means editing the list and shipping an app update through review.
- **Source:** all 89 games stay in the code.
- **Checks:** `scripts/check_release_scope.py`, which runs inside `rc_preflight`, so both Codemagic workflows run it. Tests: `ReleaseScopeTests` and the catalogue UI tests. Commit c92e6d0.
- **Flagged mappings:**
  - "Counting Adventure" maps to `counting` ("Counting Fun"). The premium `numberIsland` ("Number Adventure Island") is not in the release.
  - Shape Catcher moved from FUN to LEARN, per the owner's list.
- **What children see:**
  - App Store build: until the owner approves art, only the 7 original LEARN games. The 18 premium release games are still marked in development.
  - Internal TestFlight (`OOPSY_INTERNAL`): all 25, because every release premium game has its assets bundled.
- **Not done yet:** keeping unfinished content out of the distribution build. Art used only by the other 64 games is still bundled. Removing it is the next packaging step, a project.yml exclude list generated from `AssetManifest`. It would also remove that art from DEBUG builds, so it needs a decision first.

### Per-game status (honest: nothing below has been compiled or played since 436f8ba)
| Game | World | Kit | Invitation voice | Art | Status / next |
|---|---|---|---|---|---|
| `alphabetVillage` | LEARN | own engine | recorded | candidate PNG (approval pending) | flagship 3: bespoke village exists (houses, letter rooms); recorded letter names live; next: 3D letter blocks + door clips |
| `phonicsExpress` | LEARN | playground | device (teacher batch pending) | candidate PNG (approval pending) | functional; Reduce Motion now fades the departing train instead of racing it across the screen; bespoke pass after the flagships |
| `counting` | LEARN | **premium scene** (same route) | recorded | original vector cartoons + drawn basket (count_* art optional, internal/DEBUG only) | flagship 5 rebuilt (code only, not compiled): drag or tap each object into the basket, recorded number once per new object, no double counting, last number + cheer, Start again / Count with me buttons and VoiceOver actions, Reduce Motion, 15 window shapes covered. Reversible via `CountingAdventure.replacesClassic`; classic CountingGame kept unchanged |
| `colorsShapes` | LEARN | original learning | device (teacher batch pending) | original vector drawing (no image art) | functional; shared systems + bespoke pass after the flagships |
| `colorSort` | LEARN | original learning | device (teacher batch pending) | original vector drawing (no image art) | functional; shared systems + bespoke pass after the flagships |
| `shapeCatcher` | LEARN | own engine | recorded | original vector drawing (no image art) | functional; shared systems + bespoke pass after the flagships |
| `animalSafari` | LEARN | own engine | recorded | original vector drawing (no image art) | functional; shared systems + bespoke pass after the flagships |
| `bodyParts` | LEARN | original learning | device (teacher batch pending) | original vector drawing (no image art) | functional; shared systems + bespoke pass after the flagships |
| `feelings` | LEARN | original learning | device (teacher batch pending) | original vector drawing (no image art) | functional; shared systems + bespoke pass after the flagships |
| `patternRailway` | LEARN | playground | device (teacher batch pending) | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `littleSupermarket` | LEARN | playground | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `weatherScientist` | LEARN | choice | device (teacher batch pending) | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `oceanLab` | LEARN | choice | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `aroundTheWorld` | LEARN | choice | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `roadSafetyTown` | LEARN | choice | device (teacher batch pending) | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `ultimatePoopMachine` | FUN | **bespoke** | recorded | candidate PNG; upm_* 3D set drops in by name | flagship 1, **rebuilt (code only, not compiled)**: drag food into the hopper (chomp + wobble), turn the crank with a finger or tap (gears, tummy lights), a poop plops out, drag it to the toilet (swirl, flush), 3 flushes per round, new machine skin each round, VoiceOver actions, Reduce Motion; 8 new lines to record (batch B6) |
| `carWash` | FUN | own engine | recorded | candidate PNG (approval pending) | flagship 2: bespoke scene (soap/brush/water/dry/polish/paint, dirt grid, foam, drips, shine sweep, per-wheel cheers); now real water-splash accents, soap scrub, polish-squeak effect (synth fallback), 3D drop art hook `carwash_drop`; next: mud splats, brush spin clip |
| `dinoNursery` | FUN | playground | recorded | candidate PNG (approval pending) | flagship 4: **fixed** eggs hatching into emoji stand-ins (now the bundled baby longneck / T-rex / triceratops art); three different-looking eggs; cracked-shell stage; baby roar before "Hello"; munch effect and eat squish; bath splash + bubbles; clip hooks `baby_<kind>_happy/_eat`; **VoiceOver actions** (Tap an egg, Feed a baby, Bath time, Bounce the ball) and a progress summary, via the new shared `Playground.place(_:into:)` (code only, not compiled) |
| `iceCreamFactory` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `surpriseEggKingdom` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `animalSpa` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `kineticSand` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `paintStudio` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `musicalWaterPark` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `littleBakery` | FUN | playground | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |

### Ultimate Poop Machine short-window fix (ChatGPT source QA of fcf440c, reproduced and fixed)
- **Cause:** in short landscape windows the hopper sat above the highest point a dragged food can reach. The playground's physics top is H/2 − 90, and a food's radius is 0.42 × 0.12 × min(W, H).
- **Fix** (`PoopMachineGame.layout`): in short windows only, the machine moves down until the whole hopper is reachable. It shrinks only if it would otherwise go through the floor.
  - Portrait iPhone and iPad portrait, and 1366×1024: unchanged.
  - 1024×768: the machine moves down 3.6 pt.
  - Food, crank and toilet stay inside the play area.
- **Not changed:** the crank's touch end/cancel routing. The finished touch is also handed to the base scene, but the base scene never owned it, so that's a no-op. No shared engine change.

| Window | Hopper reachable before | After |
|---|---|---|
| 667×375 (iPhone landscape) | 20.25 of 66.15 pt (30.6%) | 66.15 of 66.15 pt (100%) |
| 932×430 | 36.42 of 75.85 pt (48.0%) | 75.85 of 75.85 pt (100%) |
| 568×320 | 4.08 of 56.45 pt (7.2%) | 56.45 of 56.45 pt (100%) |
| 480×300 (small window) | 0 of 52.92 pt (0%) | 52.92 of 52.92 pt (100%) |
| Portrait iPhone / iPad | 100% | 100%, same positions |

The new checks hold the layout to these numbers:
- **Tests:** `PoopMachineGameTests.testHopperIsPhysicallyReachableInEveryWindow` and `testTallWindowsKeepTheirLayout`.
- **Portable check:** `scripts/check_ultimatePoopMachine.py` simulates the geometry and is tied to the playground's real bounds. It fails on the fcf440c source and passes on the fix.

## Flagships first (owner, 17:16): Ultimate Poop Machine, Car Wash, Alphabet Village, Dinosaur Nursery, Counting Adventure
The shared systems are built once and reused by the other 20:

| System | Status |
|---|---|
| Ordered voice and feedback routing | done (`FeedbackVoice`, `Phonics.play`, `VoiceLibrary`) |
| Game-specific effects with synthesised fallbacks | done (`SampleFX`) |
| Mascot rig | done (`MascotStates.swift`) |
| Pre-rendered 3D clip player | done today: `ArtLoader.frames` and `ArtLoader.play` play `<clip>_00…_NN` at 12 fps, show only the first frame under Reduce Motion, and fall back when a clip is missing |
| Egg stages (cracked shell on the last tap, sparkles) | done today, in the shared playground |
| Drag/drop snap sound | done |
| Tactile drag (squash, stretch and tilt while dragging) | done (d08535e): pick-up pop, drag lean, landing squash; animals straighten up; plain scaling under Reduce Motion |
| Water/bubble particles using the new textures | next |

Exact flagship asset specs are in **`art/handoff/flagship_assets.csv`** (path, pixels, format, animation clip frames, purpose; audio keys and prompts):
- **Format:** pre-rendered 3D renders delivered as transparent PNGs, plus PNG frame sequences for animation, because the app is SpriteKit and has no 3D model runtime.
- **Matching rule:** each clip uses the same canvas and anchor as its still image.
- **Approval:** everything goes to `art/review/flagships/` first, for owner approval.

## 3D mascot and worlds (owner YES, 6 Dec 2026 17:02)
- **Mascot rig** (`PoopMachine/Wonderverse/Premium/MascotStates.swift`): 14 states. `bounce` and `tapped` are new, both with squash and stretch.
  - Idle: breathing, sway, a hop every 6.5 s, natural single and double blinks.
  - Every state change eases the pose and cross-fades the frame over 0.25 s.
  - `OopsyCharacter` is the tappable Oopsy. Each tap gives a different move, with a sound effect only, never a voice. VoiceOver reads it as a button. Under Reduce Motion it stays still.
- **Worlds** (`PoopMachine/Wonderverse/Library/LibraryView.swift`). Each world keeps its approved backdrop, `PoopMachine/Art/Home/library_fun.jpg` or `library_learn.jpg`. On top:
  - its own enamel plaque, home button and world switch: FUN in coral and magenta, LEARN in violet;
  - its own floating 3D toys around the covers: FUN has hearts, stars and balloons; LEARN has A B C 1 2 blocks and shapes;
  - Oopsy, who waves on arrival, bounces when a game is picked and ponders on a locked cover. Locked covers never show a purchase prompt.
- **Preserved:**
  - all 89 games and their routes, and every audio route;
  - the grown-up gate and the unlock pill;
  - the approved Home, which stays the default;
  - the VoiceOver labels Home and "Go to …", plus Dynamic Type.
- **Checks:** `python3 scripts/check_worlds.py`, plus `MascotRigTests` and `MascotStateTests`.

## Assets in use (exact paths)
| Path | Status |
|---|---|
| `PoopMachine/Art/Onboarding/onb_oopsy_peek{,_blink,_wave,_giggle,_book,_shoe}.png` (1200×1320 RGBA, bottom-centre anchor) | **Candidate**: owner art approval pending (`release/gates.json` → `premium_and_oopsy_art_approved`) |
| `PoopMachine/Art/Onboarding/onb_oopsy_reference_front{,_blink}.png` (1254×1254 RGBA) | Candidate, same gate |
| `PoopMachine/Art/Home/library_fun.jpg`, `library_learn.jpg` (1024×1536) | Approved library plates (unchanged) |
| `PoopMachine/Art/Oopsy/oopsy_home_plate.jpg`, `oopsy_doorway_*.png`, `oopsy_library_*_bg.jpg` | Developer-only Oopsy home preview (unchanged) |
| `PoopMachine/Audio/VoiceLibrary/*.m4a`, `PoopMachine/Audio/OopsyEffects/*.wav` | Delivered and ingested (provenance in `voice_manifest.json` and `release/effects_provenance.json`) |

## Needed from ChatGPT (in priority order)
> **UPM audio ingested (6 Dec 19:3x, source `audio/review/upm` @ 73facdb):**
> - **8 Oopsy lines:** words confirmed by recognition against all 143 mascot phrases (8/8); voice confirmed by a calibrated fingerprint (92% leave-one-out) and pitch. "Welcome" was the closest call: margin 0.67, nearest to the same-session clips, 333 Hz.
> - **3 effects:** checked by level, onset and spectrogram, then peak-normalised to -8 dBFS.
>   - Plop: a single thump.
>   - Gear churn: soft ratchet clicks.
>   - Chomp: six bites rather than one. It's accepted and capped to one play per second; a single-bite regeneration would be nicer but is optional.
> - Bundle: 321 of 500. The 3 held batch-6 clips stay held.
> **Next job, paste-ready:** `docs/CHATGPT_NEXT.md` (Ultimate Poop Machine audio, then its art, then the other flagships).
0. **Ultimate Poop Machine first** (it's rebuilt and waiting for its own assets). Everything goes in `art/review/flagships/ultimatePoopMachine/`:
   - **Art:** the `upm_*` rows of `art/handoff/flagship_assets.csv`. The code already loads these exact names and falls back to today's art when one is missing:
     - `upm_bg.jpg`
     - `upm_machine_body.png`
     - `upm_machine_wobble_00..11.png`
     - `upm_gear_big.png`, `upm_gear_small.png`
     - `upm_crank.png`
     - `upm_poop_0..3.png`, `upm_poop_plop_00..07.png`
     - `upm_toilet.png`, `upm_toilet_swirl_00..11.png`
   - **Effects:** `oopsy_fx_machine_chomp`, `oopsy_fx_gear_churn`, `oopsy_fx_plop_squish`. Their prompts are in `art/handoff/effects_batch_30.csv`.
   - **Voice:** 8 Oopsy lines, rows `B6` in `art/handoff/launch_recording_plan.csv`, with exact text and filenames.
   - **Held clips:** listen to the 3 held batch-6 clips (above) and confirm or regenerate them.
0b. **Flagship assets** (`art/handoff/flagship_assets.csv`): Ultimate Poop Machine first (machine body and wobble, hopper chomp, gears, crank, 4 friendly poops and plop clip, toilet and swirl, flush handle, room), then Car Wash (mud splats, brush spin, particles, arch), Dinosaur Nursery (3 eggs and wobble, baby happy/eat clips, nest, tub), Alphabet Village (26 letter blocks, door-open clip), Counting Adventure (numerals 0–10, basket, meadow).
   Also 7 new effects: machine_chomp, gear_churn, plop_squish, water_spray, dryer_whoosh, polish_squeak, munch. They fit within the cap (484 → 491 of 500).
   Deliver to `art/review/flagships/<game>/` with a manifest giving each file's sha256 and source. The art waits for owner approval before Claude bundles it.
1. **Next audio batch** (already generated): 32 teacher invitations in `teacher/` and 27 feedback phrases in `mascot/`.
   Name each file `oopsy_vo_<key with . → _>` (exact keys: `art/handoff/launch_recording_plan.csv`, `art/handoff/feedback_phrases.csv`), with a manifest.
2. **Optional mascot frames.** Without these, the rig reuses the six peek frames. Each must be transparent PNG, 1200×1320, with the same scale, framing and bottom-centre anchor as `onb_oopsy_peek.png`. Each goes to `art/review/oopsy/source/` for owner approval before it's bundled.
   - `onb_oopsy_peek_cheer.png`: arms up, celebrating, for `celebrate` and `clap`.
   - `onb_oopsy_peek_squish.png`: a happy squint, for `tapped`.
   - `onb_oopsy_peek_think.png`: finger on chin, for `thinking`. It would replace the book frame on locked covers.
   - `onb_oopsy_peek_hop.png`: mid-air, arms out, for `bounce` and `jump`.
3. **Optional effects** (their prompts are in `art/handoff/effects_batch_30.csv`): moo, oink, baa, ribbit, cluck, neigh, egg_tap, treasure_chest, heartbeat.

## Ready for the single native verification (6 Dec 2026)
- **What to run:** the latest commit on branch `premium/wonderverse`, workflow `oopsy-native-verification`. It's build-only: compile, unit and StoreKit fixture tests, UI tests on iPhone and iPad. There's no signing and no upload.
- **Already checked offline:** all the portable checks and the RC preflight (27 pass) succeed.
  - New guard `scripts/check_swift_static.py` stands in for a compiler where it can. It parses all 325 Swift files (tree-sitter-swift), resolves every `ProjectType.member` reference, and checks argument labels on 1,662 static and `.shared` calls.
  - It found and fixed 2 first-build failures:
    - `ReleaseScopeTests` called `LearningProfile.visibleEntries()`, but the function is `Recommender.visibleEntries()`.
    - `FirstWordsScene` had an ambiguous bare `open(…)` after `;`, now `self.open(…)`.
  - A sweep of the tests against the 25-game scope fixed 3 more stale expectations that would have failed in the run:
    - `PremiumReleaseUITests` deep-linked the locked screen through `abc` (now out of scope). It uses `counting` instead.
    - `WonderverseUITests` expected ABC, Bubble Pop and Flush in the child libraries. They now expect Counting in LEARN and no out-of-scope or unapproved game in FUN.
    - `CatalogAndAssetTests`' rule that an original stays until its replacement is ready now applies only to release games (`traceLetters` is outside the 25).
  - `check_release_scope.py` now also requires every release game's scene, or its kit, to offer VoiceOver actions and honour Reduce Motion. The two gaps it found, Dinosaur Nursery and Phonics Express, are fixed. New unit test: `PlaygroundPlaceTests`.
  - The 6 classic release games (Colours & Shapes, Colour Sort, Shape Catcher, Animal Safari, Body Parts, Feelings) were invisible to VoiceOver. Their touch canvas now allows direct interaction, so VoiceOver passes touches to the game (guarded in `check_release_scope.py`).
  - Shared bursts: under Reduce Motion every burst is capped at 4 slow, non-spinning particles (all 71 call sites, one rule). `count: 0` now really means no burst; it used to still emit one particle per colour. New unit test: `BurstBudgetTests`.
  - New offline candidate-art preflight `scripts/check_flagship_candidates.py` (UPM first). It checks size, format and mode, the 24 px clear margin, anchors, whole numbered clips, manifest SHA-256, duplicate and unknown names, and that nothing replaces an approved file. Missing assets are listed by exact name and don't fail; only wrong supplied files fail. It approves nothing and isn't part of any gate. Tests use synthetic fixtures only (`test_flagship_candidates.py`, in `check_logic`).
  - UPM optional pieces are wired (exact names, fallback = today's scene). None are needed for play, and they aren't in the art manifest's required list.
    - `upm_hopper_lid`: visual only. It fills the top band of the hopper drop zone, hinged at its bottom-left, and chomps when food is eaten.
    - `upm_hopper_chomp_00..07`: plays only when all 8 frames are bundled. A partial clip is never played; a procedural lid chomp plays instead.
    - `upm_flush_handle`: on the toilet's upper right. A tap flushes a waiting poop (the same as the VoiceOver action) and never takes a touch that starts on food or a poop. It pulls on every flush.
    - Reduce Motion: lid and handle stay still.
    - Geometry is checked in 16 windows, including short landscape and Duo-like shapes: the lid never enters the top bar (its opening shrinks to 0.21–0.26 rad in short windows), the handle target is at least 44 pt, and it never overlaps the crank, hopper, chute or food spawns.
  - It still can't type-check: a real compile is the only proof. That's not a compile: this branch hasn't been compiled since 436f8ba.
- **Starting it:** Claude couldn't start it from here, because a permissions check refused the browser access. The owner or user starts it once in Codemagic: Apps → this app → Start new build → branch `premium/wonderverse` → workflow `oopsy-native-verification`.
- **Result:** the run writes `release/verification.json` and diagnostics. Send the build log or artifacts and Claude fixes whatever fails, in one pass.
- **Still separate:** the internal TestFlight workflow stays blocked by the release gate until verification passes and the owner's art and subscription decisions are recorded.

## Owner-only blockers
- **Art approval:** Oopsy and onboarding cutouts, and the 63 premium games' art (`art/handoff/final_choices/final_choices.csv`). Alternatively, a written decision that candidate art is allowed for INTERNAL TestFlight only.
- **Subscriptions:** create both subscriptions in App Store Connect (none exist yet) and send their exact IDs. Alternatively, a written decision to use the sandbox tester unlock for internal builds. Claude does not invent IDs.
- **Native verification:** start the single `oopsy-native-verification` run once the next audio batch is integrated. No native compile of this branch has happened since 436f8ba, so no TestFlight or compile success is claimed.
- **Privacy policy URL:** needed for public release only.
