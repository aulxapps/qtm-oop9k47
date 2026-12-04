# Artwork batch6: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch6.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `obj_newspaper` | `recyclingCentre` | drawn entirely in the script on flat mint | `be53c7ae7379fa92…` | `PoopMachine/Art/Objects/obj_newspaper.png` | 101,944 |
| `obj_bottle` | `recyclingCentre` | drawn entirely in the script on flat mint | `8989424a80dbaa2d…` | `PoopMachine/Art/Objects/obj_bottle.png` | 35,274 |
| `obj_peel` | `recyclingCentre` | drawn entirely in the script on flat mint | `4595a3293608db4d…` | `PoopMachine/Art/Objects/obj_peel.png` | 64,383 |
| `obj_box` | `recyclingCentre` | drawn entirely in the script on flat mint | `230c6ccb6cad5216…` | `PoopMachine/Art/Objects/obj_box.png` | 51,790 |
| `obj_jar` | `recyclingCentre` | drawn entirely in the script on flat mint | `73d8a513d8bdcffe…` | `PoopMachine/Art/Objects/obj_jar.png` | 40,545 |
| `obj_core` | `recyclingCentre` | drawn entirely in the script on flat mint | `ca921a27fe46ad5b…` | `PoopMachine/Art/Objects/obj_core.png` | 76,668 |
| `obj_envelope` | `recyclingCentre` | drawn entirely in the script on flat mint | `7c4fbc6b4c7b64c9…` | `PoopMachine/Art/Objects/obj_envelope.png` | 76,353 |
| `obj_can` | `recyclingCentre` | drawn entirely in the script on flat mint | `20f6e4d26787b5ed…` | `PoopMachine/Art/Objects/obj_can.png` | 71,375 |
| `obj_leaves` | `recyclingCentre` | drawn entirely in the script on flat mint | `41d056dc9d097631…` | `PoopMachine/Art/Objects/obj_leaves.png` | 82,560 |
| `obj_eggshell` | `recyclingCentre` | drawn entirely in the script on flat mint | `c9afc31786367825…` | `PoopMachine/Art/Objects/obj_eggshell.png` | 68,129 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
