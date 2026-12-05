# Artwork batch38: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch38.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `robot_bg` | `buildARobot` | drawn entirely in the script (pegboard with tool outlines and a window in the top third, plain workbench, plain drawers strip) | `f794b8465845095c…` | `PoopMachine/Art/Scenes/robot_bg.jpg` | 27,759 |
| `workshop_bg` | `robotWorkshop` | drawn entirely in the script (shelves of spare-part boxes and a round window in the top third, plain floor, plain strip) | `8ff6350acaf4edbc…` | `PoopMachine/Art/Scenes/workshop_bg.jpg` | 33,354 |
| `obj_antenna` | `buildARobot` | drawn entirely in the script | `a775dbac53b1ccf7…` | `PoopMachine/Art/Objects/obj_antenna.png` | 46,314 |
| `obj_wheels` | `buildARobot` | drawn entirely in the script | `8a45782b03b110e7…` | `PoopMachine/Art/Objects/obj_wheels.png` | 112,116 |
| `robot_blueprint` | `buildARobot` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `54639c636ad0eb04…` | `PoopMachine/Art/Sprites/robot_blueprint.png` | 48,279 |
| `robot_button` | `buildARobot` | drawn entirely in the script (the same power button as workshop_button) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `26066cfc62d27878…` | `PoopMachine/Art/Sprites/robot_button.png` | 132,006 |
| `robot_spanner` | `buildARobot` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `63ebc1c959b20fa7…` | `PoopMachine/Art/Sprites/robot_spanner.png` | 92,199 |
| `obj_bulb` | `robotWorkshop` | drawn entirely in the script | `6002d11c2364a2e6…` | `PoopMachine/Art/Objects/obj_bulb.png` | 86,462 |
| `obj_oilcan` | `robotWorkshop` | drawn entirely in the script | `c34cc800fd210055…` | `PoopMachine/Art/Objects/obj_oilcan.png` | 88,397 |
| `obj_spring` | `robotWorkshop` | drawn entirely in the script (the spring drawing of batch 35) | `fcb47a924c17bf5c…` | `PoopMachine/Art/Objects/obj_spring.png` | 116,486 |
| `obj_wheel` | `robotWorkshop` | drawn entirely in the script | `c8397c4483067451…` | `PoopMachine/Art/Objects/obj_wheel.png` | 107,924 |
| `workshop_button` | `robotWorkshop` | drawn entirely in the script (the same power button as robot_button) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `26066cfc62d27878…` | `PoopMachine/Art/Sprites/workshop_button.png` | 132,006 |
| `workshop_cloth` | `robotWorkshop` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `e07fe7b18d1af381…` | `PoopMachine/Art/Sprites/workshop_cloth.png` | 71,952 |
| `workshop_music` | `robotWorkshop` | drawn entirely in the script (the music-note drawing of batch 37) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `b2fd9b880c3bc8e4…` | `PoopMachine/Art/Sprites/workshop_music.png` | 86,862 |
| `workshop_screwdriver` | `robotWorkshop` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `bd6bdfbaa7b622d6…` | `PoopMachine/Art/Sprites/workshop_screwdriver.png` | 60,044 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
