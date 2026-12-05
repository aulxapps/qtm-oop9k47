# Artwork batch36: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch36.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `farm_bg` | `happyFarm` | drawn entirely in the script (sky, soft coral barn, fence and rolling fields in the top third, plain grassy floor, plain strip) | `a2284fa113207449…` | `PoopMachine/Art/Scenes/farm_bg.jpg` | 32,204 |
| `farm_field` | `happyFarm` | drawn entirely in the script | `a8c4670145f2c95e…` | `PoopMachine/Art/Sprites/farm_field.png` | 76,705 |
| `farm_milking` | `happyFarm` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `9591f32857c2a941…` | `PoopMachine/Art/Sprites/farm_milking.png` | 64,825 |
| `farm_hand` | `happyFarm` | drawn entirely in the script (the open-hand drawing of batch 20, tilted) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `bb0720dcd3ad1275…` | `PoopMachine/Art/Sprites/farm_hand.png` | 145,726 |
| `farm_nest` | `happyFarm` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `a85cff25ba1fcd16…` | `PoopMachine/Art/Sprites/farm_nest.png` | 59,514 |
| `farm_can` | `happyFarm` | drawn entirely in the script (reuses the watering-can drawing of batch 27) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `68d67bf4108d01ec…` | `PoopMachine/Art/Sprites/farm_can.png` | 93,750 |
| `farm_sun` | `happyFarm` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `8e5f0646c5c00fac…` | `PoopMachine/Art/Sprites/farm_sun.png` | 148,616 |
| `obj_hay` | `happyFarm` | drawn entirely in the script | `493591093f47053d…` | `PoopMachine/Art/Objects/obj_hay.png` | 44,622 |
| `obj_basket` | `happyFarm` | drawn entirely in the script | `871741f43c6c7938…` | `PoopMachine/Art/Objects/obj_basket.png` | 80,745 |
| `obj_seeds` | `happyFarm` | drawn entirely in the script | `dc60bdb784944153…` | `PoopMachine/Art/Objects/obj_seeds.png` | 60,559 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
