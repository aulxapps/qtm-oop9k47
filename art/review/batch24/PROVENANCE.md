# Artwork batch24: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch24.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_interactiveDollhouse` | `interactiveDollhouse` | drawn entirely in the script (roofed open-fronted house holding the three room pictures, warm glow) | `0ebf9ace07488f6e…` | `PoopMachine/Art/Covers/cover_interactiveDollhouse.jpg` | 68,326 |
| `dollhouse_bg` | `interactiveDollhouse` | drawn entirely in the script (wallpaper and a shelf of blocks in the top third, plain floor, plain rug strip) | `343e00596462a2cf…` | `PoopMachine/Art/Scenes/dollhouse_bg.jpg` | 27,026 |
| `dollhouse_bedroom` | `interactiveDollhouse` | drawn entirely in the script | `8763037fb936d524…` | `PoopMachine/Art/Sprites/dollhouse_bedroom.png` | 82,432 |
| `dollhouse_kitchen` | `interactiveDollhouse` | drawn entirely in the script | `6299ea5d0fa301ef…` | `PoopMachine/Art/Sprites/dollhouse_kitchen.png` | 77,479 |
| `dollhouse_bathroom` | `interactiveDollhouse` | drawn entirely in the script | `0de10afb08ebbd37…` | `PoopMachine/Art/Sprites/dollhouse_bathroom.png` | 82,984 |
| `dollhouse_lamp` | `interactiveDollhouse` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `86e96837c95e2243…` | `PoopMachine/Art/Sprites/dollhouse_lamp.png` | 54,236 |
| `dollhouse_music` | `interactiveDollhouse` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `62b5e68254e33495…` | `PoopMachine/Art/Sprites/dollhouse_music.png` | 73,327 |
| `dollhouse_pot` | `interactiveDollhouse` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `1fa271e2acef253d…` | `PoopMachine/Art/Sprites/dollhouse_pot.png` | 77,480 |
| `dollhouse_bell` | `interactiveDollhouse` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `a8b6a879dd238f2c…` | `PoopMachine/Art/Sprites/dollhouse_bell.png` | 61,733 |
| `dollhouse_splash` | `interactiveDollhouse` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `9b37f3a22d4f327c…` | `PoopMachine/Art/Sprites/dollhouse_splash.png` | 106,547 |
| `obj_pillow` | `interactiveDollhouse` | drawn entirely in the script | `927022ffa5244123…` | `PoopMachine/Art/Objects/obj_pillow.png` | 63,725 |
| `obj_plate` | `interactiveDollhouse` | drawn entirely in the script | `bc7f3e6c602d6e40…` | `PoopMachine/Art/Objects/obj_plate.png` | 77,381 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
