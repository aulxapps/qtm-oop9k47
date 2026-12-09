# Alphabet Village integration candidate: house-node fix + street line / touch priority / resize (review only)

**Branch:** `claude/village-street-house-integration`, from exact production `49326ac`.

**What it combines (merge only):**
- `53a0d57`: House tracks its placed container.
- `a432abf`: door-vs-mode touch priority and the resize recompute. Its parent `313f367`, the short-window street line, comes with it.

All existing refs are untouched. Nothing was merged into production.

## Ancestry

```
49326ac ─┬─ 53a0d57 ───────────────── merge 1 (house-node fix)
         └─ 313f367 ─ a432abf ──────── merge 2 (street/touch/resize; check_logic.py list conflict resolved)
                                       └─ house-node check adapted to the street line (test model only)
                                          └─ cross-feature audit + one XCTest
```

## Conflicts

1. **Known textual conflict:** `scripts/check_logic.py`, the one-line list of extra checks. Each side added one name, and the script verified that nothing else differed. Both entries were kept, `check_village_house_nodes.py` then `check_village_street_layout.py`. No other textual conflicts; `AlphabetVillageScene.swift` merged automatically.
2. **Semantic conflict, found by `check_logic.py` after merge 2.** No app code changed for it.
   - `scripts/check_village_house_nodes.py` (from `53a0d57`) pinned production's `groundY = -H * 0.18`, which `313f367` replaces with `streetGroundY`.
   - Its resize tamper anchored on the old `didChangeSize` line.
   - The adaptation in its own commit (+17/−4, test model only):
     - The check accepts either line. The line only sets the height of the tap band.
     - The tamper now anchors on `refitForWindowChange();`.
   - The adapted check still passes on `53a0d57` alone.

The app code in this tree is exactly the union of the two fixes. Nothing was redesigned or extended.

## Cross-feature audit

`python3 art/review/qa/villageStreetHouseIntegration/cross_feature_audit.py <repo> <out>` is stdlib-only and seeded.

**How it works:**
- An independent contract states what a child should get:
  - The rendered street: container i at i·spacing on the current line.
  - The drawn controls.
  - The street line: lowered only to clear the back button by 8 pt and the stars by 4 pt, never below the drawn mode button + 4 pt, and recomputed from scratch on resize.
  - Touch priority: the visible capsule toggles the mode; door art inside the 70 pt circle opens its house; the rest of the circle toggles the mode; elsewhere, house zones open houses.
- Each variant's behaviour is derived from its own Swift source, then replayed on identical seeded inputs. The source facts read are: the House binding, the `streetGroundY` and `modeTakesTouch` bodies, the resize path, the halo and cancel lines, and the parent move.

**Coverage per variant:**

| Check | Cases |
|---|---|
| Builds (14 windows + 8 resize sequences) | 22 |
| A–Z clamp and scroll checks | 66 |
| Resize steps (rotations, Stage Manager, Duo fold, ×3 round trips each) | 132 |
| Taps after resizes | 792 |
| Edge taps (both sides of the 70 pt circle, capsule edge, door bottom/sides, house boundaries ±0.549/±0.551 and the ±0.59 gap, at 3 camera scales and 3 offsets incl. a door under the mode button) | 97,416 |
| Tap-vs-drag (10/15 pt) and cancel (each followed by an empty tap) | 80,784 |
| Reduce Motion pairs (inertia stops; the same tap gives the same house) | 88 |
| VoiceOver steps / guided quests | 880 / 110 |
| Synthetic door-over-circle precedence points | 3,841 |

**Results (mismatches against the contract):**

| Variant | Mismatches |
|---|---|
| **Integration candidate** | **0** |
| Production `49326ac` | 115,663 |
| `53a0d57` alone (street fix dropped) | 3,993 |
| `a432abf` alone (house fix dropped) | 114,172 |
| Tamper: detached node restored | 114,172 |
| Tamper: one node for every house | 114,326 |
| Tamper: stale resize geometry | 546 |
| Tamper: resize from the current line (drift) | 865 |
| Tamper: old circular priority | 2,986 |
| Tamper: door beats the visible capsule | 2,421 |

**Not a tamper: keeping the halo after cancel.** I tried it and dropped it, because it cannot change behaviour. The next pan touch always overwrites the halo, and `touchesEnded` returns early without a pan. This is recorded so it is not mistaken for a gap.

## Commands (each run twice; all outputs byte-identical, see `evidence/` and `evidence/SHA256SUMS_run1.txt`)

| Command | Result (both runs) |
|---|---|
| `python3 art/review/qa/villageStreetHouseIntegration/cross_feature_audit.py . <out>` | pass |
| `python3 art/review/qa/villageStreetTouchResize/adversarial_touch_resize_audit.py . . <out>` (a432abf suite) | pass: 22,883 layout cases, 588 touch layouts, 0 fails, 8/8 tampers. It now reports the detached `House.node` defect as absent. |
| `python3 scripts/check_village_house_nodes.py --report <out>` (53a0d57 suite) | candidate 0 fails, 5/5 tampers, production 4,530 fails |
| `python3 scripts/check_village_street_layout.py` | 0 fails |
| `python3 scripts/check_logic.py` | `OK: all logic checks passed` (`docs/INVENTORY.md` restored after each run, not committed) |

## XCTest

`PoopMachineTests/AlphabetVillageIntegrationTests.swift` adds one test for the only interaction neither branch covers: `relayoutStreetLine` moving the real tracked containers.
- It builds at 896×390 and resizes 667×375 → 1344×385 → 896×390 → 667×375 → 896×390.
- After each step it checks:
  - the same 26 container identities
  - each at i·spacing on the recomputed line
  - exactly the build line again back at 896×390 (no drift)
  - the camera clamp still reaching A and Z

It has **not been compiled or run**, because there is no Mac or Xcode here.

## Native-only limits (modelled, not executed)

- **Touch conversion:** `touch.location(in:)` through the camera and the door's parent, and `SKSpriteNode.contains` on the live door frame.
- **Frame loop only:** `SKAction` moves (VoiceOver next/previous) and the door open/close animation.
- **Input:** real `UITouch` taps, drags and system cancels.
- **Safe-area timing:** the `SafeArea` values at resize time.
- **Feel:** the scrolling street, now working, needs on-device validation. The drag speed after a camera refit is 1/k of the finger (pre-existing).

## Smallest native validation plan (not done)

1. On Xcode 26+, run `AlphabetVillageIntegrationTests`, `AlphabetVillageHouseNodeTests` and `VillageControlsLayoutTests`.
2. On an iPhone SE landscape simulator:
   - Scroll A→Z.
   - Tap a door bottom inside the mode circle (the house opens), then tap the capsule (the mode toggles).
   - Start a drag on that door: it should scroll and open nothing.
3. Repeat with Reduce Motion on (no fling) and with VoiceOver: Next/Previous/Open.
4. Rotate, and on an iPad simulator resize a Stage Manager window short → wide → back, mid-street. Houses should stay on one line with no jump on return, and taps should still match.

## Files added here

- `README.md`
- `cross_feature_audit.py`
- `evidence/`: run outputs and logs, plus `SHA256SUMS_run1.txt`
- `PoopMachineTests/AlphabetVillageIntegrationTests.swift`
