# Adversarial validation of `proposed_checker.patch` (review only, NOT applied)

Branch `claude/village-door-patch-adversarial`, based on `14d888f` (`claude/village-door-contract-audit`). It adds only this folder.

- **Not applied:** the proposal is applied **only inside disposable temp folders** with `patch`.
- **Untouched:** production sheet, loader, checker, tests, app and homepage, and 14d888f, 7eee1a8, adbbc33 and `premium/wonderverse`.
- **No decisions taken:** no policy A/B choice and no art decision.

No equivalent validation existed; the earlier adversarial audits b91eb85 and 4868b03 cover other subjects.

## Pinned sources (sha256 asserted; any mismatch stops the run)

| Source | Ref | sha256 |
|---|---|---|
| `scripts/check_flagship_candidates.py` | 49326ac | `f85f4fc9…` |
| `art/handoff/flagship_assets.csv` | 49326ac | `7b596010…` |
| `scripts/test_flagship_candidates.py` | 49326ac | `8a8f51ce…` |
| `PoopMachine/Wonderverse/Kit/WonderKit.swift` (`"%@_%02d"`, first-gap stop) | 49326ac | `2a431caf…` |
| `art/approved_baseline.json` | 49326ac | `aa426a3e…` |
| `PoopMachine/Art/Sprites/village_door.png` | 49326ac | `9ee8cb9a…` |
| `proposed_checker.patch` | 14d888f | `5466654b…` |
| patched checker (result of applying it) | temp only | `98261c22…` |

## Command (offline; run twice, all three outputs byte-identical)

    python3 -I art/review/qa/villageDoorContractAdversarial/adversarial_patch_harness.py . art/review/qa/villageDoorContractAdversarial

| Output | sha256 |
|---|---|
| `adversarial_output.txt` | `a1872b9c…` |
| `adversarial_results.json` (every case, seed `20261209`) | `26ad5c02…` |
| `future_permanent_test.patch` | `f4dda4bb…` |
| harness | `0f4c4cb3…` |

## What is compared

| Label | What it is |
|---|---|
| **CUR** | the production checker |
| **PRO** | the production checker + the proposal |
| **MOD** | an independent model of the sheet's notation (no checker code) |
| **LDR** | the production loader: `<clip>_%02d` from 00, first gap stops, exact `.png` |

**The model's rules:**
- A trailing `A..B` names A..B, zero-padded to `len(A)` when A has a leading zero and more than one digit, otherwise unpadded.
- A padded range plus an `N f` clip column is one clip.
- A clip-column range `<stem>_A..B (...)` names its frames.
- Notes in parentheses, and the format and purpose columns, never create names.
- Mismatched widths, reversed ranges, non-digit tokens and run-in digits are **ambiguous**: recorded, not scored.

**Fail-closed rule:** any PRO ≠ MOD on a scored case, or any CUR ≠ MOD not explained by the documented padding defect D1/D1b, fails the run.

## Compact expected-vs-actual matrix (full per-case detail in `adversarial_results.json`)

| Group | Cases | Expected | Actual |
|---|---|---|---|
| real range-bearing rows (all 11) | 10 scored + 1 ambiguous (L17 grouped Dino notation) | PRO = MOD | **10/10**; CUR misses only the door row (D1) |
| real unrelated rows (stills, backgrounds, alternatives, `(exists)`) | 8 | CUR = PRO = MOD | 8/8 |
| generated: padding widths 1–3 × 1/2/6/10/11 frames × start 0/1 × with/without `N f` | 60 | PRO = MOD | all scored as expected; width-1 + `N f` (25) is ambiguous (CUR = PRO) |
| special: numeric tokens (`gear2_`, `x10_`, `2024_`, `a1b2c3_`), multi-dot, `.PNG`/`.jpg`, malformed or reversed, misleading notes, count mismatch, clip-column range, silhouette text on an unpadded row, purpose text, unrelated groups | 33 (incl. 4 generated unrelated rows) | PRO = MOD or recorded ambiguity | as expected |
| seeded random rows (seed 20261209) | 48 | PRO = MOD or recorded ambiguity | as expected |
| **total** | **160** | | **116 scored: PRO = MOD 116/116**; CUR = MOD 36/116, and all 80 CUR misses are the documented padding defect; 44 ambiguous; 0 unexplained |

**Mutation testing:** every mutant of the proposal was killed (6/6).

| Mutant | Killed by, e.g. |
|---|---|
| M1 padding never kept | the real door row L15 |
| M2 pad to len(B) | the real counting row L19 (`0..10`) |
| M3 every padded range is a clip | padded still rows |
| M4 `N f` without `\b` | "6 frames" |
| M5 frame index from the last digit | 10- and 11-frame clips |
| M6 clip name keeps the trailing `_` | the door row |

**File discovery (`run()`, whole folders; F-ids):**

| Fixture | Model | CUR | PRO | Loader frames |
|---|---|---|---|---|
| F0 exact `_00.._05` | conforms | FAIL | **PASS** | 6 |
| F1 unpadded `_0.._5` | violates | **PASS** | FAIL | 0 |
| F2 mixed `_2` | violates | FAIL | FAIL | 2 |
| F3 gap | violates | FAIL | FAIL | 3 |
| F4 `_02` and `_2` | violates | FAIL | FAIL | 6 |
| F5 extra `_06` | violates | FAIL | FAIL | 7 |
| F6 `_03.PNG` | violates | FAIL | PASS ‡ | 3 |
| F7 `.jpg` | violates | FAIL | FAIL | 3 |
| F8 upper-case name | violates | FAIL | FAIL | 3 |
| F9 `_03.final.png` | violates | FAIL | FAIL | 3 |
| F10 width 3 | violates | FAIL | FAIL | 0 |
| F11 `_00` only | violates | FAIL | FAIL | 1 |
| F12 range `01..06`, files `_01.._06` | conforms (sheet) | FAIL | PASS † | **0** |
| F13 `01..06` with extra `_00` | violates | FAIL | FAIL | 7 |
| F14 unpadded still row with `.PNG` | violates | **PASS** | PASS ‡ | – |

- **‡ pre-existing:** the checker lower-cases extensions (`ext.lower()`), so `.PNG` is accepted by CUR too (F14). The iOS bundle lookup on device is case-sensitive.
- **† loader gap:** the sheet notation allows a range starting at 01, but the loader (from `_00`) can't load it.

**Regression and tamper evidence:**
- **Production checker tests:** 13 rule groups, 0 fails under CUR and under PRO.
- **Existing candidate folders, non-door results identical CUR vs PRO:**

  | Game | Ref | Result |
  |---|---|---|
  | UPM | 49326ac | 52/52 |
  | Car Wash | f34b7df | 16/16 |
  | Counting | d259919 | 17/17 |
  | Dino | fb156ce, e0efe07 | identical |
  | Alphabet blocks | adbbc33 | 32/32 |
  | door clip | 7eee1a8 | identical |

- **Tamper (pins fail closed):**
  - **T1:** a one-token edit inside a `+` line still applies, but its sha differs from the pin, so it is rejected.
  - **T2:** a truncated patch doesn't apply.
  - **T3:** a drifted base checker (`MARGIN` edited) still accepts the genuine patch. Only the base-checker pin catches that, so the pins, not `patch`, are the guard.

## Findings

**Confirmed regressions introduced by the patch: none.** Across 116 scored cases, 15 file-discovery fixtures, the production tests and 7 existing candidate folders, no non-door result changes.

**Parser ambiguities specific to the patch** (PRO accepts; recorded, not regressions):
- **Mismatched widths:** `00..5` and `00..100` are padded to `len(A)`, while `0..05` stays unpadded.
- **Frame count not compared:** an `N f` count isn't compared with the range length. `00..05` with "8 f" is still treated as a 6-frame clip.
- **Loader-incompatible clips accepted:** padded clips with width ≠ 2 (`000..005`) or not starting at 00 (`01..06`) pass, yet the loader can never load them. 22 of the scored clip cases are loader-incompatible.
- **Unpadded clips not enforced:** an `N f` column on an unpadded range (`0..5`) is not made a clip, so continuity isn't enforced there (25 generated cases).

**Pre-existing ambiguities** (CUR and PRO alike, not introduced):
- Reversed ranges (`05..00`, `z..a`) silently name nothing.
- Malformed literals (`00...05`, `a..05`, `..05`, `00..05.final.png`, `00..05.png.png`) silently become one literal name or nothing.
- Run-in digits (`synx10..12`) are read greedily as `10..12`.
- `.PNG` is accepted (F14).
- The grouped Dino clip notation (L17) isn't parsed at 49326ac; it is handled by unmerged 8a38a65.

**Verified non-ambiguous:**
- "6 frames", "approx 6 f" and "(6 f)" are not clips.
- "6f" and "6 f per egg" are clips.
- Format, purpose and path-note text never create names.

## Limitations of this validation

- **The model is a statement, not ground truth:** it is a written statement of the notation's intent. Where intent is unclear the case is recorded as ambiguous, not scored.
- **Loader behaviour is read from source:** it is checked from `WonderKit.swift` and simulated. No device, Simulator or bundle run.
- **Case-sensitivity is assumed:** case-sensitive lookup is the documented iOS device behaviour, not measured here.
- **Patch scope only:** the policy A/B wording (`proposed_sheet.patch`) and the same-silhouette branch are out of scope, apart from the production tests and the candidate runs. That branch only activates with the unapplied sheet wording.

## Future permanent test (`future_permanent_test.patch`, NOT applied)

- **What it adds:** rule group 14 in `scripts/test_flagship_candidates.py`:
  - door frames `_00.._05` as one clip;
  - counting numbers stay unpadded;
  - a synthetic partial padded clip fails whole;
  - `_3` beside the padded clip fails.
- **Red/green verified in temp roots:** red under CUR (exit 1), green under PRO (14 rule groups, 0 fails).

## Smallest safe future adoption order (owner-approved, separately; none done here)

1. **Decide the patch-specific ambiguities:** either accept them as documented, or tighten the patch. Tightening would mean requiring width 2 and start 00 for `N f` clips, comparing `N` with the range length, and failing reversed or malformed ranges. Re-run this harness either way.
2. **Apply the checker patch and the permanent test together on one branch:** expect red→green, the production tests passing, and identical candidate runs. Rebase around 8a38a65 if that merges first.
3. **Policy A/B and sheet wording**, then art approval and wiring, as separate owner decisions.
