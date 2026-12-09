# Alphabet Village street drag: 1:1 with the finger at every camera scale (review-only candidate)

**Branch:** `claude/village-street-drag-scale-fix`, one commit on exact `b7533b0`, the verified integration candidate. No existing ref is changed or merged.

## Defect (present in b7533b0 and in production 49326ac)

**Unscaled drag**
- `touchesMoved` set `cam.position.x = camStart − Δview.x`, and took velocity from `UITouch.previousLocation` in view points.
- The scene is `.resizeFill`, so one view point is one screen point. After a live resize, though, `refitForWindowChange` sets the camera scale to `k = max(designW/W, designH/H)` world points per screen point.
- With k ≠ 1, the street moved 1/k as far as the finger, and a fling coasted at 1/k of the finger's screen speed.

**Resize during a held finger**
- The view coordinates under the finger change (most of all on rotation), while `panStart`, `camStart` and the old `previousLocation` stay in the old layout. The street jumped on the next move.
- Momentum from before the resize carried on.
- A finger held through a resize could still end as a tap.

**Cancel**
- A system cancel left the last fling momentum running.

## Change (`AlphabetVillageScene.swift` only, drag/velocity only)

**Drag distance and velocity**
- `cam.position.x = camStart − (now.x − panStart.x) · k`, with `k = cam.xScale` read at the move.
- `velocity = (now.x − panLast.x) · k / max(dt, 1/120)`. This is world units per second, which `tick` already uses (`cam.x −= velocity · dt`).
- `panLast` is our own last finger position. It is set when a touch begins and after every move, replacing `previousLocation`.

**14 pt threshold**
- Unchanged, in screen points: `abs(now.x − panStart.x) > 14`.

**Live resize**
- `didChangeSize` adds `if built { rebasePanForResize() }` after the existing resize line, which is kept byte-identical.
- The rebase does three things:
  - It drops momentum.
  - If a finger is down, it re-anchors that finger where it is now, at the current camera. So there is no jump and no drift.
  - It marks the gesture as moved, so it cannot end as a tap. That includes the door-in-circle open.

**Cancel**
- `touchesCancelled` also sets `velocity = 0`.

**Unchanged**
- Layout and art, the street line and touch priority, tracked containers, guided logic, VoiceOver, and Reduce Motion (`tick` still zeroes velocity under it).
- A second finger is still ignored while one pans.

## Evidence (deterministic; every command run twice, byte-identical; `evidence/`)

**`python3 scripts/check_village_drag_scale.py --report <out>`** (new; also wired into `scripts/check_logic.py`)
- The scene's own pan-start, `touchesMoved`, rebase, cancel and `tick` statements are translated from the source and replayed. Expected values come only from the contract: the world point under the finger stays under it once the finger is past 14 screen points; momentum equals the finger's screen speed × k; a resize re-anchors and drops momentum; a cancel leaves no tap and no momentum.
- **Coverage:**
  - 584 seeded gestures, 7,649 moves, 25,072 frames.
  - Frame times 1/120, 1/60, 1/30 and 1/20 s (mixed within gestures).
  - Zooms from built windows shown in rotated, Stage Manager, Duo, wider and shorter windows.
  - 1,280 reversals and 1,106 frames clamped at house A or Z.
  - 191 mid-gesture resizes (rotation, Stage Manager, Duo), including a resize before the finger passed 14 pt.
  - 99 cancels, 124 ignored second fingers, and a fresh gesture after each.
  - Reduce Motion on and off.
  - An explicit check that the world point stays under the finger at zoom 1 and 2.
- **Results:**

| Variant | Mismatches |
|---|---|
| **Candidate** | **0** |
| `b7533b0` (before this fix) | 12,444 (e.g. zoom 2: content at 510 pt when the finger is at 520 pt) |
| T1 missing scale | 10,700 |
| T2 inverse scale | 10,896 |
| T3 threshold scaled by k | 137 |
| T4 stale gesture anchor (no rebase on resize) | 4,160 |
| T5 inertia in view units | 2,777 |
| T6 momentum kept on cancel | 1,271 |

**Existing integrated suites** (unchanged results):
- `scripts/check_village_house_nodes.py --report`: candidate 0 fails, 5/5 tampers.
- `scripts/check_village_street_layout.py`: 0 fails.
- `art/review/qa/villageStreetTouchResize/adversarial_touch_resize_audit.py . .`: pass, 22,883 layouts.
- `art/review/qa/villageStreetHouseIntegration/cross_feature_audit.py`: pass; candidate 0 mismatches.
- `python3 scripts/check_logic.py`: `OK: all logic checks passed`. `docs/INVENTORY.md` was restored after each run.

**One model adaptation, shown to be needed:**
- `check_logic.py` failed because `scripts/check_village_house_nodes.py` asserted the old pan line verbatim.
- It now accepts either the production form or the scaled form. Its drag model runs at k = 1, where both move the camera by the finger distance.
- It still passes on `53a0d57` and on `b7533b0`.

**Model assumption left unchanged:**
- The cross-feature audit's tap-vs-drag check moves the camera by the drag distance unscaled, on both its candidate side and its contract side. So it does not measure drag distance. It still checks that a drag never opens a house, and the new suite covers the distance.

## Native-only (modelled, not proven offline)

- **Coordinate contract:** with `.resizeFill`, `UITouch.location(in: view)` x maps to scene screen x with the same direction and scale, and `cam.xScale` is the world-per-screen factor. This is SpriteKit's documented camera behaviour, modelled here and not executed.
- **Finger position after a resize:** what `location(in: view)` reports for a finger held through a rotation or Stage Manager resize, and whether UIKit cancels such touches instead. Either case is handled: a cancel leads to the cancel path, a continued touch to the rebase. Which one happens is native-only.
- **Event timing:** that `didChangeSize` runs before the next `touchesMoved` for that finger, and the frame ordering of touch events before `update`.
- **No new XCTest:** the behaviour needs real `UITouch` sequences, which XCTest cannot synthesise.

## Smallest native validation plan (not done)

1. On an iPad simulator, open the village in a Stage Manager window, resize it narrower, then drag. A house should stay under the finger across the screen, and a fling should coast at the finger's speed. Repeat at the original size.
2. Hold a finger on the street, rotate the simulator, then keep dragging. The street should not jump, and lifting the finger should open nothing.
3. Fling, then rotate while it coasts. It should stop at the rotation.
4. With Reduce Motion on, the street should stop on release, and taps should still open the touched house.
5. On an iPhone, drag from house A past the start, reverse, and drag past Z. The street should stay clamped with no jump on reversal beyond the existing overscroll dead zone.

## Files

- `PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift`
- `scripts/check_village_drag_scale.py` (new)
- `scripts/check_village_house_nodes.py` (pan-line needle accepts either form)
- `scripts/check_logic.py` (one entry added)
- `art/review/qa/villageStreetDragScale/README.md` and `evidence/`
