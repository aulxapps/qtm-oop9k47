# Counting Adventure number tiles: review-only candidate set

The set is in `art/review/flagships/counting/`: 17 files, all listed in `manifest.json` with SHA-256. Nothing is
bundled, wired in or approved.

| Files | Spec (flagship_assets.csv) | Delivered |
|---|---|---|
| `count_number_0..10.png` | 11 files, 512×512 RGBA, 24 px clear margin, chunky 3D numerals | 11 files, all pass the official checker |
| `count_number_pop_00..05.png` | 6-frame reused clip, same canvas | whole clip (6 of 6): a pastel sparkle pop that fades out by frame 05 |

**Look:** glossy soft-toy enamel numerals with a pillow bevel, a specular highlight, a satin sheen, a 16 px extrusion, a
cream sticker outline and a soft contact shadow. Each digit has its own pastel: 0 sky, 1 mint, 2 butter, 3 lavender,
4 apricot, 5 aqua, 6 lime, 7 periwinkle, 8 lilac, 9 blue. `10` keeps the colours of 1 and 0. There is no red, and no solid
pixel is darker than luminance 123.

**Made with:** `make_count_numbers.py`, which is deterministic. The digit outlines come from the locally installed
Montserrat Black (SIL Open Font License 1.1, which permits rendered glyphs in artwork). Everything else is shading
code: no image service, no photos, no third-party art.

**Checks:**
- `python3 scripts/check_flagship_candidates.py art/review/flagships/counting --game counting`: 17 supplied, 17 pass,
  0 fail. The basket and background are on their own review branches.
- `python3 art/review/qa/countNumbers/qa_count_numbers.py art/review/flagships/counting`: colours, silhouettes, fit.

**Visual limits (for the owner, before any integration):**
1. The game draws the tile at 1.4 × the label font size, centred 52 pt below the top of a full-window scene (the
   game host ignores the safe area). On Dynamic Island iPhones the numeral's top is about 6 pt below the window top, so
   it overlaps the island/status bar by about 53–56 pt. On iPad it's about 18 pt under the status bar. The current text
   label has the same placement problem: 69 pt tall, top 17 pt below the window top. This is a scene layout issue, not
   an art issue. Fixing it needs a code change when the tiles are integrated (place the number below `SafeArea.top`),
   which needs owner approval.
2. The bottom of a 95 pt numeral reaches about 3 pt into the area where items float on most windows.
3. `10` is drawn about 15% smaller than the single digits so both digits fit the same canvas.
4. 3 and 5 are the closest pair in silhouette (11% of their combined area differs). Colour (lavender vs aqua) and the
   open shapes still tell them apart.
