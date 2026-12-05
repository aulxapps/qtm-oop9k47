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

## Owner correction (5 Dec 2026): the full homepage plate and its layers

| File | Size | sha256 | Status |
|---|---|---|---|
| `source/oopsy_home_plate.png` | 1254×1254 RGB | `e6bcc8492b1e82b0d1b57d02c5c62890b59ef932447fb755eaa75d9ba3df439d` | Pending. Bundled as `Art/Oopsy/oopsy_home_plate.jpg` (developer-only) |
| `source/oopsy_doorframe_fun.png` | 1000×1450 RGBA | `2612a865ce14ee2c79f0aa705a24902e894a846dc21b1b1b0e837fde72b2c4ab` | Pending, not bundled (the plate already shows the frames) |
| `source/oopsy_doorframe_learning.png` | 1000×1450 RGBA | `221c5a0eea66fb490ccfc205476deae8bb154741cbe82df459fc4a87eaadb22c` | Pending, not bundled |
| `source/oopsy_doorleaf_fun.png` | 860×1380 RGBA | `1fe913cc7c194f2a9937996fa8217521dc57acfabdb861532bddf5eeeab90d81` | Pending, not bundled: its design differs from the plate's door (no stars, ribbon label), so the opening uses the leaf cut from the plate to stay seamless |
| `source/oopsy_doorleaf_learning.png` | 860×1380 RGBA | `c59ab0447faf9ea9433801a0f3cf32248e3b69e89d57a67e4ce47a69bba79cd1` | Pending, not bundled (same reason) |
| `source/oopsy_doorway_fun.png` | 1290×2070 RGBA, arch mask (99.5 % clear outside, 100 % opaque inside) | `f2b7857e3d3cbd95b80380b98f16804ab3071fbebfabf5911615e13085a37e43` | Pending. Bundled (developer-only): seen through the opening FUN door |
| `source/oopsy_doorway_learning.png` | 1290×2070 RGBA, arch mask (same) | `a9a085f711eaf61f374d2199a64cbcfb008ed1040c218d449e6263f75435d2a1` | Pending. Bundled (developer-only) |
| `source/oopsy_library_fun_bg.png` | 2048×2732 RGB | `55667e5e4663e42663d082aeff8d5e4c71b9690319e2ed3194e171377b5247b5` | Pending. Bundled (developer-only), behind the FUN games with a 35 % white wash (middle is busy: spread 39) |
| `source/oopsy_library_learning_bg.png` | 2048×2732 RGB | `40a1ad8966f5bc16c55de9849a1070351353efedc246b864adbeef071a7253ce` | Pending. Bundled (developer-only), same wash (spread 40) |

`oopsy_home_bg` is now also bundled (developer-only), softly blurred around the square plate so portrait and wide
windows continue the garden without stretching or cropping the plate. Bundled hashes are in `provenance.json` and
checked by `scripts/check_oopsy.py`. `plate_mockup.png` compares the owner's reference with the layout on a phone,
iPad landscape and narrow Split View, and two door-opening frames.
