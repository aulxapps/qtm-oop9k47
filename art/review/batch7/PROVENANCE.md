# Artwork batch7: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch7.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_discoverUniverse` | `discoverUniverse` | drawn entirely in the script (telescope, moon, ringed planet, rocket, stars, hill) | `9894bca85d1d664e…` | `PoopMachine/Art/Covers/cover_discoverUniverse.jpg` | 55,988 |
| `universe_bg` | `discoverUniverse` | drawn entirely in the script (lavender night sky, six stars, grassy hill) | `d9f15765fa37b1ea…` | `PoopMachine/Art/Scenes/universe_bg.jpg` | 23,729 |
| `cover_seedToFlower` | `seedToFlower` | drawn entirely in the script (four pots: seed, sprout, bud, flower; the bee in the brief is a character and is left out) | `3bff04aa4d880c4e…` | `PoopMachine/Art/Covers/cover_seedToFlower.jpg` | 54,500 |
| `seed_bg` | `seedToFlower` | drawn entirely in the script (shed window with garden, sill, wooden bench front) | `51528b9cca0faf47…` | `PoopMachine/Art/Scenes/seed_bg.jpg` | 49,193 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
