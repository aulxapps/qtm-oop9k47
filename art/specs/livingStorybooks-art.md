# Art for Living Storybooks (`livingStorybooks`)

Status: the first story, **"Ant and the Big Red Apple"**, is built and uses only artwork that is already approved and
in the app (`village_interior`, `obj_ant`, `obj_apple`, `obj_aeroplane`, `obj_alligator`). all 6 manifest files are present (the cover is a local composition awaiting approval). Style, palette and the mint cut-out rule: see `alphabet-village-and-car-wash-remaining-art.md`.

## Cover: a locally composed candidate is in place (awaiting approval)
`cover_livingStorybooks` is now bundled: 1024×1024, composed by `scripts/compose_cover_storybooks.py` from the approved
room, ant, apple and alligator, with the open book, light and sparkles drawn in the script. It has no text and uses
no outside art. The bundled file is **candidate B** (`scripts/compose_cover_storybooks_v2.py`): thicker book, cast
shadows, light from the fold, floor under the book. Candidate A is kept in `art/review/` and can be restored (see
`art/incoming/LOG.md`). Compare both in `art/review/cover_livingStorybooks_AB_contact_sheet.png`. It is **not owner-approved**: beside the painted covers the room and book are still simpler and less detailed. If a painted cover is preferred, supply:

| File | Size | What it is |
|---|---|---|
| `cover_livingStorybooks.png` | 1024×1024 RGB | An open storybook on the playroom rug with Ant, the red apple and Alligator stepping out of the pages, golden story-light and sparkles rising from the fold, painted in the same soft-3D style and lighting as `cover_alphabetVillage`. No text. |

**Pose that would improve either version (not available, so not used):** `obj_alligator_open` (mouth wide open towards
the apple) — 1024×1024 on mint, same position and size as `obj_alligator`, only the jaw changes, mouth opening inside
the existing head outline; send the mouth centre in pixels. The cover uses the closed-mouth alligator until then.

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
