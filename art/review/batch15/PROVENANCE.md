# Artwork batch15: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch15.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_trainJourney` | `trainJourney` | drawn entirely in the script (engine, one coach, track, blank station sign, mountains; the riders are left out) | `a03547283731d1e0…` | `PoopMachine/Art/Covers/cover_trainJourney.jpg` | 56,911 |
| `train_bg` | `trainJourney` | drawn entirely in the script (sky, far-off mountains, plain meadow) | `a08e6492751e6692…` | `PoopMachine/Art/Scenes/train_bg.jpg` | 21,826 |
| `obj_station_sign` | `trainJourney` | drawn entirely in the script (blank board, no words) | `2996ecf384a3c292…` | `PoopMachine/Art/Objects/obj_station_sign.png` | 69,891 |
| `obj_lever` | `trainJourney` | drawn entirely in the script | `dd90148578ab3f5f…` | `PoopMachine/Art/Objects/obj_lever.png` | 107,136 |
| `cover_dinoNursery` | `dinoNursery` | drawn entirely in the script (nest, whole egg, cracked egg, melon, sleepy volcano; the baby dinosaurs are left out) | `06dddf4e820ce400…` | `PoopMachine/Art/Covers/cover_dinoNursery.jpg` | 50,639 |
| `dinonursery_bg` | `dinoNursery` | drawn entirely in the script (warm sky, sleepy volcano, leaf fronds, plain ground) | `4e54b96c998d6b8d…` | `PoopMachine/Art/Scenes/dinonursery_bg.jpg` | 20,757 |
| `obj_egg` | `dinoNursery` | drawn entirely in the script | `293dd05b14aabc17…` | `PoopMachine/Art/Objects/obj_egg.png` | 94,035 |
| `obj_egg_cracked` | `dinoNursery` | drawn entirely in the script (the same egg on the same base) | `95e37b6ddb3968b5…` | `PoopMachine/Art/Objects/obj_egg_cracked.png` | 134,130 |
| `obj_melon` | `dinoNursery` | drawn entirely in the script | `8fae78cf6c6aaa66…` | `PoopMachine/Art/Objects/obj_melon.png` | 107,734 |
| `obj_bubble_tub` | `dinoNursery` | drawn entirely in the script | `0a679ba63b0a4b21…` | `PoopMachine/Art/Objects/obj_bubble_tub.png` | 120,931 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
