# Artwork batch44: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch44.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_constructionParadise` | `constructionParadise` | supplied original (sha256 e4302e8a333417b8fc08ccf9d3d596906f1289a58a206203d8462e954c373360), already 1024×1024, copied unchanged | `e4302e8a333417b8…` | `PoopMachine/Art/Covers/cover_constructionParadise.jpg` | 148,727 |
| `cover_first500Words` | `first500Words` | supplied original (sha256 e3d72e814d0bc11cc39d6c95e12e262cc1a25838eab5b384d332921d423f02bc), already 1024×1024, copied unchanged | `e3d72e814d0bc11c…` | `PoopMachine/Art/Covers/cover_first500Words.jpg` | 99,662 |
| `cover_kineticSand` | `kineticSand` | supplied original (sha256 a71d9faaeb94d29d3c9b4eec5bcf7616337748103c64a213c05d1ca6517519ad), already 1024×1024, copied unchanged | `a71d9faaeb94d29d…` | `PoopMachine/Art/Covers/cover_kineticSand.jpg` | 147,826 |
| `cover_littleBakery` | `littleBakery` | supplied original (sha256 2f58886aa69e0c95b4bf50017394c19e67904627b776faccf00c56ca5a44f3df), already 1024×1024, copied unchanged | `2f58886aa69e0c95…` | `PoopMachine/Art/Covers/cover_littleBakery.jpg` | 121,876 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
