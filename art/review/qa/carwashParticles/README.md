# Car Wash particle group: carwash_foam + carwash_sparkle (review-only candidates)

**Spec inventory** (premium/wonderverse `art/handoff/flagship_assets.csv`): `carwash_foam.png` 128×128 ·
`carwash_drop.png` 64×128 · `carwash_sparkle.png` 128×128, all transparent RGBA with a 24 px clear margin.
Purpose: particle textures (foam, water drop, shine). There are three items, as the task expected.

| File | Status | Ref |
|---|---|---|
| `carwash_drop.png` | already a candidate; **reused unchanged, not copied here** | `claude/carwash-drop-candidate` @ `2f08c29`, sha256 `9659ccad…` |
| `carwash_foam.png` | **new here**: four glossy foam bubbles, cream bodies, sky-blue/lilac rim | this branch |
| `carwash_sparkle.png` | **new here**: glossy butter-yellow four-point twinkle, white core, cream/soft-gold rim, two tiny twinkles | this branch |

`art/review/flagships/carWash/manifest.json` lists the two new files with SHA-256 and records the reused drop by ref
and hash. Both new files are centred (centre pivot), contain no text, and have no red or dark colours.

**Made with:** `make_particles.py` (sphere and star height fields, diffuse and specular light, 8× supersampling;
numpy and Pillow; deterministic). No image service, photos or third-party art.

**Checks:**
- `check_flagship_candidates.py art/review/flagships/carWash --game carWash`: 2 supplied, 2 pass, 0 fail. The drop
  is listed as still to deliver because it lives on its own branch; the roller, mud and arch are also listed.
- `check_art_isolation.py`: passes.
- `qa_particles.py`: alpha and edge checks pass.
  - The margin is clear, the art is centred, and clear pixels carry no colour.
  - No edge pixel is darker than the art's own colours (0%).
  - Contrast against white paint: foam 71 levels, sparkle 52 levels.

**Composition:** the particles are shown over the real car and the real `carwash_bg`, using the real layout model,
in all 14 iPhone / iPad / Split View / Slide Over / Stage Manager / Duo windows. Sizes are what the scene's Burst
emitter would draw: foam 56 pt, sparkle 40 pt; the drops are drawn at the scene's 1.4r × 2.8r size (r 6–11).
See `particles_layouts_1.jpg`, `particles_layouts_2.jpg`, `particles_closeup_iphone.jpg` and
`particles_on_backgrounds.png`.

**Scene support today:**
- `carwash_drop`: `CarWashScene` loads it when it is bundled.
- `carwash_foam` and `carwash_sparkle`: **not** loaded. Foam and shine come from `Burst.emit(.foam / .sparkles)`,
  which uses the generated bubble texture and the SF Symbol "sparkle", tinted with `particleColorBlendFactor = 1`.
  Using these files needs a code change, and the tint would have to be switched off to keep their colours, so it
  needs owner approval.
- The 24 px rule also makes the drop small on screen (see that branch's notes).
