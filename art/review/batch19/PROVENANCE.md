# Artwork batch19: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch19.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_bubbleUniverse` | `bubbleUniverse` | drawn entirely in the script (bowl of foam, bubbles of many sizes, a tiny star in the biggest) | `d7d8c0140abe95ab…` | `PoopMachine/Art/Covers/cover_bubbleUniverse.jpg` | 40,172 |
| `bubbles_bg` | `bubbleUniverse` | drawn entirely in the script (pastel clouds, one plain lawn) | `ed0ce5f43c63825a…` | `PoopMachine/Art/Scenes/bubbles_bg.jpg` | 18,800 |
| `cover_animalOrchestra` | `animalOrchestra` | drawn entirely in the script (tiny bandstand, drum, violin, trumpet, notes, bunting; the players are left out) | `e0e05a41d1ab174a…` | `PoopMachine/Art/Covers/cover_animalOrchestra.jpg` | 66,950 |
| `orchestra_bg` | `animalOrchestra` | drawn entirely in the script (golden-hour sky, trees, bunting, back rail, plain bandstand floor, lawn) | `168b109f78eef57a…` | `PoopMachine/Art/Scenes/orchestra_bg.jpg` | 46,631 |
| `potty_sit` | `pottyAdventure` | drawn entirely in the script (no child and no body, as the owner chose: the little potty with a downward bounce mark) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `a127b4435669cdb9…` | `PoopMachine/Art/Sprites/potty_sit.png` | 134,600 |
| `bubbles_bowl` | `bubbleUniverse` | drawn entirely in the script | `2b1d406222ddf0dc…` | `PoopMachine/Art/Sprites/bubbles_bowl.png` | 114,843 |
| `bubbles_giant` | `bubbleUniverse` | drawn entirely in the script | `942d87b03400cfd0…` | `PoopMachine/Art/Sprites/bubbles_giant.png` | 101,982 |
| `bubbles_machine` | `bubbleUniverse` | drawn entirely in the script | `9ef53786424c3b4a…` | `PoopMachine/Art/Sprites/bubbles_machine.png` | 150,295 |
| `bubbles_blow` | `bubbleUniverse` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `4056475ba56f5fc2…` | `PoopMachine/Art/Sprites/bubbles_blow.png` | 118,567 |
| `bubbles_pop` | `bubbleUniverse` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `96bdcc70c9a52c87…` | `PoopMachine/Art/Sprites/bubbles_pop.png` | 122,102 |
| `obj_water` | `bubbleUniverse` | drawn entirely in the script | `d59d34d95b30addd…` | `PoopMachine/Art/Objects/obj_water.png` | 71,176 |
| `obj_wand` | `bubbleUniverse` | drawn entirely in the script | `7d81b27513636abb…` | `PoopMachine/Art/Objects/obj_wand.png` | 64,363 |
| `obj_star` | `bubbleUniverse` | drawn entirely in the script | `1ff145124fb20f46…` | `PoopMachine/Art/Objects/obj_star.png` | 71,756 |
| `orchestra_baton` | `animalOrchestra` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `66e3861d2b2ce6af…` | `PoopMachine/Art/Sprites/orchestra_baton.png` | 88,301 |
| `obj_drum` | `animalOrchestra` | drawn entirely in the script | `37346cd3fd5a0b43…` | `PoopMachine/Art/Objects/obj_drum.png` | 139,184 |
| `obj_trumpet` | `animalOrchestra` | drawn entirely in the script | `cf3a0648f04c7e22…` | `PoopMachine/Art/Objects/obj_trumpet.png` | 151,471 |
| `obj_guitar` | `animalOrchestra` | drawn entirely in the script | `c83f5997339a5e65…` | `PoopMachine/Art/Objects/obj_guitar.png` | 207,489 |
| `obj_violin` | `animalOrchestra` | drawn entirely in the script | `0d4fb2945cacc51c…` | `PoopMachine/Art/Objects/obj_violin.png` | 279,428 |
| `obj_flute` | `animalOrchestra` | drawn entirely in the script | `720c20c596e8946c…` | `PoopMachine/Art/Objects/obj_flute.png` | 119,521 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
