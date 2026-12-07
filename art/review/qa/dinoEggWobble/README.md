# Dinosaur Nursery: egg wobble clips (review-only candidates)

Branch `claude/dino-egg-wobble-candidate` from the pinned baseline `premium/wonderverse@49326ac`. Only `art/review/` changed.
- Nothing is bundled, loaded, approved or merged.
- No approved Home, still, CSV, checker, production code, candidate branch or release file changed.

## Inventory (before any work)
- `premium/wonderverse@49326ac` has no egg wobble frames.
- `chatgpt/dino-eggs-tier1@a225b62` holds the three repaired egg stills and their manifest only.
- No remote branch or workspace file contains `dino_egg_wobble*`. The only wobble frames anywhere are the unrelated UPM machine clip (`chatgpt/upm-wobble-art`, `chatgpt/counting-basket-tier1`). No other agent's work on these exact clips was found.

## Scene loading status (base code 49326ac)
- **Egg stills: loaded.** `FunGames.swift:311` loads `dino_egg_spotty/stripy/dotty` (slots k = 0/1/2) when bundled.
- **Egg wobble clip: not loaded.** An egg tap runs a **coded rotation** (`Playground.swift:298`: +0.25 rad, −0.25 rad, 0). No `ArtLoader.play` is called for eggs, and no Swift code references `dino_egg_wobble`.
- Using these clips would therefore need a code change plus owner approval. With one shared clip name, that code could not even tell the three eggs apart.

## Delivery: `art/review/proposals/dino_egg_wobble/`
```
spotty/dino_egg_wobble_00..05.png + manifest.json
stripy/dino_egg_wobble_00..05.png + manifest.json
dotty/dino_egg_wobble_00..05.png  + manifest.json
manifest.json   (source still hashes, every frame hash, generator hash, proposed names)
```
- The CSV's shared name (`dino_egg_wobble_00..05 (6 f per egg)`) is kept **inside** each labelled subfolder, so the three clips cannot collide.
- **Proposed per-egg mapping (documentation only, not adopted):** `spotty → dino_egg_spotty_wobble_00..05`, `stripy → dino_egg_stripy_wobble_00..05`, `dotty → dino_egg_dotty_wobble_00..05`. This matches the scene's existing `<texture>_<clip>` pattern, e.g. `baby_trex_happy`. Adopting it would need an owner-approved CSV row change, a checker change and a scene code change. None of those was made.

## The art (`make_egg_wobble.py`, deterministic)
- **Source:** the exact repaired stills, read with `git show` from `a225b62` (never changed):

  | Egg | Still sha256 |
  |---|---|
  | spotty | `a540fb28…` |
  | stripy | `49f1b824…` |
  | dotty | `1e7e99cb…` |

  All three hashes match the `a225b62` manifest.
- **Frame 00** is each still's exact bytes.
- **Frames 01–05** are a bottom-anchored mesh warp, nothing redrawn. The motion is gentle, about 0.5 s at 12 fps: 00 rest → 01 anticipation squash (5%) → 02 rock right → 03 rock left → 04 small rock right → 05 settle.
- **The rock** bends only the upper shell, by 30 px at the crown (about 4°). It is weighted to zero at and below each egg's widest row. The generator computes the margin-limited maximum per egg (spotty 178 px, stripy 199 px, dotty 168 px), and 30 px is used for all three.
- **Never wider or taller:** the squash never widens the egg and never makes it taller than the still.
- **2 px inset.** Spotty and dotty touch the 24 px side margins exactly, and resampling softens edges by about half a pixel. So frames 01–05 are drawn 2 px inside the still's box: about 0.7% smaller, with the base up to 2 px higher, which is 0.1–0.2 pt in the scene. Nothing is clipped.
- **Noise floor.** Alpha ≤ 1 (the cubic resampler's faint ringing tail) is set fully clear in frames 01–05, everywhere. This is invisible, and far below the checker's "clear" level of alpha ≤ 8.
- **Resampling choice.** Cubic was kept over bilinear: it retains 76–87% of the still's fine interior detail, where bilinear retains 52–65% and would flicker on every loop.
- **Pipeline:** premultiplied 2× cubic resampling with a straight-alpha export. numpy/scipy/Pillow only, no image service, no new dependency. Rerunning gives identical bytes.

## Checks (`qa_egg_wobble.py`, output in `qa_egg_wobble_output.txt` and `results.json`): 11 of 11 pass
- **Official checker** `8a38a65`, unchanged and read-only (sha256 `449136a5…`; its CSV is identical to the base): **6 pass, 0 fail for each egg subfolder.**
- **Checker naming limitation (reported, not changed).**
  - The checker reads the row as **one** clip `dino_egg_wobble_00..05` on the egg canvas. "(6 f per egg)" cannot be expressed, so it can validate only one egg per folder.
  - The proposed per-egg names are rejected as "not in flagship_assets.csv": all 18 fail closed in a combined folder.
  - So the per-egg subfolders are necessary for checking as long as the CSV keeps its shared name.
- **Groups:** each has exactly `dino_egg_wobble_00..05` plus a manifest, and every SHA-256 matches. Frame 00 is byte-identical to its `a225b62` still.
- **Canvas:** 640×820 RGBA. The 24 px band is **fully clear (alpha 0)** in all 18 frames.
- **Anchor:** the base centre is steady (spotty 314, stripy 316, dotty 318.5–319 px). The base row is 795 in frame 00 and 793–794 in frames 01–05 (the 2 px inset). The still's base sits on the 24 px line.
- **Straight alpha:**
  - Clear pixels are colourless.
  - No new fringe: spotty's inherited 0.38% in the still drops to 0.04–0.29%; stripy and dotty are 0.00–0.04%.
  - Edge luminance relative to the nearest pixel with alpha ≥ 240 stays within 4 levels of each still (spotty −16 to −20, stripy −1 to −2, dotty −6 to −7).
  - **Source property, reported:** the `a225b62` egg stills are slightly translucent all over (interior alpha 250–254, no pixel at 255). The frames reproduce this unchanged. That is ChatGPT's art and was not altered here.
- **Loop:** 6 unique frames per egg. The 05 → 00 change (about 2 levels on average) is smaller than any step inside the clip (2.1–9.7), so the return to the still has no jump.
- **Source fidelity:** palette distance to each still is below 0.05 in every frame.
- **Placement:** in the 14 adaptive windows (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo outer/inner/Split View), each egg sits at its own slot with a sprite of `min(W,H)×0.17` at the `obj_egg` aspect (about 54×68 pt on iPhone 17 Pro portrait, smallest about 43×54 pt).
  - Every frame is on screen and inside the safe area, and overlaps nothing (back button, tub, ball, food, the other eggs) in **14 of 14** windows for all three eggs.
- **Scope:** offline static/image QA only. Nothing was built, run on a simulator or device, or tested natively.

Contact sheet: `egg_wobble_contact.jpg` (rows: spotty, stripy, dotty; columns: frames 00–05).
