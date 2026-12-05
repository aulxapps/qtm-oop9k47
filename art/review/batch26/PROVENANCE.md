# Artwork batch26: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch26.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `doctor_bg` | `animalDoctor` | drawn entirely in the script (window, paw-print height chart without numbers, plain floor, plain cupboard strip) | `b73886b6f7061634…` | `PoopMachine/Art/Scenes/doctor_bg.jpg` | 26,182 |
| `fashion_bg` | `animalFashionStudio` | drawn entirely in the script (clothes rail with plain hangers, mirror frame, plain floor, plain strip) | `a8844d4c6bec19bb…` | `PoopMachine/Art/Scenes/fashion_bg.jpg` | 30,964 |
| `doctor_heart` | `animalDoctor` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `b509e53fe95c2cf7…` | `PoopMachine/Art/Sprites/doctor_heart.png` | 81,091 |
| `doctor_hug` | `animalDoctor` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `94ca8ac73abcddba…` | `PoopMachine/Art/Sprites/doctor_hug.png` | 57,809 |
| `doctor_torch` | `animalDoctor` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `98f804d6915eff3f…` | `PoopMachine/Art/Sprites/doctor_torch.png` | 45,974 |
| `obj_stethoscope` | `animalDoctor` | drawn entirely in the script | `84babbfc5b474869…` | `PoopMachine/Art/Objects/obj_stethoscope.png` | 122,352 |
| `obj_thermometer` | `animalDoctor` | drawn entirely in the script | `b4ee7e48e25a3ad5…` | `PoopMachine/Art/Objects/obj_thermometer.png` | 111,341 |
| `obj_bandage` | `animalDoctor` | drawn entirely in the script | `93c6995a8cbfa526…` | `PoopMachine/Art/Objects/obj_bandage.png` | 90,287 |
| `obj_cotton` | `animalDoctor` | drawn entirely in the script | `ee7e0ca665e29ed3…` | `PoopMachine/Art/Objects/obj_cotton.png` | 55,992 |
| `fashion_twirl` | `animalFashionStudio` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `5d6df09046e1ae27…` | `PoopMachine/Art/Sprites/fashion_twirl.png` | 74,684 |
| `fashion_camera` | `animalFashionStudio` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `8b851405252465b3…` | `PoopMachine/Art/Sprites/fashion_camera.png` | 127,509 |
| `fashion_mirror` | `animalFashionStudio` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `ce4a71c9966cdb7a…` | `PoopMachine/Art/Sprites/fashion_mirror.png` | 82,092 |
| `obj_glasses` | `animalFashionStudio` | drawn entirely in the script | `1a2c6997fd9f186c…` | `PoopMachine/Art/Objects/obj_glasses.png` | 120,091 |
| `obj_crown` | `animalFashionStudio` | drawn entirely in the script | `ccc09dd5be607c27…` | `PoopMachine/Art/Objects/obj_crown.png` | 90,558 |
| `obj_cape` | `animalFashionStudio` | drawn entirely in the script | `f604a7c69329c18c…` | `PoopMachine/Art/Objects/obj_cape.png` | 95,266 |
| `obj_boots` | `animalFashionStudio` | drawn entirely in the script | `3639906f73a3e11c…` | `PoopMachine/Art/Objects/obj_boots.png` | 35,566 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
