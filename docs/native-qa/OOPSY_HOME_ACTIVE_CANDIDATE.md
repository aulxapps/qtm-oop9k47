# OOPSY home: active-art candidate, native handoff

**Status: PENDING the native visual and interaction gate. Not final, not release-ready.**

Since 12 Dec 2026 this is on the private `premium/wonderverse` branch (pushed with `[skip ci]`, owner's instruction to finish everything before the final combined test). No build was started and nothing was uploaded to Apple. The art was first checked on the local candidate branches `candidate/oopsy-home-layout` (`38fa6d4`) and `candidate/oopsy-home-art-active` (`843ed3e`).

## What is active

- **Portrait windows** use `PoopMachine/Art/Oopsy/oopsy_home_portrait.png` (1024 × 1536).
- **Landscape windows** use `PoopMachine/Art/Oopsy/oopsy_home_landscape.png` (1536 × 1024).
- Both files are copied byte-for-byte from the hash-verified review candidates in `art/review/oopsy/candidates/`.
- The approved `oopsy_home_plate.jpg` stays bundled as the fallback.
- `OopsyHomeComposition.pick` chooses the picture by the window's own shape, and falls back to the approved plate whenever the picture for that orientation is missing.

**Fallback proof** (`scripts/check_oopsy.py`, a mirror of `pick` run on all 14 windows):
- as bundled: oopsy_home_landscape, oopsy_home_portrait
- portrait removed: oopsy_home_landscape, oopsy_home_plate
- landscape removed: oopsy_home_plate, oopsy_home_portrait
- both removed: oopsy_home_plate

The Swift unit test `OopsyHomeTests.testOrientationPicksTheMatchingPictureOnlyWhenBundled` covers the same behaviour. To roll back, delete the two bundled PNGs; the art is also restored by checking out `38fa6d4`.

## Checksums (SHA-256)

| File | SHA-256 |
|---|---|
| `PoopMachine/Art/Oopsy/oopsy_home_portrait.png` | `0654d882d8e0cfd33779e92d5003117a4da6117bc8633c705d07a76327bf1749` |
| `PoopMachine/Art/Oopsy/oopsy_home_landscape.png` | `7cbf6f3999edda81416e6857766bec432c4236eeaac187058a65bfcaf9b1081e` |
| `PoopMachine/Art/Oopsy/oopsy_home_plate.jpg` | `a62b34f580badf51b671f13c9cf15b1a9464a697a1076cf1d3a9d87764aa9a85` |
| `art/review/oopsy/candidates/oopsy_home_portrait.png` | `0654d882d8e0cfd33779e92d5003117a4da6117bc8633c705d07a76327bf1749` |
| `art/review/oopsy/candidates/oopsy_home_landscape.png` | `7cbf6f3999edda81416e6857766bec432c4236eeaac187058a65bfcaf9b1081e` |
| `PoopMachine/Wonderverse/Oopsy/OopsyHomeArt.swift` | `d650b0ab61fa461a316eac5a4db765b052157af2cc9b2f82e3be81eadec5a62e` |
| `PoopMachine/Wonderverse/Oopsy/OopsyPlate.swift` | `3d57dab68cee8501c0fbdaf61ff29526105138c8c552d351e5b637b033c72897` |
| `PoopMachine/Wonderverse/Oopsy/OopsyBrand.swift` | `d7b5d3f2165e0f1eb74b4adc50b39601c84d406e659e9e0693f1773321ee2cb6` |
| `PoopMachine/Wonderverse/AppNav.swift` | `fddd19d503898961bce7fa924aae0e43556b4a79db480c3b49979cb47341ca1d` |
| `PoopMachineTests/OopsyHomeTests.swift` | `006d661b622193e1a862d235f2d446fbb6b3b3e87e6388aa40b31a8db639ee9a` |
| `scripts/check_oopsy.py` | `09ffe9bd4c2c343538885105794c2dae62b47cfa7ea5b300e51fbad62f1e6941` |
| `docs/native-qa/oopsy_home_active_candidate.csv` | `455fee834d8fa40a8dbd599ed4731dd83b70ee4ee6c7642a8bdc53f2e78e3115` |

## Expected layout per window (offline mirror; to be confirmed on device)

| Window | Points | Safe t/b/l/r | Picture | Door width (pt) | Corner area (pt) | Fill |
|---|---|---|---|---|---|---|
| iPhone 17 Pro portrait | 402x874 | 62/34/0/0 | `oopsy_home_portrait` | 158 | 50 | garden fill + soft join |
| iPhone 17 Pro landscape | 874x402 | 0/21/62/62 | `oopsy_home_landscape` | 149 | 48 | garden fill + soft join |
| iPhone SE portrait | 375x667 | 20/0/0/0 | `oopsy_home_portrait` | 130 | 48 | fills screen |
| iPhone SE landscape | 667x375 | 0/0/0/0 | `oopsy_home_landscape` | 135 | 48 | fills screen |
| iPhone Pro Max portrait | 440x956 | 62/34/0/0 | `oopsy_home_portrait` | 173 | 55 | garden fill + soft join |
| iPad 13" portrait | 1032x1376 | 24/20/0/0 | `oopsy_home_portrait` | 302 | 97 | fills screen |
| iPad 13" landscape | 1376x1032 | 24/20/0/0 | `oopsy_home_landscape` | 312 | 101 | fills screen |
| iPad Split View 1/3 | 320x1032 | 24/20/0/0 | `oopsy_home_portrait` | 125 | 48 | garden fill + soft join |
| iPad Split View 1/2 landscape | 678x1032 | 24/20/0/0 | `oopsy_home_portrait` | 202 | 64 | fills screen |
| iPad Slide Over | 320x960 | 24/20/0/0 | `oopsy_home_portrait` | 125 | 48 | garden fill + soft join |
| Stage Manager short window | 700x420 | 0/0/0/0 | `oopsy_home_landscape` | 141 | 48 | fills screen |
| iPhone Duo outer (compact) | 390x844 | 59/34/0/0 | `oopsy_home_portrait` | 153 | 49 | garden fill + soft join |
| iPhone Duo inner (asymmetric insets) | 900x860 | 24/20/24/0 | `oopsy_home_landscape` | 260 | 84 | fills screen |
| iPhone Duo Split View half | 448x860 | 24/20/24/0 | `oopsy_home_portrait` | 166 | 53 | garden fill + soft join |

## Native test matrix

Record results in `docs/native-qa/oopsy_home_active_candidate.csv`, one row per window, filling in every column.

**1. Layout (all 14 windows)**
- The whole wordmark, Oopsy, both doors with their labels and play buttons, and both corner buttons are visible.
- Nothing sits under the status bar, Dynamic Island, home indicator or iPhone Duo hinge side.
- Leftover space shows the garden with a soft join: no hard seam, and no sky band across the side margins.

**2. Doors**
- Tapping a door: the glow brightens, the painted leaf swings on its hinge, the view moves forward (about 1.4 s), the welcome line plays and the matching library opens.
- The library's Home button returns to the home.
- A second tap during the entrance is ignored.
- The touch area matches the painted door. A tap just outside the door does nothing.

**3. Oopsy**
- A tap triggers a funny moment without voices overlapping.
- The touch area does not steal taps meant for the doors.

**4. Corner buttons**
- Grown-ups and Settings need the 3-second hold and then show the existing parental gate.
- Each touch area is at least 48 pt and covers its painted button.

**5. Reduce Motion**
- The glow and stars hold still.
- The door entrance becomes a short fade.

**6. VoiceOver**
- These elements are announced: "Fun Games" and "Learning Games" (with hints), "Oopsy", "Grown-ups", "Settings", and the header "OOPSY. Oops! I’m Learning!".
- The VoiceOver actions open the same libraries.

**7. Rotation and resizing**
- On iPad (both ways), Split View, Slide Over, Stage Manager and iPhone Duo (outer, inner and split), the picture switches with the window shape and the touch areas follow it.

**8. Regression**
- Library covers, game launch and return for all 89 games, pricing behind the parental gate, and offline behaviour are unchanged.

## Offline evidence

- Focused guards: `check_oopsy`, `check_oopsy_poses`, `check_art_isolation`, `check_game_worlds`, `check_worlds` and `check_release_scope` (89 games: 42 LEARN + 47 FUN), all with 0 fails. `game_tracker --check` is up to date.
- Comparison and touch-area sheets: `art/review/oopsy/candidates/evidence/`.
- The hit boxes were measured by eye on a 25 px grid, so expect up to about 10 px of error per edge. Confirm them on device.
