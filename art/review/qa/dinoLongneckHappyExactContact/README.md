# Longneck happy clip: exact-contact repair (review-only; no canvas adopted)

Branch `claude/dino-longneck-happy-exact-contact`, base `dc28765` (`claude/dino-nursery-candidate-01`).

- **What changed.** Frames 01–07 of both existing sets were regenerated so their base contact matches their own frame 00 exactly (alpha > 8 rule, as in the egg-wobble exact-anchor QA):
  - spec set: row 873, span 228..269, 42 px;
  - fit set: row 895, span 225..253, 20 px.

  In dc28765 the moving frames had contact pixel counts of 44/42/42/43/43/44/42 (spec) and 45/30/22/24/24/28/24 (fit).
- **Generator** (`../dinoLongneckHappy/make_happy.py`, sha256 `ed2f70eede6863eef87021b06dcff2dddffebb01c6d2ae586070957e3150587f`).
  - The x-scale fades in from the feet over the lowest 12% of the height, so the feet are never narrowed.
  - The lowest 10 rows are frame 00's own pixels, cross-faded over 14 rows into the warp.
  - Frame 00 of each set is produced exactly as before. The motion table is unchanged, and there are no blink or smile pixels.
- **Not changed.** Both frame 00s are byte-identical to dc28765 (fit frame 00 = the accepted still `e329aa02…`). The production still, the spec, the checker and the app are untouched. The spec set (760×900) and fit set (764×900) stay in their own folders. **Neither canvas is adopted or chosen here.**

## Results
- **`verify_exact_contact.py`: 15/15 pass.** Output: `verify_output.txt`, `results.json`.
  - exact contact in all 14 moving frames;
  - frame 00 identity and the manifests;
  - spec 24 px band clear. In the fit set, nothing visible sits in the still's 4 px band. The faint alpha maxima there are [2, 6, 2, 6, 6, 6, 6, 6], against dc28765's [2, 6, 6, 7, 6, 7, 6, 7]; the still itself has 2;
  - deterministic rebuild;
  - motion steps within 0.1 of dc28765, and the loop 07→00 unchanged.
- **Unchanged checker 8a38a65.**
  - Spec folder: 8 pass, 0 fail.
  - Fit folder: **all 8 frames rejected** ("is 764x900, expected 760x900"), as designed. It is a proposal against the current CSV rule.
- **Original `qa_happy.py` (unchanged): RESULT pass.** It places both sets in all 14 adaptive windows: on screen 14/14, safe area 14/14, overlap-free 14/14. The spec set's 6.3% size jump at clip start is unchanged and still needs an owner canvas decision. The only output change from dc28765 is frame 07's palette distance: 0.011 → 0.010.

| set | frame | sha256 |
|---|---|---|
| spec | `baby_longneck_happy_00.png` | `949c3ddbd7fb4e2aff91faf4a4886889d8ad699b7ee44b78e596d5e6d99bfc88` |
| spec | `baby_longneck_happy_01.png` | `d225a2eb0a072c6ee46e1cccaef1bc2222e966a4b5631ce6fbb4539e3cededf4` |
| spec | `baby_longneck_happy_02.png` | `8d14807e6f03289414e79c28f43c80d301a31e6e836eb0d44721b6e3e03bb84a` |
| spec | `baby_longneck_happy_03.png` | `f8285c52ff75b4a878fb2378c286b72e3201c2c445d7703208c6c9970f122940` |
| spec | `baby_longneck_happy_04.png` | `bc4422174acc90543b30691ab5f1642bbc88a1e765aac2a577f5b140b339070c` |
| spec | `baby_longneck_happy_05.png` | `c3167270894bd1960d7b00ff7aee441019a9613717058c073fe09a91079761ee` |
| spec | `baby_longneck_happy_06.png` | `efc8050f79aa6f3430d25c0a631faafa0c92bbaac7849be739a8c50305a6fc99` |
| spec | `baby_longneck_happy_07.png` | `f7b5c5fa860b65735f6885d0975c4b48c9c91f7e8878901153e90b475dd6c818` |
| fit | `baby_longneck_happy_00.png` | `e329aa02d3518b7636d5da168005152ffd0d6e75caf943951a98cf4cd47ab5d9` |
| fit | `baby_longneck_happy_01.png` | `febe17526a03b3f148d18d5abff5210f4582902f56468b2771cb84c5ec51b463` |
| fit | `baby_longneck_happy_02.png` | `776a326531d0fc71ba1c020015a0a92ff6ef69f20a248f9fd7332833cc2a3963` |
| fit | `baby_longneck_happy_03.png` | `794d23347e7ed394f76eba882a3ac73c48235b1693153fe1dbce153dd2760e17` |
| fit | `baby_longneck_happy_04.png` | `80c26b53ca7e83ce8f4037664fe13eb845fdb2ff90c22542a2684eac9ca44546` |
| fit | `baby_longneck_happy_05.png` | `3202eaa03c01792dad3f91d11e645c98d0c90ae58ca692155c5bd483c420508b` |
| fit | `baby_longneck_happy_06.png` | `9468de7e4cb5ab6bcb1ee4a42b873844e9e0adece270a921f7fada4be3be9482` |
| fit | `baby_longneck_happy_07.png` | `c316ddf968c0ec3762d8b9865ae55f05504bd8f4151586f4c5089fee509ae3d6` |
