# Artwork batch37: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch37.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `puppet_bg` | `puppetTheatre` | drawn entirely in the script (playroom corner: bunting and floor cushions in the top third, plain floor, plain strip) | `12d033b5b6cbd2d9…` | `PoopMachine/Art/Scenes/puppet_bg.jpg` | 34,744 |
| `puppet_stage` | `puppetTheatre` | drawn entirely in the script (no puppets) | `a301d7304f2804fb…` | `PoopMachine/Art/Sprites/puppet_stage.png` | 68,916 |
| `puppet_woods` | `puppetTheatre` | drawn entirely in the script (no puppets) | `83f7148e2cda5b2b…` | `PoopMachine/Art/Sprites/puppet_woods.png` | 118,399 |
| `puppet_night` | `puppetTheatre` | drawn entirely in the script (no puppets) | `af50e531f74111c4…` | `PoopMachine/Art/Sprites/puppet_night.png` | 84,819 |
| `puppet_curtain` | `puppetTheatre` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `f794f75579dfc0e3…` | `PoopMachine/Art/Sprites/puppet_curtain.png` | 46,582 |
| `puppet_dance` | `puppetTheatre` | drawn entirely in the script (reuses the shoe drawing of batch 27) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `7c017fd8e153267a…` | `PoopMachine/Art/Sprites/puppet_dance.png` | 84,774 |
| `puppet_clap` | `puppetTheatre` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `cf15771c4cb33732…` | `PoopMachine/Art/Sprites/puppet_clap.png` | 187,377 |
| `puppet_music` | `puppetTheatre` | drawn entirely in the script (reuses the note drawing of batch 17) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `b2fd9b880c3bc8e4…` | `PoopMachine/Art/Sprites/puppet_music.png` | 86,862 |
| `puppet_lamp` | `puppetTheatre` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `cdba0de6969b0334…` | `PoopMachine/Art/Sprites/puppet_lamp.png` | 57,539 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
