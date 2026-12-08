# Baby triceratops happy clip: exact planted-foot contact repair (review-only; nothing adopted)

Branch `claude/dino-trike-happy-exact-contact`, base `9eca9a9` (`claude/dino-nursery-candidate-05`). This is the exact-contact method of the longneck (`1ef6615`) and T-rex (`88e2513`) repairs. Here it is applied **after the fact** by `repair_contact.py`, so the original frames and `../dinoTrikeHappy/make_trike_happy.py` stay byte-identical.

- **Output:** `art/review/proposals/baby_triceratops_happy_exact_contact/spec/` (760×900) and `fit/` (689×848), each with frames 00..07 and `manifest.json`. Manifests pin the original hashes and the repair tool's sha256 (`0d9274d7e65af86a4f70475314be283963472d7ec85caca19050fb79b3359035`).
- **Rule.** Let `bot` be one past frame 00's lowest visible row. In each moving frame:
  - rows ≥ bot−10 are frame 00's bytes;
  - rows bot−24..bot−11 cross-fade into them;
  - rows < bot−24 (spec 850, fit 820) are the original bytes.

  Frame 00 is a byte copy: spec `62ad8aec…`; fit = the accepted still `2f6283d2…`.

## Measured contact (row, first x, last x, pixels; alpha > 8)
| set | frame 00 | moving frames before (pixels) | after |
|---|---|---|---|
| spec | [873, 369, 384, 8] | 9 / 9 / 8 / 9 / 8 / 9 / 8 (spans equal) | all [873, 369, 384, 8] |
| fit | [843, 334, 348, 7] | span 333..349, 9 / 9 / 9 / 9 / 9 / 9 / 9 | all [843, 334, 348, 7] |

## Results
- **`verify_exact_contact.py`: 18/18 pass.** Output: `verify_output.txt`, `results.json`. Contact is measured with its own code.
  - inventory: no other triceratops repair or expression work on 50 branches;
  - originals untouched (21 files equal to 9eca9a9; the still equals production);
  - manifest hashes, frame 00 copies and exact contact in all frames;
  - **above-boundary identity**: rows < 850 (spec) and < 820 (fit) byte-identical in every frame. Changes are confined to spec rows 850..874 and fit rows 820..844;
  - visible silhouette changes only inside the foot band: 230 / 384 px across 7 frames;
  - canvas and margin bands kept;
  - deterministic rebuild;
  - every loop step within 0.02 of the original; loop 07→00 unchanged (7.49 / 7.78).
- **Unchanged checker 8a38a65.**
  - Repaired spec folder: 8 pass, 0 fail.
  - Repaired fit folder: **all 8 rejected** ("is 689x848, expected 760x900"), as designed.
- **Original `qa_trike_happy.py` (unchanged) on the repaired sets: RESULT pass.** Output in `layouts/`. Across the 14 adaptive windows: on screen 14/14, safe area 14/14, overlap-free 14/14. The spec canvas's clip-start jump (8.4% narrower, 4.9% shorter) is unchanged; it is the open canvas decision.

**Limits.**
- Review-only: no canvas adopted, nothing integrated or approved, and no build or device run.
- The eat clip (candidate-06, `e0efe07`) has the same kind of drift and is not repaired here.
- The fit set's faint 4 px band alpha (max 4 in moving frames, nothing visible) is unchanged from the original.

| set | frame | sha256 |
|---|---|---|
| spec | `baby_triceratops_happy_00.png` | `62ad8aecaac7121769cb5df26a44187d75b375555b55fec3ddee1802862df7b4` |
| spec | `baby_triceratops_happy_01.png` | `679bfe318457c49d15d49fa4d74101337c9c2e2fdb795fa702e3cf1c96b1121d` |
| spec | `baby_triceratops_happy_02.png` | `ddfc847a3e99f8a4271f97526c8b417fc34d86ee01f0cc34e66370880608246c` |
| spec | `baby_triceratops_happy_03.png` | `fbe0e3b0619aaf5ddd62e9a219827b9a78783083d8f0cd63be1ddba713220277` |
| spec | `baby_triceratops_happy_04.png` | `0e2b1c91ec895fb18794dab5bef4085962908364dcddd26074bf9d981acbdc56` |
| spec | `baby_triceratops_happy_05.png` | `c97679870bf58544fda548928816ceeaff821b309c4df918a5d09be2d1fe7ce7` |
| spec | `baby_triceratops_happy_06.png` | `23ae8b6ffde0138baf5cd2e6129f436055def0036e4e17f041d991ac08382d59` |
| spec | `baby_triceratops_happy_07.png` | `28e4b6707e09c1307d6b548ca1ae45caa60270a4097cdfe08fb4141d1918fa43` |
| fit | `baby_triceratops_happy_00.png` | `2f6283d2c4e1260eda7d19b354b23acfa9d13b5b0093d85f685fab3544ec4934` |
| fit | `baby_triceratops_happy_01.png` | `1e3cb5787cf3162213180ebf5fc3650261443c504b64bb87ec34b63b6ce64507` |
| fit | `baby_triceratops_happy_02.png` | `f3d8c28572c23648ef9e129703ba032849b9d14b5964ccfd4eb9b0b9897b8f29` |
| fit | `baby_triceratops_happy_03.png` | `cf9aeed1e1146882bace5788dd399d328e5c984c3e1cb463fbf12041c65f2dc9` |
| fit | `baby_triceratops_happy_04.png` | `5e498f2ec106d241c9737e57a3cfd81b4b96fe9f15672d7b47be39cb0948897c` |
| fit | `baby_triceratops_happy_05.png` | `731920c3f84471027c42293b350d4a66cf7c794eeb0e040accd9d1f781c909ef` |
| fit | `baby_triceratops_happy_06.png` | `831a89726e4d525dacb6960d6da3c9d46301443cfb1b33411fcb0b0813f28e3f` |
| fit | `baby_triceratops_happy_07.png` | `5d804118763dd147ab285b1d0727c712de3143dab2f00ef6067338ee95ad4193` |
