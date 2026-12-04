# Artwork batch21: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch21.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_surpriseEggKingdom` | `surpriseEggKingdom` | drawn entirely in the script (giant golden egg with a crack in a nest, tiny crown, sparkles, far castles) | `730239be828afb5a…` | `PoopMachine/Art/Covers/cover_surpriseEggKingdom.jpg` | 47,425 |
| `eggs_bg` | `surpriseEggKingdom` | drawn entirely in the script (far castles on hills, bunting, plain floor, plain strip) | `1216c7a9841761c6…` | `PoopMachine/Art/Scenes/eggs_bg.jpg` | 37,177 |
| `cover_healthyHabits` | `healthyHabits` | drawn in the script (toothbrush, soap, counter, sparkles) plus the approved cut-out obj_apple | `e1625262821c2ab6…` | `PoopMachine/Art/Covers/cover_healthyHabits.jpg` | 46,128 |
| `habits_bg` | `healthyHabits` | drawn entirely in the script (mirror, window, plain counter, cupboard front) | `66c795a524ecd195…` | `PoopMachine/Art/Scenes/habits_bg.jpg` | 40,393 |
| `eggs_golden` | `surpriseEggKingdom` | drawn entirely in the script | `6d13f7c5e879bdbc…` | `PoopMachine/Art/Sprites/eggs_golden.png` | 104,592 |
| `eggs_spotted` | `surpriseEggKingdom` | drawn entirely in the script | `e5b94265ad114075…` | `PoopMachine/Art/Sprites/eggs_spotted.png` | 134,606 |
| `eggs_striped` | `surpriseEggKingdom` | drawn entirely in the script | `7d619cb5cdcd564c…` | `PoopMachine/Art/Sprites/eggs_striped.png` | 176,120 |
| `eggs_knock` | `surpriseEggKingdom` | drawn entirely in the script (a soft shape with no face around it, as the brief asks) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `7add348fbadfa0e1…` | `PoopMachine/Art/Sprites/eggs_knock.png` | 69,059 |
| `eggs_crack` | `surpriseEggKingdom` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `e54746e53b1eb6e8…` | `PoopMachine/Art/Sprites/eggs_crack.png` | 73,551 |
| `obj_blanket` | `surpriseEggKingdom` | drawn entirely in the script | `a0b1b349560af011…` | `PoopMachine/Art/Objects/obj_blanket.png` | 65,054 |
| `habits_teeth` | `healthyHabits` | drawn entirely in the script (a soft shape with no face around it, as the brief asks) | `b63fee9266d6c17b…` | `PoopMachine/Art/Sprites/habits_teeth.png` | 97,884 |
| `habits_hands` | `healthyHabits` | drawn entirely in the script (a soft shape with no face around it, as the brief asks) | `98eeb8a4b09e4db9…` | `PoopMachine/Art/Sprites/habits_hands.png` | 135,483 |
| `habits_plate` | `healthyHabits` | drawn entirely in the script | `3615c31c2750ab26…` | `PoopMachine/Art/Sprites/habits_plate.png` | 78,351 |
| `habits_brush` | `healthyHabits` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `0c22399c9d31964f…` | `PoopMachine/Art/Sprites/habits_brush.png` | 131,859 |
| `habits_bubbles` | `healthyHabits` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `42031181db50a930…` | `PoopMachine/Art/Sprites/habits_bubbles.png` | 150,212 |
| `habits_munch` | `healthyHabits` | drawn entirely in the script (a soft shape with no face around it, as the brief asks) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `af242b8dba58ce2a…` | `PoopMachine/Art/Sprites/habits_munch.png` | 102,015 |
| `obj_toothbrush` | `healthyHabits` | drawn entirely in the script | `3d865d84275b5217…` | `PoopMachine/Art/Objects/obj_toothbrush.png` | 114,916 |
| `obj_toothpaste` | `healthyHabits` | drawn entirely in the script | `39117e74f5861577…` | `PoopMachine/Art/Objects/obj_toothpaste.png` | 135,559 |
| `obj_cup` | `healthyHabits` | drawn entirely in the script | `7dbf3fb9316d7625…` | `PoopMachine/Art/Objects/obj_cup.png` | 78,220 |
| `obj_carrot` | `healthyHabits` | drawn entirely in the script | `fe708c1de9103463…` | `PoopMachine/Art/Objects/obj_carrot.png` | 111,039 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
