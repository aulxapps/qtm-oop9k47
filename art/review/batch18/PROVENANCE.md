# Artwork batch18: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch18.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_oceanLab` | `oceanLab` | drawn entirely in the script (tank with a floating boat and a sunken pebble, shell, star; the duck and crab are left out) | `4ce51d544f7925ec…` | `PoopMachine/Art/Covers/cover_oceanLab.jpg` | 40,413 |
| `oceanlab_bg` | `oceanLab` | drawn entirely in the script (porthole, shelf of shells, plain wall, wooden bench) | `c045f427e1e17ac2…` | `PoopMachine/Art/Scenes/oceanlab_bg.jpg` | 38,108 |
| `cover_pottyAdventure` | `pottyAdventure` | drawn entirely in the script (little potty, gold star, paper roll, tiles, mat) | `816c26e3a223b226…` | `PoopMachine/Art/Covers/cover_pottyAdventure.jpg` | 48,784 |
| `potty_bg` | `pottyAdventure` | drawn entirely in the script (wall tiles, small window, plain bath mat, cabinet front) | `323d389f2656837a…` | `PoopMachine/Art/Scenes/potty_bg.jpg` | 42,568 |
| `oceanlab_float` | `oceanLab` | drawn entirely in the script | `c075afc30d085300…` | `PoopMachine/Art/Sprites/oceanlab_float.png` | 54,437 |
| `oceanlab_sink` | `oceanLab` | drawn entirely in the script | `218439cb38e8dc06…` | `PoopMachine/Art/Sprites/oceanlab_sink.png` | 62,832 |
| `obj_rock` | `oceanLab` | drawn entirely in the script | `2a3160101f8f33dc…` | `PoopMachine/Art/Objects/obj_rock.png` | 78,021 |
| `obj_leaf` | `oceanLab` | drawn entirely in the script | `3c5325df14e97b3a…` | `PoopMachine/Art/Objects/obj_leaf.png` | 158,085 |
| `obj_key` | `oceanLab` | drawn entirely in the script | `e1c4aa1ced8f22e4…` | `PoopMachine/Art/Objects/obj_key.png` | 116,361 |
| `obj_coin` | `oceanLab` | drawn entirely in the script | `50f29dbf4de8dba0…` | `PoopMachine/Art/Objects/obj_coin.png` | 124,543 |
| `obj_spoon` | `oceanLab` | drawn entirely in the script | `71fe0efbea9892a0…` | `PoopMachine/Art/Objects/obj_spoon.png` | 104,427 |
| `obj_feather` | `oceanLab` | drawn entirely in the script | `76ad18a1ac2bccf8…` | `PoopMachine/Art/Objects/obj_feather.png` | 152,816 |
| `obj_anchor` | `oceanLab` | drawn entirely in the script | `7b9f6d1e35c0abcf…` | `PoopMachine/Art/Objects/obj_anchor.png` | 124,658 |
| `potty_little` | `pottyAdventure` | drawn entirely in the script | `f929070c2492a4ad…` | `PoopMachine/Art/Sprites/potty_little.png` | 135,913 |
| `potty_big` | `pottyAdventure` | drawn entirely in the script | `6c069565b6421bca…` | `PoopMachine/Art/Sprites/potty_big.png` | 101,641 |
| `potty_wait` | `pottyAdventure` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `f644166f4b254f58…` | `PoopMachine/Art/Sprites/potty_wait.png` | 51,431 |
| `potty_flush` | `pottyAdventure` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `25c2040a138d48de…` | `PoopMachine/Art/Sprites/potty_flush.png` | 195,246 |
| `obj_paper` | `pottyAdventure` | drawn entirely in the script | `e6d9d2a160282c69…` | `PoopMachine/Art/Objects/obj_paper.png` | 68,476 |
| `obj_soap` | `pottyAdventure` | drawn entirely in the script | `97a6089d6a83961b…` | `PoopMachine/Art/Objects/obj_soap.png` | 135,365 |
| `obj_towel` | `pottyAdventure` | drawn entirely in the script | `b52db5eb8695ec95…` | `PoopMachine/Art/Objects/obj_towel.png` | 29,188 |
| `obj_stool` | `pottyAdventure` | drawn entirely in the script | `6ce2b8b2bedb2745…` | `PoopMachine/Art/Objects/obj_stool.png` | 46,270 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
