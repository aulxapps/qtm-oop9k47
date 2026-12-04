# Artwork batch8: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch8.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `universe_sun` | `discoverUniverse` | drawn entirely in the script | `cc7dbc20bccf0da9…` | `PoopMachine/Art/Sprites/universe_sun.png` | 134,838 |
| `universe_moon` | `discoverUniverse` | drawn entirely in the script | `185faf14b0bb123a…` | `PoopMachine/Art/Sprites/universe_moon.png` | 69,547 |
| `universe_earth` | `discoverUniverse` | drawn entirely in the script | `9f5db34ca7a40dc0…` | `PoopMachine/Art/Sprites/universe_earth.png` | 136,197 |
| `universe_star` | `discoverUniverse` | drawn entirely in the script | `b2cb67f8a934f42a…` | `PoopMachine/Art/Sprites/universe_star.png` | 69,394 |
| `universe_rocket` | `discoverUniverse` | drawn entirely in the script | `93748ad3c016c3dd…` | `PoopMachine/Art/Sprites/universe_rocket.png` | 92,224 |
| `universe_saturn` | `discoverUniverse` | drawn entirely in the script | `b411d9729686fd5b…` | `PoopMachine/Art/Sprites/universe_saturn.png` | 140,804 |
| `universe_comet` | `discoverUniverse` | drawn entirely in the script | `edb90a7733c5f7ac…` | `PoopMachine/Art/Sprites/universe_comet.png` | 89,375 |
| `universe_astronaut` | `discoverUniverse` | drawn entirely in the script (a simple toy figure; a painted character may replace it) | `82aa776ecd4cff13…` | `PoopMachine/Art/Sprites/universe_astronaut.png` | 107,776 |
| `universe_telescope` | `discoverUniverse` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `91d650d9caa525e4…` | `PoopMachine/Art/Sprites/universe_telescope.png` | 127,592 |
| `seed_seed` | `seedToFlower` | drawn entirely in the script | `c4c4696baac725b2…` | `PoopMachine/Art/Sprites/seed_seed.png` | 62,269 |
| `seed_sprout` | `seedToFlower` | drawn entirely in the script | `ac747dfc04a3d929…` | `PoopMachine/Art/Sprites/seed_sprout.png` | 90,515 |
| `seed_bud` | `seedToFlower` | drawn entirely in the script | `b126931379d1d4de…` | `PoopMachine/Art/Sprites/seed_bud.png` | 130,233 |
| `seed_flower` | `seedToFlower` | drawn entirely in the script | `f3f9c76d84875a30…` | `PoopMachine/Art/Sprites/seed_flower.png` | 150,149 |
| `seed_thirsty` | `seedToFlower` | drawn entirely in the script | `81f037df4aa755f9…` | `PoopMachine/Art/Sprites/seed_thirsty.png` | 152,833 |
| `seed_shade` | `seedToFlower` | drawn entirely in the script | `1924485ae6cb0662…` | `PoopMachine/Art/Sprites/seed_shade.png` | 61,289 |
| `seed_pot` | `seedToFlower` | drawn entirely in the script | `03615a5dde8539a3…` | `PoopMachine/Art/Sprites/seed_pot.png` | 50,324 |
| `seed_water` | `seedToFlower` | drawn entirely in the script | `9884ca8c1bfc3910…` | `PoopMachine/Art/Sprites/seed_water.png` | 119,260 |
| `seed_sun` | `seedToFlower` | drawn entirely in the script | `fe163da756347478…` | `PoopMachine/Art/Sprites/seed_sun.png` | 119,669 |
| `seed_bee` | `seedToFlower` | drawn entirely in the script (a simple toy figure; a painted character may replace it) | `1f2ee519ed0b7b4d…` | `PoopMachine/Art/Sprites/seed_bee.png` | 98,967 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
