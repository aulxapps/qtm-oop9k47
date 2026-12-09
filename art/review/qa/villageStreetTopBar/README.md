# Alphabet Village street: door / top-bar overlap fix, layout-only candidate (not merged)

Branch `claude/village-street-topbar-fix`, based on `premium/wonderverse` @ `49326ac`.

This is a layout-only, reversible candidate: one function plus one call site.
- **Not changed:** art, the door clip (not wired), sheet, flagship checker, homepage.
- **Not run:** native or in-game verification.

## The problem (baseline 49326ac, verified)

In `AlphabetVillageScene.build()` the house line is `groundY = -0.18 H`, the house width is `min(0.56 W, 340)`, and each door spans 0.02…0.52 × house width above the line.

On **iPhone SE landscape** (667×375, no insets) the door top sits at **109.3 pt**:
- **back button:** its real bottom is 105.5 pt (72×72 at `SafeArea.leading + 14`, `SafeArea.top + 10`; `GamePlayerView.BackToLibraryButton`);
- **stars:** the star counter's bottom is 95.5 pt;
- **result:** the door overlaps the stars by 13.8 pt and the back button by 3.8 pt. The street scrolls sideways, so any door can pass under them.

All other 13 reviewed windows are clear.

## The candidate

**`VillageControlsLayout.streetGroundY(width:height:insets:houseWidth:)`** (new, pure, testable):
- It keeps `-0.18 H`, lowering the house line only as far as needed to keep door tops ≥ 8 pt below the back button (covering its 1.12× tap nudge) and ≥ 4 pt below the stars.
- It never lowers a door to within 4 pt of the mode button.

**`AlphabetVillageScene.build()`:**
- `groundY` now calls `streetGroundY`.
- `houseW` stays `min(0.56 W, 340)`.
- Door size, hinge (anchor `.zero`), letter label, peek and spacing are untouched.
- The backdrop follows automatically, because `backdropFit` is already given `groundY / k`.

**Why the street is lowered rather than the houses shrunk (rejected first attempt):**
- Shrinking the houses (SE: 340 → 305.8 pt) also cleared the top bar.
- But the sweep showed a new problem: after a live resize or rotation the camera refit shrank those doors below 44 pt, where the old layout did not (for example a 1280×375 window resized to 416×663: 41.7 pt vs 46 pt).
- Lowering the line keeps every door its approved size.

## Baseline vs candidate bounds (14 reviewed windows, screen pt, y up from centre)

| window | house | line before → after | door top before → after | back bottom | stars bottom |
|---|---|---|---|---|---|
| **iPhone SE landscape 667×375** | 340.0 | **−67.5 → −85.3** | **109.3 → 91.5** | 105.5 | 95.5 |
| iPhone 17 Pro landscape 874×402 | 340.0 | −72.4 (same) | 104.4 (same) | 119.0 | 109.0 |
| Stage Manager short 700×420 | 340.0 | −75.6 (same) | 101.2 (same) | 128.0 | 118.0 |
| other 11 (portrait phones, iPads, Split View, Slide Over, Duo outer/inner/half) | unchanged | unchanged | unchanged | — | — |

The full table is in `candidate_check_output.txt`. After the change, SE landscape's door bottom is −78.5 pt and the mode button top is −105.5 pt, so the doors stay above it.

## Tests (portable, deterministic)

`scripts/check_village_street_layout.py` (new; exports `FAILS`, wired into `scripts/check_logic.py`) mirrors `streetGroundY` and the door rectangle. It also asserts that the Swift source still contains the exact formulas.

| Coverage | Size |
|---|---|
| reviewed windows | the 14 from `scripts/check_carwash_layout.py` |
| live-resize pairs among those 14 | 182 |
| size and safe-area sweeps (phone portrait, phone landscape, iPad/Stage Manager windows, Duo) | 1,686 |
| realistic resizes (iPad/Stage Manager, Duo fold, phone rotations) | 1,179 |

| Run | Result |
|---|---|
| new check on the **baseline** Swift (49326ac sources) | exit 1: mirror mismatch; old line fails only iPhone SE landscape (door top 109.3 vs 105.5 / 95.5) — `baseline_tree_check_output.txt` |
| new check on the **candidate** (twice, byte-identical) | exit 0, **0 fails** — `candidate_check_output.txt` |
| `python3 scripts/check_logic.py` (all existing portable checks), baseline | OK: all logic checks passed |
| same, candidate | **OK: all logic checks passed** (incl. the new check) |

**Rules enforced:**
1. **Top bar:** no door top reaches the back button (8 pt) or the stars (4 pt) wherever a full-size door fits between the top bar and the mode button. That covers all 14 windows, every real iPhone and the resize pairs.
2. **No new problems:** nothing new appears versus the old layout (mode button, safe area, 44 pt tap target, backdrop cover and ground lock).
3. **Unchanged elsewhere:** only iPhone SE landscape moves.

**Recorded, not hidden:**
- **218 pre-existing cases (identical in the old layout):** live rotation or resize shrinks doors below 44 pt, and 36 rotation cases put door bottoms near the mode button.
- **152 windows of 375 pt or less in the sweeps:** a full-size door cannot fit between the top bar and the mode button.
  - Examples: 320–360 pt "phone landscape" heights (no supported iOS 26 iPhone has these), and a 375 pt iPad window with 24/20 insets.
  - Here the candidate is improved and never worse, but not claimed fixed.
  - Whether such Stage Manager windows occur, and what insets they have, cannot be modelled reliably from the repo. No speculative change was made for them.

`PoopMachineTests/VillageControlsLayoutTests.testStreetDoorsClearTheTopBarAndModeButton` is the native twin. **It has not been run** (no Xcode here).

## Changed paths

- `PoopMachine/Wonderverse/Logic/VillageControlsLayout.swift` (+20: constants + `streetGroundY`)
- `PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift` (+4 −1: `groundY` call)
- `PoopMachineTests/VillageControlsLayoutTests.swift` (+20: native twin, not run)
- `scripts/check_village_street_layout.py` (new portable check)
- `scripts/check_logic.py` (+1 entry: runs the new check)
- `art/review/qa/villageStreetTopBar/` (this README + outputs)

`docs/INVENTORY.md` is regenerated by `check_logic.py` on every run, baseline included. It was restored, not committed.

## Not verified

- **Native rendering:** no on-device or Simulator rendering, no XCTest run, no native or hosted build, and no in-game verification of the moved street line.
- **Visual review:** how the slightly lower street looks against the backdrop in iPhone SE landscape has not been checked; the geometry says the backdrop still covers and stays ground-locked.

## Owner decisions

1. Whether to adopt this candidate (a separate, reviewed merge; native and XCTest verification first).
2. Whether short-window cases of 375 pt or less matter enough to justify shrinking houses there, accepting the after-resize tap-target trade-off.
