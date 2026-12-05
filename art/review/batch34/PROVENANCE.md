# Artwork batch34: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch34.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `dragon_front` | `myLittleDragon` | supplied original pose (sha256 1a2d29cda9c5877c171067693e623e09e9826d0ce1314e7bfe3f56eea80333d3), cut as one set with a shared box by scripts/ingest_pose_set.py | `1a2d29cda9c5877c…` | `PoopMachine/Art/Sprites/dragon_front.png` | 587,127 |
| `dragon_laugh` | `myLittleDragon` | supplied original pose (sha256 351928261240635adb949524b973c3ab8d1b1e75283bc8f3c4b5328e9f26314f), cut as one set with a shared box by scripts/ingest_pose_set.py | `351928261240635a…` | `PoopMachine/Art/Sprites/dragon_laugh.png` | 574,097 |
| `dragon_surprised` | `myLittleDragon` | supplied original pose (sha256 e65f56e84034ffb1586d24fe105ae839489933304d6b7e64a8192d6f5655820c), cut as one set with a shared box by scripts/ingest_pose_set.py | `e65f56e84034ffb1…` | `PoopMachine/Art/Sprites/dragon_surprised.png` | 586,426 |
| `dragon_sleepy` | `myLittleDragon` | supplied original pose (sha256 81250af1d673691522d7fd8bf88482fc41d1bcafbbbe3d73ac3f090f54244f5e), cut as one set with a shared box by scripts/ingest_pose_set.py | `81250af1d6736915…` | `PoopMachine/Art/Sprites/dragon_sleepy.png` | 514,546 |
| `dragon_wave` | `myLittleDragon` | supplied original pose (sha256 4109b75699a8aa4d90bc04fed64b38946ea98caff186c1f55dd3d426df4fbbe0), cut as one set with a shared box by scripts/ingest_pose_set.py | `4109b75699a8aa4d…` | `PoopMachine/Art/Sprites/dragon_wave.png` | 586,938 |
| `dragon_shy` | `myLittleDragon` | supplied original pose (sha256 3e20072ab300c192b2842672fa84979ef143909e335b1cce0cc50442de1d046c), cut as one set with a shared box by scripts/ingest_pose_set.py | `3e20072ab300c192…` | `PoopMachine/Art/Sprites/dragon_shy.png` | 580,264 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
