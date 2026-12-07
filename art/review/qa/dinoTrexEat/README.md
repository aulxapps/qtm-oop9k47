# Dinosaur Nursery: baby_trex_eat_00..07 (review-only candidate)

Branch `claude/dino-nursery-candidate-04` from `premium/wonderverse@49326ac`.
- Nothing is bundled, approved, merged or integrated.
- App code, the accepted still, Home, the CSV and every other branch are unchanged. That includes candidates 01–03 (`dc28765`, `065f901`, `c4c7d58`) and the checker branch (`8a38a65`).

## Inventory and scene loading
- **Not delivered anywhere:** no `baby_trex_eat` file is on any remote branch.
- **Scene:** `DinoNurseryScene.playgroundFed` calls `ArtLoader.play("baby_trex_eat", on: baby)` (FunGames.swift:335) when the child feeds the T-rex. It plays once at 12 fps with `resize: false`, then restores the still.
  - Without the clip, the scene uses its coded squash fallback.
  - Once bundled, the clip plays **with no code change**.
  - The file is not in `AssetManifest.swift`, and bundling needs owner approval.

## The art
- **Source:** `make_trex_eat.py` (the T-rex happy generator from c4c7d58 with only the motion table changed) animates the **exact accepted still** `PoopMachine/Art/Objects/obj_baby_trex.png` (sha256 `1708db0b…`, accepted at 7aed325). It uses a deterministic, feet-anchored mesh warp. Nothing is redrawn, including the face, and the still is only read.
- **Motion** (gentle; 0.67 s at 12 fps; a complete loop where 07 flows into 00): 00 rest → 01–02 the head dips toward the food in front of the feet, with a soft crouch → 03 chew → 04 open → 05 chew → 06 rising → 07 almost at rest.
  - A "chew" squashes the top of the head 4–6 px toward the jaw.
  - The tail stays still.
  - No frame needs more room than the rest pose.
- **Rest pose:** strict `eat_00` is byte-identical to strict `baby_trex_happy_00` at c4c7d58. Fit `eat_00` is byte-identical to fit `happy_00`, which is the accepted still.

| Set | Where | Canvas | Checker @8a38a65 (default) | In the scene |
|---|---|---|---|---|
| strict (CSV) | `art/review/flagships/dinoNursery/` | 760×900, 24 px, bottom-centre | **8 pass, 0 fail** | while the clip plays the T-rex is **22.3 % narrower** (9.4–30.4 pt) and 4.9 % shorter (2.7–8.5 pt): **not acceptable for production** (owner decision on c4c7d58) |
| **fit** (no-jump proposal; prioritised for review) | `art/review/proposals/baby_trex_eat_fit/` | the still's own **610×884**, 4 px margin | **0 pass, 8 fail** ("is 610x884, expected 760x900"), as it must | no jump: frame 00 is byte-identical to the still |

**Fit exception, stated plainly:** every frame is 610×884 where the CSV says 760×900. Margins are 4 px on the sides and bottom where it needs 24, and the feet sit 4 px above the edge where it needs 24 ± 4. No check, rule, CSV or still was relaxed, and no still was re-canvassed. The full per-frame table is in `checker_8a38a65_output.txt`.

## Checks
- **Improved official checker:** read-only from exact `8a38a65` (sha256 `449136a5…`), with that commit's CSV, which is identical to this branch's. Strict set: 8 concrete passes. Fit set: 8 size failures.
- **Art isolation:** passes.
- **`qa_trex_eat.py`** (`qa_trex_happy.py` from c4c7d58 retargeted; output in `qa_trex_eat_output.txt`):
  - **Spec:** exact names, 760×900 RGBA, 24 px margin, bottom-centre (bottom 874, centre x 380).
  - **Straight alpha:** clear pixels are colourless and the fringe is 0.00%. Edge luminance relative to the nearest opaque pixel is +13/+14 (the still is +12). Dark pixels (the pupils) are 7.85–7.98%, against 8.03% in the still.
  - **Source fidelity:** frame 00 differs from the still scaled to the same box by 3.61 levels on average, the same as c4c7d58's rest frame. Palette distance is 0.009–0.017.
  - **Distinctness and loop:** all 8 frames are distinct. The head moves 7–20 px per step. The 07 → 00 step (10 px, mean colour change 12.72) sits inside the normal range (9.51–17.61), so the loop has no jump.
  - **Placement:** uses the scene's maths with the T-rex at egg slot k = 1, in 14 windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo).
    - All frames are on screen and inside the safe area, and overlap nothing in **14 of 14** windows.
    - Previews: `trex_eat_layouts_1.jpg` and `trex_eat_layouts_2.jpg`. The frame strip (fit set) is `trex_eat_frames.jpg`.
