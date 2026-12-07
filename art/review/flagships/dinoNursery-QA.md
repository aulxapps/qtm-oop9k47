# Dinosaur Nursery tub QA

- Asset: `dino_tub.png`
- Spec canvas: 1024 × 768 transparent PNG (RGBA)
- Visible content bounds at alpha > 8: `(27, 268)–(997, 739)`
- Clear margins (left, top, right, bottom): `27, 268, 27, 29 px`
- Horizontal centre: `512.0 px` on a `512 px` canvas centre
- SHA-256: `65255e76b554b780c22d680cf168e19ab43da4bdd9e09fbeb233eef080ee6561`
- Official `scripts/check_flagship_candidates.py --game dinoNursery`: 1 supplied, 1 pass, 0 fail. It reports the nest as missing because the nest remains isolated on its own review branch.
- Visual palette scan: 0 vivid-red pixels; 0 coral pixels. Only 80/301,349 alpha-visible pixels fall below the conservative dark-pixel threshold, confined to subpixel edge remnants rather than a dark design element.
- Visual review: empty shallow basin, rounded toddler-safe silhouette, soft glossy mint/aqua/cream/lavender materials, no face, text, logo, creature, water or props. Full object is visible with a large top-safe area and scales cleanly for portrait/landscape phone, iPad and Duo layouts.
- Scope: review-only art. No app code, approved Home art, release branch, build, CI or TestFlight was changed.
