# Artwork batch13: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch13.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `obj_soap_bottle` | `carWash` | drawn entirely in the script | `48433d82fbf73edd…` | `PoopMachine/Art/Objects/obj_soap_bottle.png` | 151,117 |
| `obj_sponge` | `carWash` | drawn entirely in the script | `3d4872db2fac21fd…` | `PoopMachine/Art/Objects/obj_sponge.png` | 48,776 |
| `obj_hose_nozzle` | `carWash` | drawn entirely in the script | `98c5f8353c0a20a9…` | `PoopMachine/Art/Objects/obj_hose_nozzle.png` | 90,019 |
| `obj_blower` | `carWash` | drawn entirely in the script | `1e613ff8a92b13c0…` | `PoopMachine/Art/Objects/obj_blower.png` | 101,986 |
| `obj_polish_cloth` | `carWash` | drawn entirely in the script | `dacacce73b51db6e…` | `PoopMachine/Art/Objects/obj_polish_cloth.png` | 127,038 |
| `obj_paint_bucket` | `carWash` | drawn entirely in the script | `8f53af24b86ceb8b…` | `PoopMachine/Art/Objects/obj_paint_bucket.png` | 89,909 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
