# Artwork batch12: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch12.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_themePark` | `themePark` | drawn entirely in the script (carousel with empty seats, balloons, bunting; the teddy and bunny of the brief are left out) | `79024a4a71f0b449…` | `PoopMachine/Art/Covers/cover_themePark.jpg` | 69,183 |
| `themepark_bg` | `themePark` | drawn entirely in the script (sky, bunting, far-off tents, open paved circle, plain path) | `abcb50c554f3e10e…` | `PoopMachine/Art/Scenes/themepark_bg.jpg` | 47,184 |
| `cover_wonderMachine` | `wonderMachine` | drawn entirely in the script (hopper, two ramps, paddle wheel, gear, bell, bucket, marbles) | `bdf2912b00eb9be0…` | `PoopMachine/Art/Covers/cover_wonderMachine.jpg` | 53,096 |
| `machine_bg` | `wonderMachine` | drawn entirely in the script (pale pipes and a shelf of jars in the top third, plain wall, plain floor strip); also on the list of ultimatePoopMachine | `05e73193d42f8af6…` | `PoopMachine/Art/Scenes/machine_bg.jpg` | 29,749 |
| `themepark_carousel` | `themePark` | drawn entirely in the script | `0c0aca73ca6d978b…` | `PoopMachine/Art/Sprites/themepark_carousel.png` | 132,749 |
| `themepark_train` | `themePark` | drawn entirely in the script | `72891dca88bd2971…` | `PoopMachine/Art/Sprites/themepark_train.png` | 150,939 |
| `themepark_slide` | `themePark` | drawn entirely in the script | `d815023a7bc07085…` | `PoopMachine/Art/Sprites/themepark_slide.png` | 101,811 |
| `themepark_go` | `themePark` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `71da7896437929bd…` | `PoopMachine/Art/Sprites/themepark_go.png` | 190,795 |
| `obj_balloon` | `themePark` | drawn entirely in the script | `1d895d91517d6f94…` | `PoopMachine/Art/Objects/obj_balloon.png` | 105,066 |
| `obj_hopper` | `wonderMachine` | drawn entirely in the script | `024177d38b31b28e…` | `PoopMachine/Art/Objects/obj_hopper.png` | 60,267 |
| `obj_ramp` | `wonderMachine` | drawn entirely in the script | `b3423070b4886e66…` | `PoopMachine/Art/Objects/obj_ramp.png` | 120,694 |
| `obj_paddle_wheel` | `wonderMachine` | drawn entirely in the script | `5f147389c259038e…` | `PoopMachine/Art/Objects/obj_paddle_wheel.png` | 190,902 |
| `obj_gear` | `wonderMachine` | drawn entirely in the script | `2e88424cc96a6628…` | `PoopMachine/Art/Objects/obj_gear.png` | 135,325 |
| `obj_bell` | `wonderMachine` | drawn entirely in the script | `79b0efee3308ff56…` | `PoopMachine/Art/Objects/obj_bell.png` | 97,286 |
| `obj_bucket` | `wonderMachine` | drawn entirely in the script | `b1ab9ccb9189f42d…` | `PoopMachine/Art/Objects/obj_bucket.png` | 103,745 |
| `obj_go_button` | `wonderMachine` | drawn entirely in the script | `10ba3f764b14952f…` | `PoopMachine/Art/Objects/obj_go_button.png` | 175,643 |
| `obj_marble` | `wonderMachine` | drawn entirely in the script | `b29a7b7ed5dfd192…` | `PoopMachine/Art/Objects/obj_marble.png` | 129,380 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
