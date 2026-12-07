# Car Wash: complete 16-candidate QA set with the corrected roller (review only)

Branch `claude/carwash-full-fixed-qa` from `premium/wonderverse@49326ac`. It is review-only: nothing is bundled, approved, merged or integrated, and no app code changed. It replaces `claude/carwash-full-candidate-qa@9cd1e11`, whose roller had the premultiplied fringe.

## Sources (exact blobs; nothing regenerated or edited)
| Group | Branch @ commit |
|---|---|
| drop (+ 4 px fit proposal) | `claude/carwash-drop-candidate` @ 2f08c29 |
| roller + spin_00..07 (corrected) | `claude/carwash-roller-alpha-fix` @ 299632c (**supersedes** `claude/carwash-roller-candidate` @ f41f5d0) |
| mud_0..2 | `claude/carwash-mud-candidate` @ 5872fd3 |
| foam, sparkle | `claude/carwash-particles-candidate` @ 3c9b166 |
| arch | `claude/carwash-arch-candidate` @ 1213202 |
| QA script `qa_full.py` | copied unchanged from `claude/carwash-full-candidate-qa` @ 9cd1e11 |

- **Blob check:** all 50 copied files and `qa_full.py` match their source commits (git blob id and SHA-256), with 0 mismatches.
- **Roller files:** all 9 hashes are the 299632c ones and differ from f41f5d0.
- **The other 7 candidates:** byte-identical to the 9cd1e11 inventory.
- **Manifest** (`art/review/flagships/carWash/manifest.json`): the only shared path, replaced by one manifest. It covers 16 candidate files and 35 supporting files. Each entry records its source branch and commit; the roller entries also record the superseded commit f41f5d0.

## Results
- **Official checker:** 16 supplied, 16 pass, 0 fail, 0 still to deliver.
- **Art isolation:** passes.
- **Stricter combined alpha/edge test** (`qa_full.py` from 9cd1e11, output in `qa_full_output.txt`): pass on all 16. The roller fringe is now 0.00% in all 9 files (it was 17–69% at 9cd1e11).
- **Compared with 9cd1e11:** the output is identical apart from three things: the roller fringe percentages, the roller rows' verdicts (CHECK → ok), and the overall RESULT (CHECK → pass). That covers every bounding box, pivot, clip check, and all 14 composition rows plus the summary.
- **Roller still/frame/loop** (`roller_identity_output.txt`, from 299632c's `compare_alpha_fix.py`, identical to its evidence):
  - The still equals frame 00, and there are 8 distinct frames.
  - The alpha channel and all interior pixels are identical to f41f5d0.
  - The interior frame-to-frame differences, including 07→00, are identical to f41f5d0's.
  - Regenerating from the committed generator reproduces the committed bytes. This was only compared; nothing was replaced.
- **Roller 14-window placements:** identical to f41f5d0 (1 beside the car, 13 behind it, 0 with no room).
- **Previews:** `full_layouts_1.jpg` and `full_layouts_2.jpg`.

## Unchanged conflicts and duplication (same as 9cd1e11)
- The scene loads only `carwash_drop`. Mud, foam, sparkle, roller and spin, and arch all need code changes and owner approval.
- **Rollers:** the painted rollers are at least half on screen in 8 of 14 windows, so the candidate rollers would duplicate them there. The candidate rollers overlap the painted ones by more than 10% in 3 of 14.
- **Arch:** the candidate arch beam overlaps the painted arch in 14 of 14 windows. The arch covers the guide in 14 of 14, the drive button in the three short landscape windows, and the back button and all tools in the short Stage Manager window. Both pillars are horizontally on screen in 6 of 14.
- **Sparkles:** the sparkle zone touches the guide or drive button in 11 of 14 windows.
