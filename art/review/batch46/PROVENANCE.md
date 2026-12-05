# Artwork batch46: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch46.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_iceCreamFactory` | `iceCreamFactory` | supplied original (sha256 f31bd1ce84bf7d3d0f2aa059bd770fe51a901429119bdec0ce152ca9f1aa1724), already 1024×1024, copied unchanged | `f31bd1ce84bf7d3d…` | `PoopMachine/Art/Covers/cover_iceCreamFactory.jpg` | 107,495 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
