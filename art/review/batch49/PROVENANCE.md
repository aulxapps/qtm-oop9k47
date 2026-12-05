# Artwork batch49: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch49.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `opposites_closed` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `f30b5e9041847f0d…` | `PoopMachine/Art/Sprites/opposites_closed.png` | 42,840 |
| `opposites_open` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `44afb5e194062853…` | `PoopMachine/Art/Sprites/opposites_open.png` | 48,756 |
| `opposites_cold` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `bcb10b694e173a03…` | `PoopMachine/Art/Sprites/opposites_cold.png` | 46,063 |
| `opposites_hot` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `934722c911105453…` | `PoopMachine/Art/Sprites/opposites_hot.png` | 60,889 |
| `opposites_day` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `87d8b88e0e74225d…` | `PoopMachine/Art/Sprites/opposites_day.png` | 59,364 |
| `opposites_night` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `e89b471fe6f0c33c…` | `PoopMachine/Art/Sprites/opposites_night.png` | 60,583 |
| `opposites_up` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `94ed7fbc18f94e60…` | `PoopMachine/Art/Sprites/opposites_up.png` | 67,775 |
| `opposites_down` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `a4794a17682725f2…` | `PoopMachine/Art/Sprites/opposites_down.png` | 74,492 |
| `opposites_empty` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `7693eaf2d96ef5c0…` | `PoopMachine/Art/Sprites/opposites_empty.png` | 22,663 |
| `opposites_full` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `c90d15e49331c0e4…` | `PoopMachine/Art/Sprites/opposites_full.png` | 18,686 |
| `opposites_long` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `9d8e07d575a83cbc…` | `PoopMachine/Art/Sprites/opposites_long.png` | 23,158 |
| `opposites_short` | `oppositesAdventure` | drawn entirely in the script (one of a matching pair drawn from the same base) | `ea3f0e2dea391fc7…` | `PoopMachine/Art/Sprites/opposites_short.png` | 21,821 |
| `next_candles` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `5240021162598a53…` | `PoopMachine/Art/Sprites/next_candles.png` | 43,582 |
| `next_blownout` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `95d168e5cdbff743…` | `PoopMachine/Art/Sprites/next_blownout.png` | 41,485 |
| `next_dough` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `81ce763425b2a40e…` | `PoopMachine/Art/Sprites/next_dough.png` | 47,854 |
| `next_bread` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `db457e6216caf927…` | `PoopMachine/Art/Sprites/next_bread.png` | 54,423 |
| `next_icecube` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `bbeb61fc4d0012a2…` | `PoopMachine/Art/Sprites/next_icecube.png` | 63,626 |
| `next_water` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `673aef77cfdc1806…` | `PoopMachine/Art/Sprites/next_water.png` | 64,230 |
| `next_snowman` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `e9b1bf062c20380c…` | `PoopMachine/Art/Sprites/next_snowman.png` | 78,545 |
| `next_melted` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `310c33dedb2a4d7e…` | `PoopMachine/Art/Sprites/next_melted.png` | 64,773 |
| `next_raincloud` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `e0f333728c75793f…` | `PoopMachine/Art/Sprites/next_raincloud.png` | 46,313 |
| `next_puddle` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `affabb13a9df3535…` | `PoopMachine/Art/Sprites/next_puddle.png` | 64,433 |
| `next_sunset` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `9024cf2e7605b525…` | `PoopMachine/Art/Sprites/next_sunset.png` | 33,537 |
| `next_night` | `whatHappensNext` | drawn entirely in the script (one of a matching pair drawn from the same base) | `c9b56a3d2de4f9c2…` | `PoopMachine/Art/Sprites/next_night.png` | 43,419 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
