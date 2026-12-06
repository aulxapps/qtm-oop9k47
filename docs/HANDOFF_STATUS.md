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
| 3D mascot rig + premium FUN/LEARN worlds | 64aa37b | Claude |

Live now: **195 voice recordings, 21 ElevenLabs effects, 1 CC0 effect, 37 original clips** (254 of the 500 cap; plan 484).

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
| `alphabetVillage` | LEARN | own engine | device (teacher batch pending) | candidate PNG (approval pending) | flagship 3: bespoke village exists (houses, letter rooms); recorded letter names live; next: 3D letter blocks + door clips |
| `phonicsExpress` | LEARN | playground | device (teacher batch pending) | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `counting` | LEARN | original learning | device (teacher batch pending) | original vector drawing (no image art) | flagship 5 ("Counting Adventure"): original vector game + recorded numbers; next: premium rebuild on shared drag/drop |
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
| `ultimatePoopMachine` | FUN | steps | recorded | candidate PNG (approval pending) | flagship 1: bespoke rebuild next (feed → crank → plop → flush, physics); today: generic make-it template |
| `carWash` | FUN | own engine | recorded | candidate PNG (approval pending) | flagship 2: bespoke scene exists (soap/brush/water/dry/polish/paint, dirt mask); next: particles + new mud/brush art |
| `dinoNursery` | FUN | playground | recorded | candidate PNG (approval pending) | flagship 4: hatch roar + cracked-egg stage added today; next: distinct eggs, baby clips, munch |
| `iceCreamFactory` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `surpriseEggKingdom` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `animalSpa` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `kineticSand` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `paintStudio` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `musicalWaterPark` | FUN | steps | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |
| `littleBakery` | FUN | playground | recorded | candidate PNG (approval pending) | functional; shared systems + bespoke pass after the flagships |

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
| Tactile drag (squash, stretch and tilt while dragging) | next: it has to cooperate with the playground's per-frame motion system |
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
0. **Flagship assets** (`art/handoff/flagship_assets.csv`): Ultimate Poop Machine first (machine body and wobble, hopper chomp, gears, crank, 4 friendly poops and plop clip, toilet and swirl, flush handle, room), then Car Wash (mud splats, brush spin, particles, arch), Dinosaur Nursery (3 eggs and wobble, baby happy/eat clips, nest, tub), Alphabet Village (26 letter blocks, door-open clip), Counting Adventure (numerals 0–10, basket, meadow).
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

## Owner-only blockers
- **Art approval:** Oopsy and onboarding cutouts, and the 63 premium games' art (`art/handoff/final_choices/final_choices.csv`). Alternatively, a written decision that candidate art is allowed for INTERNAL TestFlight only.
- **Subscriptions:** create both subscriptions in App Store Connect (none exist yet) and send their exact IDs. Alternatively, a written decision to use the sandbox tester unlock for internal builds. Claude does not invent IDs.
- **Native verification:** start the single `oopsy-native-verification` run once the next audio batch is integrated. No native compile of this branch has happened since 436f8ba, so no TestFlight or compile success is claimed.
- **Privacy policy URL:** needed for public release only.
