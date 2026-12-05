# Artwork batch48: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch48.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `obj_circle` | `first500Words` | drawn entirely in the script (one bold shape) | `db57661df63f6c44…` | `PoopMachine/Art/Objects/obj_circle.png` | 65,239 |
| `obj_square` | `first500Words` | drawn entirely in the script (one bold shape) | `29b024bbc0868658…` | `PoopMachine/Art/Objects/obj_square.png` | 25,474 |
| `obj_triangle` | `first500Words` | drawn entirely in the script (one bold shape) | `6080969d6a4f9100…` | `PoopMachine/Art/Objects/obj_triangle.png` | 70,277 |
| `obj_rectangle` | `first500Words` | drawn entirely in the script (one bold shape) | `fa2e9845d420a783…` | `PoopMachine/Art/Objects/obj_rectangle.png` | 24,419 |
| `obj_oval` | `first500Words` | drawn entirely in the script (one bold shape) | `0625795fa06d7bef…` | `PoopMachine/Art/Objects/obj_oval.png` | 54,575 |
| `obj_heart` | `first500Words` | drawn entirely in the script (one bold shape) | `5a095275aa69643d…` | `PoopMachine/Art/Objects/obj_heart.png` | 68,124 |
| `obj_diamond` | `first500Words` | drawn entirely in the script (one bold shape) | `190b870fa74fe24e…` | `PoopMachine/Art/Objects/obj_diamond.png` | 83,537 |
| `obj_crescent` | `first500Words` | drawn entirely in the script (one bold shape) | `7fd029ce107c8765…` | `PoopMachine/Art/Objects/obj_crescent.png` | 66,524 |
| `obj_cross` | `first500Words` | drawn entirely in the script (one bold shape) | `d97f8f2824b8e28e…` | `PoopMachine/Art/Objects/obj_cross.png` | 69,379 |
| `obj_arrow` | `first500Words` | drawn entirely in the script (one bold shape) | `7ddb1284a6a8741a…` | `PoopMachine/Art/Objects/obj_arrow.png` | 37,725 |
| `obj_hexagon` | `first500Words` | drawn entirely in the script (one bold shape) | `2763fd85fc0ce7c7…` | `PoopMachine/Art/Objects/obj_hexagon.png` | 73,947 |
| `obj_pentagon` | `first500Words` | drawn entirely in the script (one bold shape) | `24c999a3e29eba16…` | `PoopMachine/Art/Objects/obj_pentagon.png` | 59,978 |
| `obj_cube` | `first500Words` | drawn entirely in the script (one bold shape) | `e00d771729700f92…` | `PoopMachine/Art/Objects/obj_cube.png` | 20,822 |
| `obj_cone` | `first500Words` | drawn entirely in the script (one bold shape) | `a59606abcf93e72a…` | `PoopMachine/Art/Objects/obj_cone.png` | 48,962 |
| `obj_sphere` | `first500Words` | drawn entirely in the script (one bold shape) | `fe65b41eca0cc4c6…` | `PoopMachine/Art/Objects/obj_sphere.png` | 84,922 |
| `obj_cylinder` | `first500Words` | drawn entirely in the script (one bold shape) | `c84e02a19f239a7b…` | `PoopMachine/Art/Objects/obj_cylinder.png` | 37,443 |
| `obj_pyramid` | `first500Words` | drawn entirely in the script (one bold shape) | `c0a794de9a89766d…` | `PoopMachine/Art/Objects/obj_pyramid.png` | 37,194 |
| `obj_spiral` | `first500Words` | drawn entirely in the script (one bold shape) | `88f17ca4a091d5a2…` | `PoopMachine/Art/Objects/obj_spiral.png` | 93,982 |
| `obj_zigzag` | `first500Words` | drawn entirely in the script (one bold shape) | `aa05121ea33c7e78…` | `PoopMachine/Art/Objects/obj_zigzag.png` | 95,108 |
| `obj_dot` | `first500Words` | drawn entirely in the script (one bold shape) | `af2ad7452421acec…` | `PoopMachine/Art/Objects/obj_dot.png` | 55,187 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
