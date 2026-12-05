# Artwork batch35: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch35.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `monster_bg` | `squishyMonsterLand` | drawn entirely in the script (bubble-gum sky, round jelly hills in the top third, plain floor, plain strip) | `289a3e702978254f…` | `PoopMachine/Art/Scenes/monster_bg.jpg` | 25,525 |
| `monster_hand` | `squishyMonsterLand` | drawn entirely in the script (reuses the open-hand drawing of batch 20) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `9c14f59b7dd6d0c0…` | `PoopMachine/Art/Sprites/monster_hand.png` | 69,714 |
| `monster_feather` | `squishyMonsterLand` | drawn entirely in the script (reuses the feather drawing of batch 18) (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `57523d5a64482c91…` | `PoopMachine/Art/Sprites/monster_feather.png` | 173,501 |
| `monster_spring` | `squishyMonsterLand` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `fcb47a924c17bf5c…` | `PoopMachine/Art/Sprites/monster_spring.png` | 116,486 |
| `monster_hug` | `squishyMonsterLand` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `8a9240cbd1c5185e…` | `PoopMachine/Art/Sprites/monster_hug.png` | 111,075 |
| `obj_cookie` | `squishyMonsterLand` | drawn entirely in the script | `8825e4afbeb475cf…` | `PoopMachine/Art/Objects/obj_cookie.png` | 104,589 |
| `obj_pudding` | `squishyMonsterLand` | drawn entirely in the script | `47594045c991dc36…` | `PoopMachine/Art/Objects/obj_pudding.png` | 78,797 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
