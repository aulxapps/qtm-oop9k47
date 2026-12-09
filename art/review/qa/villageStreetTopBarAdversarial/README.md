# Adversarial audit: Alphabet Village street/top-bar candidate (313f367), review only

Branch `claude/village-street-topbar-adversarial`, based on `313f367` (`claude/village-street-topbar-fix`). It adds only this folder. The candidate, production `49326ac`, art, door clip, sheet, checkers and homepage are unchanged. No equivalent audit existed.

## Verdict

- **First-layout contract (0 breaches):** every first layout keeps doors ≥ 8 pt below the back button and ≥ 4 pt below the stars wherever a full-size door fits, and leaves normal layouts unchanged.
- **Confirmed regression, minor (71 cases, all resize-only):**
  - **What:** after a live resize to a shorter window, a street lowered at build can come within 4 pt of the drawn mode button. In 12 cases it overlaps it, by at most **0.077 pt**.
  - **Where:** build windows 361–395 pt tall, shown windows 345–385 pt. Realistic example: Stage Manager 896×390 (24/20 insets) → 1344×385 leaves 2.64 pt, where the baseline kept 27.9 pt.
  - **Cause:** `streetGroundY` runs once in `build()`. `didChangeSize` only rescales the camera, so the lowered line is never revisited.
- **Confirmed finding (drawn vs touch mode button):**
  - **What:** the candidate clears the **drawn** 150×70 mode button, but `touchesBegan` takes any touch within a **70 pt radius** of its centre first.
  - **Effect on iPhone SE landscape:** the lowered door bottom (−78.5 pt) sits about 8 pt inside that circle (top −70.5 pt), where the baseline door bottom (−60.7 pt) was outside it. Across the sweeps, 151 first layouts newly put door art inside the circle.
  - **Impact:** taps on the lowest few points of a door that has scrolled to the bottom-right toggle the mode instead of opening the house. The house tap zone (from 20 pt below the house line) already overlapped that circle at baseline, so no control becomes unreachable.
- **Not a defect, but out of scope:** doors are not hit-tested. `touchesEnded` opens a house anywhere in |dx| < 0.55 houseW, from 20 pt below the line up to 1.3 houseW above it. The candidate therefore separates the door **art** from the top bar. The house roof, window peek and tap zone still reach under the top bar on iPhone SE landscape, at baseline and in the candidate alike. The SwiftUI back button sits above the SpriteView and keeps its own taps.

## How it was checked (stdlib only, deterministic)

- **Command:** `python3 -I art/review/qa/villageStreetTopBarAdversarial/adversarial_street_audit.py . <out>`. Two runs gave byte-identical `audit_output.txt` and `audit_results.json`.
- **Independent of the candidate's mirror:** the harness does not import the candidate's Python mirror. It asserts **39 source facts verbatim** at 313f367:
  - the SwiftUI back-button padding and size, its tap-nudge scale and `.resizeFill`;
  - the door size, anchor and position, and the house tap zone;
  - the camera's build position and the fact that it is only ever moved in x;
  - the camera refit and controls layout on resize;
  - the star sprites, and the mode button's drawn size and 70 pt touch radius.
- **Candidate formula:** `streetGroundY` is evaluated by interpreting its own Swift body, so the tamper cases edit that text.
- **Y-axis proof:**

  | | before | after |
  |---|---|---|
  | door top, scene y-up | 109.3 pt | 91.5 pt |
  | door top, measured from the top (SwiftUI y-down) | 78.2 pt | 96.0 pt |
  | back button bottom, measured from the top | 82.0 pt | 82.0 pt |
  | clearance to the back button | −3.8 pt | +14.0 pt |
  | clearance to the stars | −13.8 pt | +4.0 pt |

  The SwiftUI back-button rectangle equals the layout model exactly.

| Coverage | Cases | Contract / regression problems |
|---|---|---|
| 14 reviewed windows, first layout | 14 | 0 (only iPhone SE landscape moves) |
| all 182 resize pairs, both directions | 182 | 0 |
| real iPhones, portrait + landscape + rotations both ways | 44 | 0 |
| Stage Manager grid + resizes; Duo + fold/unfold | 933 | 0 |
| branch thresholds (±1, 0.5, 0.01, 1e-6 pt around both branch points; line continuous) | 576 | 0 |
| seeded realistic iPad window fuzz + resizes (seed 20261209) | 3,000 | 0 |
| dense short-window band resizes (375–460 pt, real insets) | 19,934 | **70 (the regression above)** |
| arbitrary stress fuzz | 2,000 | 1 (the same class) |

**Other checks:**
- **Resize walks:** 400 seeded walks (2,203 steps). Returning to the build size is identical, and camera scrolling never moves doors vertically.
- **Scroll range:** doors sweep the full width, so a vertical overlap is always reachable.
- **Back-button nudge:** its 4.32 pt grow is covered by the 8 pt clearance.
- **Door width:** every door narrower than 44 pt (56 cases) is pre-existing.
- **Resize shortfalls (1,830):** the promise is not met after a resize, but the candidate is no worse than baseline. 887 are identical to baseline and 943 are improved but not fully cleared. The line is build-time only, so the clearance is guaranteed for the build window, not after later resizes.

**Tamper (each must be rejected; all were):**

| Tamper | Problems detected |
|---|---|
| T1 sign of the usual line reversed | 319 |
| T2 offset direction reversed | 53 |
| T3 back-button clearance removed | 26 |
| T4 stars clearance removed | 27 |
| T5 mode clearance removed | 13 |
| T6 normal layout 0.18 → 0.17 | 319 |
| T7 mode floor dropped | 13 |
| T8 every window lowered 1 pt | 319 |
| T9 oscillating resize (groundY flipped in `didChangeSize`) | rejected by the source facts |

The genuine candidate has 0 problems.

**Committed checks re-run on an exact read-only checkout of 313f367** (`committed_checks_rerun.txt`):
- `scripts/check_village_street_layout.py`: exit 0.
- `scripts/check_logic.py`: "OK: all logic checks passed".
- Both miss the regression class: the candidate's sweep never resizes a short window to an even shorter one.

**Matrix, 14 reviewed windows** (screen pt, y up; door top and door bottom shown baseline → candidate). Full data is in `audit_results.json` → `matrix_14`.

| window | line | door top | back bottom | stars bottom | mode top (drawn / touch) | door bottom |
|---|---|---|---|---|---|---|
| iPhone SE landscape | −67.5 → −85.3 | 109.3 → 91.5 | 105.5 | 95.5 | −105.5 / −70.5 | −60.7 → −78.5 |
| iPhone 17 Pro landscape | −72.4 | 104.4 | 119.0 | 109.0 | −98.0 / −63.0 | −65.6 |
| Stage Manager short | −75.6 | 101.2 | 128.0 | 118.0 | −128.0 / −93.0 | −68.8 |
| other 11 | unchanged | unchanged | — | — | — | unchanged |

## Runtime dependencies not modelled

- **Safe-area timing:** `SafeArea.*` is read from the key window when `build()` runs. With no key window it falls back to a top inset of 44 and a bottom of 20. A build at a transient size, or before the final insets, fixes `groundY` from those values.
- **Build size:** `designSize` is the size at the first `didMove`, and SpriteView may present at an intermediate size.
- **Stage Manager and Split View:** real inset values and minimum window heights are assumed from the reviewed windows, not measured.
- **Stars:** they start invisible (alpha 0) and fade in later.
- **Camera transform:** the SpriteKit camera behaviour (screen = (world − camera) / scale; camera children counter-scaled) is standard SpriteKit, but it was not executed here.

## Smallest future native validation sequence (none run here)

1. **Owner decision on the two findings:** either accept them, or make a candidate revision that also uses the 70 pt touch radius as the mode floor and re-applies the line on `didChangeSize` (or clamps it there). Re-run this harness either way.
2. **XCTest:** run `VillageControlsLayoutTests` in Simulator, including the candidate's `testStreetDoorsClearTheTopBarAndModeButton`.
3. **iPhone SE (3rd gen) Simulator, landscape:** capture a screenshot of the Alphabet Village street at first launch and after scrolling to the last house. Check that the door tops clear the back button and stars, and that a tap on the lowest door strip at the bottom-right opens the house rather than the mode.
4. **iPad Simulator, Stage Manager:** resize a 390 pt-tall window to about 385 pt and re-check door versus mode button. Rotate an iPhone landscape ↔ portrait.
5. **Only then:** a reviewed merge decision.
