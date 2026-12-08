# Baby triceratops happy: blink + tiny smile expression proposal (review-only; nothing adopted)

Branch `claude/dino-trike-happy-expression`, base `ac487e3` (the triceratops happy exact-contact repair). It uses the same design as the longneck (`df24787`) and T-rex (`713b25c`) proposals and covers both repaired sets, kept isolated. Neither canvas is adopted.

- `art/review/proposals/baby_triceratops_happy_expression/spec/` (760×900) and `fit/` (689×848) hold frames 00..07.
- `spec_layers/` and `fit_layers/` hold `expr_01..07.png`, the separate face-only layers. **Proposal frame i = repaired frame i + layer i.** Deleting a layer gives back the repaired frame byte for byte.
- Frame 00 is a byte copy: spec `62ad8aec…`, and fit = the accepted still `2f6283d2…`.
- The repaired frames, the original candidate frames, `make_trike_happy.py` and `repair_contact.py` are only read and are unchanged.
- **Face region (documented and tested):** the eye hulls + 10 px, plus discs of radius 16 px at the smile corners (411, 454) and (519, 448). It reaches at most 219 px from the face centre, so it lies wholly inside the clip's own untouched face radius (235 px around (380, 300)) and never touches the frill.
- **Blink** over frames 03–05 (0.55, 1.0, 0.45); the lids meet on a gentle closed-eye curve.
  - Lid colour is filled in smoothly from the yellow fur around the eye; brows, blush, muzzle and horn are excluded.
  - Fur texture is the forehead's fine fur (still x 380–450, y 170–230), asserted plain fur.
  - The lid reaches 7 px past the eye hull, so its soft edge falls on fur, not on the dark rim.
  - There is a light socket shadow (0.03), and the lid line uses the eye rim's own colour (122.8, 64.8, 15.6).
- **Tiny smile**: upturned curls at the two smile corners, in the smile line's own colour (182.5, 107.4, 37.3). They build over 01–04 and ease out by 07.
- Layers are warped with the clip's own mapping (bounce, nod, frill puff, tail wag). Generator: `make_trike_expression.py`, deterministic, nothing imported.

## Results
- **`verify_expression.py`: 22/22 pass.** Output: `verify_output.txt`, `results.json`.
  - inventory: no other triceratops expression work on 50 branches;
  - hashes, frame 00 identity and reversibility, byte for byte;
  - alpha identical to the repaired frames, so silhouette, margins and exact planted contact are unchanged (spec 873, 369..384, 8 px; fit 843, 334..348, 7 px);
  - tracking proof (the shared mapping reproduces every repaired frame above the contact band);
  - **face-only**: 0 layer pixels outside the face region in every frame;
  - eyelids within 12 levels of the surrounding fur (spec [4.23, 2.27, 3.76], fit [8.11, 6.74, 5.83]), and every new pixel inside the still's colour range;
  - deterministic rebuild;
  - loop continuity: largest step unchanged, and loop 07→00 unchanged (7.49 / 7.78).
- **Unchanged checker 8a38a65.**
  - Spec proposal folder: 8 pass, 0 fail.
  - Fit proposal folder: **all 8 rejected** ("is 689x848, expected 760x900"), as designed.
  - **Unvalidated by the checker:** the 14 layer files in `spec_layers/` and `fit_layers/`. They are validated only by this QA.
- **Original `qa_trike_happy.py` (unchanged) on both proposal sets: pass.** Output in `layouts/`. Across the 14 adaptive windows: on screen 14/14, safe area 14/14, overlap-free 14/14. The spec canvas's clip-start jump (8.4% narrower, 4.9% shorter) is unchanged; it is the open canvas decision.
- `expression_faces.jpg` compares repaired and expression frames for both sets.

**Notes from the work.**
- The first render showed a disc outline around each closed lid: the dark eye rim showed through the lid's soft edge, and the T-rex's 0.10 socket shadow read as grey on yellow fur. The fix was a 7 px lid pad and a 0.03 socket shadow.
- The T-rex QA's extra "top 40% of the character" line failed here because the triceratops face sits below a tall frill (the smile is at about 55% of the height). That line was dropped. The direct face-region and face-radius tests above are stricter; the lowest layer row is still reported.

**Limits.** Review-only. No canvas adopted, nothing integrated or approved, and no build or device run. The smile curls are tiny, and a very faint lid outline remains visible at full zoom.

| folder | file | sha256 |
|---|---|---|
| spec | `baby_triceratops_happy_00.png` | `62ad8aecaac7121769cb5df26a44187d75b375555b55fec3ddee1802862df7b4` |
| spec | `baby_triceratops_happy_01.png` | `cef683d6fdaae6da390ef62e2aec42bba0bf3142eb4d1a93f4b4990a822afa62` |
| spec | `baby_triceratops_happy_02.png` | `57d19c89c43f81b76a18f740d7f78ab308275193a7e9b543f0dc927de3a5ab78` |
| spec | `baby_triceratops_happy_03.png` | `4e0feba1b933d15ae13abea961687b04ee2404faf4fc0b6bf5042023671b2a71` |
| spec | `baby_triceratops_happy_04.png` | `47adc1dc728f45e8638797d25a9a5462763c1c113dfd1b1ae24a32fad84658e5` |
| spec | `baby_triceratops_happy_05.png` | `17faf5d9d9cbfee593054518136837a361f3b2570bcc4cb38b7770d22d5cd2f5` |
| spec | `baby_triceratops_happy_06.png` | `7e2d2ce99c67a0ba12c959d79693f1a031ffce4d00f7bf7766d0d95b15600173` |
| spec | `baby_triceratops_happy_07.png` | `16fc910aeda6352afa756d409bb5ef9b406e0562e89e354f55e8c2e0c5a358d4` |
| spec_layers | `expr_01.png` | `f6d04809adadc6fa990ae7ae67fa701fe927741a2f72c3f5fd7979f254391d0f` |
| spec_layers | `expr_02.png` | `7b7da3a799ff6e9ab52f2926c81ac301907d5f8f5b65359313335cc57a9eab57` |
| spec_layers | `expr_03.png` | `2b2c35641f01201c50a0efe43b7d85b5da5e1d03f6d49e390398df90c070eac3` |
| spec_layers | `expr_04.png` | `2df941dc437e3c6c112d0f6a181e1c528ceae4b83e7a244a85f71e18f0b0d193` |
| spec_layers | `expr_05.png` | `41e853eaa4c277ecce9fb129a501eca36b49b200485f0355ba99560ba3d4512e` |
| spec_layers | `expr_06.png` | `c73d472d28e4aeaf9fe11804a539183dec17847c272cc2ec0330ba1fcedc6b0d` |
| spec_layers | `expr_07.png` | `2620e5581c674df14b3b10dca1860d5b58dfa5f129722ab7f4640d776b3d5a8f` |
| fit | `baby_triceratops_happy_00.png` | `2f6283d2c4e1260eda7d19b354b23acfa9d13b5b0093d85f685fab3544ec4934` |
| fit | `baby_triceratops_happy_01.png` | `fff7ea8d4fb5e3192e7ce4276910b53142616c4aeb18334757b46524a43b4031` |
| fit | `baby_triceratops_happy_02.png` | `dacf2e76c235ebf540e947e98f811893fbd81052a28c0e04fb3e07a93cf0e358` |
| fit | `baby_triceratops_happy_03.png` | `96d43afe5a108e18409e4cb43078ce5e1257e059ce6bd782047538f1af2c337d` |
| fit | `baby_triceratops_happy_04.png` | `b0f6719283c12a30380d59dcc462afe427e6aa790269bc7b9de38b23b1b98995` |
| fit | `baby_triceratops_happy_05.png` | `a9630f915f6b285fd6bb728fe79190ec7adc5c8803d94094e190ca24efcc00f6` |
| fit | `baby_triceratops_happy_06.png` | `6c1bf3d2d04b3ca51a137e1fa818f8e55a55ae48187f38ef69baec7dedec45f7` |
| fit | `baby_triceratops_happy_07.png` | `5c47b15239a11afcc6422dae3b5c220408d590b3904c393fb1372c1f9cfe5367` |
| fit_layers | `expr_01.png` | `5d0941e0090fe765b4a5e94b5156c385fb8f510ab59b24daba61f3b3c68b6360` |
| fit_layers | `expr_02.png` | `10671e5bf0c883899fb0c21a648b17ebd2f85c98a466beefb031eadce21d44ae` |
| fit_layers | `expr_03.png` | `a14edde19ecd5b9a59052e60b48e20cbf34632e9308b90ac5e11c321bb2dcb2b` |
| fit_layers | `expr_04.png` | `8582236bbd6a7ee9c6360e9b87581935801464bdc1cda659bee88a15f24a60e2` |
| fit_layers | `expr_05.png` | `9578760e6a63a7941649ed35c072ceefc26fca23eb742c5480ec74bcb727f307` |
| fit_layers | `expr_06.png` | `5b8d8b64c0e1bcf3d8752226d27e0924eafe4c0a499636330b1dbae033d62e66` |
| fit_layers | `expr_07.png` | `6de3b7ed22f82be53efad43d26ddc7a9e74a6df90f014806e29cb4a104edab6a` |
