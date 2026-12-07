# Dinosaur Nursery: baby_longneck_happy_00..07 (review-only candidate)

Branch `claude/dino-nursery-candidate-01` from `premium/wonderverse@49326ac`. Nothing is bundled, approved, merged or integrated. App code, the accepted still and every other branch are unchanged.

## Why this group
I took inventory of `art/handoff/flagship_assets.csv`, `DinoNurseryScene` and every remote branch.

| CSV group | Status | Taken? |
|---|---|---|
| eggs `dino_egg_spotty/stripy/dotty` | ChatGPT branch `chatgpt/dino-eggs-tier1` (corrections in progress) | no, would duplicate |
| `dino_egg_wobble_00..05` | on no branch; **the scene never plays it** (egg taps rotate the node in code); depends on the unapproved eggs | no |
| `dino_nest`, `dino_tub` | ChatGPT branches `chatgpt/dino-nest-tier1`, `chatgpt/dino-tub-tier1`; the scene still draws shapes | no, would duplicate |
| baby clips `<baby>_happy_00..07`, `<baby>_eat_00..07` (stills exist) | on no branch; **the scene plays them by name** when bundled | **yes: the first one, `baby_longneck_happy`** |

**Scene loading:** `DinoNurseryScene` calls `ArtLoader.play("baby_longneck_happy", on: baby)` on hatch (FunGames.swift:321) and after a bath (:341).
- Frames are looked up as `<clip>_00…` until the first gap and played once at 12 fps (0.67 s), with `resize: false`. The still is restored afterwards.
- So **once bundled, the clip plays with no code change**. Only Dino Nursery plays `_happy` clips.
- The file is not listed in `AssetManifest.swift`, and bundling it needs owner approval.

## The art
The clip must show the **same character** as the accepted still `PoopMachine/Art/Objects/obj_baby_longneck.png` (accepted at 7aed325), because it plays on that sprite.
- `make_happy.py` therefore redraws nothing. Each frame is a deterministic, feet-anchored mesh warp of the still: 00 rest, 01 happy crouch, 02 rising, 03–04 neck swings toward the body with a little nod, 05 swings back, 06 small bounce, 07 almost at rest.
- The swing moves only the upper body, toward the body; squash only narrows. No frame needs more room than the rest pose.
- Colours are resampled from the still only, with premultiplied 2× cubic resampling and a straight-alpha export.
- It is deterministic (identical bytes on rerun) and uses numpy/scipy/Pillow only, with no image service or third-party art.

## Spec conflict: the CSV canvas does not match the bundled still
- The CSV asks for 760×900, a 24 px clear margin and bottom-centre, "same canvas as the stills".
- The bundled still is **764×900 with a 4 px margin**, and the scene stretches every clip frame to the still's sprite.

Two sets are delivered:

| Set | Where | Rules | When the clip starts in the scene |
|---|---|---|---|
| **spec** (the candidate) | `art/review/flagships/dinoNursery/` | 760×900, 24 px, bottom-centre: **pass** | the baby gets **6.3 % smaller** and its feet rise slightly (3.4–10.9 pt across the 14 windows), then it jumps back when the still is restored |
| fit (proposal only) | `art/review/proposals/baby_longneck_happy_fit/` | the still's own 764×900 / 4 px canvas; fails the CSV rule by design | **no jump**: frame 00 is byte-identical to the still |

**Owner choice:**
- keep the spec clip and accept the jump;
- relax the clip canvas rule to "the still's own canvas" and use the fit set;
- re-canvas the stills (they are approved art, so that is an owner decision).

## Checks (`qa_happy.py`, output in `qa_happy_output.txt`)
- **Official checker:** it does **not** parse this CSV row's clip notation (`baby_longneck|baby_trex|baby_triceratops + _happy_00..07`). It lists the 8 frames as NOTE "not in flagship_assets.csv" (0 fail) and still expects only egg wobble, eggs, nest and tub. The checker was not changed.
  - `qa_happy.py` applies the checker's own rules and tolerances to this row instead: exact names 00..07, no gap or extra frame, 760×900 RGBA, 24 px clear margin, bottom-centre (bottom 874, centre x 380), one canvas. **All 8 pass.**
- **Art isolation:** passes.
- **Straight alpha and edges:**
  - Clear pixels carry no colour, and the fringe is 0.00% in every frame.
  - Edge luminance relative to the nearest opaque pixel is −4, against −2 in the still.
  - Dark pixels (the designed pupils) are 1.88–1.95%, against 1.95% in the still.
- **Fidelity to the still:** frame 00 differs from the still scaled to the same box by 1.95 levels on average. The palette distance to the still is 0.011–0.012 in every frame.
- **Motion:** the head travels 16–54 px per frame (the 54 px is the crouch). Frame 07 ends 3 px from frame 00 before the scene restores the still.
- **Scene placement**, using the scene's own maths: egg sprite `min(W,H)×0.17` at the shared `obj_egg` aspect, longneck egg at (−0.3W, −0.02H), the real `dinonursery_bg`, foods, ball, drawn nest and tub, the other eggs, and the back button.
  - Covers the 14 windows: iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo outer/inner/Split View.
  - All frames are on screen and inside the safe area, and overlap nothing in **14 of 14** windows. Standing on the drawn nest is intended.
  - Previews: `longneck_happy_layouts_1.jpg` and `longneck_happy_layouts_2.jpg` show frame 04.
  - Babies are physics objects and may wander after hatching; this checks the hatch spot, where the clip first plays.

## Existing scene facts (not changed here)
- The hatched baby keeps the egg's sprite (the `obj_egg` aspect is 0.789; the still's is 0.849), so the baby and its clip both show about 7% narrower than drawn.
- On phones the baby is small: 54–75 pt tall.
