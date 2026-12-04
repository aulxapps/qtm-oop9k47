# Artwork batch16: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch16.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_animalKingdom` | `animalKingdom` | drawn entirely in the script (cliff, waterfall, pool, two bushes, sun; the animals are left out) | `19e157fa45a2e87e…` | `PoopMachine/Art/Covers/cover_animalKingdom.jpg` | 46,865 |
| `kingdom_bg` | `animalKingdom` | drawn entirely in the script (sky, plain meadow, a plain cliff for the waterfall, leaf fronds) | `d44c08d23694e303…` | `PoopMachine/Art/Scenes/kingdom_bg.jpg` | 25,778 |
| `cover_oceanParadise` | `oceanParadise` | drawn entirely in the script (open treasure chest, corals, seaweed, bubbles, fish food; the sea animals are left out) | `64f058b4998c3b44…` | `PoopMachine/Art/Covers/cover_oceanParadise.jpg` | 55,317 |
| `ocean_bg` | `oceanParadise` | drawn entirely in the script (light rays, one calm blue, corals in the bottom corners) | `8f2c41daafc255ce…` | `PoopMachine/Art/Scenes/ocean_bg.jpg` | 24,817 |
| `cover_numberIsland` | `numberIsland` | drawn entirely in the script (island, palm, boat, three fruits to count; no numerals; the animals are left out) | `e8eac0831f131ad4…` | `PoopMachine/Art/Covers/cover_numberIsland.jpg` | 50,632 |
| `island_bg` | `numberIsland` | drawn entirely in the script (sky, far-off islet, one calm sea) | `a24161c9cd2a0fc4…` | `PoopMachine/Art/Scenes/island_bg.jpg` | 23,516 |
| `obj_bush` | `animalKingdom` | drawn entirely in the script | `fa90d56eecb48698…` | `PoopMachine/Art/Objects/obj_bush.png` | 107,490 |
| `obj_treasure_chest` | `oceanParadise` | drawn entirely in the script | `755fb477c00fc1db…` | `PoopMachine/Art/Objects/obj_treasure_chest.png` | 68,803 |
| `obj_treasure_chest_open` | `oceanParadise` | drawn entirely in the script (the same chest on the same base) | `da7276d4ec69bd4a…` | `PoopMachine/Art/Objects/obj_treasure_chest_open.png` | 76,569 |
| `obj_fish_food` | `oceanParadise` | drawn entirely in the script | `664cd4fd2a3a92d6…` | `PoopMachine/Art/Objects/obj_fish_food.png` | 93,563 |
| `obj_boat` | `numberIsland` | drawn entirely in the script | `fe24102e90a0d6d1…` | `PoopMachine/Art/Objects/obj_boat.png` | 74,888 |
| `obj_banana` | `numberIsland` | drawn entirely in the script | `6b3a53ce8f773de0…` | `PoopMachine/Art/Objects/obj_banana.png` | 86,974 |
| `obj_strawberry` | `numberIsland` | drawn entirely in the script | `907fdc596875da3f…` | `PoopMachine/Art/Objects/obj_strawberry.png` | 148,878 |
| `obj_watermelon` | `numberIsland` | drawn entirely in the script | `66faee1926d1b047…` | `PoopMachine/Art/Objects/obj_watermelon.png` | 132,743 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
