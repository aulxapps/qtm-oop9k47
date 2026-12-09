# DRAFT spec addendum: Dinosaur Nursery baby clips on the still-matched FIT canvas

**Status: draft for owner review only.** This does not change `art/handoff/flagship_assets.csv`, `scripts/check_flagship_candidates.py`, the app or any approval state. It does not adopt a canvas or approve any art. If accepted, it would be applied by a separate, owner-approved change.

## Why
- **The sheet row conflicts with itself.** The `dinoNursery` baby row (`2bc34b2`) asks for `760x900` and also says "same canvas as the stills". The bundled stills are not 760×900:

  | still | canvas | sha256 (49326ac) |
  |---|---|---|
  | `obj_baby_longneck.png` | 764×900 | `e329aa02…` |
  | `obj_baby_trex.png` | 610×884 | `1708db0b…` |
  | `obj_baby_triceratops.png` | 689×848 | `2f6283d2…` |

- **Zero size jump.** The game swaps a playing clip's texture into the still's sprite node. A 760×900 clip therefore jumps at clip start, while a clip on the still's own canvas, whose frame 00 *is* the still, does not. Figures are recomputed from pixels in supplement `08d0e20` and equal handoff `176f327` D1:

  | character | still canvas | strict 760×900 jump | fit jump |
  |---|---|---|---|
| longneck | 764x900 | 5.86% narrower, 6.28% shorter | 0% |
| trex | 610x884 | 22.27% narrower, 4.92% shorter | 0% |
| triceratops | 689x848 | 8.41% narrower, 4.88% shorter | 0% |

- **The T-rex jump is already ruled out.** The owner has ruled a 22.3% squeeze unacceptable for production.
- **No other change is needed.** The fit canvas needs no still re-canvas and no node-scaling code.

## Draft rule (proposed wording for the baby clip row)
> `baby_longneck|baby_trex|baby_triceratops` + `_happy_00..07` and `_eat_00..07` (8 frames each, in order): each frame uses **exactly the character's bundled still canvas** (longneck 764×900, T-rex 610×884, triceratops 689×848), sRGB 8-bit RGBA PNG, non-interlaced. **Frame 00 is byte-identical to the bundled still.** Every frame keeps the still's planted contact exactly (lowest visible row, first and last x, and pixel count at alpha > 8) and the still's own clear margin (nothing visible within 4 px of any edge; corners transparent). The 24 px margin and the 760×900 canvas do not apply to these clips.

Enforced by the draft review checker `check_fit_canvas.py` (rules R1–R8, below). The flagship checker is unchanged: it keeps rejecting fit frames on size, which is expected until an owner-approved spec change.

| rule | requirement |
|---|---|
| R1 | exactly `_00.._07` + `manifest.json`, nothing missing or extra |
| R2 | well-formed 8-bit RGBA non-interlaced PNG: IHDR first, every chunk complete with a valid CRC, no unknown critical chunk, one complete zlib stream in consecutive IDATs, IEND present; sRGB: untagged, or only sRGB-consistent tags (`sRGB` intent 0–3, `gAMA` 45455, `cHRM` = sRGB primaries, `cICP` 1,13,0,1); `iCCP`, any other gAMA/cHRM/cICP value and duplicate colour chunks are rejected (anything else fails closed) |
| R3 | canvas = the character's still canvas; the still is the pinned file |
| R4 | frame 00 byte-identical to the still |
| R5 | exact planted contact equal to the still's in every frame |
| R6 | nothing visible within 4 px of the edge; corners transparent |
| R7 | manifest hash per frame; frame-00 `base_sha256`/`original_sha256` and the manifest's still hash consistent |
| R8 | (with `--pins`) every frame equals its pinned SHA-256 |

## Limits
- The fit canvas keeps the stills' 4 px margin, not 24 px. The 14-window QA of every pinned clip still places it on screen, inside the safe area and overlap-free in 14/14 windows.
- R1–R7 cannot detect a pixel edit when the manifest is rehashed consistently. That is what R8's pins are for; a re-pin needs a review.
- The pins registry is trusted input; `--pin` and `--pins` must be given together (otherwise a usage error, exit 2).
- Unchanged, not checked by R1–R7 (all caught by R8 pins): `base_ref`/`original_ref` strings, moving-frame `base_sha256`, extra or duplicate manifest entries, `tEXt`/`acTL` ancillary chunks and bytes after `IEND`.
- "Untagged = sRGB" follows the PNG/W3C default; the checker cannot prove the pixel values were authored in sRGB, only that no tag claims otherwise.
- Eggs, nest and tub are unaffected by this addendum.
