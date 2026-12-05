# Artwork batch25: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch25.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `pirate_bg` | `pirateIsland` | drawn entirely in the script (pale sky, two clouds, far islands, gentle waves at the horizon, plain sea, plain sand strip) | `bf9e5533f028468b…` | `PoopMachine/Art/Scenes/pirate_bg.jpg` | 25,244 |
| `pirate_ship` | `pirateIsland` | drawn entirely in the script | `25c1c5d661b44a35…` | `PoopMachine/Art/Sprites/pirate_ship.png` | 102,470 |
| `pirate_island` | `pirateIsland` | drawn entirely in the script | `d24884577c1fb314…` | `PoopMachine/Art/Sprites/pirate_island.png` | 136,588 |
| `pirate_chest` | `pirateIsland` | drawn entirely in the script | `71d42b5138e391eb…` | `PoopMachine/Art/Sprites/pirate_chest.png` | 75,431 |
| `pirate_wind` | `pirateIsland` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `1d41edb6eeb7678f…` | `PoopMachine/Art/Sprites/pirate_wind.png` | 55,388 |
| `pirate_oar` | `pirateIsland` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `75b16334ff7c7552…` | `PoopMachine/Art/Sprites/pirate_oar.png` | 158,236 |
| `pirate_digging` | `pirateIsland` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) (the same spade-lifting-sand drawing as beach_digging, compose_art_batch20.digging_L) | `c46af5da3b92ba86…` | `PoopMachine/Art/Sprites/pirate_digging.png` | 141,306 |
| `pirate_cheer` | `pirateIsland` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `64f272e7318a428f…` | `PoopMachine/Art/Sprites/pirate_cheer.png` | 134,747 |
| `obj_map` | `pirateIsland` | drawn entirely in the script | `0321278bfeb57634…` | `PoopMachine/Art/Objects/obj_map.png` | 54,245 |
| `obj_telescope` | `pirateIsland` | drawn entirely in the script | `be823745e9cd4294…` | `PoopMachine/Art/Objects/obj_telescope.png` | 103,247 |
| `obj_gem` | `pirateIsland` | drawn entirely in the script | `b3a16a2ede58a2b2…` | `PoopMachine/Art/Objects/obj_gem.png` | 49,064 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
