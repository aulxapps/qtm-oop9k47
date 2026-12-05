# Artwork batch43: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch43.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `wildlife_bg` | `wildlifeDiscovery` | drawn entirely in the script (warm sky and gum trees in the top half, plain sandy patch, dry grass strip) | `84698716b7038698…` | `PoopMachine/Art/Scenes/wildlife_bg.jpg` | 37,749 |
| `wildlife_gumtree` | `wildlifeDiscovery` | drawn entirely in the script (a home only, no animal) | `3d9e3ea878cb83f6…` | `PoopMachine/Art/Sprites/wildlife_gumtree.png` | 119,682 |
| `wildlife_burrow` | `wildlifeDiscovery` | drawn entirely in the script (a home only, no animal) | `57f0942e0ec3a6df…` | `PoopMachine/Art/Sprites/wildlife_burrow.png` | 79,137 |
| `wildlife_creek` | `wildlifeDiscovery` | drawn entirely in the script (a home only, no animal) | `82e99064d478a933…` | `PoopMachine/Art/Sprites/wildlife_creek.png` | 59,390 |
| `wildlife_grassland` | `wildlifeDiscovery` | drawn entirely in the script (a home only, no animal) | `e538f15012a001a5…` | `PoopMachine/Art/Sprites/wildlife_grassland.png` | 59,838 |
| `wildlife_branch` | `wildlifeDiscovery` | drawn entirely in the script (a home only, no animal) | `0fabf866a8032f3e…` | `PoopMachine/Art/Sprites/wildlife_branch.png` | 63,227 |
| `wildlife_log` | `wildlifeDiscovery` | drawn entirely in the script (a home only, no animal) | `9e731a22c7460ef8…` | `PoopMachine/Art/Sprites/wildlife_log.png` | 70,856 |
| `wildlife_hollow` | `wildlifeDiscovery` | drawn entirely in the script (a home only, no animal) | `9f9220f5455607c4…` | `PoopMachine/Art/Sprites/wildlife_hollow.png` | 50,244 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
