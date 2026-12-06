# count_bg.jpg: Counting Adventure background candidate (review only)

`art/review/flagships/counting/count_bg.jpg` is not bundled and not approved. CountingAdventureScene keeps its drawn
sky-to-meadow gradient until the owner approves the file and it is bundled in a separate commit.

- **Spec:** 2048×3072, JPG q90, opaque, plain light centre 70%. The file is JPEG q90 (standard tables), RGB, opaque, and passes `check_flagship_candidates.py`.
- **Centre 70%:** the box from 15% to 85% of the width and height has luminance from 240 to 255 (mean 248) and almost no edges (max local change 1.1 per pixel).
- **Edges:** sky, clouds and sun sit in the top 15%. Rolling hills and 46 small flowers sit in the bottom 15%, and the hills rise a little into the left and right 15%.
- **Palette:** cream, white, soft light blue, light green, butter yellow and lavender. No pixel is darker than luminance 173, and there is no saturated red.
- **Provenance:** drawn procedurally by `make_count_bg.py` (numpy/scipy/Pillow, fixed seed), and the same bytes come out on every run. No generation service, photos or third-party material were used.
- **Known limit:** the game aspect-fills the background. In iPad landscape it shows mostly the plain centre with a little sky and ground, which is exactly what the spec asks for. The meadow is fully visible in portrait.
