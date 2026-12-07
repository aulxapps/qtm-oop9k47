# Dinosaur Nursery: baby_triceratops_happy_00..07 (review-only candidate)

Branch `claude/dino-nursery-candidate-05` from `premium/wonderverse@49326ac`.
- Nothing is bundled, approved, merged or integrated.
- App code, the accepted still, Home, the CSV and every other branch are unchanged. That includes candidates 01–04 (`dc28765`, `065f901`, `c4c7d58`, `046ed10`) and the checker branch (`8a38a65`).

## Inventory and scene loading
- **Not delivered anywhere:** no `baby_triceratops_happy` or `baby_triceratops_eat` file is on any remote branch.
- **Scene:** `DinoNurseryScene` calls `ArtLoader.play("baby_triceratops_happy", on: baby)` when the triceratops hatches from the third egg (FunGames.swift:321) and after a bath (:341). It plays once at 12 fps with `resize: false`, then restores the still.
  - Once bundled, the clip plays **with no code change**.
  - The file is not in `AssetManifest.swift`, and bundling needs owner approval.

## The art
- **Source:** `make_trike_happy.py` animates the **exact accepted still** `PoopMachine/Art/Objects/obj_baby_triceratops.png`. The measured canvas is **689×848**, the margin 4 px, the sha256 `2f6283d2…`, accepted at 7aed325.
- **Method:** the same deterministic pipeline as candidates 01–04 (feet-anchored mesh warp, premultiplied 2× cubic resampling, straight-alpha export). Nothing is redrawn and the still is only read.
- **Motion** (gentle; 0.67 s at 12 fps; a complete loop where 07 flows into 00), each part only where the shape allows:
  - **Soft bounce:** a crouch of up to 5% and a rebound, never taller than the rest pose.
  - **Small nod:** head and frill dip 2–12 px, above the shoulders only.
  - **Frill puff:** the lilac frill is drawn up to 10 px in toward the face. It applies only outside the face circle and in the upper half, so the face, horns and the body's lilac spots are untouched. The frill never grows, so it always fits the canvas.
  - **Tail wag:** the little tail moves up and down ±10 px. It touches the left margin, so it cannot sway sideways.

| Set | Where | Canvas | Checker @8a38a65 (default) | In the scene |
|---|---|---|---|---|
| strict (CSV) | `art/review/flagships/dinoNursery/` | 760×900, 24 px, bottom-centre | **8 pass, 0 fail** | while the clip plays the triceratops is **8.4 % narrower** (3.6–11.5 pt) and 4.9 % shorter (2.6–8.5 pt), then jumps back |
| **fit** (no-jump proposal) | `art/review/proposals/baby_triceratops_happy_fit/` | the still's own **689×848**, 4 px margin | **0 pass, 8 fail** ("is 689x848, expected 760x900"), as it must | no jump: frame 00 is byte-identical to the still |

**Fit exception, stated plainly:** every frame is 689×848 where the CSV says 760×900. Clear margins are 4 px at the bottom and left (up to 13 px right and 53 px top while the frill is drawn in) where the CSV needs 24, and the feet sit 4 px above the edge where it needs 24 ± 4. No check, rule, CSV or still was relaxed or re-canvassed. The per-frame table is in `checker_8a38a65_output.txt`.

## Checks
- **Improved official checker:** read-only from exact `8a38a65` (sha256 `449136a5…`), with that commit's CSV, which is identical to this branch's. Strict set: 8 concrete passes. Fit set: 8 size failures.
- **Art isolation:** passes.
- **`qa_trike_happy.py`** (`qa_trex_happy.py` from c4c7d58, retargeted to the third egg slot k = 2; output in `qa_trike_happy_output.txt`):
  - **Spec:** exact names, 760×900 RGBA, 24 px margin, bottom-centre (bottom 874, centre x 375–380 against 380 ± 23).
  - **Straight alpha:** clear pixels are colourless and the fringe is 0.00%. Edge luminance relative to the nearest opaque pixel is −6 to −8 (the still is −8). Dark pixels (the pupils) are 1.79–1.87%, against 1.86% in the still.
  - **Source fidelity:** frame 00 differs from the still scaled to the same box by 0.83 levels on average. Palette distance is 0.008–0.021. The fit frame 00 is byte-identical to the still.
  - **Distinctness, loop and return pose:** all 8 frames are distinct. The head moves 5–39 px per step (39 px is the crouch). The 07 → 00 step (7 px, mean colour change 7.49) sits inside the normal range (5.28–19.40), so the loop has no jump.
  - **Placement:** uses the scene's maths (egg sprite `min(W,H)×0.17`, `obj_egg` aspect, triceratops egg at (−0.3W + 2.2·size, −0.02H)) over the real background, foods, ball, nest, tub, the other eggs and the back button, in 14 windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo).
    - All frames are on screen and inside the safe area, and overlap nothing in **14 of 14** windows.
    - Previews: `triceratops_happy_layouts_1.jpg` and `triceratops_happy_layouts_2.jpg`. The frame strip (fit set) is `triceratops_happy_frames.jpg`.

## Existing scene facts (unchanged)
- The hatched baby keeps the egg's sprite aspect (0.789, where the triceratops still is 0.813), so it already shows about 3% narrower than drawn.
- On phones the baby is 54–75 pt tall.
