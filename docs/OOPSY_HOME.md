# OOPSY — Oops! I’m Learning!: the Oopsy home

This follows Deep's owner direction of 5 Dec 2026:
- **Name:** OOPSY — Oops! I’m Learning! (renamed 5 Dec 2026 from “Oopsy’s Fun & Learning World”; app icon label “OOPSY”)
- **Mascot:** Oopsy
- **Tagline:** “Oops! I’m Learning!”
- **Signature line:** “Oopsy! Let’s try again!”

Everything here is **developer-only and pending Deep's review**.
- The approved home stays the default.
- No game, approval, stable ID, price or purchase identifier changed.
- The bundle display name, bundle IDs, App Store name and release settings are unchanged. Renaming the shipped app is a separate step for Deep, together with App Store Connect.

**Turn it on:** `-devGames YES -devOopsyHome YES` (with `-skipWelcome YES` for quick checks).

## Owner decision (11 Dec 2026): the Oopsy home is the home

- The Oopsy home is the home every child sees. The old playroom home ("Poop Machine" title, Plop on a cloud) stays in the source for developers only: `-devGames YES -devClassicHome YES`.
- The 14 unapproved preview sounds stay developer-only behind their own switch: `-devGames YES -devOopsyHome YES` (`OopsyBrand.showsDevPreview`).
- The libraries use `oopsy_library_fun_bg` / `oopsy_library_learning_bg` behind the covers, matching the doors.

### iPhone and iPad redesign: asset names and hit-box contract

**Approved original (image-to-image reference):** `PoopMachine/Art/Oopsy/oopsy_home_plate.jpg`, 1254 × 1254. The kept original is `art/review/oopsy/source/oopsy_home_plate.png`. The garden without doors or Oopsy is `PoopMachine/Art/Oopsy/oopsy_home_bg.jpg`, 1536 × 1536.

**Target assets.** Bundle them in `PoopMachine/Art/Oopsy/`. Without them the approved square plate is used everywhere.

| Asset | Pixels | Used for | Must always stay visible (`keep`, art pixels) |
|---|---|---|---|
| `oopsy_home_portrait.png` | 1024 × 1536 | Every portrait window. iPhone shows it whole in width, with sky above and lawn below; iPad fills the screen. | x 130–895, y 255–1150 (Grown-ups button to Settings button, wordmark to door bottoms) |
| `oopsy_home_landscape.png` | 1536 × 1024 | Every landscape window. iPhone shows it whole in height, with garden at the sides; iPad fills the screen. | x 270–1265, y 40–835 (wordmark to door bottoms) |

**Review candidates (11 Dec 2026).** ChatGPT made both from the approved plate. They are staged in `art/review/oopsy/candidates/` with hashes in `provenance.json`. They are **not bundled**, so the app still shows the approved plate.

The hit boxes in `OopsyHomeComposition` are measured on these files (`measured: true`). The brief's 62 % and 66 % crop would have cut through the corner buttons (portrait) and the wordmark (landscape). Instead, `keep` is widened to cover them, and the adaptive layout fills the leftover space with soft matching scenery. Nothing important is cropped.

To use a candidate, copy it unchanged into `PoopMachine/Art/Oopsy/`. To go back, delete the copy.

**Choosing a picture.** The window's own shape decides: height ≥ width means portrait, otherwise landscape. Device type is never used. If a picture is missing, the approved plate is used instead.

**Placement.** One rule applies to every window (`OopsyPlateLayout.compute`):
1. The `keep` region is always wholly inside the safe area. That clears the status bar, Dynamic Island, notch, home indicator and the iPhone Duo hinge side.
2. Within that limit, the picture is as large as possible, up to filling the window. The scenery outside `keep` may be cropped.
3. Where it cannot fill the window, the garden shows around it: sky above, lawn below and garden at the sides. Only the picture's inner edges fade into it, over 7 % of its shorter side.

**Hit boxes.** All values are in the art's own pixels (top-left origin) in `OopsyHomeComposition`, and are mapped to points with `L.rect` and `L.point`:
- the FUN and LEARNING door leaves (touch area; the leaf that swings open is cut from exactly this rectangle);
- the glowing rims;
- the play-button centres and radius (each must lie inside its door);
- the Grown-ups and Settings centres and radius (touch area at least 48 pt, kept inside both the picture and the safe area);
- Oopsy's rectangle (must not overlap a door);
- up to 8 star points in open sky.

If the pictures are replaced, re-measure every value on the new art and run `scripts/check_oopsy.py`.

**Checks.**
- `scripts/check_oopsy.py` mirrors the layout on all 14 window shapes. Each redesign is checked only in its own orientation; the plate is checked everywhere.
- It checks that key content stays inside the safe area, that doors are at least 88 pt wide, and that corner touch areas are at least 48 pt and cover their painted buttons.
- It checks that the plate's fit is unchanged.
- `PoopMachineTests/OopsyHomeTests.swift` holds the same contract as unit tests (12 windows, including iPhone Duo in both orientations).

## Owner correction (5 Dec 2026): the full homepage plate

Deep's direction is to make the home **exactly like the reference**. The Oopsy home now shows the owner's full square
scene (`oopsy_home_plate`) at rest, fitted whole inside the safe area: never stretched or cropped. Around it the matching
garden continues, softly blurred.

On top of the painted scene:
- **Doors:** transparent arch-shaped touch areas lie exactly over the painted doors, measured on the 1254 px plate and checked on 14 windows. Door touch areas are 89–288 pt wide.
- **Oopsy:** a transparent touch area over the painted mascot.
- **Corner buttons:** transparent 3-second-hold areas over the painted Grown-ups and Settings buttons, at least 48 pt and kept inside the plate. They lead to the existing parental gate.
- **Glow:** the gold and cyan door rims and the play-button halos breathe gently, one slow cycle every 4.8 s, never flashing.
- **Stars:** eight small stars twinkle and drift slowly, 3–5 s each.
- **Reduce Motion:** the glow and stars hold still.

**Door entrance**
- The leaf that swings open is cut from the plate itself, so the door that moves is pixel-identical to the scene at rest.
- Behind it the arch-shaped `oopsy_doorway_fun` or `oopsy_doorway_learning` is revealed.
- The same 1.4 s hinge-and-forward camera, welcome and libraries follow as before.

**Libraries:** in the preview, the libraries use `oopsy_library_*_bg` with a soft wash so covers stay readable.

**Still pending:** all of this, plus the earlier drawn stand-in (`OopsyDrawnHome`), shows only if the plate is missing. Everything is developer-only and pending Deep's approval.

## What is built

Code is in `PoopMachine/Wonderverse/Oopsy/`.

**Home**
- A bright garden with Oopsy peeking between two big arched doors:
  - the orange and gold **FUN** door (controller and play symbol) opens the existing FUN library;
  - the blue **LEARNING** door (book, “ABC 123” and play symbol) opens the existing LEARN library.
- **Corner buttons:** Grown-ups (top left) and Settings (top right). Each uses the existing 3-second hold and then the existing parental gate.

**Door entrance**
- **Hinge:** the tapped door's leaf swings open on its hinge over 0.6 s.
- **Camera:** after 0.45 s the view moves forward through the doorway (scale about the door's centre, easing in, 0.9 s), about **1.4 s** in total.
- **Reduce Motion:** a 0.35 s fade replaces the movement.
- **Double taps:** further taps are ignored while a door opens.
- **Welcome:** “Welcome to Oopsy’s Fun World!” or “Welcome to Oopsy’s Learning World!” is spoken, shown as a heading and announced to VoiceOver.
  - The heading never takes touches, so the library's back button works at once.
- **Library:** shows every accessible game in that world from the current catalogue. Games launch and return to their own library, and the library returns home, exactly as before.

**Personality, stage 1**
- Tapping Oopsy cycles harmless funny moments without repeating: giggle, dance, sneeze, tumble, shoe on his head, upside-down book.
- Kind “try again” and “thank you for helping” lines.
- Costumes earned by finishing learning games: after 3, 6, 10, 15 and 20 games. They are never sold or advertised.
- Original alphabet and counting song words.

**Motion and sound**
- All motion follows Reduce Motion: every reaction becomes a gentle hop.
- All sound follows the parent's switches (see Audio).

**Layout**
- Pure geometry (`OopsyHomeLayout`), mirrored by `scripts/check_oopsy.py` and proved on 14 window shapes: iPhone portrait and landscape, iPhone SE, iPad, Split View, Slide Over, Stage Manager, and iPhone Duo outer, inner and split.
- Doors are 118–340 pt wide and never sit under the corner buttons or title.

**Tests**
- `PoopMachineTests/OopsyHomeTests.swift` (unit).
- `PoopMachineUITests/OopsyHomeUITests.swift` (UI): each door leads into its library, and a second tap during the entrance is ignored.
- Native build and test are still pending: hosted runs cannot start on the account right now.

Until painted layers arrive, every layer below is drawn by the app as a stand-in. When a file with the exact name is bundled, the app uses it instead.

## Artwork layers for the animated entrance (exact specs)

**Common rules**
- PNG, sRGB.
- **RGBA with real transparency** for every layer except backgrounds. A flat-mint (`#8ED5A8`) version is also accepted, and the intake cuts it out.
- Soft 3D toy look and soft top-left light, matching the Oopsy reference.
- No text except the logo and the door words FUN and LEARNING.
- Each layer is a separate file, so the app can animate them independently.

| File | Size (px) | What it is | Notes for the animation |
|---|---|---|---|
| `oopsy_logo.png` | 1600×560 RGBA | Wordmark “Oopsy’s Fun & Learning World” with the tagline “Oops! I’m Learning!” below it, rounded friendly letters, purple and gold | Shown in the title band (aspect about 2.86:1); must read at 280 pt wide |
| `oopsy_home_bg.png` | 2732×2732 RGB | The bright 3D fantasy garden: sky, soft hills, flowers, a path leading to where the doors stand. No doors, no Oopsy, no text | Filled to every window. Keep the busy detail in the outer 20 %; the centre band (where the doors stand) calm and evenly lit |
| `oopsy_peek.png` | 1200×1320 RGBA | Oopsy peeking: head, shoulders and hands, looking at the child, smiling. Fluffy purple, big blue eyes, golden horns, amber aviator goggles on his forehead | Sits behind the doors in the gap between them. The bottom edge is cut flat (hidden by the door edges); hands may rest on the door edges |
| `oopsy_doorframe_fun.png`, `oopsy_doorframe_learning.png` | 1000×1450 RGBA | The fixed arched frame: stone or wood with gold trim, a round top (the arch radius is half the width), standing on a small step | The outer arch touches all four canvas edges. The doorway opening is inset 70 px at the sides and top; leave it opaque (the doorway layer covers it) |
| `oopsy_doorway_fun.png`, `oopsy_doorway_learning.png` | 1290×2070 RGB(A), arch-shaped | The world glimpsed through the open door. FUN: warm playground lights, balloons, confetti glow. LEARNING: a soft magical library, floating letters and numbers, a gentle blue-gold glow | Seen as the leaf swings open, then enlarged about 3.4× as the camera moves through, so it is drawn at 1.5× the opening size and must stay soft and calm when enlarged |
| `oopsy_doorleaf_fun.png` | 860×1380 RGBA, arch-shaped | Orange and gold door leaf: a big game controller and play symbol, the word FUN, a round golden handle on the right | Hinged on its **left** edge (it swings open towards the left). Keep the hinge side plain for 40 px |
| `oopsy_doorleaf_learning.png` | 860×1380 RGBA, arch-shaped | Soft sky-blue door leaf: an open book with “ABC” and “123” and a play symbol, the word LEARNING, a round golden handle on the left | Hinged on its **right** edge |
| `oopsy_library_fun_bg.png`, `oopsy_library_learning_bg.png` | 2048×2732 RGB | The inside of each world, behind the game tiles. FUN: a playful room beyond the door. LEARNING: a cosy magical library | Optional; it would replace the library backdrop **only in the Oopsy preview**. The approved `library_learn` and `library_fun` plates stay untouched. The middle 80 % holds tiles: keep it plain and light |

**For the personality stages** (each 1200×1320 RGBA, same canvas and scale as `oopsy_peek`, so they swap without jumping):
- `oopsy_peek_giggle`
- `oopsy_peek_sneeze`
- `oopsy_peek_shoe` (a shoe on his head)
- `oopsy_peek_book` (holding a book upside down)
- `oopsy_peek_wave`

**Costume overlays** (800×600 RGBA, sitting on his head between the horns):
- `oopsy_costume_star_cap`
- `oopsy_costume_rainbow_scarf` (900×500, at the neck)
- `oopsy_costume_explorer_hat`
- `oopsy_costume_music_bow`
- `oopsy_costume_space_helmet`

**Reference:** `art/review/oopsy/source/oopsy_reference_front.png` (pending owner approval; see its `PROVENANCE.md`). It is not bundled.

## Audio: manifest and playback plan

`audio/oopsy_audio_manifest.json` lists every cue, its category, file names, length, words and status. `OopsyAudio` plays them.

**Offline only**
- Bundled files only; no cloud voice and no network.
- No recordings of children.

**Approval gate**
- A file plays only if it is bundled **and** its name is in `OopsyAudioManifest.approved`. That set is **empty**: nothing is locked until Deep chooses.
- Until then, each cue falls back to the app's existing offline sounds:
  - boing and giggle for the FUN door;
  - sparkle and chime for the LEARNING door;
  - a giggle for Oopsy;
  - the device's own speech for spoken lines;
  - the jingle stays silent.

**Switches**
- The master sound switch, plus three independent switches: music (`musicEnabled`), voice (`voiceEnabled`) and sound effects (`sfxEnabled`, a new key that defaults to on).
- The parent toggle for sound effects is added when Deep approves.

**Playback**
- One voice line at a time (a new line stops the last), so narration never overlaps.
- Every cue plays at one gentle level, under the parent's volume.

**Clear teaching speech stays separate**
- Letter sounds, numbers and words keep using the clear `Phonics` voice, never a playful character voice.
- Playful reactions use the Oopsy cues.

**Languages:** files live in `Audio/Oopsy/<locale>/`. A new language adds a folder with the same names.

**Supporting voices** (bunny, elephant, monkey, duck, teddy, penguin, lion cub)
- Auditions only: none integrated or locked until Deep selects.
- Naming: `friend_<animal>_<cue>_<n>.m4a`.

**Wiring now**
- Home opens: jingle, then greeting (once per launch).
- FUN door: boing and “hehehe”.
- LEARNING door: magical chime.
- After entering a door: the welcome.
- Oopsy tapped: a giggle, then his funny-moment line.

**Next**
- The cues `correct` (“Yippity yay!” and varied affirmations), `incorrect` (“Oopsy daisy!”, “Oopsy! Let’s try again!”) and `completed` (“Woohoo! We did it!”) are ready. They join the shared game helpers once Deep approves the voice, so all 63 games pick them up in one place.

**Approval flow**
1. Files land in `audio/incoming/<locale>/`.
2. Deep listens and approves.
3. The approved names are added to `OopsyAudioManifest.approved`.
4. The files are copied to `PoopMachine/Audio/Oopsy/<locale>/` as a folder resource. That is a one-line project change made at that point, not before.

## Personality stages

1. **Built:** the funny moments on tap, the signature and try-again lines, earned costumes (data and storage), and original song words.
2. **Painted Oopsy poses and costume overlays:** these swap the drawn stand-in in.
3. **Animal friends** (bunny, elephant, monkey, duck, teddy, penguin, lion cub) introduce games in the library, each with one short original line. Their voices come after Deep chooses.
4. **Sung alphabet and counting songs:** original melodies, with words from `OopsySongs`, played under the music switch.
5. **“Help Oopsy find it” moments in learning games:** Oopsy makes a harmless mistake and the child helps, using the `correct`, `incorrect` and `completed` cues.

## App Store screenshot plan (8 screens)

Sizes: iPhone 6.9″ 1320×2868 and iPad 13″ 2064×2752. Each screen has a headline in the top 18 % and the real app screen below. The screens are captured from the developer preview only after Deep approves it.

| # | Headline | What the screen shows |
|---|---|---|
| 1 | Little Minds. Big Adventures. | The Oopsy home: garden, both doors, Oopsy peeking |
| 2 | Oops! Learning Is Fun! | Oopsy mid-mistake (shoe on his head) with the “Oopsy! Let’s try again!” bubble |
| 3 | Discover ABC & 123 | Alphabet Village and a counting game side by side |
| 4 | Explore Colours & Shapes | Colour Lab and a shapes game |
| 5 | Meet Adorable Animal Friends | Animal Kingdom with the friendly animals |
| 6 | Play, Think & Discover | The FUN library grid with covers |
| 7 | Giggles in Every Game | A playful moment (Bubble Universe or Ultimate Poop Machine) |
| 8 | Made for Little Learners | The parent view: parental gate, sound switches, no ads, offline |

No screen shows a price or purchase prompt to children. All text is real, and the screens show real gameplay.

## Preview sounds (owner pack, 5 Dec 2026)

Fourteen original sounds supplied by the owner (locally synthesised, no samples, no AI service, no voices) are bundled byte-for-byte as `PoopMachine/Audio/OopsyPreview/oopsy_preview_<name>.wav`; the ZIP, originals and provenance are kept in `audio/review/oopsy-original-preview/`. They play **only in the developer Oopsy preview** (`OopsyPreviewAudio.enabled` = the same switch as the Oopsy home), at a gentler gain (0.55) than approved cues, and each follows its own switch under the master sound switch (jingle: music; everything else: sound effects).

| Moment | Preview sound |
|---|---|
| Home opens | instrumental jingle draft (4.65 s); a voice line waits until it ends, any new narration fades it out |
| Fun door | boing, then magic door |
| Learning door | chime, then magic door |
| Correct / try again / finished | star sparkle / cartoon hiccup / celebration (the spoken line still uses the device voice) |
| Oopsy's mistakes | giggle: bubble pop or quack; dance: tiny footsteps; sneeze: cartoon sneeze; tumble: soft tumble; shoe on head: squeak; upside-down book: whoosh |

At most two effects play at once. No voice cue uses a preview file: the five audition voices, the sung jingle and the signature laugh stay unchosen, and `OopsyAudioManifest.approved` stays empty. Gates before release: owner approval, device listening QA, native build and tests.

## Reaction sound candidates (5 Dec 2026, Codex)
Ten original nonverbal cartoon reactions (three Oopsy giggles, a pratfall giggle, and bunny, elephant, monkey, penguin, lion-cub and teddy reactions; 24 kHz mono, peaks -14.4 dBFS) are kept in `audio/review/oopsy-reaction-preview/` with their provenance, generator and the supplied ZIP, and listed under `reaction_candidates` in `audio/oopsy_audio_manifest.json`. They are **not bundled**: the giggles are part of Oopsy's character voice and wait for the voice audition (the existing check already refuses a preview sound on the mascot-giggle or signature-laugh cues), and the animal reactions are cartoon effects that need per-game reaction hooks and listening review; they must never stand in for real animal sounds when an animal's sound is being taught. `scripts/check_oopsy.py` verifies their hashes and fails if any is bundled before the owner chooses it.

## Voice rights review (5 Dec 2026, Codex)
`docs/voice-rights-review-2026-12-05/` keeps Codex's commercial-audio provenance review, the upstream README and voice list, the MIT wrapper licence, the audition generator scripts and the six-voice byte comparison. Disposition: **audition only**. Source provenance is strong, but output and commercial rights for that voice archive are an open upstream question, so no speech model, style archive, runtime or generated spoken clip is bundled until the owner chooses a voice and the rights review is closed. The app's teacher and narrator use the device's own offline voice. `scripts/check_oopsy.py` fails if any `.onnx`/`.bin` model file or a reference to the audition model enters the app. This is technical provenance, not legal advice.
