# Baby longneck eat clip: exact planted-foot contact repair (review-only; nothing adopted)

Branch `claude/dino-longneck-eat-exact-contact`, base `065f90145f56dae0bac7ff77bf98de208e555a05` (`claude/dino-nursery-candidate-02`). That ref was resolved from the pin in the Dino Nursery supplement `08d0e20` and equals the remote head.

It uses the separate post-processing method of the verified triceratops eat repair (`fb156ce`). `repair_contact.py` differs from that tool only in names and docstring. The original frames, manifests and `../dinoLongneckEat/make_eat.py` stay byte-identical.

- **Output:** `art/review/proposals/baby_longneck_eat_exact_contact/spec/` (760×900) and `fit/` (764×900), each with frames 00..07 and `manifest.json`. Manifests pin the original hashes and the tool's sha256 (`e4fda3ae8372ce77028d52942eecab2f619e25fc96fbb4b2c5e52eea1e70632e`).
- **Rule:** in moving frames, rows ≥ bot−10 are frame 00's bytes and rows bot−24..bot−11 cross-fade. Rows < bot−24 (spec 850, fit 872) are the original bytes.
- **Frame 00 byte copies:** spec `949c3ddb…`; fit = the accepted still `e329aa02…`.

## Measured contact (row, first x .. last x / pixels; alpha > 8)
| set | frame 00 | moving frames 01..07 before | after |
|---|---|---|---|
| spec | [873, 228, 269, 42] | 227..269/43, 227..269/43, 227..269/43, 227..269/43, 227..269/43, 227..269/43, 228..269/42 (row 873) | all equal frame 00 |
| fit | [895, 225, 253, 20] | 224..253/24, 224..253/24, 224..253/24, 224..253/24, 224..253/24, 224..253/24, 224..253/24 (row 895) | all equal frame 00 |

## Results
- **`verify_exact_contact.py`: 18/18 pass.** Output: `verify_output.txt`, `results.json`. Contact is measured with its own code.
  - inventory: no other longneck eat repair on 50 branches;
  - originals untouched (21 files equal to 065f901);
  - hashes and original hashes, frame 00 copies, and exact contact in all 16 frames;
  - **above-band identity**: changes are confined to spec rows 851..874 and fit rows 873..897;
  - silhouette changes only in the foot band: 122 / 362 px across 7 frames;
  - canvas and bands kept;
  - deterministic rebuild;
  - steps within 0.01 of the original, and loop 07→00 unchanged (9.05 / 9.47).
- **Unchanged checker 8a38a65.**
  - Repaired spec folder: 8 pass, 0 fail.
  - Repaired fit folder: **all 8 rejected** ("is 764x900, expected 760x900"), as designed.
- **Original `qa_eat.py` (unchanged) on the repaired sets: RESULT pass.** Output in `layouts/`. Across the 14 adaptive windows: on screen 14/14, safe area 14/14, overlap-free 14/14. The spec canvas's 6.3% size jump at clip start is unchanged; it is the open canvas decision.

**Limits.**
- Review-only: no canvas adopted, nothing integrated or approved, and no build or device run.
- Spec frame 07 was already exact. It is still processed, which changes no visible contact (rows 851..874 only).
- The fit set's faint 4 px band alpha is no higher than the original (max 6 against the original's 7; the still has 2), and nothing in it is visible.
- The T-rex eat clip (`046ed10`) is still unrepaired.

| set | frame | sha256 |
|---|---|---|
| spec | `baby_longneck_eat_00.png` | `949c3ddbd7fb4e2aff91faf4a4886889d8ad699b7ee44b78e596d5e6d99bfc88` |
| spec | `baby_longneck_eat_01.png` | `d25905759a6411cc9f8264a090eaea75577597c511748e4076a1518050ec5ace` |
| spec | `baby_longneck_eat_02.png` | `d25ab43650994069e7a65117c4adf01ffbb8b4874e83b916d1089182f7421808` |
| spec | `baby_longneck_eat_03.png` | `2ee608b58c423a125bccf90e1ab959d208a166396617dcbcca9dfc15cc7fe675` |
| spec | `baby_longneck_eat_04.png` | `33bca3662a7c478363b4c07639ee3a62cfe449788e982ecf41ec6a09d6583f3d` |
| spec | `baby_longneck_eat_05.png` | `12e16b0b2ea347023282fbb12bbb4125031e313b7d7d78688d8fb87166701a99` |
| spec | `baby_longneck_eat_06.png` | `65b5bde600d33b4ebf151b2e281545f787d48672bd75be1db4673856f58e7600` |
| spec | `baby_longneck_eat_07.png` | `1445ffa08a9c6e09e4eba8795df1798af5ef912bace690db5fa4b4cf0a4cb4eb` |
| fit | `baby_longneck_eat_00.png` | `e329aa02d3518b7636d5da168005152ffd0d6e75caf943951a98cf4cd47ab5d9` |
| fit | `baby_longneck_eat_01.png` | `14d5ffcfb2150c18f88f6215f560e3ef2a2cf5c7acbdafdcc7bcaba2bf351b87` |
| fit | `baby_longneck_eat_02.png` | `b75be11169f73e59e30c6d7270b72313be78547ecbc5cd9efb96949e750ddb9a` |
| fit | `baby_longneck_eat_03.png` | `47cedb9a5abc452ca0f3834a2037720e2cdbef43f5841c7768afe575e7995ecc` |
| fit | `baby_longneck_eat_04.png` | `bdfe8a23cf8bf16071cb3dc778972e944eab03f31ee1419738d4e4e791fcdac8` |
| fit | `baby_longneck_eat_05.png` | `e5f754cf262db14329cf81fa26c01c25a03624aa84d43417a56f4f584936c098` |
| fit | `baby_longneck_eat_06.png` | `93090271f3e6ac51808ce502de113f7a1a7214e80fb4f24a09ce97674c837c5d` |
| fit | `baby_longneck_eat_07.png` | `27d9d34cd2cb7ae7628d961d77b8ebdba1bf5f1b2d5b4f23356be2613a03ac78` |
