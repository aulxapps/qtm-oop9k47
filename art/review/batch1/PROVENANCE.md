# Artwork batch 1: provenance

Status: **candidates, not owner-approved**. All five games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch1.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_bigSmallWorld` | `bigSmallWorld` | approved `panda_wave` and `obj_apple` (twice, two sizes) on a meadow drawn in the script | `dbd16d3a1185b2ef…` | `PoopMachine/Art/Covers/cover_bigSmallWorld.jpg` | 95,738 |
| `bigsmall_bg` | `bigSmallWorld` | drawn entirely in the script (sky, soft hills) | `cd5a005f3d3beb6c…` | `PoopMachine/Art/Scenes/bigsmall_bg.jpg` | 23,701 |
| `cover_puzzleKingdom` | `puzzleKingdom` | drawn entirely in the script (four toy squares, crown, wall) | `afe25709a0f6ca5d…` | `PoopMachine/Art/Covers/cover_puzzleKingdom.jpg` | 50,252 |
| `puzzle_bg` | `puzzleKingdom` | drawn entirely in the script (wall, arched window, rail, floor) | `ab159bc276fba6cf…` | `PoopMachine/Art/Scenes/puzzle_bg.jpg` | 36,049 |
| `cover_shadowTheatre` | `shadowTheatre` | theatre drawn in the script; the shadow is the outline of the approved `obj_apple` | `667a8477a673c1f8…` | `PoopMachine/Art/Covers/cover_shadowTheatre.jpg` | 53,756 |
| `shadow_bg` | `shadowTheatre` | drawn entirely in the script (curtains, valance, wooden front) | `b7f8fbc6d9165a92…` | `PoopMachine/Art/Scenes/shadow_bg.jpg` | 59,138 |
| `cover_memoryMansion` | `memoryMansion` | mansion drawn in the script; the four window pictures are the approved `obj_apple`, `obj_ant`, `obj_aeroplane`, `obj_alligator` | `ba4d49ec62156c02…` | `PoopMachine/Art/Covers/cover_memoryMansion.jpg` | 84,809 |
| `memory_bg` | `memoryMansion` | drawn entirely in the script (wallpaper, chandelier, alcove, chequered floor) | `8bd05dcc33da1d98…` | `PoopMachine/Art/Scenes/memory_bg.jpg` | 85,131 |
| `memory_door` | `memoryMansion` | drawn entirely in the script on flat mint #8ED5A8 | `99666fd83a5b2be9…` | `PoopMachine/Art/Sprites/memory_door.png` | 74,016 |
| `cover_musicalRainbow` | `musicalRainbow` | drawn entirely in the script; the six bands are the game's own colours | `98f0a3927bffea9c…` | `PoopMachine/Art/Covers/cover_musicalRainbow.jpg` | 59,136 |
| `rainbow_bg` | `musicalRainbow` | drawn entirely in the script (sky, clouds, hill) | `c30f85804fd9b8c7…` | `PoopMachine/Art/Scenes/rainbow_bg.jpg` | 23,557 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert this commit. Replacing with painted art: put the new file in `art/incoming` under the same name and run `python3 art/tools/process_incoming.py <file>`, then remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` shows each cover, the cover as the library crops it (0.9-wide box), the scenery, and the scenery in a 393×852 phone, an 852×393 phone and a 1366×1024 iPad with the back button, progress dots and choice cards where the app puts them.

## Known limits

- Flat, soft-shaded shapes: simpler than the painted Alphabet Village and Car Wash covers.
- In portrait phones the progress dots sit over the Memory Mansion chandelier.
- In landscape phones only the middle band of each scenery is visible, so the cards sit over the Puzzle Kingdom rail and the Memory Mansion alcove sill.
- Checked on rendered mock-ups only, not in the running app.
