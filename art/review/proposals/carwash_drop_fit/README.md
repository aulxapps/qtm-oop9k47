# carwash_drop: spec candidate and fit proposal (review only)

Both files are original procedural art drawn by `make_drop.py`, which is deterministic and uses no generation
service and no third-party material. Neither is bundled or approved.

| File | Margin | Checker | In game (node is r·1.4 × r·2.8 pt, r = 6–11) |
|---|---|---|---|
| `art/review/flagships/carWash/carwash_drop.png` | 24 px (the current flagship rule) | **PASS** | drop is only 16 of the texture's 64 px wide, so about 2–4 pt wide on screen: smaller than the current glow fallback |
| `art/review/proposals/carwash_drop_fit/carwash_drop.png` | 4 px (as used by the bundled obj_* art) | fails the 24 px rule (by design) | fills the 1:2 node: about 10–14 pt wide, reads as a drop |

**Spec conflict for the owner:** a 24 px margin on a 64×128 particle texture leaves a 16×80 box. CarWashScene scales the
whole texture to the drip node, so a spec-exact drop is tiny. Either relax the margin for particle textures
(drop/foam/sparkle) to about 4 px, or keep the spec and accept a small drop. The checker was not changed.
