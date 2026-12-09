# Alphabet Village street: touch priority (option B) + resize recompute (fix 2), review-only candidate

Branch `claude/village-street-touch-resize-fix`, based on exact `313f367`. This branch does not change `313f367`, `adeb017` or `premium/wonderverse` (`49326ac`).
Nothing was merged, built natively or hosted, or tested by the owner. There is no TestFlight build, dependency or spend.

## What changed

**Touch priority, inside the mode button's 70 pt circle only**
- The mode button keeps its 70 pt touch circle, and it always wins on its drawn capsule. That capsule is 150×70 pt with a 35 pt radius, plus half of its 5 pt stroke.
- Inside the circle but off the capsule, a touch on a visible door goes to that house.
- "Visible door" means the door's live frame in its real parent node, taken through `touch.location(in: parent)`. That frame accounts for camera scroll and scale and for door animations. A door that is hidden, or whose alpha is 0.01 or less, never takes a touch.
- If no door is under the touch, the mode button wins exactly as before.

**Gesture semantics**
- On a door touch inside the circle, the house is recorded at the start of the touch (`haloDoorHouse`).
- On a tap (no move), that house's room opens.
- On a drag, the street scrolls and nothing opens. On cancel, the record is cleared.
- Room touches, the guide poke and the back button are unchanged. The back button is the SwiftUI overlay above the SpriteView. Outside the circle, behaviour is byte-identical to before.

**Resize and rotation**
- `didChangeSize` now runs `refitForWindowChange` → `relayoutStreetLine` → `layoutControls`.
- `relayoutStreetLine` recomputes the line from scratch for the current window and the `SafeArea` insets, using `streetGroundY(…, houseWidth: houseW / k, usual: build line / k)`.
- Each house moves as a whole (its real parent node), so size, door, hinge and letter stay unchanged. The backdrop follows because `layoutControls` re-fits it to the new line.
- The line depends only on build size, camera scale and the current window. It has no drift, no oscillation, and any non-short window keeps exactly its previous on-screen line.

**Unchanged**
- House or door size, artwork, the homepage, the door animation, other controls and production gestures outside the circle.

## Results (portable, stdlib Python; double run byte-identical)

`python3 art/review/qa/villageStreetTouchResize/adversarial_touch_resize_audit.py . . <out>` returns **pass**:

**Layout coverage: 22,883 cases, 0 problems**
- The 14 reviewed windows.
- All 182 resize pairs between them.
- 11 phones in portrait, landscape and both rotations.
- 544 Stage Manager windows.
- 25 Duo fold/unfold resizes.
- 19,952 short-window resizes. This is the adeb017 regression class: **0 of the 71 regressions remain**.
- 122 safe-area changes.
- 2,000 threshold heights in 0.5 pt steps.

**Repeated resize**
- 500 seeded walks (2,941 steps) all return to exactly the build line, so there is no drift.

**Touch priority: 588 layouts × 101 scroll positions × a 21×21 grid, 0 violations**
- On the 313f367 line, this sweep finds 436 first layouts with door art inside the 70 pt circle. That is a superset of adeb017's 151; the historical harness reproduces its own 151, see `historical/`.
- 260,109 sampled door touches fall off the capsule. All of them went to the mode button before, and all go to the house now.

**Gesture semantics**
- Tap opens the house, drag opens nothing, cancel clears the record. Outside the circle nothing changes.

**Tamper tests: all 8 rejected**
- T1: stale line (no relayout).
- T2: the 70 pt circle used as the clearance floor.
- T3: the sign of the line reversed.
- T4: relayout computed from the current line (drift).
- T5: a door beating the visible capsule.
- T6: the old rule, where a door never wins.
- T7: the production line ignored after a resize.
- T8: back-button clearance removed.
- A synthetic door covering the whole circle checks capsule-over-door precedence explicitly. Real layouts never put a door on the capsule.

**`scripts/check_village_street_layout.py`** (wired into `check_logic.py`)
- Adds source needles for the new code, the from-scratch resize model and 2,442 short-window resizes.
- Checks the 896×390→1344x385 example and 13,122 touch-grid cases.
- 0 fails. Swapping its resize model to the stale one makes it fail.
- `python3 scripts/check_logic.py` → `OK: all logic checks passed`. `docs/INVENTORY.md` was restored.

**XCTest twins** in `PoopMachineTests/VillageControlsLayoutTests.swift`
- `testStreetLineRecomputedOnResizeWithoutDrift` and `testModeTouchPriority`.
- They have **not been compiled or run** (no Mac/Xcode here).

## Bounds (scene points, y up, origin at the window centre)

**iPhone SE landscape 667×375**

| | Production | Candidate |
|---|---|---|
| Door top | 109.3 | 91.5 |
| Door bottom | −60.7 | −78.5 |

- Back-button bottom is 105.5 and stars bottom is 95.5.
- The drawn mode capsule top is −105.5 and the touch-circle top is −70.5.
- The bottom 8.0 pt of the doors sits inside the touch circle. Touches there now open the house; on the capsule they still toggle the mode.

**Built 896×390, shown 1344×385 (insets 24/20)**

| | Production | 313f367 | Candidate |
|---|---|---|---|
| Door bottom above drawn mode top | 27.91 | 2.64 | 4.00 |
| Door top | 105.2 | 80.0 | 81.3 |
| Door top below back-button bottom (86.5) | — | — | 5.18 |

The 14-window matrix is in `audit_results.json` (`matrix_14`). Only iPhone SE landscape moves its line.

## Mathematical limits (reported, not claimed fixed)

**Fitting a full-size door**
- The door spans 0.5 × house width. In some short windows it cannot fit between the top-bar clearance (back − 8, stars − 4) and the drawn mode floor (+4).
- First layout: 409 swept windows, the tallest 389.5 pt (e.g. 568–874 × 350). After a resize: 1344×385 with 24/20 insets has 165 pt of room against a 170 pt door.
- There the existing safe policy holds:
  - The mode floor wins.
  - The door is never higher than production.
  - The top bar is not claimed clear.

**Moving the doors out of the 70 pt circle**
- Doing that would need shrinking the approved door, which the contract does not allow. The touch-priority rule is used instead.

**44 pt reachability**
- Every door narrower than 44 pt in any swept case was already that narrow in production (the first-layout minimum is 75.3 pt, in Split View 1/3 and Slide Over; narrower only after extreme camera-scaled resizes).
- The capsule always reaches the mode button, and the back button is unaffected. No control becomes unreachable.

## Findings outside this contract (not changed here)

1. **`House.node` is detached (pre-existing in production `49326ac`, since `a4d69bc`).**
   - `makeHouse` returns a fresh `SKNode()` that is never added or positioned; the house lives in the local `n`. So every `house.node.position.x` is 0.
   - The `update` camera clamp `max(houses.first!.node.position.x, min(houses.last!.node.position.x, …))` therefore pins the camera at x 0, and the street cannot scroll.
   - The street tap lookup in `touchesEnded` only matches house "a".
   - VoiceOver next/previous and the wiggle rotation act on the detached node.
   - The adeb017 audit modelled houses at their real positions and missed this.
   - This candidate avoids `House.node` (it uses `door.parent` and the recorded house). It does not fix the defect, because a fix changes production scrolling and VoiceOver behaviour; that needs an owner decision and a separate candidate.
2. **Development stand-ins are not moved on resize.** These are the drawn hills and road, used only when the `village_bg` backdrop art is missing. The supplied backdrop is re-fitted.
3. **Insets are read at resize time.** `SafeArea` is read when `didChangeSize` runs, the same source and timing `layoutControls` already uses. If SwiftUI delivers new insets after the size change, the line updates on the next size change only. This is the same as the existing controls; it is not new.

## Native validation still needed (not done)

- Compile the app and the XCTest twins on Xcode 26+.
- On device or simulator, check:
  - SE landscape door taps in the circle off the capsule.
  - Capsule taps toggle the mode.
  - Drag starting on a door.
  - Rotation and Stage Manager resizes back and forth.
  - Duo fold/unfold.
  - VoiceOver.

## Files

- `PoopMachine/Wonderverse/Logic/VillageControlsLayout.swift`
- `PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift`
- `PoopMachineTests/VillageControlsLayoutTests.swift`
- `scripts/check_village_street_layout.py`
- `art/review/qa/villageStreetTouchResize/`:
  - `adversarial_touch_resize_audit.py`
  - `audit_output.txt`
  - `audit_results.json`
  - `historical/adeb017_harness_on_313f367.txt`
  - `historical/adeb017_harness_on_candidate.txt` — its camera-only model and verbatim facts still match, so it is **not** evidence for this candidate
  - `README.md`
