# Baby T-rex happy: blink + tiny smile expression proposal (review-only; nothing adopted)

Branch `claude/dino-trex-happy-expression`, base `88e2513` (the T-rex exact-contact repair). It uses the same design as the longneck proposal (`df24787`) and covers both existing sets, kept isolated. Neither canvas is adopted.

- `art/review/proposals/baby_trex_happy_expression/spec/` (760×900) and `fit/` (610×884) hold frames 00..07.
- `spec_layers/` and `fit_layers/` hold `expr_01..07.png`, the separate face-only layers. **Proposal frame i = repaired frame i + layer i.** Deleting a layer gives back the repaired frame byte for byte.
- Frame 00 is a byte copy: spec `0a079a54…`, and fit = the accepted still `1708db0b…`.
- The repaired frames and `../dinoTrexHappy/make_trex_happy.py` are only read and are unchanged.
- **Blink** over frames 03–05 (0.55, 1.0, 0.45), on each eye's convex hull (whites, iris, pupil, rim and highlight). The upper and lower lids meet on a gentle closed-eye curve.
  - Lid colour is filled in smoothly from the orange fur around the eye; the blush and dark markings are excluded.
  - Fur texture is the snout top's fine fur (still x 270–350, y 150–195), asserted plain: opaque, nothing dark, orange hue. Pale fur tips are included.
  - The lid is shaded toward its edge, with a soft socket shadow at its outer boundary so it reads as a rounded lid.
  - The lid line uses the eye rim's own colour (106.7, 28.2, 7.0).
- **Tiny smile**: upturned curls at the two dimpled corners, measured at (143, 297) and (466, 286), in the dimples' own colour (171.9, 60.3, 12.0). They build over 01–04 and ease out by 07.
- Layers are warped with the clip's own mapping (including the exact-contact revision). Generator: `make_trex_expression.py`, deterministic, numpy/scipy/Pillow, nothing imported.

## Results
- **`verify_expression.py`: 22/22 pass.** Output: `verify_output.txt`, `results.json`.
  - inventory: no other T-rex expression work on 49 branches;
  - every hash matches its manifest, and frame 00 identity holds;
  - reversibility, byte for byte;
  - alpha identical to the repaired frames (silhouette, margins and planted contact unchanged: spec row 873, span 310..361, 22 px; fit row 879, span 232..285, 21 px);
  - tracking proof (the shared mapping reproduces every repaired frame above the contact band);
  - **face-only**: 0 layer pixels outside the warped face region (eye hulls + 6 px, mouth corners r 16) in every frame, all in the top 40% of the character;
  - eyelids within 12 levels of the surrounding fur (spec [5.32, 2.47, 4.42], fit [3.51, 8.09, 10.7]), and every new pixel inside the still's colour range;
  - deterministic rebuild;
  - loop continuity: largest step unchanged, and loop 07→00 unchanged (10.38 / 10.83).
- **Unchanged checker 8a38a65.**
  - Spec proposal folder: 8 pass, 0 fail.
  - Fit proposal folder: **all 8 rejected** ("is 610x884, expected 760x900"), as designed.
  - **Unvalidated by the checker:** the 14 layer files in `spec_layers/` and `fit_layers/`. They are validated only by this QA.
- **Original `qa_trex_happy.py` (unchanged) on both proposal sets: pass.** Output in `layouts/`. Across the 14 adaptive windows: on screen 14/14, safe area 14/14, overlap-free 14/14. The spec canvas's 22.3% narrower jump at clip start is unchanged; it is the open canvas decision.
- `expression_faces.jpg` compares repaired and expression frames for both sets.

**Measurement notes.**
- The longneck QA's "< 3% of the character" size test was a proxy for "face only". The T-rex's eyes are much larger relative to its body (a full blink covers 4.75%), so it failed. It was replaced by the direct and stricter face-region boundary test above. The area is still reported.
- The fur-patch guard first required r − b > 100 everywhere. 0.33% of the snout patch is pale fur tips (r − b 95–100), so the guard now checks for opaque, no dark pixels, and orange hue (r > g > b, r − b ≥ 90).

**Limits.** Review-only. No canvas adopted, nothing integrated or approved, and no build or device run. The smile curls are deliberately tiny, and the closed lid is soft fur rather than a sculpted lid.

| folder | file | sha256 |
|---|---|---|
| spec | `baby_trex_happy_00.png` | `0a079a5487cebc25de5672240b4495a408d67ab064e16244594c2b1dde5a6f38` |
| spec | `baby_trex_happy_01.png` | `ab6b1cc4628d0148e0566c30ef6f1f6271acfea62d79f835094489d6eb502c7f` |
| spec | `baby_trex_happy_02.png` | `83516146f8c1dbe60d3b1a3a9879a1277bd585b02dcf855524c3e971e04b50ef` |
| spec | `baby_trex_happy_03.png` | `4b9a539a47c0e167155fc11bc5ee3c4fc5a80eca1dc85baef42d474602eef5eb` |
| spec | `baby_trex_happy_04.png` | `457aa56fc23d811102b9978f6c82779290e4519e4c416e65143c89071bf864ed` |
| spec | `baby_trex_happy_05.png` | `a52d33aa16fd0a35d4dcc71da877d864763697afffb870d41356c3df86bf5ed1` |
| spec | `baby_trex_happy_06.png` | `c6ebb81b96f0f52ea8c36c1c3ca0bc47fcd2ba5af12225a25514535c323dbbbe` |
| spec | `baby_trex_happy_07.png` | `f3e02e5dba4d12cd4e9d4806409998b2951099b1a7954d2fe60d8099c910d232` |
| spec_layers | `expr_01.png` | `c1f5cd1d5a29ea95c4b1e87d41daddb5c59e34295c56125b8ab1adff0bb79b45` |
| spec_layers | `expr_02.png` | `d84e344fbdc92d7972166349f1bda6846a2b8d342761d4ba817e7c2a3a81a391` |
| spec_layers | `expr_03.png` | `ccff186363be9cadacbe8c00ad34508bf3b1dcf95150fc205018147acea8edbb` |
| spec_layers | `expr_04.png` | `833db669fdd3008ddb3fc5d652ca4fcf91db37634691f59f161c0559e23d7a6a` |
| spec_layers | `expr_05.png` | `a92c7ef568adc540a752528760773fd9f92430856148a169b285287a3a0c69ac` |
| spec_layers | `expr_06.png` | `27eee73988a633d759054c33afc97aaa04537e33007380687f3c718cd05c6704` |
| spec_layers | `expr_07.png` | `2a2040ae6a189b5013180e4aea2e98637f7d2536cd2ca4682a56cc8e745311ab` |
| fit | `baby_trex_happy_00.png` | `1708db0b8b6b0701e9429b058cd0193a750f91ce7a8bc16320a0634305830c55` |
| fit | `baby_trex_happy_01.png` | `471aa69cf4b47254e9ecf74c9af2f23675c1ea6647ac3356ceda7f629dba3a04` |
| fit | `baby_trex_happy_02.png` | `01a1e69c4dcc3a55c9c1efe6c9a7a236ff7d36e4773779b2bf12b49d2b913e1c` |
| fit | `baby_trex_happy_03.png` | `ef959ae4fc298c46d32f60ef31393b38162011fe94897a4642e46e8baef32601` |
| fit | `baby_trex_happy_04.png` | `99d2a13409c8d006ab793ca92cf8d55720139ed0186f7e57c6ab5f0daacaa0b1` |
| fit | `baby_trex_happy_05.png` | `69046f6c179f6039946415f183d11f6bdad3f39129074571699036eddff8acf7` |
| fit | `baby_trex_happy_06.png` | `988e20326c82661572ab31a0e424e730f0c4787d91bb851d9e1c0a15d436afdd` |
| fit | `baby_trex_happy_07.png` | `85b20654eb7db7a4e4440b4308e8806385456c203717cc77d4cd8adf445261b2` |
| fit_layers | `expr_01.png` | `eef195cc066a5b95bede1361efc9624dc90deda323c597ede92251a77598b600` |
| fit_layers | `expr_02.png` | `3431a589dff08f0f8aebde5c96ab907b234cffbeb2e00b53ae2cb98ce38fbb80` |
| fit_layers | `expr_03.png` | `fc5ac753d7e25d6161f2bb635fe9f8de48c1d3d215217c2854bd1b9687147fa1` |
| fit_layers | `expr_04.png` | `4d09ebc990ea5077c39d8155f3679d03d99dabf40bee481b364019d6c24fd730` |
| fit_layers | `expr_05.png` | `de3babb06eb64f4b35589f51e9c4c2b5147cd05fb83f18e88a7917b83880e002` |
| fit_layers | `expr_06.png` | `15b2e5860cc42c32a3691fb133935859451453cd080a5b5cbe4ed07866d32dbb` |
| fit_layers | `expr_07.png` | `3c229a5a8bce1034141d72a9e0dbd477fe70ef8f69d242efb1da74cc5aac8d22` |
