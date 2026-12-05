# Oopsy reference (pending, not bundled)

| File | Received | Size | sha256 | Status |
|---|---|---|---|---|
| `source/oopsy_reference_front.png` | 5 Dec 2026, supplied with the owner's homepage direction (a generated visual candidate derived from Deep's homepage reference) | 1254×1254 RGBA, transparent | `e7f9c102c51d543b0b1c993d7e1f8506af3eeda57a9b12c418cb8c7161f59b0b` | **Pending owner approval.** Kept untouched as the character reference for the Oopsy layers in `docs/OOPSY_HOME.md`. Not bundled in the app and not placed near any approved file. |

Notes for review: the face shows one small front tooth and dark eye outlines; the home and personality specs keep
Oopsy friendly (no sharp teeth, no claws). Deep decides whether this is the final Oopsy design.
| `source/oopsy_fun_world_background.png` | 5 Dec 2026, early landscape world scene from the art contributor | 1672×941 RGB | `cf809cbed850e587416f2e1911f6c042c934513d660e48c34915235cef5a08dd` | **Pending review only.** Not bundled. |
| `source/oopsy_learning_world_background.png` | 5 Dec 2026, early landscape world scene from the art contributor | 1672×941 RGB | `a601a80ebade9a0670ec0f3fed94f6c936aa528be1882132ca717520c78af578` | **Pending review only.** Not bundled. |

Crop assessment of the two world scenes (measured, nothing changed):
- Composition works for a wide view: busy detail at both sides, a calm middle (lightness spread 12 fun, 16 learning
  across the middle 80 % of a portrait crop), a clear path or floor leading into the world.
- As the specified portrait library (2048×2732) a centre crop keeps only 42 % of the width, so the houses, swings,
  bookshelves and arches are lost and only the plain path or floor stays; it would also need 2.9× enlargement.
- As the arch doorway (1290×2070) the crop keeps 35 % of the width and needs 2.2× enlargement.
- As a wide variant (2732×1536) nothing is cut, but it needs 1.6× enlargement.
- Recommendation: keep these as the look-and-feel reference; supply the doorway and library layers at their native
  sizes, with the side detail moved inwards so it survives the portrait shape.
| `source/oopsy_logo.png` | 5 Dec 2026, from the art contributor | 1600×560 RGBA | `f6d8d883447363159182a5e191b9bfa9c24c662c6a530bcfebb8ec41e979b89e` | **Pending owner approval.** Not bundled yet. |
| `source/oopsy_home_bg.png` | 5 Dec 2026, from the art contributor (upscaled from a 1254 px original) | 2732×2732 RGB | `72eb992f72f02d503b73cc8dc875e7586a44e74b103a416a7eae106bf5a3b037` | **Pending owner approval.** Not bundled yet. |

Validation of the logo and home background (measured, nothing changed):
- `oopsy_logo`: exact 1600×560 (aspect 2.86, as specified); real transparency (34 % fully clear, 0.9 % soft edge
  pixels, every border row and column fully clear); subject box x 80-1523, y 14-550, so the letters come within 14 px
  of the top and 10 px of the bottom: fine for the title band (it is fitted, never cropped). It reads "OOPSY" with the
  tagline "Oops! I’m Learning!"; the full name "Oopsy’s Fun & Learning World" is not in the artwork, so VoiceOver keeps
  saying the full name and tagline (already wired). Deep decides whether the short wordmark is the logo.
- `oopsy_home_bg`: exact 2732×2732 RGB; centre is calm (lightness spread 20 over the middle 60 %, 17 over the middle
  40 %), busy detail (tree house, rainbow, flowers) sits at the sides as asked. On a phone in portrait the view keeps
  the middle 46 % of the width (x 737-1995), so the tree house is cropped away there and shows on iPad and landscape.
  It was upscaled about 2.2× from 1254 px, so fine detail is soft (mean edge strength 2.5); acceptable for a
  background, a native-resolution render would be sharper. The horizon sits at about 66 % of the height; the doors
  stand on the grass below it.
- Bundling plan: once Deep approves the preview art, both files are bundled under the exact names `oopsy_logo` and
  `oopsy_home_bg`; the Oopsy home already loads them by those names (developer-only), and nothing else changes.
