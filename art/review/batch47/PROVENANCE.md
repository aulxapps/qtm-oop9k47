# Artwork batch47: provenance

Status: **candidates, not owner-approved**. Their games stay behind the developer switch (`pendingApproval` in `art/manifest.json`).

Every file was produced by `python3 scripts/compose_art_batch47.py` (Pillow + numpy, deterministic): shapes drawn in the approved palette, plus approved, already bundled cut-outs where stated. No generation service, no downloads, no third-party art, no text, nothing from the approved Home or Plop.

| File | Game | Made from | Source PNG sha256 | Bundled as | Bytes |
|---|---|---|---|---|---|
| `bakery_bg` | `littleBakery` | drawn entirely in the script, to the brief, in the game's own palette | `2eef47fe8c3af23e…` | `PoopMachine/Art/Scenes/bakery_bg.jpg` | 27,015 |
| `construction_bg` | `constructionParadise` | drawn entirely in the script, to the brief, in the game's own palette | `2159f2797481c98a…` | `PoopMachine/Art/Scenes/construction_bg.jpg` | 24,031 |
| `icecream_bg` | `iceCreamFactory` | drawn entirely in the script, to the brief, in the game's own palette | `0ec56fedecbb875d…` | `PoopMachine/Art/Scenes/icecream_bg.jpg` | 23,322 |
| `next_bg` | `whatHappensNext` | drawn entirely in the script, to the brief, in the game's own palette | `670721b9ab8236fb…` | `PoopMachine/Art/Scenes/next_bg.jpg` | 39,746 |
| `opposites_bg` | `oppositesAdventure` | drawn entirely in the script, to the brief, in the game's own palette | `f9fffadea850ed04…` | `PoopMachine/Art/Scenes/opposites_bg.jpg` | 27,319 |
| `sand_bg` | `kineticSand` | drawn entirely in the script, to the brief, in the game's own palette | `642de4e78696faa3…` | `PoopMachine/Art/Scenes/sand_bg.jpg` | 24,142 |
| `village_bg` | `alphabetVillage` | drawn entirely in the script, to the brief, in the game's own palette | `597f417a283ae968…` | `PoopMachine/Art/Scenes/village_bg.jpg` | 28,512 |
| `words_bg` | `first500Words` | drawn entirely in the script, to the brief, in the game's own palette | `5965138d9e5d3a02…` | `PoopMachine/Art/Scenes/words_bg.jpg` | 11,947 |

## Reversing

One file: `git rm <bundled path>` and remove its name from the game's `pendingApproval`; the game falls back to its stand-in. The whole batch: revert its commit. Replacing with painted art: put the new file in `art/incoming` under the same name, run `python3 art/tools/process_incoming.py <file>`, and remove the name from `pendingApproval` once approved.

## Review

`contact_sheet.png` in this folder.
