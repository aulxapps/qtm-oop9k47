# Dinosaur Nursery: baby_trex_happy_00..07 (review-only candidate)

Branch `claude/dino-nursery-candidate-03` from `premium/wonderverse@49326ac`.
- Nothing is bundled, approved, merged or integrated.
- App code, the accepted still, Home, the CSV and every other branch are unchanged. That includes `claude/dino-nursery-candidate-01@dc28765`, `claude/dino-nursery-candidate-02@065f901` and `claude/flagship-checker-clip-groups@8a38a65`.

## Inventory and scene loading
- **Not delivered anywhere:** no `baby_trex_happy` or `baby_trex_eat` file is on any remote branch.
- **Scene:** `DinoNurseryScene` calls `ArtLoader.play("baby_trex_happy", on: baby)` when the T-rex hatches from the middle egg (FunGames.swift:321) and after a bath (:341). It plays once at 12 fps with `resize: false`, then restores the still.
  - Once bundled, the clip plays **with no code change**.
  - The file is not in `AssetManifest.swift`, and bundling needs owner approval.

## The art
- **Source:** `make_trex_happy.py` animates the **exact accepted still** `PoopMachine/Art/Objects/obj_baby_trex.png` (sha256 `1708db0b…`, accepted at 7aed325). It uses a deterministic, feet-anchored mesh warp with the same treatment as candidates 01/02. Nothing is redrawn, including the face, and the still is only read.
- **Motion** (gentle; 0.67 s at 12 fps; a complete loop where 07 flows into 00):
  - **Soft bounce:** a crouch of 3.5–5% and a rebound, never taller than the rest pose.
  - **Small nod:** the head dips 2–12 px, above the shoulders only.
  - **Tail wiggle:** the curled tail sways ±14 px in a soft local region.
  - The head fills the still almost edge to edge, so there is no tilt and no sideways head motion. No frame needs more room than the rest pose.

| Set | Where | Canvas | Checker @8a38a65 (default) | In the scene |
|---|---|---|---|---|
| **strict** (CSV) | `art/review/flagships/dinoNursery/` | 760×900, 24 px, bottom-centre | **8 pass, 0 fail** | while the clip plays, the T-rex is **22.3 % narrower** (9.4–30.4 pt) and 4.9 % shorter (2.7–8.5 pt), then jumps back |
| **fit** (no-jump proposal) | `art/review/proposals/baby_trex_happy_fit/` | the still's own **610×884**, 4 px margin | **0 pass, 8 fail** ("is 610x884, expected 760x900"), as it must | no jump: frame 00 is byte-identical to the still |

**Why the strict jump is larger than for the longneck:**
- The CSV gives one 760×900 canvas (aspect 0.84) for all three babies. The T-rex still is far narrower (610×884, aspect 0.69).
- The scene stretches every frame to the still's sprite, so a strict frame shows the T-rex squeezed sideways.
- The CSV's own phrase "same canvas as the stills" cannot hold for the T-rex.

**Fit exception, stated plainly:** every frame is 610×884 where the CSV says 760×900. Margins are 4 px on the sides and bottom where it needs 24, and the feet sit 4 px above the edge where it needs 24 ± 4. No check, rule, CSV or still was relaxed. The full table is in `checker_8a38a65_output.txt`.

## Checks
- **Improved official checker:** read-only from exact commit `8a38a65` (sha256 `449136a5…`), with that commit's CSV, which is identical to this branch's. Strict set: 8 concrete passes. Fit set: 8 size failures.
- **Art isolation:** passes.
- **`qa_trex_happy.py`** (from `qa_eat.py` at 065f901, retargeted to the T-rex slot (egg k = 1) and measuring width and height jumps; output in `qa_trex_happy_output.txt`):
  - **Spec:** exact names, 760×900 RGBA, 24 px margin, bottom-centre (bottom 874, centre x 380).
  - **Straight alpha:** clear pixels are colourless and the fringe is 0.00%.
    - Edge luminance relative to the nearest opaque pixel is +13 to +14 (the still is +12): the T-rex's soft fur edges are light.
    - Dark pixels (the large pupils) are 7.80–7.91%, against 8.03% in the still.
  - **Source-still fidelity:** frame 00 differs from the still scaled to the same box by 3.61 levels on average (limit 4; fine fur resampled at 0.968). Palette distance is 0.009–0.012. The fit frame 00 is byte-identical to the still.
  - **Distinctness and loop:** all 8 frames are distinct. The 07 → 00 step (5 px, mean colour change 10.43) sits inside the normal step range (2–36 px, 7.95–26.42), so the loop has no jump.
  - **Placement:** uses the scene's maths (egg sprite `min(W,H)×0.17`, `obj_egg` aspect, T-rex egg at (−0.3W + 1.1·size, −0.02H)) over the real background, foods, ball, nest, tub, the other eggs and the back button, in 14 windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo).
    - All frames are on screen and inside the safe area, and overlap nothing in **14 of 14** windows.
    - Previews: `trex_happy_layouts_1.jpg` and `trex_happy_layouts_2.jpg`. The frame strip (fit set) is `trex_happy_frames.jpg`.

## Existing scene facts (unchanged)
- The hatched baby keeps the egg's sprite aspect (0.789, where the T-rex still is 0.690), so the T-rex already shows about 14% wider than drawn.
- On phones the baby is 54–75 pt tall.
