# Artwork batch2: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch2.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_aroundTheWorld` | `aroundTheWorld` | globe and meadow drawn in the script; approved `panda_wave`, `obj_alligator`, `obj_aeroplane`. The brief asks for a penguin, kangaroo and giraffe: not available yet, so approved characters stand in | `b153253f88b552b8…` | `PoopMachine/Art/Covers/cover_aroundTheWorld.jpg` | 94,282 |
| `world_bg` | `aroundTheWorld` | drawn entirely in the script (wall map of abstract land shapes, round frame, suitcase-pattern floor) | `11ecc82c19453162…` | `PoopMachine/Art/Scenes/world_bg.jpg` | 71,751 |
| `world_snow` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `544577b306e93e0f…` | `PoopMachine/Art/Sprites/world_snow.png` | 105,237 |
| `world_desert` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `2cb9835ae93e4d44…` | `PoopMachine/Art/Sprites/world_desert.png` | 128,655 |
| `world_jungle` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `5656718e9d309890…` | `PoopMachine/Art/Sprites/world_jungle.png` | 316,766 |
| `world_ocean` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `73f4a8f2ae5bee0e…` | `PoopMachine/Art/Sprites/world_ocean.png` | 241,991 |
| `world_savanna` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `7cabe23321784df9…` | `PoopMachine/Art/Sprites/world_savanna.png` | 193,072 |
| `world_bamboo` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `c1759f4b9f0bb61a…` | `PoopMachine/Art/Sprites/world_bamboo.png` | 154,549 |
| `world_river` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `b57a8fb7432501ea…` | `PoopMachine/Art/Sprites/world_river.png` | 142,828 |
| `world_outback` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `33864eaeeabd2e99…` | `PoopMachine/Art/Sprites/world_outback.png` | 142,933 |
| `world_arctic` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `c459ac2aedaab8f5…` | `PoopMachine/Art/Sprites/world_arctic.png` | 108,969 |
| `world_reef` | `aroundTheWorld` | drawn entirely in the script as a framed place picture on flat mint | `56d6e5f2de1139f8…` | `PoopMachine/Art/Sprites/world_reef.png` | 260,714 |
| `obj_panda` | `aroundTheWorld` | the approved `panda_front` pose placed on flat mint, unchanged | `05ad1fc6dbfdb542…` | `PoopMachine/Art/Objects/obj_panda.png` | 481,319 |
| `cover_miniatureAirport` | `miniatureAirport` | airport drawn in the script; the approved `obj_aeroplane` | `eeda1e90eb99e55d…` | `PoopMachine/Art/Covers/cover_miniatureAirport.jpg` | 84,273 |
| `airport_bg` | `miniatureAirport` | drawn entirely in the script | `f3e30bfea992a63c…` | `PoopMachine/Art/Scenes/airport_bg.jpg` | 29,309 |
| `airport_gate` | `miniatureAirport` | drawn entirely in the script on flat mint | `956507a188490486…` | `PoopMachine/Art/Sprites/airport_gate.png` | 75,130 |
| `airport_runway` | `miniatureAirport` | runway drawn in the script; the approved `obj_aeroplane` | `0cd82db94c0f5517…` | `PoopMachine/Art/Sprites/airport_runway.png` | 232,151 |
| `airport_belt` | `miniatureAirport` | drawn entirely in the script on flat mint | `be2006060aa16181…` | `PoopMachine/Art/Sprites/airport_belt.png` | 53,145 |
| `airport_go` | `miniatureAirport` | the approved `obj_aeroplane`, tilted up, on flat mint | `f73e92f44753b489…` | `PoopMachine/Art/Sprites/airport_go.png` | 309,652 |
| `airport_landing` | `miniatureAirport` | the approved `obj_aeroplane`, tilted down, on flat mint | `ee079fa63fe70f0a…` | `PoopMachine/Art/Sprites/airport_landing.png` | 303,580 |
| `airport_wave` | `miniatureAirport` | drawn entirely in the script on flat mint | `215327a8243ed20d…` | `PoopMachine/Art/Sprites/airport_wave.png` | 92,194 |
| `obj_suitcase` | `miniatureAirport` | drawn entirely in the script on flat mint | `8e03c0c287da1796…` | `PoopMachine/Art/Objects/obj_suitcase.png` | 54,491 |
| `obj_backpack` | `miniatureAirport` | drawn entirely in the script on flat mint | `45de39ffec7f2ba3…` | `PoopMachine/Art/Objects/obj_backpack.png` | 85,102 |
| `obj_ticket` | `miniatureAirport` | drawn entirely in the script on flat mint | `45f0c95333d8a9bd…` | `PoopMachine/Art/Objects/obj_ticket.png` | 81,711 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
