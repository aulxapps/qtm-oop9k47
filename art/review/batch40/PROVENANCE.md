# Artwork batch40: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch40.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `cover_buildARobot` | `buildARobot` | supplied original (sha256 1ab406e60c49c88eb134c772f62b1447e6016dff2da4549d6b24f6c3a35e0fde), already 1024×1024, copied unchanged | `1ab406e60c49c88e…` | `PoopMachine/Art/Covers/cover_buildARobot.jpg` | 125,090 |
| `cover_robotWorkshop` | `robotWorkshop` | supplied original (sha256 2a9f32da0e1255dde6a2b39255a9f9ff3d2bb4f696683a0b743f9b5f3b83c2ce), already 1024×1024, copied unchanged | `2a9f32da0e1255dd…` | `PoopMachine/Art/Covers/cover_robotWorkshop.jpg` | 143,056 |
| `cover_paintStudio` | `paintStudio` | supplied original (sha256 1dae3aa9c06d430ad7a70fcdbbdbdcc6c361b79bb62878d161f830aabf3d537c), already 1024×1024, copied unchanged | `1dae3aa9c06d430a…` | `PoopMachine/Art/Covers/cover_paintStudio.jpg` | 167,704 |
| `cover_toyWorkshop` | `toyWorkshop` | supplied original (sha256 270151e3507a6132daea5c7e6cac1927741002de0f3ff063ed90759648f1aeec), already 1024×1024, copied unchanged | `270151e3507a6132…` | `PoopMachine/Art/Covers/cover_toyWorkshop.jpg` | 192,264 |
| `cover_feelingsVillage` | `feelingsVillage` | supplied original (sha256 2f3f323f32dfe63e40bde25afe85a366daa6ca680ccb83859678e329c658becf), already 1024×1024, copied unchanged | `2f3f323f32dfe63e…` | `PoopMachine/Art/Covers/cover_feelingsVillage.jpg` | 138,100 |
| `cover_whatHappensNext` | `whatHappensNext` | supplied original (sha256 c0fc032f6c26ac34c8f5814de78ba60c508fe82dab52d9d6e2aecaa165f9c91d), already 1024×1024, copied unchanged | `c0fc032f6c26ac34…` | `PoopMachine/Art/Covers/cover_whatHappensNext.jpg` | 71,304 |
| `cover_wildlifeDiscovery` | `wildlifeDiscovery` | supplied original (sha256 404778db10329f6c71b038ba78e4f2ae36c13471e2f4ab94e43f735554f3bd8a), already 1024×1024, copied unchanged | `404778db10329f6c…` | `PoopMachine/Art/Covers/cover_wildlifeDiscovery.jpg` | 231,857 |
| `cover_oppositesAdventure` | `oppositesAdventure` | supplied original (sha256 c8d5f83c5e441b09f19d8745089868369a95ebd34c210142f119d3e80721db43), already 1024×1024, copied unchanged | `c8d5f83c5e441b09…` | `PoopMachine/Art/Covers/cover_oppositesAdventure.jpg` | 116,265 |
| `cover_roadSafetyTown` | `roadSafetyTown` | supplied original (sha256 9d8cf87ec779a6dfd7103a098f09208db20842c74424a5cd0a6ec307456e97ba), already 1024×1024, copied unchanged | `9d8cf87ec779a6df…` | `PoopMachine/Art/Covers/cover_roadSafetyTown.jpg` | 195,126 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
