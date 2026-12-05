# Artwork batch30: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch30.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_ultimatePoopMachine` | `ultimatePoopMachine` | drawn entirely in the script (the machine, the approved obj_apple dropping in, the approved homepage Plop at the chute, scaled only) | `b0cc2beec37bc847…` | `PoopMachine/Art/Covers/cover_ultimatePoopMachine.jpg` | 56,384 |
| `machine_classic` | `ultimatePoopMachine` | drawn entirely in the script | `3301beb7417a3cae…` | `PoopMachine/Art/Sprites/machine_classic.png` | 105,102 |
| `machine_turbo` | `ultimatePoopMachine` | drawn entirely in the script | `1500bfffda6581aa…` | `PoopMachine/Art/Sprites/machine_turbo.png` | 137,409 |
| `machine_rainbow` | `ultimatePoopMachine` | drawn entirely in the script | `fbd8f34a00b29cfd…` | `PoopMachine/Art/Sprites/machine_rainbow.png` | 104,776 |
| `machine_crank` | `ultimatePoopMachine` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `b7cde50157a61809…` | `PoopMachine/Art/Sprites/machine_crank.png` | 108,304 |
| `machine_flush` | `ultimatePoopMachine` | drawn entirely in the script (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `e482b16c00353dc4…` | `PoopMachine/Art/Sprites/machine_flush.png` | 106,394 |
| `machine_plop` | `ultimatePoopMachine` | the approved homepage Plop (PoopMachine/Art/Home/home_poop.png), scaled only, placed on mint; not redrawn (1024×1024 source, not the 512 of the brief: the pipeline needs 1024) | `dd0d083ee8088e3d…` | `PoopMachine/Art/Sprites/machine_plop.png` | 402,581 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
