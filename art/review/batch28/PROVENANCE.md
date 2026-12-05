# Artwork batch28: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch28.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_pirateIsland` | `pirateIsland` | supplied original (sha256 dde8e864899d94512a3099e67f9edf09e07706fefe42d136fbf37dbcc2531e06), resized 1254→1024 with Lanczos, nothing redrawn | `c008d3f0317227a2…` | `PoopMachine/Art/Covers/cover_pirateIsland.jpg` | 142,448 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
