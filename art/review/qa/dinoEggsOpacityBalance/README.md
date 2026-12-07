# Dinosaur Nursery eggs: opaque shells and balanced size (review-only candidates)

Branch `claude/dino-eggs-opacity-balance-review` from the pinned `premium/wonderverse@49326ac`. Only `art/review/` changed.
- **No existing art changed.** The `chatgpt/dino-eggs-tier1@a225b62` stills, the `edb03a1` wobble, and every other candidate and branch are untouched.
- No approved Home, production code, asset list, spec, CSV, checker, approval decision or release file changed.

## Inventory (before any work)
No branch or workspace holds an opacity or size repair of the eggs. The only egg stills are the originals on `chatgpt/dino-eggs-tier1` (still at `a225b62`), and nothing had been pushed since the handoff (`176f327`).

## What was measured on the a225b62 stills, and what changed
| | spotty | stripy | dotty |
|---|---|---|---|
| shell interior alpha (before) | 248–254, **0 % at 255** | mostly 251–255, plus a soft contact shadow under the base (alpha about 20–210) | 245–254, **0 % at 255** |
| content (before → after) | 592×767 → same | **504×649 → 589×759** (uniform 1.1695× about the bottom-centre) | 592×751 → same |
| shell interior at alpha 255 (after) | **100 %** | **100 %** | **100 %** |

**Rule** (`make_eggs_opaque_balanced.py`, deterministic):
1. **Stripy only:** one uniform scale about the bottom-centre, so its height equals the mean of spotty and dotty (premultiplied Lanczos, straight-alpha export). The content aspect is kept: 0.7766 before, 0.7760 after.
2. **All three:** alpha ≥ 240 becomes 255 (a solid shell). Lower alpha is kept exactly, so the antialiased outline ramp and stripy's soft shadow are unchanged. RGB is never altered.

**Results:**
- **Spotty and dotty:** RGB is **byte-identical** wherever visible, and alpha changed only where it was already ≥ 240. The outline ramp is the same pixel count (4,027 and 4,145).
- **Size balance:** the height spread between the eggs is now **2.1 %** (was **18.2 %**). On screen, stripy is now **0.0 %** smaller than the mean of the other two (was 14.5 % smaller), in all 14 windows.
- **Canvas:** all three stay on 640×820 RGBA, with the 24 px band fully clear and the bottom on the 24 px line (row 795). They stay centred.
- **Known costs, reported:**
  - Upscaling keeps about **66 %** of stripy's fine interior detail (Laplacian variance). That is mild visually, because the shell is mostly smooth gradients.
  - Stripy's baked contact shadow is pale pink, so over dark backgrounds it reads as a faint light glow. It was kept, because it is not shell. Removing or re-tinting it would be a separate decision.

## Regenerated wobble (only because the stills passed)
`make_egg_wobble.py` is the `edb03a1` generator, unchanged except that it reads the new stills. Motion, the 2 px inset, the noise floor and the maths are identical.
- Each egg keeps its own folder (`wobble/<egg>/dino_egg_wobble_00..05.png` + manifest).
- **Frame 00 is byte-identical to the new still** in each group, so the still-to-frame continuity holds.
- The shells are 100 % solid in every frame, and the base stays steady.
- The 05 → 00 change (1.9–2.6) is inside the clip's own step range (2.0–9.7).

## Checks (`qa_eggs_opacity_balance.py`, output in `qa_output.txt` and `results.json`): 14 of 14 pass
- **Checker** `8a38a65` (unchanged, read-only; its CSV is identical to the base): **3/3 pass** on the stills, and **6/6 pass** on each wobble subfolder.
- **Naming limitation (reported, not changed):** the CSV's `dino_egg_wobble_00..05 (6 f per egg)` is one shared name, so the checker can validate one egg per folder. The proposed per-egg names (`dino_egg_<egg>_wobble_00..05`) are rejected as not in the CSV: all 18 fail closed.
- **Alpha:** no new fringe (spotty keeps its source 0.38 %; the others 0 %), clear pixels are colourless, and edge luminance is unchanged from the source.
- **Placement:** in the 14 adaptive windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo), before and after, all eggs are inside the safe area and clear of the back button, the tub and each other.
- **Reproducible:** rerunning the generators gives byte-identical stills and frames. Rerunning the QA gives byte-identical `results.json` and images.
- **Scope:** offline static/image QA only. Nothing was built, run on a simulator or device, or tested natively.

## Files
- `art/review/proposals/dino_eggs_opacity_balance/stills/dino_egg_{spotty,stripy,dotty}.png` + `manifest.json`
- `art/review/proposals/dino_eggs_opacity_balance/wobble/{spotty,stripy,dotty}/dino_egg_wobble_00..05.png` + `manifest.json` each
- `art/review/proposals/dino_eggs_opacity_balance/manifest.json`: an index of every hash, the source a225b62 hashes, the generator hashes and the proposed names
- **Evidence:**
  - `before_after_contact.jpg`: before and after on cream and on dark blue.
  - `layouts_before_after_1/2.jpg`: per window, before | after.
  - `wobble_contact.jpg`
