# Artwork batch32: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch32.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_spaceStation` | `spaceStation` | drawn entirely in the script (a toy rocket flying towards the station, the moon behind, soft lilac space) | `85c37f47fb2196da…` | `PoopMachine/Art/Covers/cover_spaceStation.jpg` | 41,722 |
| `station_bg` | `spaceStation` | drawn entirely in the script (soft lilac space, stars, a ringed planet in the top third, plain floor, plain strip) | `6eddcdf07bab55f7…` | `PoopMachine/Art/Scenes/station_bg.jpg` | 23,671 |
| `station_rocket` | `spaceStation` | drawn entirely in the script | `ee604ead5a119214…` | `PoopMachine/Art/Sprites/station_rocket.png` | 92,121 |
| `station_orbit` | `spaceStation` | drawn entirely in the script | `bdd6d06bd658c9e2…` | `PoopMachine/Art/Sprites/station_orbit.png` | 80,754 |
| `station_moon` | `spaceStation` | drawn entirely in the script | `5f523caf2f91186a…` | `PoopMachine/Art/Sprites/station_moon.png` | 84,738 |
| `station_countdown` | `spaceStation` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `77199f699300bc37…` | `PoopMachine/Art/Sprites/station_countdown.png` | 55,516 |
| `station_launch` | `spaceStation` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `c9e01303734f4db6…` | `PoopMachine/Art/Sprites/station_launch.png` | 89,230 |
| `station_dock` | `spaceStation` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `e8aaebe1b301a173…` | `PoopMachine/Art/Sprites/station_dock.png` | 102,919 |
| `station_float` | `spaceStation` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `5ac2bd80fd5db039…` | `PoopMachine/Art/Sprites/station_float.png` | 97,340 |
| `station_hop` | `spaceStation` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `edf530571207fd6b…` | `PoopMachine/Art/Sprites/station_hop.png` | 60,539 |
| `obj_spacehelmet` | `spaceStation` | drawn entirely in the script | `f2f290d1cffb8b8f…` | `PoopMachine/Art/Objects/obj_spacehelmet.png` | 81,572 |
| `obj_battery` | `spaceStation` | drawn entirely in the script | `68fea922cd6be8dd…` | `PoopMachine/Art/Objects/obj_battery.png` | 48,851 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
