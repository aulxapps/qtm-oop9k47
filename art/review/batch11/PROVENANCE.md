# Artwork batch11: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch11.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_patternRailway` | `patternRailway` | drawn in the script (engine, three wagons, track, hills) plus the approved cut-outs obj_apple and obj_ant as the loads | `236153edc5eb04b8…` | `PoopMachine/Art/Covers/cover_patternRailway.jpg` | 63,926 |
| `railway_bg` | `patternRailway` | drawn entirely in the script (sky, hills, one level track with its rail top on row 520, plain meadow) | `59157e9d1ad8ec29…` | `PoopMachine/Art/Scenes/railway_bg.jpg` | 33,718 |
| `railway_engine` | `patternRailway` | drawn entirely in the script | `d0544460d69013ff…` | `PoopMachine/Art/Sprites/railway_engine.png` | 153,108 |
| `railway_carriage` | `patternRailway` | drawn entirely in the script | `9abc203fba23d122…` | `PoopMachine/Art/Sprites/railway_carriage.png` | 57,380 |
| `cover_phonicsExpress` | `phonicsExpress` | drawn entirely in the script (engine, three wagons with blank blocks, sound curves; no letters) | `922c2f31bfef8d45…` | `PoopMachine/Art/Covers/cover_phonicsExpress.jpg` | 56,749 |
| `phonics_bg` | `phonicsExpress` | drawn entirely in the script (sky, hills, trees, plain meadow) | `a8a43c9d989ff31a…` | `PoopMachine/Art/Scenes/phonics_bg.jpg` | 21,390 |
| `obj_locomotive` | `phonicsExpress` | drawn entirely in the script | `7f66d9694d4fa9f8…` | `PoopMachine/Art/Objects/obj_locomotive.png` | 128,852 |
| `obj_carriage` | `phonicsExpress` | drawn entirely in the script | `015945d21ab8a7a9…` | `PoopMachine/Art/Objects/obj_carriage.png` | 86,680 |
| `obj_letter_block` | `phonicsExpress` | drawn entirely in the script (blank face: the app writes the letter) | `e5e10bd11b064285…` | `PoopMachine/Art/Objects/obj_letter_block.png` | 56,512 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
