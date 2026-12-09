# Adversarial audit: draft FIT-canvas checker and pin registry (5eaf9a3)

Review-only, A$0. This report audits `claude/dino-fit-canvas-rule-proposal` at
`5eaf9a352163d691bb8cd0798bf165e7ae892ab1`. It does **not** modify, approve or adopt that proposal, any art, or the canvas rule.

## Scope and method

- **Read-only checkout:**
  - Command: `git worktree add --detach /tmp/fitaudit_ro 5eaf9a3`, then `chmod -R a-w` on the rule folder.
  - Audited files:

    | File | sha256 |
    |---|---|
    | `check_fit_canvas.py` | `8f266f79fea5f9cf51cb571668b287f84abc70f0a1bff9e1bdc376ac53029cf8` |
    | `fit_clip_pins.json` | `323957137ce39b706bf08581ef95dc5f0932388fd73e4370f851fb2baea55cd3` |
    | `make_pins.py` | `2e20d885e8c8d1542e1ffc3478ee4c6dfe42313290e6bee190982d436a8ed67e` |

- **Harness:** `audit_fit_canvas.py` is stdlib only and fully offline.
  - It extracts the pinned frames and production stills (49326ac) with `git show` into a disposable temp folder, then tampers with them using its own PNG encoder.
  - It runs the proposal's checker unchanged as `python3 -I check_fit_canvas.py …`.
  - It runs `make_pins.py` only against disposable local bare "origins". No network is used.
  - It deletes the temp folder at the end.
- **Command:**

  ```
  python3 -I art/review/qa/dinoFitCanvasAudit/audit_fit_canvas.py /tmp/fitaudit_ro <repo> art/review/qa/dinoFitCanvasAudit
  ```

- **Outputs:**
  - `audit_output.txt` is the matrix.
  - `audit_results.json` holds each case, its first three FAIL lines and the counts.
- **Determinism:** two full runs gave a byte-identical `audit_output.txt`. Their `audit_results.json` files were identical once temp paths were normalised to `<tmp>`.

**Classes:**

| Class | Meaning |
|---|---|
| `ok` | Behaves as the proposal states. |
| `limitation` | Weakness the proposal documents: R1–R7 can't see a consistently rehashed edit, and pins are trusted input. |
| `gap` | Something the proposal never claims to check. |
| `defect` | Contradicts the proposal's own stated rule or claim. |

## Result: 65 cases — ok 48, documented limitations 5, gaps 7, defects 5

| Area | Cases | Outcome |
|---|---|---|
| Names and inventory (extra file, subdir, `.PNG`, `_3`, `_08`, duplicate or reordered frames, manifest order) | A1–A10 | R1 rejects every bad name. Duplicate or reordered frames pass without pins (limitation) and fail R8 with pins. |
| PNG metadata with identical pixels (recompress, tEXt, gAMA, iCCP, bad CRC, data after IEND, acTL, 16-bit, truncated) | B1–B11 | With pins, R8 catches every byte change. Without pins, see the defects below. 16-bit and truncated files fail R2. |
| Pins (bad JSON, unknown id, `--pins` without `--pin`, swapped or alternate pin, corrupted hash, attacker re-pin) | C1–C8 | Swapped or corrupted pins fail R8. A re-pinned registry passes (limitation: the registry is trusted). Bad arguments exit 1 with a traceback. |
| Cross-character (wrong still, renamed frames either way, unknown character) | D1–D5 | All fail: R3 plus R4/R5/R7, or "unknown clip name". |
| Contact-only tampering, rehashed | E1–E7 | Alpha changed but still > 8, or recolour one row above: PASS (limitation, R8 catches). Removed, lowered or shifted contact: R5. Frame-00 edit: R4. |
| Transparent border and corners | F1–F8 | Alpha 8 in the band passes (by design). Alpha 9 at x=3, the last column, the top or the bottom fails R6. Visible at x=4 passes. Corner alpha 1 fails R6. |
| Recorded source and base refs | G1–G8 | Wrong `base_ref`, wrong moving-frame `base_sha256`, extra or duplicate manifest entries all pass (gaps). Bad frame-00 base/original hash, wrong still hash or a missing manifest fail R7. |
| Registry, refs and determinism | H1–H6, I1–I2 | Registry stills and canvases equal the checker constants. All 72 pinned hashes re-verify at their refs. Missing or inaccessible refs fail closed. Repeat runs are identical, and make_pins reproduces the committed registry byte for byte. |

## Concrete defects (checker or registry claims contradicted)

1. **B4/B5: sRGB not enforced.** The addendum requires "sRGB 8-bit RGBA PNG". Without pins, a frame with a `gAMA` 1.0 chunk or a non-sRGB `iCCP` profile passes R1–R7 even though it renders differently.
2. **B7: corrupt PNG accepted.** R2 and the docstring say "anything else fails closed". `decode_alpha` never checks chunk CRCs, so a frame with corrupted IDAT CRCs passes R1–R7. Strict decoders may reject such a file.
3. **C8: pin check skipped silently.** `--pin trex_eat` without `--pins` runs no R8 check and exits 0 (PASS). The summary line only says "rules R1-R7", so an explicitly requested pin check is skipped without a warning.
4. **H6: "offline" claim is wrong.** The `make_pins.py` docstring says "offline", but it runs `git ls-remote origin`, which uses the network for a real remote. This is a documentation defect only.
5. **C1–C3, H4/H5: robustness notes.** These fail closed, but through a Python traceback with exit code 1, which is the same code as FAIL.
   - When the branch is absent from origin, H4 says "remote head moved", which is misleading.

   These are not counted in the five defects but should be fixed with them.

All five can be fixed inside the proposal's own files and need no relaxation:
- reject non-sRGB colour chunks (gAMA ≠ 45455, iCCP, cHRM), or require exactly sRGB or none;
- verify CRCs;
- fail when `--pin` and `--pins` aren't given together;
- reword the docstring;
- turn argument errors into FAIL lines.

## Gaps (not claimed by the proposal; recorded, not defects)

- **G1:** `base_ref` / `original_ref` strings are not checked.
- **G2:** moving-frame `base_sha256` is not checked.
- **G3/G4:** extra or duplicate manifest entries are not checked (the last entry wins).
- **B3, B8, B9:** tEXt, trailing bytes after IEND and acTL are accepted without pins.

All of these are caught by R8 when pins are used.

## Preserved

The following were not modified:
- the proposal commit 5eaf9a3 and every existing branch;
- all art candidates, the production app and the homepage;
- the authoritative sheet;
- `scripts/check_flagship_candidates.py`.

No integration, merge, approval, build, user test, TestFlight, dependency, key, billing or spend was involved.
