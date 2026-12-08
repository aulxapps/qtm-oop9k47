# Dinosaur Nursery cracked stripy/dotty variants: review-only (not bundled, not approved, not integrated)

Branch `claude/dino-egg-cracked-variants`, based on `a1c23b2` (the spotty cracked candidate). Owner decision: each egg keeps its own pattern when it cracks.

## Files (in `art/review/flagships/dinoNursery/`)
| file | sha256 | source (a225b62, unchanged) |
|---|---|---|
| `dino_egg_stripy_cracked.png` | `c83f17f6ca2b2a9dc618f40c4a5a96173555838189c0ed54a7f213b43a2485f8` | `dino_egg_stripy.png` `49f1b824…a17f` |
| `dino_egg_dotty_cracked.png` | `86059bf2cab57de90f1b16e3c8aa534f6375b33684480a32356fad0604f255a4` | `dino_egg_dotty.png` `1e7e99cb…16d1` |
| `obj_egg_cracked.png` (spotty, a1c23b2, kept byte for byte) | `bb9b8dd3840493d51dd6c91825a3ea82929ab007c97a9cc846652c000c1351a9` | `dino_egg_spotty.png` `a540fb28…281f` |

All three share one treatment. `make_egg_cracked_variants.py` runs the unchanged spotty generator from a1c23b2 with only its geometry mapped onto each egg's own outline: crack height, zigzag, hinge, opening depth, hairline cracks and cap margin. The tilt, colours, strokes, layering and export are unchanged. Mapping spotty onto itself rebuilds the existing candidate byte for byte. The manifest records sources and hashes.

## Evidence (reproduce: `python3 art/review/qa/dinoEggCrackedVariants/verify_egg_cracked_variants.py . art/review/qa/dinoEggCrackedVariants`)
`verify_output.txt` and `results.json` report 25/25 checks passing.

**Per variant:**
- 640×820 RGBA, no ICC profile; margins ≥ 24 px with the bottom at exactly 24.
- Same base row, base span and width as its own whole egg, centred.
- Deterministic rebuild.
- From below the crack and hairlines down to the base, every row is byte-identical to its own whole egg (stripy from row 459, dotty from row 406). The lower outline and opacity are identical.
- Pattern continuity: colour match with its own egg is 0.918 for stripy and 0.941 for dotty, against at most 0.302 with any other egg.
- Light palette only, and clean edges.

**Across the 14 windows**, with all three cracked states in their own slots:
- same base and width as the whole egg;
- 100% of each base rests on the nest;
- inside the safe area and clear of the back button, foods, ball, tub and each other.

`before_after_1.jpg` and `before_after_2.jpg` compare today's game (the flat `obj_egg_cracked` in every slot) with the per-egg cracked states. `variants.jpg` shows each whole and cracked pair.

**Metric note.** The first draft of the pattern check compared a fixed band above the crack line. On the horizontally striped egg, that band is confounded by the tipped cap sitting about 50 px lower, giving 0.778 against an arbitrary 0.80. The check now compares the whole visible egg. The fixed-band figures are kept in `results.json` (`info_fixed_band_above_crack`) for information.

## Unchanged checker 8a38a65: unvalidated files
The three whole eggs pass. The checker has no rule for any cracked file:
- `dino_egg_stripy_cracked.png` and `dino_egg_dotty_cracked.png` are reported as **fails** ("not in flagship_assets.csv"). This is its fail-closed rule for unlisted `dino_*` names, not a defect in the art.
- `obj_egg_cracked.png` is reported as a note.

All three are covered by this QA and the a1c23b2 QA instead.

## Proposed filename mapping and spec addendum (review notes only; nothing canonical is changed)
| egg | whole (bundled path) | proposed cracked (bundled path) |
|---|---|---|
| spotty | `PoopMachine/Art/Sprites/dino_egg_spotty.png` | `PoopMachine/Art/Sprites/dino_egg_spotty_cracked.png` (this folder's `obj_egg_cracked.png`, renamed) |
| stripy | `PoopMachine/Art/Sprites/dino_egg_stripy.png` | `PoopMachine/Art/Sprites/dino_egg_stripy_cracked.png` |
| dotty | `PoopMachine/Art/Sprites/dino_egg_dotty.png` | `PoopMachine/Art/Sprites/dino_egg_dotty_cracked.png` |

- **Proposed sheet row change (`art/handoff/flagship_assets.csv`, dinoNursery egg row).** Replace `obj_egg_cracked.png (exists) + dino_egg_spotty/stripy/dotty.png` with `dino_egg_spotty/stripy/dotty.png + dino_egg_spotty/stripy/dotty_cracked.png`, keep 640x820 and the same format text, and change the note "cracked stage reused" to "each egg has its own cracked stage on the same canvas and base".
- **Effect.** The unchanged checker would then measure the six files.
- **Code impact (future integration task, not done).** `Playground` currently loads `obj_<word>_cracked` for every egg. Per-egg states need the scene to supply each egg's cracked texture, for example `dino_egg_<pattern>_cracked` with `obj_egg_cracked` as the fallback. `obj_egg_cracked` stays the shared fallback for other games' eggs.
- All of this needs owner approval, a spec edit and a separate integration task.
