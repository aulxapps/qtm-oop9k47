# Artwork batch10: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch10.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_writingGarden` | `writingGarden` | drawn entirely in the script (a traced wavy line with flowers, a toy pencil, a butterfly; no letters) | `431a7c5f2e2c41c2…` | `PoopMachine/Art/Covers/cover_writingGarden.jpg` | 48,116 |
| `garden_bg` | `writingGarden` | drawn entirely in the script (sky, one calm meadow, flowers at the edges) | `ca956369d200bf15…` | `PoopMachine/Art/Scenes/garden_bg.jpg` | 27,420 |
| `obj_flower` | `writingGarden` | drawn entirely in the script | `08c80bc64ecbaf52…` | `PoopMachine/Art/Objects/obj_flower.png` | 137,466 |
| `obj_butterfly` | `writingGarden` | drawn entirely in the script | `8a53037498797960…` | `PoopMachine/Art/Objects/obj_butterfly.png` | 166,148 |
| `cover_colourLab` | `colourLab` | drawn entirely in the script (three flasks on a shelf, mixing bowl, paintbrush, bench) | `8364b051da6f88b1…` | `PoopMachine/Art/Covers/cover_colourLab.jpg` | 52,291 |
| `colourlab_bg` | `colourLab` | drawn entirely in the script (lab wall, shelf, wooden bench) | `b83e9ac5af2fadb2…` | `PoopMachine/Art/Scenes/colourlab_bg.jpg` | 32,970 |
| `obj_flask` | `colourLab` | drawn entirely in the script | `d59fbf3472cf8ded…` | `PoopMachine/Art/Objects/obj_flask.png` | 107,636 |
| `obj_mixing_bowl` | `colourLab` | drawn entirely in the script | `c7421ffbc022fa17…` | `PoopMachine/Art/Objects/obj_mixing_bowl.png` | 97,946 |
| `obj_paintbrush` | `colourLab` | drawn entirely in the script | `73e844a4738fef15…` | `PoopMachine/Art/Objects/obj_paintbrush.png` | 85,638 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
