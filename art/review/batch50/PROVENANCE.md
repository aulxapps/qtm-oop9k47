# Artwork batch50: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch50.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `bakery_bowl` | `littleBakery` | drawn entirely in the script | `f0865306046dc0be…` | `PoopMachine/Art/Sprites/bakery_bowl.png` | 36,176 |
| `bakery_bowl_batter` | `littleBakery` | drawn entirely in the script | `c88d57ee990f5206…` | `PoopMachine/Art/Sprites/bakery_bowl_batter.png` | 59,607 |
| `bakery_oven` | `littleBakery` | drawn entirely in the script | `641ac591e1ab5042…` | `PoopMachine/Art/Sprites/bakery_oven.png` | 51,842 |
| `bakery_spoon` | `littleBakery` | drawn entirely in the script | `a96502e5f8c91c5c…` | `PoopMachine/Art/Sprites/bakery_spoon.png` | 49,824 |
| `bakery_treat_biscuit` | `littleBakery` | drawn entirely in the script | `4d19bd4060787298…` | `PoopMachine/Art/Sprites/bakery_treat_biscuit.png` | 66,428 |
| `bakery_treat_bread` | `littleBakery` | drawn entirely in the script | `503972cc5310ac3b…` | `PoopMachine/Art/Sprites/bakery_treat_bread.png` | 54,255 |
| `bakery_treat_cake` | `littleBakery` | drawn entirely in the script | `b88af3816b573ed0…` | `PoopMachine/Art/Sprites/bakery_treat_cake.png` | 56,120 |
| `bakery_treat_cupcake` | `littleBakery` | drawn entirely in the script | `ff7ee167aeebb5ac…` | `PoopMachine/Art/Sprites/bakery_treat_cupcake.png` | 34,731 |
| `obj_flour` | `littleBakery` | drawn entirely in the script | `d473b1b77e81ab45…` | `PoopMachine/Art/Objects/obj_flour.png` | 40,323 |
| `obj_icing` | `littleBakery` | drawn entirely in the script | `586328bafd527e59…` | `PoopMachine/Art/Objects/obj_icing.png` | 70,267 |
| `obj_sugar` | `littleBakery` | drawn entirely in the script | `ed801c68f42834c6…` | `PoopMachine/Art/Objects/obj_sugar.png` | 50,011 |
| `obj_sprinkles` | `littleBakery` | drawn entirely in the script | `ea275d47f5fa5f97…` | `PoopMachine/Art/Objects/obj_sprinkles.png` | 66,812 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
