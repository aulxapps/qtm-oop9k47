# Counting basket candidate QA

Run from the repository root:

```sh
python3 art/review/qa/countingBasket/check_candidate.py
```

The check fails closed unless the review folder contains exactly the sprite and
its manifest, the manifest hash matches, the sprite is 1024x768 RGBA, its
visible pixels keep at least 24 px clear on all sides, its bottom sits at row
744, it is horizontally centred, and it contains no strongly saturated red
pixels.

This is review-only artwork. It is not integrated into the app by this branch.
