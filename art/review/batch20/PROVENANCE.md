# Artwork batch20: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch20.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_animalSpa` | `animalSpa` | drawn entirely in the script (tub of foam, towel, brush, bow, bubbles; the puppy and duck are left out) | `7835f2fe43c6b192…` | `PoopMachine/Art/Covers/cover_animalSpa.jpg` | 51,408 |
| `spa_bg` | `animalSpa` | drawn entirely in the script (tiled wall, round mirror, plain raised platform, shelf front) | `e98015b450c8e4a7…` | `PoopMachine/Art/Scenes/spa_bg.jpg` | 42,572 |
| `cover_magicalBeach` | `magicalBeach` | drawn entirely in the script (sandcastle with flag, bucket, spade, gentle wave, plain starfish without a face) | `0f671d195f687061…` | `PoopMachine/Art/Covers/cover_magicalBeach.jpg` | 45,326 |
| `beach_bg` | `magicalBeach` | drawn entirely in the script (pale sky, calm sea line, one striped umbrella, plain sand, plain strip) | `93886f3157933d68…` | `PoopMachine/Art/Scenes/beach_bg.jpg` | 27,989 |
| `spa_shower` | `animalSpa` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `01e3da16187f8d99…` | `PoopMachine/Art/Sprites/spa_shower.png` | 72,045 |
| `spa_dryer` | `animalSpa` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `4d4d907d3a9e2947…` | `PoopMachine/Art/Sprites/spa_dryer.png` | 109,137 |
| `spa_comb` | `animalSpa` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `dae6905c9af3e568…` | `PoopMachine/Art/Sprites/spa_comb.png` | 54,916 |
| `obj_brush` | `animalSpa` | drawn entirely in the script | `c24a6b032d8b4026…` | `PoopMachine/Art/Objects/obj_brush.png` | 237,229 |
| `obj_bow` | `animalSpa` | drawn entirely in the script | `e98855af0d48e121…` | `PoopMachine/Art/Objects/obj_bow.png` | 182,762 |
| `beach_castle` | `magicalBeach` | drawn entirely in the script | `2ab8b6b16503eeb4…` | `PoopMachine/Art/Sprites/beach_castle.png` | 37,365 |
| `beach_bay` | `magicalBeach` | drawn entirely in the script | `8a70067a355f7f05…` | `PoopMachine/Art/Sprites/beach_bay.png` | 186,920 |
| `beach_hole` | `magicalBeach` | drawn entirely in the script | `f7c5f86b28c14757…` | `PoopMachine/Art/Sprites/beach_hole.png` | 98,883 |
| `beach_digging` | `magicalBeach` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `c46af5da3b92ba86…` | `PoopMachine/Art/Sprites/beach_digging.png` | 141,306 |
| `beach_hand` | `magicalBeach` | drawn entirely in the script (one soft shape in the palette peach, no detail) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `f4c8b95d08b21407…` | `PoopMachine/Art/Sprites/beach_hand.png` | 65,575 |
| `beach_wave` | `magicalBeach` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `7563f87cd3f56587…` | `PoopMachine/Art/Sprites/beach_wave.png` | 117,693 |
| `obj_spade` | `magicalBeach` | drawn entirely in the script | `1b2f1361f96485b7…` | `PoopMachine/Art/Objects/obj_spade.png` | 116,966 |
| `obj_shell` | `magicalBeach` | drawn entirely in the script | `dc52521f69044f8b…` | `PoopMachine/Art/Objects/obj_shell.png` | 136,007 |
| `obj_flag` | `magicalBeach` | drawn entirely in the script | `360cbd4da535343a…` | `PoopMachine/Art/Objects/obj_flag.png` | 87,667 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
