# Artwork batch17: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch17.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_musicalWaterPark` | `musicalWaterPark` | drawn entirely in the script (fountain with five jets, notes, potted palms, ball, float ring; the duck is left out) | `10f4f044ee80fbe8…` | `PoopMachine/Art/Covers/cover_musicalWaterPark.jpg` | 73,066 |
| `waterpark_bg` | `musicalWaterPark` | drawn entirely in the script (sky, low wall, potted palms, plain tiled floor, one row of tiles, plain path) | `197fc91d4d5106dd…` | `PoopMachine/Art/Scenes/waterpark_bg.jpg` | 38,459 |
| `waterpark_fountain` | `musicalWaterPark` | drawn entirely in the script | `8a9634a549088b94…` | `PoopMachine/Art/Sprites/waterpark_fountain.png` | 83,879 |
| `waterpark_slide` | `musicalWaterPark` | drawn entirely in the script | `480715efdb48f351…` | `PoopMachine/Art/Sprites/waterpark_slide.png` | 129,216 |
| `waterpark_pool` | `musicalWaterPark` | drawn entirely in the script | `017f4aa9f81ed77e…` | `PoopMachine/Art/Sprites/waterpark_pool.png` | 140,372 |
| `waterpark_drop` | `musicalWaterPark` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `67272492b2ec2cb4…` | `PoopMachine/Art/Sprites/waterpark_drop.png` | 82,424 |
| `waterpark_go` | `musicalWaterPark` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `465756239462aaec…` | `PoopMachine/Art/Sprites/waterpark_go.png` | 201,740 |
| `waterpark_jet` | `musicalWaterPark` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `6926b718650ded86…` | `PoopMachine/Art/Sprites/waterpark_jet.png` | 66,120 |
| `obj_ball` | `musicalWaterPark` | drawn entirely in the script | `d5423aa8e2831780…` | `PoopMachine/Art/Objects/obj_ball.png` | 126,224 |
| `obj_floatring` | `musicalWaterPark` | drawn entirely in the script | `42f45351464222f4…` | `PoopMachine/Art/Objects/obj_floatring.png` | 187,023 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
