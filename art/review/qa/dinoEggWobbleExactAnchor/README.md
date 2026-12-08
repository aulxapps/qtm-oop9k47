# Dino Nursery wobble exact-anchor QA

This is a review-only QA addendum for `claude/dino-egg-wobble-candidate` at
`edb03a18a41e10d7e5bc6450d608b24f9d2e913a`.

The original QA allowed the bottom row to move by up to three pixels. Its saved
`results.json` records a real shift in every moving frame: spotty and dotty move
from row 795 to 794, while stripy moves from row 795 to 793. That is acceptable
under the old tolerance but does not satisfy the later exact-base requirement.

`verify_exact_anchor.py` adds a fail-closed rule without changing the existing
candidate, generator, manifests, flagship sheet, checker, app code, approval
states or Home. For every egg and every frame it requires:

- 640×820 RGBA and the existing clear 24 px margin;
- the exact frame-00 bottom row;
- the exact frame-00 bottom contact span and contact-pixel count.

Run from the repository root:

```sh
python3 art/review/qa/dinoEggWobbleExactAnchor/verify_exact_anchor.py .
```

The current candidate is expected to fail until the moving frames are rebuilt
with the lower contact patch held byte-stable. A valid follow-up must regenerate
all three six-frame clips atomically, rerun the existing 11 checks plus this
check, and keep frame 00 byte-identical to each `a225b62` still. No production
or native work is authorized by this QA addendum.
