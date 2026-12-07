# Dinosaur Nursery: baby_triceratops_eat_00..07 (review-only candidate)

Branch `claude/dino-nursery-candidate-06` from `premium/wonderverse@49326ac`.
- Nothing is bundled, approved, merged or integrated.
- App code, the accepted still, Home, the CSV and every other branch are unchanged. That includes candidates 01–05 (`dc28765`, `065f901`, `c4c7d58`, `046ed10`, `9eca9a9`) and the checker branch (`8a38a65`).

## Inventory and scene loading
- **Not delivered anywhere:** no `baby_triceratops_eat` file is on any remote branch.
- **Scene:** `DinoNurseryScene.playgroundFed` calls `ArtLoader.play("baby_triceratops_eat", on: baby)` (FunGames.swift:335) when the child feeds the triceratops. It plays once at 12 fps with `resize: false`, then restores the still.
  - Without the clip, the scene uses its coded squash fallback.
  - Once bundled, the clip plays **with no code change**.
  - The file is not in `AssetManifest.swift`, and bundling needs owner approval.

## The art
- **Source:** `make_trike_eat.py`, which is candidate-05's `make_trike_happy.py` (9eca9a9) with the same placement maths, a new motion table and one chew term. It animates the **exact accepted still** `PoopMachine/Art/Objects/obj_baby_triceratops.png` (689×848, 4 px margin, sha256 `2f6283d2…`, accepted at 7aed325).
- **Method:** a deterministic, feet-anchored mesh warp. Nothing is redrawn and the still is only read.
- **Motion** (gentle; 0.67 s at 12 fps; a complete loop where 07 flows into 00):
  - 00 rest → 01–02 head and frill dip toward the food in front of the feet, with a soft crouch → 03 chew → 04 open → 05 chew → 06 rising → 07 almost at rest.
  - A "chew" squashes the crown 4–6 px toward the jaw.
  - The frill follows the dip and draws in 1–6 px; it never grows.
  - The tail stays still, and the face is translated, never repainted.
- **Rest frames:** both are **byte-identical to candidate-05's** `baby_triceratops_happy_00`. Strict: `62ad8aec…`. Fit: `2f6283d2…`, which is the accepted still.

| Set | Where | Canvas | Checker @8a38a65 (default) | In the scene |
|---|---|---|---|---|
| strict (CSV) | `art/review/flagships/dinoNursery/` | 760×900, 24 px, bottom-centre | **8 pass, 0 fail** | while the clip plays the triceratops is 8.4 % narrower (3.6–11.5 pt) and 4.9 % shorter (2.6–8.5 pt), then jumps back |
| **fit** (no-jump proposal) | `art/review/proposals/baby_triceratops_eat_fit/` | the still's own **689×848**, 4 px margin | **0 pass, 8 fail** ("is 689x848, expected 760x900"), as it must | no jump: frame 00 is byte-identical to the still |

**Fit exception, stated plainly:** every frame is 689×848 where the CSV says 760×900. Clear margins are 4 px at the left and bottom in every frame, 4–10 px on the right and 4–72 px at the top (the top grows as the head dips), where the CSV needs 24 on every side. The feet sit 4 px above the edge where it needs 24 ± 4. No check, rule, CSV or still was relaxed or re-canvassed. The per-frame table is in `checker_8a38a65_output.txt`.

## Checks
- **Improved official checker:** read-only from exact `8a38a65` (sha256 `449136a5…`), with that commit's CSV, which is identical to this branch's. Strict set: 8 concrete passes. Fit set: 8 size failures.
- **Art isolation:** passes.
- **Reproducibility:** rerunning the generator gives identical bytes for both sets.
- **`qa_trike_eat.py`** (`qa_trike_happy.py` from 9eca9a9, retargeted; output in `qa_trike_eat_output.txt`):
  - **Spec:** exact names, 760×900 RGBA, 24 px margin, bottom-centre (bottom 874, centre x 377–380).
  - **Straight alpha:** clear pixels are colourless and the fringe is 0.00%. Edge luminance relative to the nearest opaque pixel is −6 to −8 (the still is −8).
  - **Dark pixels** (the pupils): 1.57–1.84%, against 1.86% in the still. They are slightly fewer while the crown squash compresses the eyes a little.
  - **Source fidelity:** frame 00 differs from the still scaled to the same box by 0.83 levels on average. Palette distance is 0.008–0.023.
  - **Distinctness, loop and return pose:** all 8 frames are distinct. The head moves 8–21 px per step. The 07 → 00 step (11 px, mean colour change 9.82) sits inside the normal range (7.18–13.59), so the loop has no jump.
  - **Placement:** uses the scene's maths with the triceratops at the third egg slot (k = 2) over the real background, foods, ball, nest, tub, the other eggs and the back button, in 14 windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo).
    - All frames are on screen and inside the safe area, and overlap nothing in **14 of 14** windows.
    - Previews: `triceratops_eat_layouts_1.jpg` and `triceratops_eat_layouts_2.jpg`. The frame strip (fit set) is `triceratops_eat_frames.jpg`.
