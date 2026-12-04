# Artwork batch5: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch5.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `numcon_digger` | `numberConstruction` | drawn entirely in the script on flat mint (the digger of the batch 3 cover) | `1821e5ea6140b3f1…` | `PoopMachine/Art/Sprites/numcon_digger.png` | 68,144 |
| `numcon_block` | `numberConstruction` | drawn entirely in the script on flat mint | `989a79f5922eb3fa…` | `PoopMachine/Art/Sprites/numcon_block.png` | 40,723 |
| `weather_sunny` | `weatherScientist` | drawn entirely in the script as a framed picture on flat mint | `0cc1c0081fb12d44…` | `PoopMachine/Art/Sprites/weather_sunny.png` | 171,369 |
| `weather_rainy` | `weatherScientist` | drawn entirely in the script as a framed picture on flat mint | `4a7ac1a2a9726a27…` | `PoopMachine/Art/Sprites/weather_rainy.png` | 162,801 |
| `weather_snowy` | `weatherScientist` | drawn entirely in the script as a framed picture on flat mint | `ea4d1e149a1bd51d…` | `PoopMachine/Art/Sprites/weather_snowy.png` | 103,964 |
| `weather_windy` | `weatherScientist` | drawn entirely in the script as a framed picture on flat mint | `b8f8233f8e900df0…` | `PoopMachine/Art/Sprites/weather_windy.png` | 163,245 |
| `obj_sunhat` | `weatherScientist` | drawn entirely in the script on flat mint | `bc7b19e70d7483b5…` | `PoopMachine/Art/Objects/obj_sunhat.png` | 82,636 |
| `obj_umbrella` | `weatherScientist` | drawn entirely in the script on flat mint (the umbrella of the batch 3 cover) | `a694e3b2bdfc0835…` | `PoopMachine/Art/Objects/obj_umbrella.png` | 73,625 |
| `obj_mittens` | `weatherScientist` | drawn entirely in the script on flat mint | `ca070af87f3859e8…` | `PoopMachine/Art/Objects/obj_mittens.png` | 77,797 |
| `obj_kite` | `weatherScientist` | drawn entirely in the script on flat mint (the kite of the batch 3 cover) | `64c442db02dbb58c…` | `PoopMachine/Art/Objects/obj_kite.png` | 17,681 |
| `recycling_paper` | `recyclingCentre` | drawn entirely in the script on flat mint (a bin of the batch 3 cover) | `f2ec53ec43347abe…` | `PoopMachine/Art/Sprites/recycling_paper.png` | 63,933 |
| `recycling_bottles` | `recyclingCentre` | drawn entirely in the script on flat mint | `9090efb0f1571848…` | `PoopMachine/Art/Sprites/recycling_bottles.png` | 71,905 |
| `recycling_food` | `recyclingCentre` | drawn entirely in the script on flat mint | `a05b850c66fd3537…` | `PoopMachine/Art/Sprites/recycling_food.png` | 91,624 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
