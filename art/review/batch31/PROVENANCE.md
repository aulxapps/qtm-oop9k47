# Artwork batch31: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch31.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_animalDoctor` | `animalDoctor` | supplied original (sha256 84faf4a9e967f657cf62c90c3a5013abc1b2cdcba8adba800b49e38498310311), resized 1254→1024 with Lanczos, nothing redrawn | `764ea97422af20ce…` | `PoopMachine/Art/Covers/cover_animalDoctor.jpg` | 109,968 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
