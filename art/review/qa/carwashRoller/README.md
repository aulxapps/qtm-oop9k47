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

## Alpha-export correction (branch `claude/carwash-roller-alpha-fix`, supersedes f41f5d0's 9 PNGs)
**Defect:** the f41f5d0 roller and spin frames had a grey premultiplied fringe at soft edges. The stricter edge test on
`claude/carwash-full-candidate-qa@9cd1e11` found 17–69% of edge pixels darker than any colour in the art.

**Cause:** in `make_roller.py`, `over()` already keeps the canvas premultiplied (colour × coverage over a clear black
canvas). The export then multiplied by alpha a second time and divided only once.

**Fix:** one line in the export step, `pm = np.dstack([rgb, a])`. Nothing in the drawing changed: shapes, colours, light,
strips, caps, axle, phases and loop are all untouched. The output is deterministic (identical bytes on rerun).

**Evidence:**
- `compare_alpha_fix.py` and its output `compare_alpha_fix_output.txt`, against f41f5d0:
  - Canvas, mode and the whole alpha channel are byte-identical in all 9 files.
  - Every interior pixel (more than 1 px inside the outline) is byte-identical.
  - Changes are confined to the outline: soft pixels, plus 3–15 outline pixels per frame whose alpha rounds to 255, each
    moved by at most 1 level.
  - Edge luminance relative to the nearest opaque art went from a median of −20 to −88 levels to 0. The fringe went from
    17–69% to 0.00%.
  - The still equals frame 00. There are 8 distinct frames. The interior frame-to-frame difference images, including
    07→00, are byte-identical to f41f5d0's, so the loop timing and seamlessness are unchanged.
- `roller_alpha_before_after.png`: a 4× zoom of the left edge on the floor colour and on the app's sky blue
  (before | after for each).
- `combined_qa_9cd1e11_output.txt`: the stricter combined test from 9cd1e11, run unchanged on the full 16-file inventory
  (the other 7 files read unchanged from 9cd1e11) with these 9 swapped in.
  - It passes for all 16 files.
  - Its 14-window composition metrics are identical to 9cd1e11's, and `qa_roller_layouts.py` gives the same 14 placements
    as f41f5d0.
  - Previews: `combined_layouts_1.jpg` and `combined_layouts_2.jpg`.

The scene still does not load these files: with the backplate, the painted rollers are the bay's brushes, so using
them needs code and owner approval.
