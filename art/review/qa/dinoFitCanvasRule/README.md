# Still-matched FIT canvas rule: draft addendum and review checker (review-only)

Branch `claude/dino-fit-canvas-rule-proposal`, based on `premium/wonderverse` @ `49326ac`. It adds only `art/review/qa/dinoFitCanvasRule/`. Nothing is adopted, approved, merged or generated, and the flagship sheet and flagship checker are unchanged.

| file | what |
|---|---|
| `SPEC_ADDENDUM_DRAFT.md` | draft rule text, zero-jump rationale and limits |
| `check_fit_canvas.py` | standalone **stdlib-only** draft checker (R1–R8), sha256 `8f266f79fea5f9cf51cb571668b287f84abc70f0a1bff9e1bdc376ac53029cf8` |
| `make_pins.py` → `fit_clip_pins.json` | exact refs and frame hashes of the pinned fit clips (remote heads verified) |
| `test_fit_canvas.py` → `test_output.txt`, `test_results.json` | tests on disposable copies (Pillow only re-encodes the tampered copies) |

## Pinned clips
| id | role | branch | ref | folder | canvas |
|---|---|---|---|---|---|
| `longneck_happy` | primary (repaired + expression) | `claude/dino-longneck-happy-expression` | `df24787bd7e42398fac9dba378d273c6314e0007` | `art/review/proposals/baby_longneck_happy_expression/fit` | 764x900 |
| `longneck_eat` | primary (repaired) | `claude/dino-longneck-eat-exact-contact` | `54491054333b4b1044ed12b180e7f8a0951feb62` | `art/review/proposals/baby_longneck_eat_exact_contact/fit` | 764x900 |
| `trex_happy` | primary (repaired + expression) | `claude/dino-trex-happy-expression` | `713b25c658ff5088888b3e2c344fece966fdc993` | `art/review/proposals/baby_trex_happy_expression/fit` | 610x884 |
| `trex_eat` | primary (repaired) | `claude/dino-trex-eat-exact-contact` | `ea6ee5f5a9ee6bfb24ccee33042fcc8becae330b` | `art/review/proposals/baby_trex_eat_exact_contact/fit` | 610x884 |
| `triceratops_happy` | primary (repaired + expression) | `claude/dino-trike-happy-expression` | `84144ce6360739eee27ca7e556d1424b6e2279dd` | `art/review/proposals/baby_triceratops_happy_expression/fit` | 689x848 |
| `triceratops_eat` | primary (repaired) | `claude/dino-trike-eat-exact-contact` | `fb156cec641b3ce7953db70111c14427e3d3efce` | `art/review/proposals/baby_triceratops_eat_exact_contact/fit` | 689x848 |
| `longneck_happy_repaired` | alternate (repaired, no expression) | `claude/dino-longneck-happy-exact-contact` | `1ef66150ec9c2cda6918880078b224b06d392bf7` | `art/review/proposals/baby_longneck_happy_fit` | 764x900 |
| `trex_happy_repaired` | alternate (repaired, no expression) | `claude/dino-trex-happy-exact-contact` | `88e2513ee7a84e99a3b3e4e5a18b4081ea8f0d76` | `art/review/proposals/baby_trex_happy_fit` | 610x884 |
| `triceratops_happy_repaired` | alternate (repaired, no expression) | `claude/dino-trike-happy-exact-contact` | `ac487e364f36b851735d484862e77c0d386ea8f3` | `art/review/proposals/baby_triceratops_happy_exact_contact/fit` | 689x848 |

## Commands and results (offline after `git fetch`)
    python3 art/review/qa/dinoFitCanvasRule/make_pins.py . art/review/qa/dinoFitCanvasRule/fit_clip_pins.json
    python3 art/review/qa/dinoFitCanvasRule/test_fit_canvas.py . art/review/qa/dinoFitCanvasRule
    # single clip, e.g.:
    python3 -I art/review/qa/dinoFitCanvasRule/check_fit_canvas.py <clip_dir> PoopMachine/Art/Objects/obj_baby_trex.png baby_trex_eat --pins art/review/qa/dinoFitCanvasRule/fit_clip_pins.json --pin trex_eat

**Result: pass.**
- **Pinned clips:** all 9 (6 primary + 3 alternates) PASS R1–R8 on disposable copies. The decoded contact agrees with Pillow in every frame.
- **Reject tests:** 13/13 behave as expected.
- **Placement:** all 9 recorded 14-window placements are on screen, inside the safe area and overlap-free in 14/14 windows, with a fit size jump of 0%.

| reject test (copies of `trex_happy`) | expected | outcome |
|---|---|---|
| wrong dimensions (frame 03 re-canvassed to 760x900, rehashed) | FAIL R3 | as expected |
| missing frame 05 | FAIL R1 | as expected |
| extra frame 08 | FAIL R1 | as expected |
| frame 00 swapped for frame 01, manifest + base rehashed | FAIL R4 | as expected |
| inconsistent base_sha256 on frame 00 | FAIL R7 | as expected |
| one body pixel changed in frame 02, manifest rehashed (no pins) | PASS (R1-R7 cannot see a consistently rehashed pixel edit) | as expected |
| one body pixel changed in frame 02, manifest rehashed (with pins) | FAIL R8 | as expected |
| contact drift: foot widened in frame 04, rehashed | FAIL R5 | as expected |
| visible pixel in the 4 px band of frame 06, rehashed | FAIL R6 | as expected |
| frame 02 re-saved as RGB (unsupported), rehashed | FAIL R2 | as expected |
| manifest "still" hash wrong | FAIL R7 | as expected |
| longneck still given for the T-rex clip | FAIL R3 | as expected |
| strict 760x900 set of the same clip | FAIL R3 x8 | as expected |

**Test note.** The first contact-drift test copied a fully transparent pixel. The T-rex contact row is sparse (21 px across 232..285), so it changed nothing visible and was caught only by R8. The test now copies the row's most opaque pixel, and R5 rejects it: contact becomes 879, 218..285, 33 px against the still's 879, 232..285, 21 px.

## Unresolved (owner)
- Accept or reject the draft rule. If accepted, a separate change would edit the sheet row and give the flagship checker a still-canvas rule.
- Choose expression or repaired-only for the happy clips.
- Approve the art.
- Native and hosted gates: none run (A$0).
