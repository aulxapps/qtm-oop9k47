# Dinosaur Nursery: baby_longneck_eat_00..07 (review-only candidate)

Branch `claude/dino-nursery-candidate-02` from `premium/wonderverse@49326ac`.
- Nothing is bundled, approved, merged or integrated.
- App code, the accepted still, Home, the CSV and every other branch are unchanged. That includes `claude/dino-nursery-candidate-01@dc28765` and `claude/flagship-checker-clip-groups@8a38a65`.

## Inventory and scene loading
- **Not delivered anywhere:** `baby_longneck_eat` appears on no remote branch.
- **Scene:** `DinoNurseryScene.playgroundFed` calls `ArtLoader.play("baby_longneck_eat", on: baby)` (FunGames.swift:335) when the child feeds the longneck. It plays frames `_00…` once at 12 fps with `resize: false`, then restores the still.
  - Without the clip, the scene uses its coded squash fallback.
  - Once bundled, the clip plays **with no code change**.
  - The file is not in `AssetManifest.swift`, and bundling needs owner approval.

## The art
- **Source:** `make_eat.py` animates the **exact accepted still** `PoopMachine/Art/Objects/obj_baby_longneck.png` (sha256 `e329aa02…`, accepted at 7aed325). It uses a deterministic, feet-anchored mesh warp with the same treatment as the happy clip at dc28765. Nothing is redrawn and the still is only read.
- **Motion** (gentle; 0.67 s at 12 fps; a complete loop where 07 flows into 00): 00 rest → 01–02 the head dips toward the food (slightly toward the body) → 03 munch → 04 chew → 05 munch → 06 rising → 07 almost at rest.
  - "Munch" is a 5–7 px squash of the head only.
  - The face is never repainted, and no frame needs more room than the rest pose.
- **Process:** premultiplied 2× cubic resampling with a straight-alpha export. numpy/scipy/Pillow only, deterministic (identical bytes on rerun), with no image service or new dependency.

| Set | Where | Canvas | Default checker @8a38a65 | In the scene |
|---|---|---|---|---|
| **strict** (CSV) | `art/review/flagships/dinoNursery/` | 760×900, 24 px clear margin, bottom-centre | **8 pass, 0 fail** | the baby gets 6.3 % smaller while the clip plays (3.4–10.9 pt), then jumps back |
| **fit** (no-jump proposal; preferred for review) | `art/review/proposals/baby_longneck_eat_fit/` | the still's own 764×900, 4 px margin | **0 pass, 8 fail** ("is 764x900, expected 760x900"), as it must | no jump: frame 00 is byte-identical to the still |

**Fit exception, stated plainly:** every fit frame is 764×900 where the CSV says 760×900. Clear margins are 4 px on the sides and bottom where the CSV needs 24, and the feet sit 4 px above the edge where the CSV needs 24 ± 4. It is a review-only alternative: no check, rule, CSV or still was relaxed. The full margin table is in `checker_8a38a65_output.txt`.

## Checks
- **Improved official checker:** `scripts/check_flagship_candidates.py` read-only from exact commit `8a38a65` (sha256 `449136a5…`), with that commit's CSV, which is identical to this branch's. Output is in `checker_8a38a65_output.txt`.
  - Strict set: 8 concrete passes.
  - Fit set: 8 size failures.
- **Art isolation:** passes.
- **`qa_eat.py`** (`qa_happy.py` from dc28765 retargeted, plus loop and distinctness checks; output in `qa_eat_output.txt`):
  - **Spec:** exact names, 760×900 RGBA, 24 px margin, bottom-centre (bottom 874, centre x 380) on all 8 frames.
  - **Straight alpha:** clear pixels are colourless, the fringe is 0.00%, and edge luminance relative to the nearest opaque pixel is −4 (the still is −2). Dark pixels (the pupils) are 1.72–1.94%, against 1.95% in the still.
  - **Source-still identity:** frame 00 differs from the still scaled to the same box by 1.95 levels on average. Palette distance to the still is 0.011–0.020. The fit frame 00 is byte-identical to the still.
  - **Distinctness and loop:** all 8 frames are distinct. The head moves 6–26 px per step. The 07 → 00 step (14 px, mean colour change 9.07) sits inside the normal step range (colour change 6.65–11.76), so the loop has no jump.
  - **Placement:** uses the scene's own maths (egg sprite `min(W,H)×0.17` at the `obj_egg` aspect, longneck at (−0.3W, −0.02H)) over the real background, foods, ball, nest, tub, the other eggs and the back button, in 14 windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo).
    - All frames are on screen and inside the safe area, and overlap nothing in **14 of 14** windows.
    - The baby stands on the drawn nest as intended.
    - Previews: `longneck_eat_layouts_1.jpg` and `longneck_eat_layouts_2.jpg`. The frame strip is `longneck_eat_frames.jpg`.
- **Note:** strict `eat_00` is byte-identical to strict `happy_00` at dc28765 (sha `949c3ddb…`). Both are the same rest pose, from the same still and the same maths.

## Existing scene facts (unchanged)
- The hatched baby keeps the egg's sprite aspect (0.789, where the still is 0.849), so it shows about 7% narrower than drawn.
- On phones the baby is 54–75 pt tall.
- Babies are physics objects; placement is checked at the hatch spot.
