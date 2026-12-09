# Baby T-rex eat clip: exact planted-foot contact repair (review-only; nothing adopted)

Branch `claude/dino-trex-eat-exact-contact`, base `046ed101d116dea8ba3197258f519e120fa79d20` (`claude/dino-nursery-candidate-04`). That ref was resolved from the pin in the Dino Nursery supplement `08d0e20` and equals the remote head.

It uses the separate post-processing method of the verified longneck eat (`5449105`) and triceratops eat (`fb156ce`) repairs. `repair_contact.py` differs from the longneck tool only in names and docstring. The original frames, manifests and `../dinoTrexEat/make_trex_eat.py` stay byte-identical.

- **Output:** `art/review/proposals/baby_trex_eat_exact_contact/spec/` (760×900) and `fit/` (610×884), each with frames 00..07 and `manifest.json`. Manifests pin the original hashes and the tool's sha256 (`19f10b18759849ff4d473c37bdb8aa593e6b7f542baf180fcfa1d68c60f0750c`).
- **Rule:** in moving frames, rows ≥ bot−10 are frame 00's bytes and rows bot−24..bot−11 cross-fade. Rows < bot−24 (spec 850, fit 856) are the original bytes.
- **Frame 00 byte copies:** spec `0a079a54…`; fit = the accepted still `1708db0b…`.
- **Pre-check:** this eat clip's generator keeps the tail still, so only the bounce (under 1 px in the band) moves the lowest rows. The mean difference there was 0.6–7.2 levels. A visual check of frame 03, which has the most change, shows no ghosting.

## Measured contact (row, first x .. last x / pixels; alpha > 8)
| set | frame 00 | moving frames 01..07 before | after |
|---|---|---|---|
| spec | [873, 310, 361, 22] | 310..361/23, 310..361/23, 310..361/23, 310..361/23, 310..361/23, 310..361/23, 310..361/22 (row 873) | all equal frame 00 |
| fit | [879, 232, 285, 21] | 232..285/24, 232..285/24, 232..285/24, 232..285/24, 232..285/24, 232..285/24, 232..285/23 (row 879) | all equal frame 00 |

## Results
- **`verify_exact_contact.py`: 18/18 pass.** Output: `verify_output.txt`, `results.json`. Contact is measured with its own code.
  - inventory: no other T-rex eat repair on 50 branches;
  - originals untouched (21 files equal to 046ed10);
  - hashes and original hashes, frame 00 copies, and exact contact in all 16 frames;
  - **above-band identity**: changes are confined to spec rows 851..874 and fit rows 857..880;
  - silhouette changes only in the foot band: 326 / 637 px across 7 frames;
  - canvas and bands kept (fit faint band max 5 = original = the still's own);
  - deterministic rebuild;
  - steps within 0.01 of the original, and loop 07→00 unchanged (12.73 / 13.08).
- **Unchanged checker 8a38a65.**
  - Repaired spec folder: 8 pass, 0 fail.
  - Repaired fit folder: **all 8 rejected** ("is 610x884, expected 760x900"), as designed.
- **Original `qa_trex_eat.py` (unchanged) on the repaired sets: RESULT pass.** Output in `layouts/`. Across the 14 adaptive windows: on screen 14/14, safe area 14/14, overlap-free 14/14. The spec canvas's clip-start jump (22.3% narrower, 4.9% shorter) is unchanged; the owner has ruled it unacceptable for production, and it is the open canvas decision.

**Limits.**
- Review-only: no canvas adopted, nothing integrated or approved, and no build or device run.
- Spec frame 07 was already exact. It is still processed, which changes no visible contact.
- With this repair, every one of the six baby clips has an exact-contact candidate.

| set | frame | sha256 |
|---|---|---|
| spec | `baby_trex_eat_00.png` | `0a079a5487cebc25de5672240b4495a408d67ab064e16244594c2b1dde5a6f38` |
| spec | `baby_trex_eat_01.png` | `08c83f0cb0fa6eb6a2cf30023189e0b7bfe5624a051bded23c1da4e18ed47123` |
| spec | `baby_trex_eat_02.png` | `4f868b85c8b52586d51cbd7493e8fae8ed1138557d2bac12231b14173346455a` |
| spec | `baby_trex_eat_03.png` | `bd2f1666ca60e36de41db43f9fb101d6bc7a8dda98aecfc132606eb3da4f4b8a` |
| spec | `baby_trex_eat_04.png` | `a4449f032977d596bfa490871a52917705e551b880b418c434a22f004139d0e8` |
| spec | `baby_trex_eat_05.png` | `1bde62361928987a750528e95def71e088c8b69524b8f1a6a6749eef3a5ce725` |
| spec | `baby_trex_eat_06.png` | `f945339ca557420c83081b507b17ccaff5dded2ad78ee3a675db8c4cf7cc7526` |
| spec | `baby_trex_eat_07.png` | `1c6c70f2c0b6cc2d62f5982b7c545431c3092be6f15acf4663da87020936c72f` |
| fit | `baby_trex_eat_00.png` | `1708db0b8b6b0701e9429b058cd0193a750f91ce7a8bc16320a0634305830c55` |
| fit | `baby_trex_eat_01.png` | `9b11f3c0ab9be48234d0b466577d337ad6770610c846dc4de01536aa35a1dfee` |
| fit | `baby_trex_eat_02.png` | `0ded8c9ff2bd56ae67bb01b421a6c46c616afe3119cbff14497f7569e82283c1` |
| fit | `baby_trex_eat_03.png` | `fa886ab3c9c3e6e7f6e65e2aa9f685ff7282bbbcda8f28d1a03545aa57eff34a` |
| fit | `baby_trex_eat_04.png` | `30866fccd4b932d7cf3247238e1a77ca125016e0fade5e8c79df9e5366c9254c` |
| fit | `baby_trex_eat_05.png` | `49675576490c35de0c8ceabd29ce72e54fa22736429b3aa0bf8f56ab6a5626d5` |
| fit | `baby_trex_eat_06.png` | `55718497424d2636f99dfbb074b3b9ab991766140a2cf456044cb572e7408303` |
| fit | `baby_trex_eat_07.png` | `20f1d8f26e29bea64571563ee3847af6e40820cea7d9c79d8d25648eff78c79a` |
