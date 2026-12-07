# Car Wash roller brush and 8-frame spin loop: review-only candidates

The files are in `art/review/flagships/carWash/`, all listed in `manifest.json` with SHA-256. Nothing is bundled,
wired in or approved, and the app doesn't load this art yet.

| File | Spec | Result |
|---|---|---|
| `carwash_brush_roller.png` | 512×768 RGBA, 24 px clear margin, centre pivot | passes (the still is spin frame 00) |
| `carwash_brush_spin_00..07.png` | 8-frame loop | whole clip. The roller turns exactly one colour period over 8 frames, so frame 8 would equal frame 00 (proved in code, max difference ≤2 levels) |

**Official checker:** `check_flagship_candidates.py art/review/flagships/carWash --game carWash` gives 9 supplied, 9 pass,
0 fail. It adds a NOTE that the still and frame 00 are identical, which is intended. Mud, particles and the arch are
listed as still to deliver. They were not part of this batch.

**Look:** a plush barrel roller of soft cloth strips in sky blue, mint and cream, with fine fibres, gentle valleys between
strips, a ruffled edge, light-blue enamel end caps, a cream top face and a silver axle. There is no red and nothing dark.
Lighting is diffuse plus gloss from the top left. It was drawn by `make_roller.py`: deterministic, using numpy and
Pillow only, with no image service, photos or third-party material.

**Layout check** (`qa_roller_layouts.py`, 14 iPhone/iPad/Split View/Duo windows, using the real Car Wash layout model):
- **Beside the car:** fits only in iPad 13" landscape. Everywhere else the tools, pots, drive button or guide
  leave no side room.
- **Behind the car** (drawn under it): fits in the other 13 without leaving the safe area or covering a control.
  On phones it only fits at 1.0× car height, so it shows mainly around the car's outline.
- Contact sheets: `roller_layouts_1.jpg` and `roller_layouts_2.jpg`.

**Visual limit:** the bundled carwash_bg backplate already paints two large fluffy rollers, teal and yellow with a
spiral. A separate pastel striped roller in front of them duplicates those and doesn't match their colourway. The
backplate is what the app shows now, so the scene only draws its own rollers when there is no backplate. Before
integrating, the owner should decide whether a separate animated roller is wanted at all with this backplate, and if
so, whether it should match the backplate's teal/yellow spiral instead of these pastels.
