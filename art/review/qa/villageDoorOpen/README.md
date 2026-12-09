# Alphabet Village `village_door_open_00..05`: review-only candidate clip

Branch `claude/village-door-open-candidate`, based on the pinned production baseline `premium/wonderverse` @ `49326ac`. It adds only:
- `art/review/flagships/alphabetVillage/`: 6 frames + `manifest.json`;
- `art/review/qa/villageDoorOpen/`: generator, QA, outputs, review sheet.

Nothing is bundled, wired, adopted or approved. The loader, sheet, checker, homepage and production code are unchanged.

## Inventory before starting (2026-12-09)

- **No existing door work:** no branch, commit or file for `village_door_open` exists locally or on `origin`. The only Alphabet Village candidate is `claude/abc-block-candidate` @ adbbc33 (letter blocks), which is not touched.
- **Required still and background already exist:** `PoopMachine/Art/Sprites/village_door.png` (718×855, sha256 `9ee8cb9a…`) is bundled, and `PoopMachine/Art/Scenes/village_interior.jpg` is bundled and in the owner-approved baseline. So **only the 6 frames are added**.
- **Approval status of the base still:** `village_door.png` is not listed in `art/approved_baseline.json`.

## Naming: `_00.._05` is authoritative (no sheet or checker edit)

| Source | Says |
|---|---|
| `art/handoff/flagship_assets.csv` row (literal) | `PoopMachine/Art/Sprites/village_door_open_00..05.png`, 718x855 (same as village_door), 6 f |
| `art/handoff/next_3d_batch.csv` rows 67–72 | `village_door_open_00.png` … `village_door_open_05.png`, clip `village_door_open` |
| production loader `WonderKit.frames(_:)` | `String(format: "%@_%02d", clip, i)`: loads `_00`, `_01`, … and stops at the first gap |
| unchanged `scripts/check_flagship_candidates.py` | expects `village_door_open_0..5` |

**Why the checker differs:** the row's clip column is just "6 f", so the checker doesn't treat the row as a clip. Its numbered-range branch, written for unpadded stills like `count_number_0..10`, turns `00..05` into `range(0, 6)` and drops the padding. Frames named `_0.._5` would never be found by the app.

**Delivery:** the frames are named `_00.._05`. With those names the unchanged checker reports them as "not in flagship_assets.csv" notes (exit 0, 0 fails) and lists `_0.._5` as missing.

## The clip

| Frame | 00 | 01 | 02 | 03 | 04 | 05 |
|---|---|---|---|---|---|---|
| leaf angle | 0° (byte copy of `village_door.png`) | 12° | 30° | 50° | 66° | 78° |

- **Playback:** once, closed → open, with ease-out spacing. It is not a loop.
- **The leaf:** the still's own leaf pixels are perspective-warped about its left hinge as it swings inward, slightly cooler as it turns from the key light. Its free edge faces into the room, so no edge face is drawn.
- **The doorway:** it shows the owner-approved room art `village_interior.jpg`, aspect-filled with its floor on the threshold, gently blurred and lightened. The result is a lit room, nothing dark.
- **Unchanged pixels:** the teal frame, hinges, feet, every transparent pixel and the whole alpha channel are copied from the still. The only exception is a boundary ring of 4 px or less: its anti-aliased teal/purple pixels lose only their leaf-purple share (no purple seam against the room). Pure-teal ring pixels are unchanged.

**Provenance:**
- `make_village_door_open.py` (sha256 `7d916a4b…`): numpy, scipy and Pillow, all existing dependencies.
- No image service, photo, third-party art, account, key or spend.
- `manifest.json` (sha256 `131c1324…`) lists every frame's SHA-256, angle and source.

## Commands (offline)

    python3 -I art/review/qa/villageDoorOpen/make_village_door_open.py . art/review/flagships/alphabetVillage
    python3 -I art/review/qa/villageDoorOpen/qa_village_door_open.py .

## Checks run (`qa_output.txt`, `qa_results.json`; RESULT: pass)

| Check | Result |
|---|---|
| unchanged checker on the delivery (`_00.._05`) | exit 0, 0 fails; frames reported as notes, `_0.._5` as missing (naming conflict above) |
| DIAGNOSTIC: checker on disposable copies renamed `_0.._5` | 6 fails, all "picture enters the 24 px clear margin" |
| DIAGNOSTIC: the production `village_door.png` itself under that name | the same margin fail (content 4,4–714,851) |
| 718×855 8-bit RGBA PNG | 6/6 |
| frame 00 = `village_door.png` | byte-identical |
| alpha channel identical to the still | 6/6: one content box 4,4–714,851, so fixed hinge/ground anchor, fixed scale, 0% jump, transparent edges unchanged (outer 4 px alpha 0) |
| no crop / no recolour outside the leaf, doorway and ≤4 px ring | 6/6 byte-identical |
| frame order | visible leaf area strictly shrinking 309,720 → 35,531 px |
| near-black pixels | none added (the still has 1,252; open frames fewer) |
| deterministic rebuild | 6/6 byte-identical |
| PROPOSED street check, 14 windows, first layout (camera scale 1, door rect from `AlphabetVillageScene`) | doors vertically inside the safe area 14/14; below the top bar and clear of back/HUD/mode 13/14 |

**The margin conflict:** the sheet asks for a 24 px clear margin and also for the same canvas/anchor as `village_door.png`, whose own content reaches 4 px from the edges. This clip keeps the still's geometry exactly, because the scene stretches the texture to a fixed door size and any re-margined frame would visibly jump.

**Pre-existing finding, not caused by the clip:** in **iPhone SE landscape** the first house's door top (about 109 pt) reaches into the back button and star HUD band (back button bottom about 105.5 pt). The clip has the same footprint as the bundled still, so production has the same condition today.

## Not verified

- **In-game playback:** the scene still squashes the still with `scaleX`. Wiring `WonderKit.play("village_door_open", …)` is a separate, owner-gated change.
- **The letter label:** the door's letter label is a child of the door sprite. How it should behave while the leaf swings is not addressed.
- **Native rendering:** no on-device or Simulator rendering, and no native or hosted build (A$0).
- **Toddler testing:** no user tests.
- **Camera refit:** after a live window resize, the camera refit (scale ≠ 1) is not modelled.

## Remaining owner decisions

1. Approve or reject the door-opening art, and approve the base still `village_door.png`, which is not in the approved baseline.
2. Resolve the sheet's self-conflict: 24 px margin versus the still's 4 px canvas.
3. Separately, correct the sheet or checker so the checker expects `_00.._05` (not done here).
4. Wire the clip, decide the label behaviour, and run native/hosted verification under the A$0 gate.
5. Look at the pre-existing iPhone SE landscape door/top-bar overlap.
