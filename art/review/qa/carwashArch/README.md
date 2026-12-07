# Car Wash arch: carwash_arch.png (review-only candidate)

**Spec** (premium/wonderverse `art/handoff/flagship_assets.csv`): one file, `PoopMachine/Art/Sprites/carwash_arch.png`,
1536×1024, sRGB transparent PNG (RGBA), trimmed with a 24 px clear margin. Purpose: "wash tunnel arch in front of the
car". The row names no pivot or anchor. This candidate stands bottom-centre: centred, with its feet on the bottom margin line.

**Inventory before work:** no `carwash_arch` existed on any remote branch or in the app. The roller, mud, drop and
particle candidates stay untouched on their own branches.

**Design:** a foreground rinse gantry the car drives through.
- Two plump enamel pillars with mint-and-cream candy bands, teal feet and sky-blue ball caps.
- A cream top beam with a butter-yellow stripe, five sky-blue spray nozzles with falling drops, and a few bubbles on top.
- It deliberately does not repeat what the approved `carwash_bg` already paints: the purple door arch with
  star, cloud and bulbs, the teal/yellow rollers, the pipes and the shelves.
- The opening between the pillars is fully transparent (73% of the width).
- No text, no red, nothing dark (opaque luminance 138–255).

**Made with:** `make_arch.py` (numpy/scipy/Pillow, deterministic). No image service, photos or third-party art.
SHA-256 is in `art/review/flagships/carWash/manifest.json`.

**Checks:**
- `check_flagship_candidates.py art/review/flagships/carWash --game carWash`: 1 supplied, 1 pass, 0 fail. The other
  Car Wash files are on their own branches.
- `check_art_isolation.py`: passes.
- `qa_arch.py` asset checks pass. The margin is clear, clear pixels carry no colour, the arch is centred (x 768.0),
  its feet are at y 998, the opening is clear, and there are 0% fringe pixels.

**Composition** (`qa_arch.py`, real layout model, 14 windows; `arch_layouts_1.jpg`, `arch_layouts_2.jpg`)

Proposed placement: centred on the car, feet on its ground line, 1.44 × car width.
- In all 14 windows the car fits between the pillars and under the nozzles. Drops may land on the roof.
- In 6 of 14 windows both pillars are fully on screen: phone landscape, iPad portrait and landscape, Stage Manager,
  and Duo inner.
- In 8 of 14 windows each pillar is only about 57% on screen, because the arch is wider than the window: phone
  portrait, Split View, Slide Over, and Duo outer and half.
- It overlaps the guide (Panda) beside the car in every window. In landscape phones it also overlaps the drive button.
  In the short Stage Manager window it also overlaps the back button and the tool column.
- So, if it is ever used, it must be drawn under the controls and guide (they sit at a higher z). In narrow
  and short windows it would need a smaller or no arch.

**Scene support:** CarWashScene does **not** load `carwash_arch`. Its only "arch" logic is about the arch painted
in the backplate: zoom to keep it in view, and bubbles from it. Using this file needs a code change and owner
approval. The work stays review-only.
