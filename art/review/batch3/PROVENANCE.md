# Artwork batch3: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch3.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_numberConstruction` | `numberConstruction` | drawn entirely in the script (digger, three blocks, fence, sand) | `8a14958270ee5cd7…` | `PoopMachine/Art/Covers/cover_numberConstruction.jpg` | 51,089 |
| `numcon_bg` | `numberConstruction` | drawn entirely in the script (sky, fence, level sandy strip, sand) | `da2ccaab1a98823f…` | `PoopMachine/Art/Scenes/numcon_bg.jpg` | 37,073 |
| `cover_weatherScientist` | `weatherScientist` | drawn entirely in the script (sun behind a cloud, weather station, umbrella, kite) | `bd055f4f16ff4f20…` | `PoopMachine/Art/Covers/cover_weatherScientist.jpg` | 55,785 |
| `weather_bg` | `weatherScientist` | drawn entirely in the script (round window, cushion, wooden shelf) | `85b3ca1000a2f396…` | `PoopMachine/Art/Scenes/weather_bg.jpg` | 54,987 |
| `cover_recyclingCentre` | `recyclingCentre` | drawn entirely in the script (three smiling bins, newspaper, bottle, apple core) | `271a579cabb46cad…` | `PoopMachine/Art/Covers/cover_recyclingCentre.jpg` | 58,995 |
| `recycling_bg` | `recyclingCentre` | drawn entirely in the script (yard, truck, sorting table, paving) | `936778ff1ad10aa6…` | `PoopMachine/Art/Scenes/recycling_bg.jpg` | 49,055 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
