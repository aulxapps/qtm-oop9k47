# Artwork batch22: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch22.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_myLittleDragon` | `myLittleDragon` | drawn in the script (den, rug, open toy box, ball, heart) plus the approved cut-out obj_apple; the dragon is left out | `757ba01913a96f4e…` | `PoopMachine/Art/Covers/cover_myLittleDragon.jpg` | 55,779 |
| `dragon_bg` | `myLittleDragon` | drawn entirely in the script (wall, round window, plain rug, plain floor) | `3102d809e02949f3…` | `PoopMachine/Art/Scenes/dragon_bg.jpg` | 26,423 |
| `cover_littleSupermarket` | `littleSupermarket` | drawn in the script (awning, counter, basket of fruit and bread) plus the approved Panda pose panda_wave | `499d0cc8aba54742…` | `PoopMachine/Art/Covers/cover_littleSupermarket.jpg` | 73,903 |
| `market_bg` | `littleSupermarket` | drawn entirely in the script (cream wall, empty shelf unit, mint floor) | `627e26d14ed8f435…` | `PoopMachine/Art/Scenes/market_bg.jpg` | 43,375 |
| `dragon_box` | `myLittleDragon` | drawn entirely in the script (1024×1024 source: the pipeline needs 1024) | `0ab520cefd6da896…` | `PoopMachine/Art/Sprites/dragon_box.png` | 75,342 |
| `dragon_moon` | `myLittleDragon` | drawn entirely in the script (1024×1024 source: the pipeline needs 1024) | `9a3ce23a4d9f0f09…` | `PoopMachine/Art/Sprites/dragon_moon.png` | 89,441 |
| `obj_block` | `myLittleDragon` | drawn entirely in the script | `d8b9a43a8e52d2ed…` | `PoopMachine/Art/Objects/obj_block.png` | 43,118 |
| `market_basket` | `littleSupermarket` | drawn entirely in the script (1024×1024 source: the pipeline needs 1024) | `8a143161c1636997…` | `PoopMachine/Art/Sprites/market_basket.png` | 102,239 |
| `market_till` | `littleSupermarket` | drawn entirely in the script (1024×1024 source: the pipeline needs 1024) | `3b04d1d9da23c2eb…` | `PoopMachine/Art/Sprites/market_till.png` | 76,597 |
| `obj_orange` | `littleSupermarket` | drawn entirely in the script | `bb67fba1e4902846…` | `PoopMachine/Art/Objects/obj_orange.png` | 96,726 |
| `obj_grapes` | `littleSupermarket` | drawn entirely in the script | `6f2e21efc0153f11…` | `PoopMachine/Art/Objects/obj_grapes.png` | 189,048 |
| `obj_bread` | `littleSupermarket` | drawn entirely in the script | `2124f7ee0a8ba50e…` | `PoopMachine/Art/Objects/obj_bread.png` | 72,263 |
| `obj_milk` | `littleSupermarket` | drawn entirely in the script | `e93c5beaa31fdc0f…` | `PoopMachine/Art/Objects/obj_milk.png` | 51,492 |
| `obj_honey` | `littleSupermarket` | drawn entirely in the script | `d6e89e6af43a27f5…` | `PoopMachine/Art/Objects/obj_honey.png` | 125,965 |
| `obj_tomato` | `littleSupermarket` | drawn entirely in the script | `51018848b1262998…` | `PoopMachine/Art/Objects/obj_tomato.png` | 141,987 |
| `obj_corn` | `littleSupermarket` | drawn entirely in the script | `4827311da73a9ef0…` | `PoopMachine/Art/Objects/obj_corn.png` | 159,063 |
| `obj_cheese` | `littleSupermarket` | drawn entirely in the script | `b3031fa877e22235…` | `PoopMachine/Art/Objects/obj_cheese.png` | 64,042 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
