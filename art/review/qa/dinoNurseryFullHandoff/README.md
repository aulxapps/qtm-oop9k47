# Dinosaur Nursery: integration-readiness handoff (documentation only)

Branch `claude/dino-nursery-full-review-handoff` from `premium/wonderverse@49326ac`. Only `art/review/qa/dinoNurseryFullHandoff/` was added.

**Nothing is integrated.** No file was copied into production, and no CSV, checker, loader, spec, approved-art, Home or code change was made. Nothing was merged, and no hosted job, user test, paid service or TestFlight was used.

**Evidence type:** all results here are **offline**: git objects, image analysis, static reading of the base code, and the shared 14-window layout model. **No native result exists** for any Dino Nursery candidate. Nothing was built, run on a simulator or device, or covered by XCTest.

## Reproduce
`python3 art/review/qa/dinoNurseryFullHandoff/build_handoff.py . <out_dir>`
- Every file is read with `git show` from the pinned commits below. Rerunning gives byte-identical outputs.
- Outputs:
  - `inventory.json`: refs, bundled stills, all 119 candidate files with SHA-256, manifest match, canvas, margins, proposed target path, scene-loading status and per-group checker results, plus per-window placement.
  - `inventory.csv`: the same per-file rows in compact form.
  - `decisions.json`: the gap/decision matrix.
  - `contact_all_candidates.jpg`, `placement_14_windows_1.jpg` / `_2.jpg`.
  - `build_output.txt`: the run log.

## Pinned refs (verified with `git ls-remote`; all exact)
| Ref | Commit | Holds |
|---|---|---|
| `premium/wonderverse` | `49326ac` | scene code, bundled stills, CSV, AssetManifest, art baseline |
| `claude/flagship-checker-clip-groups` | `8a38a65` | checker (used read-only, unchanged; its CSV is identical to the base) |
| `chatgpt/dino-eggs-tier1` | `a225b62` | repaired eggs: spotty, stripy, dotty |
| `chatgpt/dino-nest-tier1` | `f576884` | `dino_nest.png` |
| `chatgpt/dino-tub-tier1` | `3a0bd82` | `dino_tub.png` |
| `claude/dino-egg-wobble-candidate` | `edb03a1` | 3 × 6 egg wobble frames (one subfolder per egg) |
| `claude/dino-nursery-candidate-01..06` | `dc28765`, `065f901`, `c4c7d58`, `046ed10`, `9eca9a9`, `e0efe07` | six baby clips, strict and fit each |
| `claude/dino-nursery-consolidated-qa` | `686dbdc` | six-clip acceptance QA |

No earlier full handoff existed.

## Bundled stills vs review-only candidates
**Bundled today** (in the app at `49326ac` and listed in `AssetManifest.swift` for `dinoNursery`):
- The names are `cover_dinoNursery`, `dinonursery_bg`, `obj_egg`, `obj_egg_cracked`, `obj_baby_longneck`, `obj_baby_trex`, `obj_baby_triceratops`, `obj_leaves`, `obj_melon` and `obj_bubble_tub`. Paths and hashes are in `inventory.json`.
- **None of them is in `art/approved_baseline.json`**. That art-gate baseline currently covers other assets, such as the Panda characters. So "bundled" here does not mean "baseline-approved".

**Review-only candidates:** 119 files, none bundled. Every SHA-256 matches its committed manifest.

| Group | Ref | Files | Checker @8a38a65 | Proposed target path (only after approval) | Scene loads it today? |
|---|---|---|---|---|---|
| eggs (repaired) | a225b62 | 3 | **3/3 pass** | `PoopMachine/Art/Objects/dino_egg_{spotty,stripy,dotty}.png` | **yes**, by name when bundled (FunGames.swift:311) |
| nest | f576884 | 1 | **1/1 pass** | `PoopMachine/Art/Objects/dino_nest.png` | **no**: draws an ellipse shape (:287) |
| tub | 3a0bd82 | 1 | **1/1 pass** | `PoopMachine/Art/Objects/dino_tub.png` | **no**: draws a rounded-rect shape (:290) |
| egg wobble | edb03a1 | 18 | **6/6 pass per egg subfolder** | CSV: `…/dino_egg_wobble_00..05.png`, **one shared name for three eggs**. Proposed: `dino_egg_<egg>_wobble_00..05.png` | **no**: an egg tap runs a coded rotation (Playground.swift:298) |
| baby clips, strict | 6 commits | 48 | **48/48 pass** | `PoopMachine/Art/Objects/<baby>_<happy\|eat>_00..07.png` | **yes**, by name when bundled (FunGames.swift:321/335/341) |
| baby clips, fit (proposal) | 6 commits | 48 | **0/48 pass**: size failures, as they must be under the current rules | same names; would need the D1 rule | yes, by name when bundled |

**Completeness against the CSV:** all 59 expected `dinoNursery` files are supplied by a candidate. The only names supplied by more than one group are `dino_egg_wobble_00..05`, the per-egg collision (D2).

## Contact sheet and placement
- **`contact_all_candidates.jpg`:** eggs, nest, tub, all 18 wobble frames, and the 48 fit baby frames (happy cream, eat mint). The strict baby sets are in `686dbdc`'s `contact_strict_760x900.jpg`.
- **`placement_14_windows_1/2.jpg`:** the real `dinonursery_bg`, with the nest and tub textures aspect-fitted into the shapes the scene draws today (thin outlines), plus the three repaired eggs at their slots, the foods, the ball and the back button. All 14 adaptive windows are shown: iPhone 17 Pro / SE / Pro Max portrait and landscape, iPad 13" portrait and landscape, Split View 1/3 and 1/2, Slide Over, Stage Manager short window, iPhone Duo outer, inner and Split View.
- **Measured:**
  - Nest, tub and eggs are inside the safe area in **14/14** windows. The tub is clear of the back button, food and ball in 14/14; the nest and eggs are clear of the back button in 14/14; the eggs sit on the nest in 14/14.
  - Drawing the textures at the shapes' own sizes would change their aspect ratio by **0.72–5.07× (nest)** and **0.42–2.92× (tub)**, so integration must aspect-fit them, not fill.
  - The aspect-fitted nest is narrower than the row of three eggs in **9/14** windows, which are named in D4.
  - The baby-clip placement (14/14 for all six clips, both sets) is in `686dbdc`.

## Gap and decision matrix (full text in `decisions.json`)
| # | Gap | Measured fact | Options (recommended first) | Who decides | Blocks |
|---|---|---|---|---|---|
| D1 | Baby clip canvas, strict vs fit | Strict passes 48/48 but jumps while playing: longneck 5.9 % narrower / 6.3 % shorter, T-rex **22.3 %** narrower (up to 30 pt), triceratops 8.4 % / 4.9 %. Fit: 0 % jump but fails the rule. | **A** scoped rule "clips of existing stills use the still's canvas and margin" (CSV row edit, checker change with tests), so fit passes as delivered · B resize the sprite in code · C re-canvas stills (declined) · D ship strict (unacceptable) | owner | any baby clip |
| D2 | Egg wobble filename collision | CSV `dino_egg_wobble_00..05 (6 f per egg)` is one shared name. The checker can validate one egg per folder; the proposed names fail closed. | **A** `dino_egg_<egg>_wobble_00..05` (CSV row edit, checker expansion, loader call) · B one shared clip for all eggs · C no wobble clips | owner | egg wobble |
| D3 | Egg tap: coded rotation vs clip playback | Today: rotate +0.25/−0.25/0 rad; no `ArtLoader.play` for eggs. | **B** play `<egg>_wobble`, falling back to the rotation when absent (same pattern as the baby `_eat` fallback) · A keep the rotation only · C play both (check the combined motion stays gentle) | owner, then code review | wobble having any effect |
| D4 | Nest and tub textures not loaded | Drawn as shapes. Aspect-fitted textures fit safely, but the nest is narrower than the egg row in 9/14 windows; filling the shape would distort it 0.42–5.07×. | **A** load the texture when bundled, aspect-fit and bottom-anchor it in the existing rect, keep the shape as fallback and the bath target unchanged, and size the nest to the egg row · B keep the shapes | owner, then code review | nest/tub art in the game |
| D5 | Repaired egg stills approval | 3/3 pass. Slightly translucent (interior alpha 250–254). Stripy is a smaller egg (68 px side margins). | approve as is · or ask ChatGPT for opaque interiors and a matched stripy size first | owner | eggs and the wobble derived from them |
| D6 | Asset gates | `AssetManifest` lists only the 10 bundled names, and `approved_baseline.json` has no Dino files. | After approval: copy to target paths, add the names, extend the baseline, run the art gates | owner | release |
| D7 | Native and release gates | Offline evidence only. Hosted builds are paused (free minutes exhausted; A$0). | After approval and integration on a branch: native build, scene UI tests, visual check on all window classes, then internal TestFlight only with owner approval | owner (spend and approval) | any user-facing release |

## Proposed naming (documentation only; nothing adopted)
- **Egg wobble:** `dino_egg_spotty_wobble_00..05`, `dino_egg_stripy_wobble_00..05`, `dino_egg_dotty_wobble_00..05`. This is the egg texture name + `_wobble`, matching the scene's existing `<texture>_<clip>` pattern (`baby_trex_happy`). The CSV clip cell would become `dino_egg_spotty|dino_egg_stripy|dino_egg_dotty + _wobble_00..05`, a notation the `8a38a65` checker already parses (grouped clips).
- **Baby clips:** the names are unchanged (`<baby>_<happy|eat>_00..07`). Only the canvas rule (D1) is open.
- **Nest and tub:** unchanged (`dino_nest`, `dino_tub`).

## Test plan after approvals (documentation only; none run)
1. **Static, in a review branch:** the checker with the approved rule changes, plus regression tests (complete, missing, extra, duplicate, malformed, wrong size); `check_art_isolation.py`; `check_logic.py`; the AssetManifest and art-baseline gates.
2. **Native unit:**
   - `ArtLoader.frames` finds 8 frames for each `<baby>_<happy|eat>` and 6 for each `<egg>_wobble`, and none for unknown names.
   - The fallbacks (coded squash, coded rotation, drawn shapes) still run when the frames are absent.
3. **Native UI** (simulator, release-scope Dino Nursery), each step with `OOPSY_UI_TESTING=1` and `OOPSY_SILENT_AUDIO=1`:
   - Tap each egg three times: it wobbles, then hatches the right baby (longneck / T-rex / triceratops), and `_happy` plays once and restores the still.
   - Feed each baby: `_eat` plays once.
   - Bathe a baby in the tub: `_happy` plays.
   - No size jump at clip start or end, and the bath drop target still works.
4. **Visual:** screenshots in the 14 window classes, compared with `placement_14_windows_*.jpg`. Check that nothing overlaps the back button, the guide or other controls, and that everything stays inside the safe areas.
5. **Device / TestFlight:** internal TestFlight only after the owner approves the art and the spend.
