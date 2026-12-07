# Car Wash: complete candidate inventory, consolidated QA (review only)

Branch `claude/carwash-full-candidate-qa` from `premium/wonderverse@49326ac`. It is review-only: nothing is bundled, approved, merged or integrated, and no app code changed.

## What was combined
The exact files from five source commits, copied with `git checkout <commit> -- <path>`. No art was regenerated or edited.

| Group | Source branch @ commit | Files |
|---|---|---|
| drop | `claude/carwash-drop-candidate` @ 2f08c29 | `carwash_drop.png`, plus the 4 px fit proposal in `art/review/proposals/carwash_drop_fit/` |
| roller + spin | `claude/carwash-roller-candidate` @ f41f5d0 | `carwash_brush_roller.png`, `carwash_brush_spin_00..07.png` |
| mud | `claude/carwash-mud-candidate` @ 5872fd3 | `carwash_mud_0..2.png` |
| particles | `claude/carwash-particles-candidate` @ 3c9b166 | `carwash_foam.png`, `carwash_sparkle.png` |
| arch | `claude/carwash-arch-candidate` @ 1213202 | `carwash_arch.png` |

Each group's generator, QA script and previews came along unchanged under `art/review/qa/carwash*/`.

**Collisions:** the only shared path was `art/review/flagships/carWash/manifest.json`. As instructed, it is replaced by one manifest. That manifest keeps every original entry (sha256, source, generator hash) and adds `source_commit` and `source_branch`. It also lists the 28 supporting files with their SHA-256.

**Blob check:** all 44 files are byte-identical to their source commits. Both the git blob id and the SHA-256 match, with 0 mismatches.

## Checks
- **Official checker** (`check_flagship_candidates.py ... --game carWash`): 16 supplied, 16 pass, 0 fail, 0 still to deliver. It notes that the roller is byte-identical to spin frame 00, which is intended (the still is the held frame).
- **Art isolation:** passes.
- **Alpha/edge** (`qa_full.py`, full output in `qa_full_output.txt`):
  - All 16 files have the right canvas, RGBA, a clear 24 px margin, no colour in clear pixels, no red and nothing dark.
  - Pivots hold: the roller is centred. The spin frames keep the same axis (within 3 px) and the same cap rows; their side edges move 63–68 / 443–448 px as the bristles turn. The mud states share one centre. Foam and sparkle are centred. The arch is bottom-centre.
  - There are 8 distinct spin frames, and frame 00 equals the roller still.
  - **Defect: the roller and all 8 spin frames have a premultiplied edge fringe.** Their semi-transparent edge pixels store colour already multiplied by alpha. Edge luminance has a median of 74, which un-premultiplies to about 242, while the opaque body's median is 200. Over a light background this shows as a faint grey line along the outline.
  - The roller's own QA predates the stricter fringe test and missed this. The other 7 files have 0% fringe.
  - The art is **not** changed here. The fix would be to regenerate from `make_roller.py` with straight (un-premultiplied) alpha, as a separate task.
- **Composition:** one review over the real `carwash_bg` and `vehicle_0_body` in the 14 windows of `scripts/check_carwash_layout.py`.
  - The backplate is placed with the same maths as `CarWashScene.layoutBackplate`, so the painted rollers and arch appear where the app shows them.
  - Candidate placements are each group's own proposals.
  - Previews: `full_layouts_1.jpg` and `full_layouts_2.jpg`. Blue outlines mark the controls: back button, drive, tools and guide.

## What the current scene loads
Only `carwash_drop` is loaded, when bundled in the art folders: `CarWashScene.swift:498` draws it at r·1.4 × r·2.8 pt. It is not listed in `AssetManifest.swift`. The other 15 files are not loaded by any code, so each needs a code change and owner approval:

| File(s) | What the scene does today | What using the file would need |
|---|---|---|
| `carwash_mud_0..2` | Mud is procedural (`CarWashSurface`, a per-finger cleaning grid drawn as one texture) | Swap the surface rendering for decals, or mask decals with the grid |
| `carwash_foam`, `carwash_sparkle` | `Burst.emit(.foam / .sparkles)` with FXTexture bubble / SF Symbol, tinted | A Burst texture override for Car Wash |
| `carwash_brush_roller`, `spin_00..07` | Side rollers exist **only without the backplate** (procedural `brushTexture()`, rotated); with the backplate, the painted rollers are the bay's brushes | A new node with frame animation, and a decision on the painted rollers |
| `carwash_arch` | Never loaded; zoom (`archTop`) and bubbles refer to the **painted** arch | A new foreground node drawn under the controls |

## Conflicts and duplication (14 windows)
- **Painted rollers vs candidate rollers:** the backplate already paints two teal and yellow rollers. In the 8 windows where they are at least half on screen, the candidate rollers would be a second, differently coloured pair.
  - The candidate rollers fit beside the car in 1/14 windows, and behind it (drawn under the car) in 13/14.
  - They overlap the painted rollers by more than 10% in 3/14.
  - In iPhone 17 Pro / Pro Max portrait, Duo outer, Split View 1/3 and Slide Over, the backplate zoom pushes the painted rollers almost fully off screen (0–8% visible). There the candidate rollers would be the only ones visible.
- **Painted arch vs candidate arch:** the candidate beam lies over the painted arch and door in all 14 windows (20–96% of the beam), giving two arches. Its pillars stand partly over the painted rollers in 10/14 windows (up to 39%).
- **Arch vs controls:**
  - The arch covers the guide (Panda) in 14/14 windows.
  - It also covers the drive button in both iPhone landscape windows and the short Stage Manager window.
  - In the short Stage Manager window it also covers the back button and all six tools.
- **Arch on screen:** both pillars are horizontally on screen in 6/14 windows. The beam is cut by the top edge in the 3 short landscape windows.
- **Sparkles:** the sparkle zone just above the roof touches the guide or drive button in 11/14 windows. They are short-lived bursts, but they would be drawn under the controls.
- Mud, foam and drops sit on the car body, which the layout already keeps clear of every control.

So a combined integration would need several owner decisions:
1. Keep or replace the painted rollers, or drop the candidate rollers.
2. Keep the painted arch, the candidate arch, or neither.
3. Draw the arch below the controls and guide, and scale it down or hide it in narrow and short windows.
4. Fix the roller fringe.
5. Settle the drop margin question (see `proposals/carwash_drop_fit/README.md`).
