# Art for Living Storybooks (`livingStorybooks`)

Status: the first story, **"Ant and the Big Red Apple"**, is built and uses only artwork that is already approved and
in the app (`village_interior`, `obj_ant`, `obj_apple`, `obj_aeroplane`, `obj_alligator`). 5 of 6 manifest files are
present. Style, palette and the mint cut-out rule: see `alphabet-village-and-car-wash-remaining-art.md`.

## Required to finish story 1
| File | Size | What it is |
|---|---|---|
| `cover_livingStorybooks.png` | 1024×1024 RGB | Cover: an open storybook with Ant, the red apple and Alligator stepping out of the pages, Magical Playroom style. No text. |

## Wanted for story 1 (each lifts the quality; the game already works without them)
| File | Size | What it is |
|---|---|---|
| `obj_alligator_open.png` | 1024×1024 on mint | Same alligator, same position and size, mouth wide open (shown as the apple comes close). Send the mouth centre in pixels. |
| `obj_alligator_blink.png`, `obj_ant_blink.png`, `obj_apple_blink.png` | 1024×1024 on mint | Eyes closed, everything else identical to the base file. |
| `story_antApple_bg.png` | 1024×1536 RGB | A sunny garden path for this story (it currently borrows the Alphabet Village room). Grass and path across the lower third, floor line near row 1150, **plain in the middle**, sky at the top where the words sit. |
| `story_spot.png` | 512×256 on mint | A soft golden picnic rug seen from the front, low and wide: the place things are carried to (currently a glow). |

The last two are not loaded yet; when they arrive they are wired in and added to the manifest.

## Next stories (not built; each needs its own short script approved first)
Each story is 5–6 pages, at most three characters per page, one action per page (tap, carry, feed). A story needs:
one 1024×1536 backdrop (`story_<id>_bg`), its characters as `obj_<name>` cut-outs (1024×1024 on mint, facing right)
with optional `_blink` / `_open` poses. Reusing the 500-word and Alphabet Village objects is encouraged, so most
stories need only a backdrop and one or two new characters.
