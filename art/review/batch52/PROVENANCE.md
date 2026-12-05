# Artwork batch52: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch52.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `railway_bg` | `patternRailway` | drawn in scripts/compose_art_variants1.py as railway_bg_v2 (visual differentiation alternative) | `64f2ac84bb8043e7…` | `PoopMachine/Art/Scenes/railway_bg.jpg` | 46,952 |
| `cover_patternRailway` | `patternRailway` | drawn in scripts/compose_art_variants1.py as cover_patternRailway_v2 (visual differentiation alternative) | `36eea0cf0af9e2d9…` | `PoopMachine/Art/Covers/cover_patternRailway.jpg` | 64,553 |
| `phonics_bg` | `phonicsExpress` | drawn in scripts/compose_art_variants1.py as phonics_bg_v2 (visual differentiation alternative) | `4ae9ef41f0bde5ae…` | `PoopMachine/Art/Scenes/phonics_bg.jpg` | 36,842 |
| `cover_phonicsExpress` | `phonicsExpress` | drawn in scripts/compose_art_variants1.py as cover_phonicsExpress_v2 (visual differentiation alternative) | `078edb4298340639…` | `PoopMachine/Art/Covers/cover_phonicsExpress.jpg` | 61,983 |
| `train_bg` | `trainJourney` | drawn in scripts/compose_art_variants1.py as train_bg_v2 (visual differentiation alternative) | `057dfc3bc782991a…` | `PoopMachine/Art/Scenes/train_bg.jpg` | 25,742 |
| `cover_trainJourney` | `trainJourney` | drawn in scripts/compose_art_variants1.py as cover_trainJourney_v2 (visual differentiation alternative) | `a19085061753cc42…` | `PoopMachine/Art/Covers/cover_trainJourney.jpg` | 41,867 |
| `bubbles_bg` | `bubbleUniverse` | drawn in scripts/compose_art_variants2.py as bubbles_bg_v2 (visual differentiation alternative) | `d13529707b7b159f…` | `PoopMachine/Art/Scenes/bubbles_bg.jpg` | 24,083 |
| `garden_bg` | `writingGarden` | drawn in scripts/compose_art_variants2.py as garden_bg_v2 (visual differentiation alternative) | `ac378582e447d047…` | `PoopMachine/Art/Scenes/garden_bg.jpg` | 46,800 |
| `spa_bg` | `animalSpa` | drawn in scripts/compose_art_variants2.py as spa_bg_v2 (visual differentiation alternative) | `6c9576fc24b63f86…` | `PoopMachine/Art/Scenes/spa_bg.jpg` | 34,891 |
| `colourlab_bg` | `colourLab` | drawn in scripts/compose_art_variants2.py as colourlab_bg_v2 (visual differentiation alternative) | `adc492e5e2c2dc33…` | `PoopMachine/Art/Scenes/colourlab_bg.jpg` | 26,099 |
| `potty_bg` | `pottyAdventure` | drawn in scripts/compose_art_variants2.py as potty_bg_v2 (visual differentiation alternative) | `96fde40d172b2b68…` | `PoopMachine/Art/Scenes/potty_bg.jpg` | 25,169 |
| `poopmachine_bg` | `ultimatePoopMachine` | drawn in scripts/compose_art_variants1.py as poopmachine_bg (visual differentiation alternative) | `58557f9d45e7685c…` | `PoopMachine/Art/Scenes/poopmachine_bg.jpg` | 26,911 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
