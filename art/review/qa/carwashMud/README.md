# Car Wash mud group: carwash_mud_0, carwash_mud_1, carwash_mud_2 (review-only candidates)

The files are in `art/review/flagships/carWash/`, all listed in `manifest.json` with SHA-256. Nothing is bundled,
wired in or approved.

**Spec** (premium/wonderverse `art/handoff/flagship_assets.csv`): 512×512, sRGB transparent PNG (RGBA), trimmed with
a 24 px clear margin, soft brown splats; purpose: "dirt the child scrubs off".

| File | State | Coverage |
|---|---|---|
| `carwash_mud_0.png` | heavy: big puffy splat, lobes, a drip, flung drops | 31.6 % |
| `carwash_mud_1.png` | medium: smaller, flatter splat, fewer lobes and drops | 13.0 % |
| `carwash_mud_2.png` | light: a thin, slightly see-through smudge of small dots | 3.8 % |

All three share the same canvas, centre (±0.5 px) and light direction, so a decal can swap state in place.

**Colour:** light caramel "pudding" mud close to the scene's own mud tint, with no red and nothing dark (body luminance
108–243).

**Made with:** `make_mud.py` (metaball height field with glossy diffuse and specular light; numpy, scipy and Pillow; fixed
seeds). It reproduces identical bytes every run. No image service, photos or third-party art were used.

**Checks:**
- `scripts/check_flagship_candidates.py art/review/flagships/carWash --game carWash`: 3 supplied, 3 pass, 0 fail.
  The roller, particles and arch are listed as still to deliver: the roller is on its own branch, the rest were not part
  of this group.
- `scripts/check_art_isolation.py`: passes.
- `qa_mud.py` alpha and edge checks: the margin is clear, fully transparent pixels carry no colour, there is no dark halo
  (edge pixels are at most 10 luminance below the body), the art is centred, and coverage goes heavy > medium > light.
  Result: pass.
- Composition (`qa_mud.py`): the decals are placed on the real car (`vehicle_0_body`, clipped to its silhouette) over
  the real `carwash_bg`, using the real layout model in all 14 iPhone / iPad / Split View / Slide Over / Stage Manager /
  Duo windows. Decals are 79 pt (Split View 1/3) to 168 pt (iPad). See `mud_layouts_1.jpg`, `mud_layouts_2.jpg` and
  `mud_progressive.jpg` (heavy, medium, light, clean).

**Important:** the shipped Car Wash scene does **not** load these files. It draws mud procedurally:
`CarWashSurface` is a 96-column grid tinted (0.62, 0.46, 0.33) that the child scrubs away locally. Using the splats
would need a code change (for example, decals per region that step heavy → medium → light as that region's mud
falls) and owner approval. The decal spots in the composition check are a proposal only. The mock-up draws the car
body without its separate wheel layer, so the wheels show black there.
