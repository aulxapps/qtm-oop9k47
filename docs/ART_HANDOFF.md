# Art hand-off for an outside graphics producer

Repo `deepaul781-svg/poop-machine` (private), branch `premium/wonderverse`.
The full list is `art/handoff/pending_art.csv`, one row per file. Regenerate it with `python3 scripts/art_handoff.py`, which reads the real manifest, bundle and briefs.

Totals (`art/handoff/summary.json`): 1,091 distinct files across the 63 premium games.
- 780 missing.
- 301 local candidates awaiting owner approval.
- 10 approved.
- 140 of the missing files show characters (animals, faces, children, robots, monsters).
- 31 games have every file.
- `machine_plop` is the approved Plop. Reuse it and never redraw it.

Nothing supplied is approved by arriving. Every accepted file is recorded as `pendingApproval`, and every premium game stays developer-only until Deep approves it.

## Canvas sizes

| Kind | Canvas | Background | Count missing |
|---|---|---|---|
| Cut-out sprite or object (`obj_*`, `<game>_<thing>`) | 1024×1024 | flat mint `#8ED5A8`, 40 px clear margin, no shadow on the mint | 649 |
| Button or small token (briefs say 512) | 512×512 (1024 is also accepted) | flat mint | 74 |
| Cover `cover_<gameId>` | 1024×1024, square, full-bleed | RGB, no transparency; the centre 80 % must read on its own | 24 |
| Scenery `<game>_bg` | 1024×1536 portrait, full-bleed | RGB; keep the middle third calm for play | 24 |
| Dragon poses `dragon_<pose>` | 1024×1536 | flat mint; all six on one shared scale and foot line | 6 |
| Wide strips (see CSV) | 1024×720 | flat mint | 3 |
| Vehicles `vehicle_N` | 1536×1024 | flat mint; body, paint, wheel layers; hubs at the hint points in `art/specs/vehicle_hints.json` | 0 |

Rules the intake checks enforce:
- Cut-outs keep at least half the canvas filled, a clean single outline and no mint inside the subject.
- Covers keep the subject inside the crop.
- Sceneries keep the calm zones free of clutter.
- Small items keep contrast on the white card.

## Visual direction

Match the approved files. The reference set is `art/approved_baseline.json`: Home, Panda poses, Library plates, `obj_apple`, `obj_aeroplane`, `obj_alligator`, `obj_ant`, `cover_alphabetVillage`, `cover_carWash`, `carwash_bg`, `village_interior` and vehicles 0/1.

- **Look:** a polished, soft 3D toy look, like rounded vinyl or clay toys. Use one large readable subject per cut-out, with chunky shapes and no thin parts.
- **Light:** a soft key light from the top left and gentle rim light. Shadows are soft purple, never grey or black.
- **Palette** (`compose_art_batch1.PAL`):

  | Colour | Hex | Colour | Hex | Colour | Hex |
  |---|---|---|---|---|---|
  | purple | `#7136B8` | lavender | `#B59AE9` | turquoise | `#58C7C0` |
  | sky | `#8CCEF2` | golden | `#FFC84D` | amber | `#F4A84C` |
  | peach | `#FFB68D` | coral | `#E9945B` | mint | `#8ED5A8` |
  | cream | `#FFF0D9` | ivory | `#FFF8EE` | wood | `#C99568` |
  | white | `#FFFFFF` | | | | |

- **Avoid:** black, red, dark blue, dark grey and dark brown.
- **Faces:** big friendly eyes, small smile, nothing scary.
- **Clutter:** minimal. No text, letters or numerals inside pictures unless the brief asks for a letter.
- **Originality:** everything must be original. No known characters, logos, brands or traced artwork.

## Priority

1. The 140 missing character files. Briefs with poses are in `art/specs/character-gaps.md` and the `art/specs/<game>.md` tables.
2. The 24 missing covers and 24 missing sceneries (see the CSV, `kind` column).
3. The other missing cut-outs, by game. `first500Words` (435) and `alphabetVillage` (64) are the biggest. The other games each need 1–22.
4. Optional upgrades for the 301 flat local candidates (`status=candidate`), keeping the same file names.

## How to deliver

Put PNGs with the exact CSV file names in `art/incoming/` on a separate branch of the same private repo, or send them to Deep. Do not push to `premium/wonderverse`, open pull requests or run CI.

Intake is always:
1. `python3 scripts/ingest_generated.py <file> --inspect`.
2. Then the normal run. It hashes the original, checks the subject and every cut-out rule, and undoes everything if one check fails.

Rules are never relaxed to fit a picture. A picture that fails is redrawn.

## Prototype backdrops (optional)

The three developer-only prototypes (`docs/PROTOTYPES.md`) use gradient backdrops. They pick up these files if they are ever supplied:
- `proto_dots_bg`, `proto_maze_bg` and `proto_scale_bg`: 1024×1536 RGB, very calm.
- Matching `obj_<word>` toys for the dot pictures, maze toys and scale items, as listed in that doc.
