# Remaining art: Magical Alphabet Village and Ultimate Car Wash

Everything here is still missing (`python3 art/tools/check_assets.py` lists it). File names are exact: the app loads
art by name. Style: the approved Magical Playroom look (soft 3D toy render, warm light, rounded forms, palette
below). No text, letters, logos or watermarks in any image. No black, dark blue, dark grey, dark brown or strong red.

Palette: royal purple #7136B8, lavender #B59AE9, turquoise #58C7C0, sky #8CCEF2, golden #FFC84D, amber #F4A84C,
peach #FFB68D, coral #E9945B, mint #8ED5A8, cream #FFF0D9, ivory #FFF8EE, toy wood #C99568.

**Cut-out rule (all `obj_*`, `village_house_*`, `village_door`, vehicles):** flat mint backdrop **#8ED5A8** edge to
edge, no shadow on the backdrop, no mint-coloured parts on the subject itself, subject fully inside the frame with
at least 40 px clear on every side. PNG, RGB.

Send files by attaching them here or placing them in `Downloads\PoopMachine-Art`. Each one is processed, checked and
logged in `art/incoming/LOG.md`.

## A. Alphabet Village (6 of 102 present)

### A1. `village_bg.png` — street backdrop, 1024×1536 RGB (full bleed, no mint)
- Sky and soft far hills in the top 60%. **The line where houses stand is row 1044** (68% down). Below it: a wide
  cream/peach path and grass to the bottom edge.
- No houses, doors, letters or characters painted in (the app places 26 houses on the line and scrolls them).
- Keep the nicest scenery in the centre 60% of the width and between rows 250 and 1300: wide windows crop the top
  and bottom, narrow ones crop the sides. The row-1044 line is always kept on the houses.

### A2. `village_house_0.png` … `village_house_5.png` — six house designs, 1024×1280 on mint
- Front view, standing on the bottom edge (ground at row 1270), filling the width (walls from about x 60 to 964).
- Six different wall/roof colour pairs from the palette, so neighbours never match.
- **Leave the doorway empty** (a plain darker-cream recess): x 297–727, rows 748–1260. The app puts the swinging
  door and the letter there.
- **One round or arched window, empty and lit**, centred at (256, 481), about 200 px wide. The app shows a peeking
  object in it.
- Nothing else that reads as a letter or number.

### A3. `village_door.png` — one door, 860×1024 on mint
- A single closed toy door (cream or ivory, golden knob on the right), filling the frame. It hinges on its left
  edge. Leave the middle of the door plain: the big letter is drawn there.

### A4. Room objects B–Z — 87 files, each 1024×1024 on mint
Same framing as the approved `obj_apple` / `obj_ant` / `obj_alligator`: one friendly toy-like subject, centred,
about 80% of the frame. Animals and vehicles **face right**, side-on or three-quarter. Faces: big glossy eyes, small
smile, optional pink cheeks.

`obj_banana, obj_bear, obj_ball, obj_butterfly, obj_cake, obj_cow, obj_cat, obj_car, obj_donut, obj_dog, obj_duck,
obj_drum, obj_elephant, obj_egg, obj_eagle, obj_frog, obj_fish, obj_flower, obj_fox, obj_grapes, obj_goat,
obj_giraffe, obj_guitar, obj_honey, obj_hippo, obj_helicopter, obj_horse, obj_ice_cream, obj_iguana, obj_insect,
obj_jellyfish, obj_juice, obj_jeep, obj_kiwi_fruit, obj_koala, obj_kangaroo, obj_kite, obj_lemon, obj_lion,
obj_ladybird, obj_leaf, obj_mango, obj_monkey, obj_mouse, obj_moon, obj_nuts, obj_nest, obj_noodles, obj_orange,
obj_otter, obj_octopus, obj_owl, obj_pear, obj_pig, obj_penguin, obj_parrot, obj_queens_crown, obj_quail,
obj_rice_ball, obj_rabbit, obj_rocket, obj_rainbow, obj_strawberry, obj_snake, obj_snail, obj_sun, obj_tomato,
obj_turtle, obj_train, obj_teddy, obj_umbrella, obj_unicorn, obj_ufo, obj_violin, obj_van, obj_volcano,
obj_watermelon, obj_whale, obj_worm, obj_box, obj_trex, obj_yoghurt, obj_yak, obj_yoyo, obj_yacht, obj_zucchini,
obj_zebra`

Notes: `obj_egg` is whole and uncracked. `obj_chick` (also needed) is the baby that hatches from it. `obj_nuts`
is a small bowl of mixed nuts. `obj_box` is a closed gift-style toy box. `obj_insect` is a friendly beetle (not the
ant or ladybird). Australian spelling/items: `obj_yoghurt` tub, `obj_ladybird`, `obj_aeroplane` (done).

### A5. Animation poses (optional, each lifts the quality; same canvas, same position and scale as the base file)
The app swaps poses in place, so **the subject must not move or resize between files**: only the named part changes.
- `obj_<name>_blink.png` — eyes closed, everything else identical. For every subject with a face.
- `obj_<name>_open.png` — mouth wide open, ready to eat. Only for the 17 that are fed in the game: `alligator, bear,
  cow, dog, goat, hippo, iguana, koala, lion, monkey, otter, pig, rabbit, snake, turtle, yak, zebra`.
- First wanted: `obj_alligator_open`, `obj_alligator_blink`, `obj_ant_blink`, `obj_apple_blink`.
- The pose must stay inside the base image's outline (open the mouth within the head shape; do not lengthen the
  snout). The tool cuts every pose with its base file's box and warns if a pose sticks out or has moved.
- Send the base file and its poses together. With each `_open` file, send the mouth centre in pixels on the 1024
  canvas (for the approved alligator it is (828, 484)).

## B. Ultimate Car Wash (8 of 20 present)

### B1. `vehicle_2.png`, `vehicle_3.png` — 1536×1024 on mint
Same as the approved family car and van: side view **facing right**, both wheels fully visible and round, gold hubs,
dark tyres, tyre bottoms on one level line near row 900–925, vehicle spanning about x 130–1400. One clear body
colour (it is what the paint tool recolours); glass, lights, face and trim in other colours. Suggested: a small
ute/pickup and a little bus, so the four vehicles differ. Send hub centres and the tyre-bottom row with each.

### B2. Six tool icons — each 1024×1024 on mint
Shown small inside a white round button (about 66 pt), so: one bold object, thick shapes, no thin parts, centred,
about 78% of the frame, slight three-quarter tilt.
- `obj_soap_bottle` — pump bottle with a few bubbles on it.
- `obj_sponge` — chunky yellow sponge. **Also used large as the scrubber under the child's finger**, so make it
  flat-on and symmetrical.
- `obj_hose_nozzle` — turquoise spray nozzle pointing right.
- `obj_blower` — friendly rounded hair-dryer-style blower pointing right.
- `obj_polish_cloth` — folded lavender cloth with a sparkle.
- `obj_paint_bucket` — small bucket with a brush resting in it (cream paint, so no colour is implied).

Not needed any more: `obj_brush_roller` and `garage_door` (both are painted into the approved workshop backplate).

**Batches 13 and 14 candidates (5 Dec 2026), Car Wash:** the six tools (`art/review/batch13/`) and `vehicle_2` (a little ute, lavender) and `vehicle_3` (a little bus, butter yellow) (`art/review/batch14/`) are bundled as locally drawn candidates awaiting approval. `vehicle_0` and `vehicle_1` are approved and were not touched. Car Wash file gap: none. Approval gap: those 8 pictures. Hub centres (420, 780) and (1100, 780), tyre-bottom row 910, for both. The flat drawn style is simpler than the two painted vehicles. Body colours for future vehicles: the layer tool only finds body colours of moderate strength (a strong yellow is out of its range) and treats cream trim on a yellow body as body.
