# Dinosaur Nursery: consolidated six-clip acceptance QA (offline, review only)

Branch `claude/dino-nursery-consolidated-qa` from `premium/wonderverse@49326ac`. Only this folder was added.
- Nothing is integrated, bundled, approved or merged.
- The checker, CSV, accepted stills, Home, app code and all candidate branches are unchanged.

**Scope: offline static/image QA only.** It reads git objects and images; it does not build, run or test the app (no simulator, XCTest, device or hosted build). Native verification that the clips play in the scene is still to be done after an owner decision to bundle.

## Inventory (remote heads, verified with `git ls-remote`)
| Ref | Head | Content |
|---|---|---|
| `premium/wonderverse` | `49326ac` | scene code, accepted stills, CSV |
| `claude/flagship-checker-clip-groups` | `8a38a65` | improved checker (used read-only, unchanged) |
| `claude/dino-nursery-candidate-01` | `dc28765` | `baby_longneck_happy` strict + fit |
| `claude/dino-nursery-candidate-02` | `065f901` | `baby_longneck_eat` strict + fit |
| `claude/dino-nursery-candidate-03` | `c4c7d58` | `baby_trex_happy` strict + fit |
| `claude/dino-nursery-candidate-04` | `046ed10` | `baby_trex_eat` strict + fit |
| `claude/dino-nursery-candidate-05` | `9eca9a9` | `baby_triceratops_happy` strict + fit |
| `claude/dino-nursery-candidate-06` | `e0efe07` | `baby_triceratops_eat` strict + fit |

No consolidated Dino QA existed before this branch.

## How to reproduce
`python3 art/review/qa/dinoNurseryConsolidated/qa_dino_consolidated.py . <out_dir>`
- It reads every blob with `git show` from the pinned commits above, so the result does not depend on what is checked out.
- Rerunning gives byte-identical `results.json` and contact sheets.
- Outputs:
  - `results.json`: machine-readable; every hash, check, per-window layout row and jump.
  - `report_console.txt`: the run log.
  - `contact_strict_760x900.jpg` and `contact_fit_still_canvas.jpg`: rows are longneck, T-rex and triceratops; columns are happy 00–07 (cream) then eat 00–07 (mint). Each tile is fitted to its thumbnail, so the scale jump is measured in `results.json`, not shown in the sheets.

## Results: 11 of 11 checks pass
1. **Six complete groups.** Each candidate holds exactly `<clip>_00..07` in strict and fit, plus a manifest each.
2. **All 96 frames match their SHA-256 manifests.**
3. **Accepted stills.** `obj_baby_longneck` (764×900, `e329aa02…`), `obj_baby_trex` (610×884, `1708db0b…`) and `obj_baby_triceratops` (689×848, `2f6283d2…`) are unchanged since 7aed325 and identical to the hashes recorded in both of their clip manifests.
4. **Checker `8a38a65`** (sha256 `449136a5…`, its CSV identical to the base) on the **combined 48 strict frames: 48 pass, 0 fail**. No baby clip is missing. What remains is the 6 non-clip items owned elsewhere: the eggs, nest, tub and the egg wobble.
5. **Fit sets are rejected under the current rules:** 0 pass and 8 size failures each ("is 764x900 / 610x884 / 689x848, expected 760x900"). They are review-only proposals and are not acceptable as delivered under the CSV.
6. **Rest frames.** Per baby, strict `happy_00` is byte-identical to strict `eat_00`. Fit `happy_00` and `eat_00` are both byte-identical to the accepted still.
7. **Straight alpha.** The fringe is 0% in all 96 frames, and every generated frame has colourless clear pixels. A fit frame 00 is the still itself and keeps the still's own value: the longneck still has value 2 in clear pixels, and the others 0. Soft edges are no darker than each still's.
8. **Unique frames and loop.** All 12 clip sets have 8 unique frames. Every 07→00 seam sits inside that clip's normal frame-to-frame range.
9. **Scene-loader names in the base code.** `let babies = ["baby_longneck", "baby_trex", "baby_triceratops"]` (egg slots 0/1/2). `ArtLoader.play("\(o.art)_happy")` is called twice (hatch and bath), and `ArtLoader.play("\(eater.art)_eat")` once (feeding, with a coded-squash fallback). Frames resolve as `"%@_%02d"` and play with `resize: false, restore: true`. All 48 names exist.
10. **Layout.** All three babies, both sets, in all 14 windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo): every frame is on screen and inside the safe area, and overlaps nothing.
11. **Fit sets have zero scale jump** in every window.

## Strict-versus-still scale jump
The scene stretches each clip frame to the still's sprite (`resize: false`). So a frame whose canvas or margin differs from the still makes the baby change size when the clip starts, and jump back when the still is restored.

| Baby | Still canvas | Strict 760×900 / 24 px | Fit (still canvas) |
|---|---|---|---|
| longneck | 764×900, 4 px | **5.9 % narrower** (2.5–8.0 pt), **6.3 % shorter** (3.4–10.9 pt) | 0 % |
| T-rex | 610×884, 4 px | **22.3 % narrower** (9.4–30.4 pt), **4.9 % shorter** (2.6–8.6 pt) | 0 % |
| triceratops | 689×848, 4 px | **8.4 % narrower** (3.6–11.5 pt), **4.9 % shorter** (2.6–8.5 pt) | 0 % |

So the strict sets pass the checker but **are not production-acceptable as they stand** (owner decision on the T-rex). The fit sets have no jump but **fail the current rules**.

## Bounded recommendation for zero jump (no change made here)
**Recommended: one owner-approved, narrowly scoped spec change, and nothing else.**
- The CSV row for these clips already says "same canvas as the stills". The conflict is only its `760x900` pixels value and the 24 px margin.
- Rule for clips of **stills that already exist** (`(exist) + clips` rows only): the frames use **the existing still's own canvas and clear margin**.
- The checker change matching that rule is small: for grouped clips, take the expected size and margin from the existing still in the base instead of the pixels column. Keep fail-closed tests for wrong size, missing frames and malformed notation.
- The global 24 px rule stays unchanged for all new art.
- With that rule, the 48 fit frames already delivered would pass as they are. They have 0 % jump, are byte-identical at rest to the approved stills, and need no regeneration, no code change and no change to any approved still.
- It needs: owner approval; a CSV edit to that one row; a checker change with tests (review branch); bundling approval; and native verification of playback on a simulator or device.

**Not recommended:**
- **Re-canvassing the approved stills to 760×900.** It changes approved art, which the owner has already declined. It would also alter every other game that shows these stills: the longneck appears in Alphabet Village.
- **Changing scene code to resize the sprite while a clip plays.** It is an app-code change touching every ArtLoader clip, and it adds a native-test burden.
- **Shipping the strict sets.** The visible size jump (up to 30 pt) is unacceptable.

Until an owner decision, keep all six candidate branches unchanged and both sets review-only.
