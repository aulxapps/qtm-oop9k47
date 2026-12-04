# Artwork batch9: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch9.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_shapeFactory` | `shapeFactory` | drawn entirely in the script (two gears, belt, five shapes) | `4f5e39c988f5c2c2…` | `PoopMachine/Art/Covers/cover_shapeFactory.jpg` | 54,338 |
| `factory_bg` | `shapeFactory` | drawn entirely in the script (pale wall, two gears, plain floor) | `e4c60c67340180c9…` | `PoopMachine/Art/Scenes/factory_bg.jpg` | 23,644 |
| `obj_shape_circle` | `shapeFactory` | drawn entirely in the script | `ba36691be8358ff2…` | `PoopMachine/Art/Objects/obj_shape_circle.png` | 123,217 |
| `obj_shape_square` | `shapeFactory` | drawn entirely in the script | `d8d81adcaf3bc14e…` | `PoopMachine/Art/Objects/obj_shape_square.png` | 43,169 |
| `obj_shape_triangle` | `shapeFactory` | drawn entirely in the script | `b862e428f6ddab42…` | `PoopMachine/Art/Objects/obj_shape_triangle.png` | 60,807 |
| `obj_shape_rectangle` | `shapeFactory` | drawn entirely in the script | `8b18d200432ecf16…` | `PoopMachine/Art/Objects/obj_shape_rectangle.png` | 31,854 |
| `obj_shape_star` | `shapeFactory` | drawn entirely in the script | `8adc4d2125f07f3a…` | `PoopMachine/Art/Objects/obj_shape_star.png` | 85,386 |
| `obj_shape_heart` | `shapeFactory` | drawn entirely in the script | `00803e7fa49da85c…` | `PoopMachine/Art/Objects/obj_shape_heart.png` | 121,778 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
