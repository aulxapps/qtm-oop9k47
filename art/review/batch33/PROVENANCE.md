# Artwork batch33: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch33.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_squishyMonsterLand` | `squishyMonsterLand` | supplied original (sha256 fb912d36db605b770d2af8850907c6bf74207040a370ac6fa2a5374de4d14cb2), already 1024×1024, copied unchanged | `fb912d36db605b77…` | `PoopMachine/Art/Covers/cover_squishyMonsterLand.jpg` | 171,106 |
| `cover_happyFarm` | `happyFarm` | supplied original (sha256 75452ff5a3cac4721c8f36a9ce24a875df7424781301527e5d1d4cebc2254a02), already 1024×1024, copied unchanged | `75452ff5a3cac472…` | `PoopMachine/Art/Covers/cover_happyFarm.jpg` | 151,074 |
| `cover_puppetTheatre` | `puppetTheatre` | supplied original (sha256 aa0a7d8e10a1026730758c3588e9db0105c7c034e631646cb1c890b6d244680d), already 1024×1024, copied unchanged | `aa0a7d8e10a10267…` | `PoopMachine/Art/Covers/cover_puppetTheatre.jpg` | 305,266 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
