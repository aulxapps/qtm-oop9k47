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
| 3D mascot rig + premium FUN/LEARN worlds | see `git log -1 -- docs/HANDOFF_STATUS.md` | Claude |

Live now: **195 voice recordings, 21 ElevenLabs effects, 1 CC0 effect, 37 original clips** (254 of the 500 cap; plan 484).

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
