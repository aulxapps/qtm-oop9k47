# Artwork batch51: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch51.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `icecream_bell` | `iceCreamFactory` | drawn entirely in the script | `d1c5eb4a5ac17ed7…` | `PoopMachine/Art/Sprites/icecream_bell.png` | 54,702 |
| `icecream_churn` | `iceCreamFactory` | drawn entirely in the script | `6d11a84376343523…` | `PoopMachine/Art/Sprites/icecream_churn.png` | 50,923 |
| `icecream_cone` | `iceCreamFactory` | drawn entirely in the script | `16e6c8dfcd8e67b5…` | `PoopMachine/Art/Sprites/icecream_cone.png` | 86,391 |
| `icecream_freezer` | `iceCreamFactory` | drawn entirely in the script | `e39e702eb6214027…` | `PoopMachine/Art/Sprites/icecream_freezer.png` | 50,044 |
| `icecream_jug` | `iceCreamFactory` | drawn entirely in the script | `f62cb2b9aae5da00…` | `PoopMachine/Art/Sprites/icecream_jug.png` | 47,480 |
| `icecream_lolly` | `iceCreamFactory` | drawn entirely in the script | `01f6e9d53ac39066…` | `PoopMachine/Art/Sprites/icecream_lolly.png` | 59,572 |
| `icecream_sundae` | `iceCreamFactory` | drawn entirely in the script | `3d8dd5a8f3accce8…` | `PoopMachine/Art/Sprites/icecream_sundae.png` | 41,092 |
| `obj_vanilla` | `iceCreamFactory` | drawn entirely in the script | `5c81c064fb91ae90…` | `PoopMachine/Art/Objects/obj_vanilla.png` | 45,172 |
| `obj_wafer` | `iceCreamFactory` | drawn entirely in the script | `fc8a0767dd4c18e2…` | `PoopMachine/Art/Objects/obj_wafer.png` | 78,654 |
| `construction_house` | `constructionParadise` | drawn entirely in the script | `c19b5cd765e23d1e…` | `PoopMachine/Art/Sprites/construction_house.png` | 95,318 |
| `construction_tower` | `constructionParadise` | drawn entirely in the script | `10f9a08ba5eddd07…` | `PoopMachine/Art/Sprites/construction_tower.png` | 58,899 |
| `construction_bridge` | `constructionParadise` | drawn entirely in the script | `485611977a01ad53…` | `PoopMachine/Art/Sprites/construction_bridge.png` | 55,949 |
| `construction_crane` | `constructionParadise` | drawn entirely in the script | `b319ffb654b5d662…` | `PoopMachine/Art/Sprites/construction_crane.png` | 69,960 |
| `construction_brush` | `constructionParadise` | drawn entirely in the script | `80cb9251bb903de7…` | `PoopMachine/Art/Sprites/construction_brush.png` | 45,306 |
| `construction_digger` | `constructionParadise` | drawn entirely in the script | `70c7ca0ef32fbd6c…` | `PoopMachine/Art/Sprites/construction_digger.png` | 55,213 |
| `construction_hammer` | `constructionParadise` | drawn entirely in the script | `27771ba8ae6aa629…` | `PoopMachine/Art/Sprites/construction_hammer.png` | 39,459 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
