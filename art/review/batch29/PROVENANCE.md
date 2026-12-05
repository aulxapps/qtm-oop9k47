# Artwork batch29: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch29.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_animalFashionStudio` | `animalFashionStudio` | supplied original (sha256 415ba92fcf46409ae5f59a579efc5b2e5f08b05fe770296e5351f1a899272203), resized 1254→1024 with Lanczos, nothing redrawn | `f4f06e3461f6faec…` | `PoopMachine/Art/Covers/cover_animalFashionStudio.jpg` | 211,254 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
