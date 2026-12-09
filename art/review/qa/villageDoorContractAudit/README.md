# `village_door_open` contract audit and proposed fix (review only, NOT applied)

Branch `claude/village-door-contract-audit`, based on production `49326ac`. It adds only this folder.

The sheet, the loader, the existing checker, the app and the homepage are unchanged. The two patches below are files for review; they are **not applied** anywhere in the repo. The audit harness applies them only inside disposable folders.

No equivalent audit existed:
- `claude/flagship-checker-clip-groups` (8a38a65, unmerged) adds Dino grouped-clip notation.
- `claude/handoff-flagship-spec-resolution` (2bc34b2) fixes the hand-off generator.

Neither touches numbered-range padding or the door margin.

## Pinned inputs (all read with `git show`, sha256 asserted)

| Input | Ref | sha256 |
|---|---|---|
| `scripts/check_flagship_candidates.py` | 49326ac | `f85f4fc9…` |
| `art/handoff/flagship_assets.csv` | 49326ac | `7b596010…` |
| `scripts/test_flagship_candidates.py` | 49326ac | `8a8f51ce…` |
| `PoopMachine/Wonderverse/Kit/WonderKit.swift` (loader `"%@_%02d"`) | 49326ac | `2a431caf…` |
| `PoopMachine/Art/Sprites/village_door.png` | 49326ac | `9ee8cb9a…` |
| `art/approved_baseline.json` | 49326ac | `aa426a3e…` |
| `village_door_open_00..05.png` (6 frames) | 7eee1a8 | as in that branch's manifest |

## Command (offline; run twice, all four outputs byte-identical)

    python3 -I art/review/qa/villageDoorContractAudit/audit_door_contract.py . art/review/qa/villageDoorContractAudit

## Configurations compared

| Configuration | Checker | Sheet |
|---|---|---|
| **C0** current | production checker | production sheet |
| **C1** | proposed checker patch | production sheet |
| **C2** | proposed checker patch | proposed sheet wording |

**Independent contract model:** separate from the checker, written from the sheet literal and the loader.
- Policy A: the still's geometry, frame 00 byte-identical.
- Policy B: a 24 px margin.
- It also simulates the loader: `<clip>_%02d` from 00, stopping at the first gap.

## Expected vs actual (`audit_output.txt`; 14/14 as expected)

| Fixture | Contract A | Contract B | Loader frames | C0 current | C1 | C2 |
|---|---|---|---|---|---|---|
| X0 exact 7eee1a8 clip `_00.._05` | conforms | violates | 6 | **NOT-CHECKED** (notes only) | FAIL (24 px) | **PASS** |
| X1 renamed `_0.._5` | violates | violates | **0** | FAIL (margin only) | FAIL | FAIL |
| X2 mixed padding (`_2`) | violates | violates | 2 | FAIL | FAIL | FAIL |
| X3 missing `_03` | violates | violates | 3 | **NOT-CHECKED** | FAIL | FAIL |
| X4 `_02` and `_2` both | violates | violates | 6 | FAIL | FAIL | FAIL |
| X5 extra `_06` | violates | violates | 7 | **NOT-CHECKED** | FAIL | FAIL |
| X6 frame 00 re-encoded | violates | violates | 6 | **NOT-CHECKED** | FAIL | FAIL |
| X7 frame 00 pixel changed | violates | violates | 6 | **NOT-CHECKED** | FAIL | FAIL |
| X8 frame 03 re-margined (jump) | violates | violates | 6 | **NOT-CHECKED** | FAIL | FAIL |
| X9 all frames re-margined (policy B shape) | violates | conforms | 6 | **NOT-CHECKED** | PASS | FAIL |
| X10 760×900 canvas | violates | violates | 6 | **NOT-CHECKED** | FAIL | FAIL |
| X11 pixel at x=1 | violates | violates | 6 | **NOT-CHECKED** | FAIL | FAIL |
| X12 still alone as `_00` | violates | violates | 1 | **NOT-CHECKED** | FAIL | FAIL |
| X13 wrong manifest hash | violates | violates | 6 | FAIL (manifest) | FAIL | FAIL |

**What the matrix shows:**
- **C0 skips correct names:** it never evaluates correctly named door frames. It only evaluates the loader-invisible `_0.._5` names (X1), and the manifest hash (X13).
- **C2 matches policy A everywhere.**
- **C1 vs C2 is the policy choice:** C1 shows that the naming fix alone leaves the margin conflict. That conflict is settled by the sheet wording, not by checker code.

## No hidden regression (unrelated rows)

- **Spec parse, all five games:** 0 non-door entries change under C1 or C2.
  - The only zero-padded range in the sheet is the door row.
  - Unpadded ranges stay unpadded: `count_number_0..10` and `carwash_mud_0..2`.
- **Existing candidate folders, C0 / C1 / C2** (every non-door result identical):

  | Game | Ref | Result |
  |---|---|---|
  | UPM | 49326ac | 52/52 |
  | Car Wash | f34b7df | 16/16 |
  | Counting | d259919 | 17/17 |
  | Dino | fb156ce, e0efe07 | 0 fails |
  | Alphabet blocks | adbbc33 | 32/32 |

  The door clip at 7eee1a8 goes from not checked (C0) to 6 fails (C1) to 6/6 pass (C2).
- **Production checker tests** (`test_flagship_candidates.py`): 13 rule groups, 0 fails under C0, C1 and C2.
- **Patch application:** both patches apply cleanly to the pinned files (`patch --dry-run`).

## Classification

**Confirmed defects:**
- **D1 checker padding:** the checker's numbered-range parser drops zero padding (`00..05` → `_0.._5`). That contradicts the sheet literal, `next_3d_batch.csv` and the loader.
- **D1b checker clip handling:** the "6 f" clip column is not read as a clip, so partial, gapped and extra door frames are never failed (X3, X5, X12).
- **D2 sheet:** the door row requires both a 24 px margin and the same canvas/anchor as `village_door.png`, whose content reaches 4 px from the edge. No delivery can meet both.

**Documented limitations:**
- **Loader:** `WonderKit.frames` stops at the first gap, as its own comment says, so bad naming plays fewer frames, silently.
- **Silhouette rule:** the proposed rule compares content boxes (alpha > 8), not every alpha value. Per-pixel alpha identity stays a QA-script check, as in 7eee1a8.
- **Branch conflict:** the patch is against 49326ac. Unmerged 8a38a65 edits the same `load_spec` and needs a rebase.

**Owner policy choices:**
- **Policy A (proposed wording):** the door clip keeps `village_door.png`'s canvas, anchor and silhouette, with frame 00 byte-identical. There is no in-game jump, and it matches 7eee1a8.
- **Policy B:** keep the 24 px margin. That needs re-rendering `village_door.png` itself (not in the approved baseline) or accepting a visible size jump when the clip starts (X8/X9).
- **Frame 00:** whether frame 00 must be byte-identical to the still. Proposed: yes.

## The proposed patches (`proposed_checker.patch`, `proposed_sheet.patch`)

**Checker patch** (+11 lines, 2 hunks):
- A zero-padded range (`00..05`) keeps its padding.
- A padded range with an `N f` clip column becomes one whole clip, so the existing clip-continuity rules apply.
- Rows whose format says "silhouette as X.png" check the content box against that bundled still and frame 00 bytes, instead of the 24 px margin.

**Sheet patch** (only the door row, file line 15):
- Replaces "trimmed with 24 px clear margin, same canvas/anchor as village_door.png" with "same canvas, anchor and silhouette as village_door.png (keeps that still's own 4 px edge instead of the 24 px margin; frame 00 byte-identical to it)".
- Policy B would need different wording instead.

## Smallest safe future adoption sequence (each step owner-approved, separate)

1. **Owner chooses the D2 policy:** A (as proposed) or B.
2. **Checker patch alone** (pure defect fix): apply `proposed_checker.patch` on a branch. Run `scripts/test_flagship_candidates.py`, add regression cases for the padded range and the door clip (X0–X5, X12), and re-run every existing candidate folder above (expect no change). Rebase onto or after 8a38a65 if that merges first.
3. **Sheet wording for the chosen policy:** `proposed_sheet.patch` for A. Re-run the checker on the 7eee1a8 clip (expect 6/6 under A).
4. **Only then**, as a separate owner decision: approve the art, wire `WonderKit.play("village_door_open", …)`, and run native/hosted checks under the A$0 gate.

None of these steps is taken here.
