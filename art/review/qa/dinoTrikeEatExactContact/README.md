# Baby triceratops eat clip: exact planted-foot contact repair (review-only; nothing adopted)

Branch `claude/dino-trike-eat-exact-contact`, base `e0efe07` (`claude/dino-nursery-candidate-06`). It uses the separate post-processing method verified in the triceratops happy repair (`ac487e3`). `repair_contact.py` differs from that tool only in the clip name and docstring. The original frames, manifests and `../dinoTrikeEat/make_trike_eat.py` stay byte-identical.

- **Output:** `art/review/proposals/baby_triceratops_eat_exact_contact/spec/` (760×900) and `fit/` (689×848), each with frames 00..07 and `manifest.json`. Manifests pin the original hashes and the tool's sha256 (`feb2a8dafcb0564f3303512a2cabc8d786a890af55b89a3895face9c38b8611a`).
- **Rule:** in moving frames, rows ≥ bot−10 are frame 00's bytes and rows bot−24..bot−11 cross-fade. Rows < bot−24 (spec 850, fit 820) are the original bytes.
- **Frame 00 byte copies:** spec `62ad8aec…`; fit = the accepted still `2f6283d2…`.

## Measured contact (row, first x, last x, pixels; alpha > 8)
| set | frame 00 | moving frames before | after |
|---|---|---|---|
| spec | [873, 369, 384, 8] | same span, 9 / 9 / 9 / 9 / 9 / 9 / 8 px | all [873, 369, 384, 8] |
| fit | [843, 334, 348, 7] | span 333..349, 9 / 9 / 9 / 9 / 9 / 9 / 9 px | all [843, 334, 348, 7] |

## Results
- **`verify_exact_contact.py`: 18/18 pass.** Output: `verify_output.txt`, `results.json`. Contact is measured with its own code.
  - inventory: no other eat repair on 50 branches;
  - originals untouched (21 files equal to e0efe07);
  - hashes and original hashes, frame 00 copies, and exact contact in all 16 frames;
  - **above-band identity**: changes are confined to spec rows 851..873 and fit rows 821..844;
  - silhouette changes only in the foot band: 163 / 310 px across 7 frames;
  - canvas and bands kept;
  - deterministic rebuild;
  - steps within 0.01 of the original, and loop 07→00 unchanged (9.81 / 10.10).
- **Unchanged checker 8a38a65.**
  - Repaired spec folder: 8 pass, 0 fail.
  - Repaired fit folder: **all 8 rejected** ("is 689x848, expected 760x900"), as designed.
- **Original `qa_trike_eat.py` (unchanged) on the repaired sets: RESULT pass.** Output in `layouts/`. Across the 14 adaptive windows: on screen 14/14, safe area 14/14, overlap-free 14/14. The spec canvas's clip-start jump (8.4% narrower, 4.9% shorter) is unchanged; it is the open canvas decision.

**Limits.** Review-only: no canvas adopted, nothing integrated or approved, and no build or device run. The fit set's faint 4 px band alpha (max 4, nothing visible) is unchanged from the original.

| set | frame | sha256 |
|---|---|---|
| spec | `baby_triceratops_eat_00.png` | `62ad8aecaac7121769cb5df26a44187d75b375555b55fec3ddee1802862df7b4` |
| spec | `baby_triceratops_eat_01.png` | `210057c86e64f04c10e696fdff7c1d99c55e25de505a773ccfc6db2a86177dbc` |
| spec | `baby_triceratops_eat_02.png` | `91263518d7e4fad96f77e9507b4c0e974f3d7b333ad9f426b428622c725aba72` |
| spec | `baby_triceratops_eat_03.png` | `2a8e514d95cb749009c364a8a0e94c17206beff3655d09fb1a055ab6e1974d98` |
| spec | `baby_triceratops_eat_04.png` | `60950f6459df86734eea90afcccab36dcbaf16383d36bb06f84f74f31350424b` |
| spec | `baby_triceratops_eat_05.png` | `b161d29ccb4ad1edff8f3c4a0aa496af656b49eae22c28d7085f045fa4dd2a29` |
| spec | `baby_triceratops_eat_06.png` | `5f393f29be81b1ecb70d70f318b6071be919a2423a17680ba5f8868a56c17891` |
| spec | `baby_triceratops_eat_07.png` | `db6deaca8f34aa95be2262e6de6eb905272f691afd6f886cb867eb50e3ca2443` |
| fit | `baby_triceratops_eat_00.png` | `2f6283d2c4e1260eda7d19b354b23acfa9d13b5b0093d85f685fab3544ec4934` |
| fit | `baby_triceratops_eat_01.png` | `cc28c610e00c71f5e2f03726b852bf734782202d590f15660859df4c26512b46` |
| fit | `baby_triceratops_eat_02.png` | `fab5ac0a9f36479461c826cf1c5b9ceaefae7edeeaa45cc120bb5c6bb5c0838a` |
| fit | `baby_triceratops_eat_03.png` | `72d104838a1b8e4bfd15fd59ecb2123715199f82b763bb7224078216c71fd977` |
| fit | `baby_triceratops_eat_04.png` | `a719d38ce320a2f634cedd7fb15069279042cabbc75876350397a96c4c3659dc` |
| fit | `baby_triceratops_eat_05.png` | `5d6c09f40fb899abebfc2f1c2be5ee922525622f3345fb953c6c6e05528a2823` |
| fit | `baby_triceratops_eat_06.png` | `50359432d449fdc99446f13541d7d0a03a1441c0b0f591eb235b57b228b25677` |
| fit | `baby_triceratops_eat_07.png` | `82a6084a6cc7a6642de17038807561f9c63beca59e6e5804cbc1bb225e51bc9a` |
