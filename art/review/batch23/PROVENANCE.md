# Artwork batch23: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch23.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_snowWonderland` | `snowWonderland` | drawn entirely in the script (snowman with a carrot nose, sledge, snowy trees, falling snow) | `063d8e8ae5dacf17…` | `PoopMachine/Art/Covers/cover_snowWonderland.jpg` | 39,658 |
| `snow_bg` | `snowWonderland` | drawn entirely in the script (pale sky, far hills, rounded snowy trees, plain snowfield, plain strip) | `266f4fb253a8320c…` | `PoopMachine/Art/Scenes/snow_bg.jpg` | 21,852 |
| `snow_snowman` | `snowWonderland` | drawn entirely in the script | `01e586e043eecf8e…` | `PoopMachine/Art/Sprites/snow_snowman.png` | 65,082 |
| `snow_sledge` | `snowWonderland` | drawn entirely in the script | `9323e538fa241120…` | `PoopMachine/Art/Sprites/snow_sledge.png` | 92,409 |
| `snow_igloo` | `snowWonderland` | drawn entirely in the script | `89129ce2455f72dc…` | `PoopMachine/Art/Sprites/snow_igloo.png` | 73,274 |
| `snow_snowball` | `snowWonderland` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `3cb25ac05179936b…` | `PoopMachine/Art/Sprites/snow_snowball.png` | 92,287 |
| `snow_cloud` | `snowWonderland` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `fb4085202baadbf3…` | `PoopMachine/Art/Sprites/snow_cloud.png` | 74,819 |
| `snow_push` | `snowWonderland` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `37131dccf9bc5760…` | `PoopMachine/Art/Sprites/snow_push.png` | 95,105 |
| `snow_block` | `snowWonderland` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `39026f723e8ec8ec…` | `PoopMachine/Art/Sprites/snow_block.png` | 28,648 |
| `obj_hat` | `snowWonderland` | drawn entirely in the script | `35b9066d9c9e8c86…` | `PoopMachine/Art/Objects/obj_hat.png` | 85,815 |
| `obj_scarf` | `snowWonderland` | drawn entirely in the script | `d115fccb29df9258…` | `PoopMachine/Art/Objects/obj_scarf.png` | 75,494 |
| `obj_lantern` | `snowWonderland` | drawn entirely in the script | `e6be870fde6c1f91…` | `PoopMachine/Art/Objects/obj_lantern.png` | 55,135 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
