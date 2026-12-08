# Review: chatgpt/dino-nest-adaptive-sizing @ b52af97 (Dinosaur Nursery nest sizing, code-only candidate)

This is a read-only review. The candidate branch is not changed, merged, built or tested natively. This folder lives on its own review branch `claude/dino-nest-adaptive-sizing-review` (from `premium/wonderverse@49326ac`).

## Verdict
**`b52af97b6a3e439cda9661998ac3851edffbb689` is verified and needs no revision for its stated scope**, which is sizing the drawn fallback nest ellipse from the egg row. All 11 offline checks pass.

Before integrating it you should know three things:
1. **Fallback only.** The candidate does not load the nest art (`dino_nest`). When the art is integrated later, the sprite must be sized from its **full canvas** (rule below), or the visible nest will not cover the eggs in any window.
2. **Native verification is still required.** It has not been done: nothing was built or run on a simulator or device.
3. **Optional tidy-up:** the hard-coded `1194.0 / 464.0` is the visible-shell size of the review-only `f576884` nest. A one-line comment naming that source, or deriving it from the texture once the art is bundled, would stop it going stale if the art is redrawn.

## Identity and hashes (verified)
- **Ancestry:** `b52af97` has a single parent, `49326ac` (`premium/wonderverse`). Its merge base is also `49326ac`, and the commit subject carries `[skip ci]`.
- **Scope:** it changes **one file**, `PoopMachine/Wonderverse/Games/FunGames.swift` (+12/−2, `DinoNurseryScene.setUp`). No art, checker, script or test file changed.
- **Hashes:**
  - nest `f576884` `d42a234f…` matches its manifest; the unchanged checker `8a38a65` (`449136a5…`) passes it 1/1;
  - balanced eggs `46bd3ea`: spotty `0789acb2…`, stripy `c51f4747…`, dotty `48ea340c…`;
  - `obj_egg` (`c25ed583…`) and `dinonursery_bg` are identical in base and candidate.
- **Nothing depends on the nest geometry:** `PlaygroundPlaceTests` uses its own synthetic target, and `check_art_batch21.py` is unrelated art.

## What the candidate does (modelled exactly; the 10 formulas are asserted against the source)
- Egg size is `min(W,H) × 0.17`. Egg sprite width is `size × min(1.4, obj_egg aspect)`, the same rule `PlayObject` uses for the real eggs.
- `eggRowWidth = 2.2·size + eggWidth`, and `eggRowCenterX = −0.3W + 1.1·size`, which is the centre of the middle egg.
- The ellipse is `1.12 × eggRowWidth` wide, its height is width ÷ (1194/464), and it sits at (`eggRowCenterX`, −0.05H), as before. It has a 6 pt white stroke (3 pt outside).

## Measured in the 14 adaptive windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo)
| Check | Result |
|---|---|
| Every egg's base centre inside the ellipse at the egg's own x (an ellipse narrows away from its centre line) | **14/14** |
| Each egg's whole base width on the ellipse | **100 %** for all three eggs, in all 14 windows |
| Ellipse including its stroke: on screen and inside the safe area | **14/14** |
| Clear of the back button, tub, foods and ball | **14/14** |
| **Sprite vs shell bounds:** the candidate measures the egg row on **full sprite bounds** (transparent margins included) | nest = **1.143 ×** the visible shell row (proposal `9071e6f`: 1.12 × the shell row), i.e. **+2.0 %** larger in every window. Acceptable: a slightly larger overhang, and still safe and overlap-free everywhere. No change needed. |
| Nest size range | 182×71 pt (Split View 1/3, Slide Over) to 587×228 pt (iPad 13") |

## Fallback ellipse vs actual nest art: the rule for the art integration step
The nest art is a 1536×512 canvas whose visible shell is 1194×464, centred (171 px clear at each side, 24 px at top and bottom).
- **Naive:** `SKSpriteNode(texture: dino_nest, size: CGSize(width: nestWidth, height: nestWidth / nestAspect))` would make the visible nest only **77.7 %** of the ellipse and squash the art to **0.858×** its width (a 3.0:1 canvas in a 2.573:1 box). It would cover the egg row in **0/14** windows.
- **Correct:** the sprite size is `CGSize(width: nestWidth * 1536/1194, height: nestWidth * 1536/1194 / 3.0)`, centred at the same point. The visible nest then equals the ellipse and covers the egg row in **14/14**. Keep the ellipse as the fallback when the texture is absent.

## Evidence (`review_nest_sizing.py`; reproducible: identical bytes on rerun)
- `review_output.txt` and `results.json`: per-window sprite row, shell row, candidate and proposal sizes, base support for each egg, bounds, overlaps, and both art-sizing simulations.
- `review_layouts_1.jpg` and `review_layouts_2.jpg`: for each of the 14 windows, the candidate's fallback ellipse (left) and the nest art drawn with the correct rule (right), with the balanced eggs, foods, ball, tub and back button.
- **Scope:** offline static/image review only. No build, simulator, XCTest, device, hosted CI or user test.
