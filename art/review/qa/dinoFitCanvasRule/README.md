# Still-matched FIT canvas rule: draft addendum and review checker (review-only)

Branch `claude/dino-fit-canvas-rule-proposal`, based on `premium/wonderverse` @ `49326ac`. It adds only `art/review/qa/dinoFitCanvasRule/`. Nothing is adopted, approved, merged or generated, and the flagship sheet and flagship checker are unchanged.

| file | what |
|---|---|
| `SPEC_ADDENDUM_DRAFT.md` | draft rule text, zero-jump rationale and limits |
| `check_fit_canvas.py` | standalone **stdlib-only** draft checker (R1–R8), sha256 `a9c1a0ece9f6b91cac269659925282cd58e149beaa079cbf6b05cd094b346c8f` (was `8f266f79…` at 5eaf9a3) |
| `make_pins.py` → `fit_clip_pins.json` | exact refs and frame hashes of the pinned fit clips, read offline from exact local commit objects (registry unchanged, sha256 `32395713…`) |
| `test_fit_canvas.py` → `test_output.txt`, `test_results.json` | tests on disposable copies (Pillow only re-encodes the tampered copies) |
| `test_fit_canvas_regressions.py` → `regression_output.txt`, `regression_results.json` | **stdlib-only** regression tests for the five audited defects (54 cases) |
| `audit_after_output.txt`, `audit_after_results.json` | the independent 65-case audit (4868b03, unchanged, read-only) re-run against these fixes |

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
    python3 art/review/qa/dinoFitCanvasRule/make_pins.py . art/review/qa/dinoFitCanvasRule/fit_clip_pins.json   # offline; exits 2 if a pinned object is missing
    python3 -I art/review/qa/dinoFitCanvasRule/test_fit_canvas_regressions.py . art/review/qa/dinoFitCanvasRule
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

## Defect fixes after the adversarial audit (`claude/dino-fit-canvas-audit` @ `4868b03`)
Branch `claude/dino-fit-canvas-rule-fixes`, based on exact proposal commit `5eaf9a3`, changes only this folder. It fixes the checker and pin tooling; it does **not** adopt or approve the rule, any canvas or any art, and the pinned registry is byte-identical.

| audit defect | fix | regression tests |
|---|---|---|
| B7 corrupt PNG accepted (CRCs never checked) | R2 validates every chunk up to IEND: length in bounds, CRC, IHDR first and unique, no unknown critical chunk, consecutive IDATs, one complete zlib stream with nothing after it, IEND present | S1–S13 (also B11) |
| B4/B5 sRGB not enforced | documented deterministic rule: untagged = sRGB (PNG/W3C default; all 75 pinned frames and stills are untagged IHDR/IDAT/IEND); accepted tags only `sRGB` intent 0–3, `gAMA` 45455, `cHRM` = sRGB primaries, `cICP` 1,13,0,1; rejected: `iCCP`, any other gAMA/cHRM/cICP value, duplicate colour chunks | K1–K10 reject, P1–P5 accept |
| C8 `--pin` without `--pins` silently skipped R8 | `--pin` and `--pins` must be given together, else `ERROR usage`, exit 2 | E1–E2 |
| H6 `make_pins.py` claimed offline but ran `ls-remote origin` | reads only the exact full commit hashes already in the local object store (`cat-file -e`, `git show`), lazy fetch disabled; no remote, fetch or branch lookup; writes nothing unless every object is present | M1–M4 |
| C1–C3, H4/H5 tracebacks with exit 1; "remote head moved" for a missing branch | exit codes: 0 PASS, 1 candidate FAIL (`FAIL R<n>` lines), 2 usage / missing ref (`ERROR usage:` / `ERROR missing ref: commit <hash> (<pin, branch>) is not in the local object store`), 3 internal (`ERROR internal:`) | E3–E14, M5–M9 |

Backward compatible: same arguments, same `FAIL R<n>` / `PASS:` lines, exit 0/1 unchanged; only malformed invocations changed from tracebacks to exit 2.

**Before → after (independent audit harness from `4868b03`, unchanged and read-only, sha256 `b010cd2c…`):**

| | ok | documented limitations | gaps (not claimed) | defects |
|---|---|---|---|---|
| 5eaf9a3 (before) | 48 | 5 | 7 | 5 (B4, B5, B7, C8, H6) |
| this branch (after) | 53 | 5 | 7 | **0** |

Changed cases: B4, B5, B7 → FAIL R2; C8 → exit 2; H6 → no `ls-remote`; C1–C3 → exit 2 instead of a traceback; H4/H5 → exit 2 with a truthful missing-commit message; B6 now FAIL R2 + R8 (gAMA 1.0 also violates the sRGB rule). Every other case is unchanged. Two audit-harness wording notes are stale, not checker behaviour: its header and JSON hard-code "proposal 5eaf9a3", and its note on C1–C3/C8 says "exits 1 with a Python traceback" for any non-FAIL result, while the actual column shows rc=2 and a usage line.

**Determinism:** original suite run twice (identical after temp-path normalisation); regression suite run twice (byte-identical); audit run twice (byte-identical output and JSON); `make_pins.py` twice from a remote-less clone and from a clone whose origin is an unreachable host (byte-identical to the committed registry).

**Remaining limits (unchanged on purpose):** R1–R7 cannot see a consistently rehashed pixel edit (A6, A8, E1, E6; R8 catches); the pins registry is trusted input (C7); not checked without pins: `base_ref`/`original_ref` strings (G1), moving-frame `base_sha256` (G2), extra or duplicate manifest entries (G3/G4), `tEXt` (B3), bytes after IEND (B8) and `acTL` (B9). "Untagged = sRGB" is a convention: the checker proves no tag claims another colour space, not how the pixels were authored.

## Unresolved (owner)
- Accept or reject the draft rule. If accepted, a separate change would edit the sheet row and give the flagship checker a still-canvas rule.
- Choose expression or repaired-only for the happy clips.
- Approve the art.
- Native and hosted gates: none run (A$0).
