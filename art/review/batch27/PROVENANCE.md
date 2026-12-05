# Artwork batch27: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch27.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_fantasyCastle` | `fantasyCastle` | drawn entirely in the script (the gatehouse on a hill, pennants, a rainbow path to the gate, clouds) | `880fea19b2ad9cc2…` | `PoopMachine/Art/Covers/cover_fantasyCastle.jpg` | 51,271 |
| `castle_bg` | `fantasyCastle` | drawn entirely in the script (sky, far rainbow, clouds and soft hills in the top third, plain floor, plain strip) | `00f116e591c84546…` | `PoopMachine/Art/Scenes/castle_bg.jpg` | 27,407 |
| `castle_gatehouse` | `fantasyCastle` | drawn entirely in the script | `2d6b3d228a01d4c5…` | `PoopMachine/Art/Sprites/castle_gatehouse.png` | 91,256 |
| `castle_hall` | `fantasyCastle` | drawn entirely in the script | `23c1ff629b2c094f…` | `PoopMachine/Art/Sprites/castle_hall.png` | 59,878 |
| `castle_garden` | `fantasyCastle` | drawn entirely in the script | `b336e9c6e16908a4…` | `PoopMachine/Art/Sprites/castle_garden.png` | 71,400 |
| `castle_gate` | `fantasyCastle` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `cde63d66ee6dfd38…` | `PoopMachine/Art/Sprites/castle_gate.png` | 76,880 |
| `castle_horn` | `fantasyCastle` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `595ae5f7fcb28288…` | `PoopMachine/Art/Sprites/castle_horn.png` | 48,160 |
| `castle_dance` | `fantasyCastle` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `4d6b1353ad2f1cca…` | `PoopMachine/Art/Sprites/castle_dance.png` | 107,368 |
| `castle_can` | `fantasyCastle` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `68d67bf4108d01ec…` | `PoopMachine/Art/Sprites/castle_can.png` | 93,750 |
| `castle_wand` | `fantasyCastle` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `561bae07fdf3f7e1…` | `PoopMachine/Art/Sprites/castle_wand.png` | 89,440 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
