# Artwork batch39: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch39.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `paint_bg` | `paintStudio` | drawn entirely in the script (big window and shelves of paint jars in the top third, two tidy splashes, plain floor, plain strip) | `ef699a49b439bba8…` | `PoopMachine/Art/Scenes/paint_bg.jpg` | 33,025 |
| `toyshop_bg` | `toyWorkshop` | drawn entirely in the script (shelves of finished toys and a round window in the top third, plain floor, plain strip) | `ce39e65f26b22b7e…` | `PoopMachine/Art/Scenes/toyshop_bg.jpg` | 34,069 |
| `paint_flower` | `paintStudio` | drawn entirely in the script (on the shared easel; reference art/handoff/reference_easel.png) | `fdb69c55945e634f…` | `PoopMachine/Art/Sprites/paint_flower.png` | 79,348 |
| `obj_pinkpaint` | `paintStudio` | drawn entirely in the script | `4e21a6d11d558401…` | `PoopMachine/Art/Objects/obj_pinkpaint.png` | 42,916 |
| `obj_yellowpaint` | `paintStudio` | drawn entirely in the script | `d7d77da38cbe7a38…` | `PoopMachine/Art/Objects/obj_yellowpaint.png` | 45,282 |
| `obj_bluepaint` | `paintStudio` | drawn entirely in the script | `f77e62676aa5195a…` | `PoopMachine/Art/Objects/obj_bluepaint.png` | 43,127 |
| `obj_greenpaint` | `paintStudio` | drawn entirely in the script | `515b2f9f5878ed8d…` | `PoopMachine/Art/Objects/obj_greenpaint.png` | 55,820 |
| `obj_glitter` | `paintStudio` | drawn entirely in the script | `34c813b72b807e67…` | `PoopMachine/Art/Objects/obj_glitter.png` | 54,316 |
| `obj_frame` | `paintStudio` | drawn entirely in the script | `6b1522c6e81e0cdd…` | `PoopMachine/Art/Objects/obj_frame.png` | 40,504 |
| `paint_brush` | `paintStudio` | drawn entirely in the script (the same brush as toyshop_brush) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `2aebab44566e3896…` | `PoopMachine/Art/Sprites/paint_brush.png` | 44,612 |
| `paint_pencil` | `paintStudio` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `2322353f9420b7ee…` | `PoopMachine/Art/Sprites/paint_pencil.png` | 92,701 |
| `paint_wand` | `paintStudio` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `8268e3d2d9797c6e…` | `PoopMachine/Art/Sprites/paint_wand.png` | 59,858 |
| `toyshop_car` | `toyWorkshop` | drawn entirely in the script (on the shared bench; reference art/handoff/reference_bench.png) | `b144ee0217744575…` | `PoopMachine/Art/Sprites/toyshop_car.png` | 58,737 |
| `toyshop_boat` | `toyWorkshop` | drawn entirely in the script (on the shared bench) | `bb821bae71a1ce43…` | `PoopMachine/Art/Sprites/toyshop_boat.png` | 55,501 |
| `toyshop_brush` | `toyWorkshop` | drawn entirely in the script (the same brush as paint_brush) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `2aebab44566e3896…` | `PoopMachine/Art/Sprites/toyshop_brush.png` | 44,612 |
| `toyshop_fluff` | `toyWorkshop` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `e2853b6b8aa372f3…` | `PoopMachine/Art/Sprites/toyshop_fluff.png` | 55,188 |
| `toyshop_hammer` | `toyWorkshop` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `41b5512ae68cbb88…` | `PoopMachine/Art/Sprites/toyshop_hammer.png` | 120,121 |
| `toyshop_hug` | `toyWorkshop` | drawn entirely in the script (the hug drawing of batch 35) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `8a9240cbd1c5185e…` | `PoopMachine/Art/Sprites/toyshop_hug.png` | 111,075 |
| `toyshop_sandpaper` | `toyWorkshop` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `0c5bb4dc5614ea59…` | `PoopMachine/Art/Sprites/toyshop_sandpaper.png` | 43,330 |
| `obj_buttons` | `toyWorkshop` | drawn entirely in the script | `6473473fe1eb2243…` | `PoopMachine/Art/Objects/obj_buttons.png` | 97,000 |
| `obj_ribbon` | `toyWorkshop` | drawn entirely in the script | `35cd8288b0afa94a…` | `PoopMachine/Art/Objects/obj_ribbon.png` | 86,072 |
| `obj_sail` | `toyWorkshop` | drawn entirely in the script | `0b3dd1ad5c1913b0…` | `PoopMachine/Art/Objects/obj_sail.png` | 32,542 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
