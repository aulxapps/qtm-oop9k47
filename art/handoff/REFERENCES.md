# Shared-prop references for character art

Some character files must sit on a prop that is also drawn locally. Draw the character on top of these exact props
(same canvas, size and position) so a set reads as one:

| Reference | Used by (local) | Still needed from the art contributor |
|---|---|---|
| `reference_easel.png` (1024×1024 on mint) | `paint_flower` | `paint_butterfly`, `paint_fish`: paint the picture inside the canvas area (x 250–774, y 140–600) |
| `reference_bench.png` (1024×1024 on mint) | `toyshop_car`, `toyshop_boat` | `toyshop_bear`: the teddy sits on the bench top (y ≈ 680) |

Made by `scripts/compose_art_batch39.py`; not bundled.

| `reference_twig.png` (compact, revised) | — | `next_caterpillar`, `next_butterfly`: the same short twig; the cocoon hangs from its middle (see `reference_twig_with_cocoon_size.png`: about 470×600 px, cream/peach, never pale green, so it fills at least half the box). In `next_butterfly` the same cocoon is empty and the butterfly perches on the twig. |
| `reference_pedlight.png` | `road_greenlight` | `road_redlight`: this exact light with the red standing person lit, plus the child and grown-up at the kerb |
