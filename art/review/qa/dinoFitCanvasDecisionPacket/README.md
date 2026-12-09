# Dino Nursery fit-canvas decision packet (review-only evidence)

Branch `claude/dino-fit-canvas-decision-packet`, based on the repaired validator `f3477f24f32a3cde366dfe9ac35b9c21542c657b`. It adds only this folder.

This packet is evidence only. **It makes no recommendation**, and selects, approves, adopts and integrates nothing. The rule, the pins, the source art, the authoritative sheet and the flagship checker are unchanged.

## What is compared

All nine clips pinned in `art/review/qa/dinoFitCanvasRule/fit_clip_pins.json` at f3477f2 (sha256 `32395713…`):

| character | expression happy (primary) | repaired-only happy (alternate) | eat (primary) | canvas = still |
|---|---|---|---|---|
| longneck | `df24787` | `1ef6615` | `5449105` | 764x900 |
| T-rex | `713b25c` | `88e2513` | `ea6ee5f` | 610x884 |
| triceratops | `84144ce` | `ac487e3` | `fb156ce` | 689x848 |

The full refs, folders and the SHA-256 of every frame are in `packet_manifest.json` → `checks.clips`.

## Sheets

**Display and labelling:**
- Every frame is shown at **1:1**, the same scale for all characters and all clips.
- Frames are pasted unaltered with their transparency kept: no resampling, cropping of frames, recolouring or compositing onto a background.
- Labels sit only in separate cream strips.

**Evidence labels:**
- A and B rows, eat rows and contact bands are **source pixels, unaltered**.
- Row C is a **derived evidence mask, not art**.

| file | content | size | bytes | sha256 |
|---|---|---|---|---|
| `longneck_happy_variants.png` | A expression 00–07 / B repaired-only 00–07 / C pixels where A ≠ B | 6224x2928 | 13,450,842 | `2c612f33e465be93cb3943ab2c29f8b6fc057f776c1e48d7366213a5096a9198` |
| `longneck_eat.png` | eat 00–07 | 6224x976 | 6,048,262 | `e80eb66c742d4ba4d247beda8c5e461a1f9eaf3a7b643360199820786e321229` |
| `longneck_contact_bands.png` | full-width rows 872–899 of the still + 24 frames (happy expression, happy repaired-only, eat) | 1204x850 | 360,157 | `f477b6946986d31bb934a63013cab08f6d0a859b922a590143fc981fb988fee3` |
| `trex_happy_variants.png` | as above | 4992x2880 | 12,728,136 | `dbdb3557bb7641a57025991bd651d3b57efed125fbc401f95765e146e0fbc2f8` |
| `trex_eat.png` | eat 00–07 | 4992x960 | 6,311,616 | `4337144ef8e34e86547337136be9e7e6eb7656d56d872351d8f534da75723815` |
| `trex_contact_bands.png` | rows 856–883 | 1050x850 | 416,485 | `4d6593c5319f0446e4987c44a39d3792a4da6cccd804b70eea0c670f4d05859c` |
| `triceratops_happy_variants.png` | as above | 5624x2772 | 11,989,573 | `d4d3d3766de8d32c1f51115e1ed3af6204d2d97f554e56fa5ba89f7092ff4362` |
| `triceratops_eat.png` | eat 00–07 | 5624x924 | 6,051,406 | `29a16aac7fe21be174ce15c18de9cf9a93628e2b3ad074a480c3314ac87932da` |
| `triceratops_contact_bands.png` | still contact row − 23 … last row | 1129x850 | 377,841 | `617f713035a4f3d2b2fa6fb74639d00e9710e1abf6dc20d4314b1386cfa83b12` |

**Other files:**

| file | sha256 |
|---|---|
| `packet_manifest.json` (machine-readable sources, checks and file hashes) | `6ffbaad65d1169362760be6c6539c3d6010d3c8bad0cb89a70880b617bd38fcb` |
| `build_output.txt` | `7fd6407bb5fc6f9ce673a99552fa9563973b1c29c505e0e816d9b1637a37881c` |
| `rebuild_check.txt` | `808687734f7670418391383012fbd62850e7b29765a2ce61f8f7b6db22dedf08` |
| `make_packet.py` (generator; stdlib + Pillow, an existing dependency) | `dc5d8de9bb4d484bf22c7e9cec1fe8bf88a33e336e15c0d7c4febec74142212b` |

## Checks (all pass; see `packet_manifest.json`, `all_checks_pass: true`)

| check | result |
|---|---|
| every frame's SHA-256 equals its pin at f3477f2 | 9/9 clips, 72 frames |
| exactly `_00.._07` + `manifest.json`, in order, at each pinned ref (`git ls-tree`) | 9/9 |
| frame 00 byte-identical to the production still (49326ac) | 9/9 |
| exact contact (lowest row, first x, last x, count at alpha > 8) equals the still in every frame | 72/72 frames |
| canvas = still canvas → still-to-clip size jump | 0 % for all 9 |
| recorded adaptive layouts: on screen, inside safe area, overlap-free 14/14; fit size jump 0 %; RESULT pass | 9/9 QA records (file and sha256 in manifest) |
| f3477f2 checker (sha `a9c1a0ec…`) run on every clip with pins | 9/9 PASS, exit 0 |
| f3477f2 committed results | audit ok 53 / limitations 5 / gaps 7 / defects 0; regressions 54/54; original suite pass, 13/13 rejects |
| every pasted region re-read from the saved sheet equals its source pixels | 171/171 |

**Live re-runs this session.** The suites were re-run from read-only checkouts of f3477f2 and 4868b03, not only read from their committed results:
- **Regression suite:** 54/54. Pass/fail is identical to the committed results. The only text difference is that the E3 usage message echoes the checkout path; the f3477f2 suite does not normalise it.
- **65-case audit:** `audit_results.json` is byte-identical to the committed `audit_after_results.json` (ok 53, limitations 5, gaps 7, defects 0).

## Expression vs repaired-only happy: labelled, reversible differences (no preference stated)

- **Frame 00 is identical in both variants.** It is byte-identical to the still.
- **Frames 01–07 differ only by an expression layer.** Each expression frame's manifest `base_sha256` equals the repaired-only pin for that frame. `Image.alpha_composite(repaired, fit_layers/expr_NN.png)` reproduces the expression frame **byte-for-byte**, and every changed pixel lies under the layer's alpha.
- **The difference is reversible.** Dropping the layer gives back the pinned repaired-only frame exactly.

Changed pixels per frame (00–07):

| character | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 |
|---|---|---|---|---|---|---|---|---|
| longneck | 0 | 94 | 129 | 7726 | 11417 | 6690 | 114 | 77 |
| T-rex | 0 | 61 | 94 | 12703 | 19187 | 10712 | 84 | 53 |
| triceratops | 0 | 73 | 105 | 10982 | 16679 | 9581 | 97 | 72 |

Frames 03–05 have the largest changed areas (the blink, eyes closed in 04); 01, 02, 06 and 07 change at most 129 px each. Per-frame bounding boxes and layer hashes are in `checks.happy_pairs`. No contact pixel changes, because the contact check passes for both variants.

## Commands (offline after checkout; lazy fetch disabled)

    git checkout -b claude/dino-fit-canvas-decision-packet f3477f24f32a3cde366dfe9ac35b9c21542c657b
    python3 -I art/review/qa/dinoFitCanvasDecisionPacket/make_packet.py . art/review/qa/dinoFitCanvasDecisionPacket            # build, exit 0
    python3 -I art/review/qa/dinoFitCanvasDecisionPacket/make_packet.py . art/review/qa/dinoFitCanvasDecisionPacket --check    # rebuild to temp: 11/11 byte-identical

**Determinism.** The rebuild check covers all 9 sheets, the manifest and the build log. It is deterministic for a given Pillow version: here Pillow 13.0.0 with FreeType 2.14.3, which draws the label text and is recorded in the manifest. Another Pillow or FreeType version may rasterise labels differently, but frame pixels are unaffected (checked by the 171 region comparisons).

## Remaining owner decisions (none taken here)

1. Adopt or reject the draft still-matched FIT canvas rule. Adoption would need a separate sheet-row and flagship-checker change.
2. For each character, choose expression happy or repaired-only happy. This packet does not recommend either.
3. Approve or reject the six baby clips as art. None are approved, and every Dino Nursery asset remains pendingApproval.
4. Integration and the native/hosted gates. None were run (A$0).
