# Baby T-rex happy clip: exact-contact repair (review-only; no canvas adopted)

Branch `claude/dino-trex-happy-exact-contact`, base `c4c7d58` (`claude/dino-nursery-candidate-03`). It uses the technique proven in the longneck repair (`1ef6615`).

- **Measured drift at c4c7d58.** Every moving frame kept the base row, but the contact span slid sideways by up to 5 px and the pixel count varied:
  - spec frame 00 row 873, span 310..361, 22 px; moving frames 23/23/22/25/23/24/23 px. Frame 03 was already exact.
  - fit frame 00 row 879, span 232..285, 21 px; moving frames 24/23/23/23/22/23/23 px.

  **Cause:** the tail-wiggle region is centred 70 px above the feet and still moved the ground row (about 37% of the sway).
- **Repair** (`../dinoTrexHappy/make_trex_happy.py`, sha256 `a789c61ae9ac977ba4fbd1dbc5278764ae73ca37ef953a73c4b986caadf49220`).
  - The tail sway fades to zero over the lowest 6% of the height. The tail tip stays planted while the curl still wiggles.
  - The lowest 10 rows are frame 00's own pixels, cross-faded over 14 rows.
  - Frame 00 paths, the motion table, the canvases and the design are unchanged.
- **Now:** every moving frame matches its own frame 00 exactly (spec row 873, span 310..361, 22 px; fit row 879, span 232..285, 21 px).
- **Frame 00s unchanged:** spec `0a079a54…`; fit = the accepted still `1708db0b…`.

## Results
- **`verify_exact_contact.py`: 15/15 pass.** Output: `verify_output.txt`, `results.json`.
  - exact contact in 14/14 moving frames;
  - frame 00 identity, and every hash matches its manifest;
  - spec 24 px band clear;
  - fit set: nothing visible in the still's 4 px band, with faint maximum 5. That equals the still's own bottom rows, which the repair holds byte for byte; three c4c7d58 frames had 4 there;
  - deterministic rebuild;
  - per-frame steps within 0.11 of c4c7d58, and loop 07→00 at 10.38 / 10.83 (was 10.45 / 10.90).
- **Unchanged checker 8a38a65.**
  - Spec: 8 pass, 0 fail.
  - Fit: **all 8 rejected** ("is 610x884, expected 760x900"), as designed. It is a proposal against the current CSV rule.
- **Original `qa_trex_happy.py` (unchanged): RESULT pass.** Output in `../dinoTrexHappy/qa_trex_happy_output.txt`. Across the 14 adaptive windows: on screen 14/14, safe area 14/14, overlap-free 14/14.
  - The spec canvas still makes the T-rex 22.3% narrower at clip start. The owner has said that is unacceptable for production; it is an open canvas decision and is not touched here.

**Measurement note.** My first fit-band rule ("no higher than c4c7d58") failed on frames 04, 06 and 07: 5 against 4. That 5 is the still's own bottom-row value, now held exactly. The rule now allows the higher of c4c7d58's level and the still's own.

| set | frame | sha256 |
|---|---|---|
| spec | `baby_trex_happy_00.png` | `0a079a5487cebc25de5672240b4495a408d67ab064e16244594c2b1dde5a6f38` |
| spec | `baby_trex_happy_01.png` | `7ef75ac37bad1c09ba3203b30493e6dd72dc2c708a0e8fe7488c1b65e91779ea` |
| spec | `baby_trex_happy_02.png` | `1cc0eb0e4d764c972657c45c2c327cf9825f82bee2aa4cc3fab8dbd587533c53` |
| spec | `baby_trex_happy_03.png` | `ab3ba5273f4d97cbc87f27e1e54fcf23a628b402a9d61a8e92c82aff88b1fe50` |
| spec | `baby_trex_happy_04.png` | `6ee0b248cd7e510b51a080edd174eb20dfc946acf2d2f307df6f6c44912fce2f` |
| spec | `baby_trex_happy_05.png` | `54f1bb6c5945b2735556c1cdb7c96e7977262682a3893dbacbcee554f5cb3a9a` |
| spec | `baby_trex_happy_06.png` | `10b7ccaa305fef926a02eb49e35298edaddc32580c9a128b41cfe87066a00e02` |
| spec | `baby_trex_happy_07.png` | `4115ed4eaeb9247e9996121d395598f0e3c29b6edf51d96f23ddd040c826c48a` |
| fit | `baby_trex_happy_00.png` | `1708db0b8b6b0701e9429b058cd0193a750f91ce7a8bc16320a0634305830c55` |
| fit | `baby_trex_happy_01.png` | `69e55387ad0dd5d1599746c94d07027a69def2e2d579a0716ff6ba27aec38e11` |
| fit | `baby_trex_happy_02.png` | `a7cb6384ee991616c8b7ee5b91e631cb92d3b9a14ca06856b0a88ff8968bf4b0` |
| fit | `baby_trex_happy_03.png` | `3a74f9be89b8e0674d3ce5fcb51a84922ceea09e34feed1fc026f644aa9c84e1` |
| fit | `baby_trex_happy_04.png` | `382767b06188bfba2177445e3b0cb5d8b8b22d5b424614e55a89158265039902` |
| fit | `baby_trex_happy_05.png` | `7ad0435cc2bb7655b391a4586bf475ec57401d330dc18429580fd14fce6e67e8` |
| fit | `baby_trex_happy_06.png` | `b646cc6b947fbcf6e8ea5f7781aca8be3fe5f13c239c19b0e7788e703edff01e` |
| fit | `baby_trex_happy_07.png` | `2b6877ea0f8e99dd398687870717261346bae0cf59fb904d6f03b5aad5bb7842` |
