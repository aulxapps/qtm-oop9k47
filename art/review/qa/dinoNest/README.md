# Dinosaur Nursery nest candidate QA

Run from the repository root:

```sh
python3 art/review/qa/dinoNest/check_candidate.py
```

The check fails closed unless the review folder contains exactly the sprite and
manifest, the manifest hash matches, the sprite is a 1536x512 RGBA PNG, visible
pixels keep at least 24 px clear on every edge, the nest is horizontally
centred, and no vivid red/coral pixels are present.

This artwork is review-only and is not integrated into the app by this branch.
