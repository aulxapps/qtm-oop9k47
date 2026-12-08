# Longneck happy: blink + tiny smile expression proposal (review-only; nothing adopted)

Branch `claude/dino-longneck-happy-expression`, base `1ef6615` (the exact-contact repair). It covers both existing sets, kept isolated, and does not adopt either canvas.

- `art/review/proposals/baby_longneck_happy_expression/spec/` (760×900) and `fit/` (764×900) hold frames 00..07.
- `spec_layers/` and `fit_layers/` hold `expr_01..07.png`, the separate expression layers. **Proposal frame i = repaired frame i + layer i.** Deleting a layer gives back the repaired frame byte for byte.
- Frame 00 of each set is a byte copy: spec `949c3ddb…`, and fit = the accepted still `e329aa02…`.
- **Blink** over frames 03–05 (0.55, 1.0, 0.45). The upper and lower lids meet on a gentle closed-eye curve.
  - Lid colour is filled in smoothly from the fur around each eye (multi-scale normalised convolution).
  - Fur texture is the forehead's fine fur (still x 520–610, y 30–110, asserted plain fur), mirrored so there are no seams.
  - The lash line is in the brows' own sampled colour.
- **Tiny smile**: small upturned curls at both mouth corners, in the mouth line's own sampled colour. They build over frames 01–04 and ease out by 07.
- Layers are authored in still coordinates and warped with the clip's own mapping (`../dinoLongneckHappy/make_happy.py` constants and maths), so they move with the head. Generator: `make_expression.py`, deterministic, numpy/scipy/Pillow, nothing imported.

## Results
- **`verify_expression.py`: 22/22 pass.** Output: `verify_output.txt`, `results.json`.
  - inventory: no other longneck expression work on 49 branches;
  - every hash matches its manifest, and frame 00 identity holds;
  - reversibility, byte for byte;
  - alpha channel identical to the repaired frames, so canvas, margins and the exact foot contact cannot change (spec row 873 span 228..269 42 px; fit row 895 span 225..253 20 px);
  - tracking proof: the shared mapping reproduces every repaired frame above the contact band;
  - layers confined to the face, at most 3% of the character;
  - eyelids within 12 levels of the surrounding fur (8.8–11.1);
  - every new pixel inside the accepted still's colour range;
  - deterministic rebuild;
  - loop continuity: steps no larger than the repaired set's, and the loop 07→00 unchanged.
- **Unchanged checker 8a38a65.**
  - Spec proposal folder: 8 pass, 0 fail.
  - Fit proposal folder: all 8 frames rejected ("is 764x900, expected 760x900"), as designed.
  - **Unvalidated by the checker:** the 14 layer files in `spec_layers/` and `fit_layers/`. They are not checker files and are validated only by this QA.
- **Original `qa_happy.py` (unchanged) on both proposal sets: pass.** Output in `layouts/`. Across the 14 adaptive windows: on screen 14/14, safe area 14/14, overlap-free 14/14. Dark pixels drop while the eyes are closed (frame 04 0.52%, against 1.94% at rest). The spec set's 6.3% size jump at clip start is unchanged; it is the open canvas decision.
- `expression_faces.jpg` compares repaired and expression frames for both sets.

**Measurement note.** The first QA run compared new pixels with the spec frame 00's colour range. 8 fur-highlight lid pixels reached blue 255, while that frame tops out at 254 only because downscaling narrows it; the accepted still reaches 255. The reference is now the accepted still's range for both sets.

**Limits.** Review-only. No canvas adopted, nothing integrated or approved, and no build or device run. The smile curls are deliberately tiny, and the closed lid is a soft fur shape rather than a sculpted lid.

| folder | file | sha256 |
|---|---|---|
| spec | `baby_longneck_happy_00.png` | `949c3ddbd7fb4e2aff91faf4a4886889d8ad699b7ee44b78e596d5e6d99bfc88` |
| spec | `baby_longneck_happy_01.png` | `cd78f5a2532679451336c678a7f61d0c275b55dd713d042f1834f49275010ba0` |
| spec | `baby_longneck_happy_02.png` | `443b513efd0a18754a353c32ac794dd4fc19256e82bd0ea2eb4cda880ad9ac49` |
| spec | `baby_longneck_happy_03.png` | `d3eb014767db9ecf4fca653f98604660ce0c745f1fc6a31aa112a848eedf8c74` |
| spec | `baby_longneck_happy_04.png` | `bd58c0949a81157b398c0292229eb0ab9294bb427118aada92a2490d7949d5ef` |
| spec | `baby_longneck_happy_05.png` | `8f3c9e09f7ff7285befe59ef673d88df3aa7bedd3d6f2d2415c816d13de59be4` |
| spec | `baby_longneck_happy_06.png` | `d1ac87841472b80a49b65b4fd9a99f286ea8d3729d20e578c2d0bee6c29f1904` |
| spec | `baby_longneck_happy_07.png` | `80222b819d037962075c545e97aafd967008f9314f96f5c56321ca8d2e807a25` |
| spec_layers | `expr_01.png` | `ad0b5f2603c9b31c593b931177b065f8ace9c00481b8ac4803223e8cc376fa4d` |
| spec_layers | `expr_02.png` | `f7e564d5eb5fe8c1ffe5b75c1e20d07153c4df000c5a505fbe3e93948fedffe2` |
| spec_layers | `expr_03.png` | `807bf6b6880572951178a6633212042f5726141c699acf4109d18faf31d1440f` |
| spec_layers | `expr_04.png` | `353cafaf4c545cc52517818cc3c4ad340c04afe124b7a7bd5d4648dd2df9d0b7` |
| spec_layers | `expr_05.png` | `d53241cc4aaf1a078c24100e628c404b00193cdec280db878de17e90546b46c0` |
| spec_layers | `expr_06.png` | `78ed7f0af086bf64ba3423604e308951bf9ceae88065487e902324e05902b4fa` |
| spec_layers | `expr_07.png` | `014141d43aa86fc90d10aa8a355f1b2bbe1ff1af69a7143f4bd0310ccab7665a` |
| fit | `baby_longneck_happy_00.png` | `e329aa02d3518b7636d5da168005152ffd0d6e75caf943951a98cf4cd47ab5d9` |
| fit | `baby_longneck_happy_01.png` | `eb1416967be2b1f9b81db727c408fed9610b21b49b02f11247836af4f2dfe747` |
| fit | `baby_longneck_happy_02.png` | `7db32d96d1935cd9b3010cd5214fbaedf5d3036bb4e904f32d0ff04547d93b4d` |
| fit | `baby_longneck_happy_03.png` | `0c839182f615c880f627a622191398aff87de151df71ad9bbf7671546612f91c` |
| fit | `baby_longneck_happy_04.png` | `0b5d367fe1a95e06b9e0f0a6f63d13304bc22c2f93121d874f7f4fd06e0667f0` |
| fit | `baby_longneck_happy_05.png` | `ca68f12c3a531d3cb7ed0507b0ac5dde4778d518c0129abffd23c40e7432964c` |
| fit | `baby_longneck_happy_06.png` | `271a12f2faab6fd6f435c068f30f3ae3c2cf2b9ef84303e98009705c9d5535a2` |
| fit | `baby_longneck_happy_07.png` | `a14d5be8595ec362910f780a3e8e484db01c41d23b8b763109cbff0cb24be8e2` |
| fit_layers | `expr_01.png` | `8041bdf846fed5d7057313e23f1b0ac7fe29991786a38b9ec0667a6c02727e7f` |
| fit_layers | `expr_02.png` | `194555077e94e1617e73e7450f1fdad473f247229de11a58588484ec9b2e915a` |
| fit_layers | `expr_03.png` | `23f9c09fc2b085332ee8e3110124666311d2434fdb0033029791e46778003c83` |
| fit_layers | `expr_04.png` | `fa634fac0a76a2b97062b52d96761495e127029a023f3ad5d1f4869c36485974` |
| fit_layers | `expr_05.png` | `2ca577a997567f601c008e55b1633c4d20d171052db27d6e5dfd15b776da6c29` |
| fit_layers | `expr_06.png` | `5a68558ae6cf442557d9f221fce31c42a8b30f705ebe02efd627c3541f728177` |
| fit_layers | `expr_07.png` | `1a434228f5aafca1e0ee25ec7c5d8f578ddb302dcf9e95799787d00c2259f8c9` |
