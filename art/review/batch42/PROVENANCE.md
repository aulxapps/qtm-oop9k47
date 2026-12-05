# Artwork batch42: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch42.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `road_bg` | `roadSafetyTown` | drawn entirely in the script (little shops and sky in the top band, plain footpath, softly paved strip) | `96ec786973a64465…` | `PoopMachine/Art/Scenes/road_bg.jpg` | 38,618 |
| `road_greenlight` | `roadSafetyTown` | drawn entirely in the script (the same light as art/handoff/reference_pedlight.png) | `189439a6f15a9b18…` | `PoopMachine/Art/Sprites/road_greenlight.png` | 62,101 |
| `road_zebra` | `roadSafetyTown` | drawn entirely in the script | `726f572c09dcd575…` | `PoopMachine/Art/Sprites/road_zebra.png` | 19,842 |
| `road_road` | `roadSafetyTown` | drawn entirely in the script | `9b397439dd93445a…` | `PoopMachine/Art/Sprites/road_road.png` | 74,479 |
| `road_helmet` | `roadSafetyTown` | drawn entirely in the script | `9fbadfe5f8c88012…` | `PoopMachine/Art/Sprites/road_helmet.png` | 97,991 |
| `road_seatbelt` | `roadSafetyTown` | drawn entirely in the script | `2c0d9508cfa031d3…` | `PoopMachine/Art/Sprites/road_seatbelt.png` | 69,866 |
| `road_cap` | `roadSafetyTown` | drawn entirely in the script | `eece44c391f11e12…` | `PoopMachine/Art/Sprites/road_cap.png` | 39,129 |
| `road_bright` | `roadSafetyTown` | drawn entirely in the script | `7cd826939a1a07ae…` | `PoopMachine/Art/Sprites/road_bright.png` | 64,946 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
