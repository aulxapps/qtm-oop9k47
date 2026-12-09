# Alphabet Village letter blocks: review-only candidate family

Branch `claude/abc-block-candidate`, based on the pinned production baseline `premium/wonderverse` @ `49326ac`. It adds only:
- `art/review/flagships/alphabetVillage/`: 32 PNGs plus `manifest.json`;
- `art/review/qa/abcBlocks/`: generator, QA, outputs and review sheet.

Nothing is bundled, adopted, approved or wired into code. The production app, homepage, authoritative sheet and flagship checker are unchanged.

## Why this family

**Inventory** (2026-12-09, all local and remote refs):

| Game | Existing candidates | Status |
|---|---|---|
| Car Wash | `claude/carwash-full-fixed-qa` f34b7df: all 16 files, 16/16 on the official checker | complete |
| Counting | numbers + pop d259919, background 124b533, basket `chatgpt/counting-basket-tier1` fa53246 | complete |
| Alphabet Village | no candidate branch, commit or file anywhere | open |

**Priority:** in `art/handoff/next_3d_batch.csv`, `abc_block_a..z` are tier 2 (priorities 25–50). Their `abc_block_bounce_00..05` clip and `village_door_open_00..05` are tier 3. The highest-priority absent family is therefore **`abc_block_a..z` plus their bounce clip**. `village_door_open` stays absent and is not started here.

## Spec (from `art/handoff/flagship_assets.csv`)

| Item | Requirement |
|---|---|
| Files | `abc_block_a..z.png` (26 files) |
| Canvas | 512×512 |
| Format | sRGB transparent PNG (RGBA), 24 px clear margin |
| Look | chunky 3D letter blocks, upper-case, one colour family per vowel/consonant |
| Clip | `abc_block_bounce_00..05` (6 frames, "any one letter; reused"), same canvas |
| Anchor | none stated for these rows |
| Code | not loaded yet (`code_already_loads_it: no`) |

## What was made

- **The blocks:** toy ABC cubes in the approved soft-3D glossy-enamel look: a rounded cube in a gentle three-quarter view with an inflated, embossed upper-case letter.
- **Colour families:**
  - vowels A E I O U: soft green family;
  - consonants: soft blue family;
  - tones vary slightly inside each family;
  - no red and nothing dark (0 near-black pixels).
- **Placement:** every still has the identical block silhouette and position, with content box 93,133–419,477.
  - Each letter has the same cap height.
  - M and W are the only letters narrowed, to fit the face width, so they read slightly smaller.
- **Bounce clip:** uses the "A" block. The frames are rest, squash, stretch-up, peak (62 px), falling stretch and landing squash, then loop back. Frame 00 is a byte copy of `abc_block_a.png`.
- **Contact shadow:** a soft blue-grey shadow shrinks and fades while the block is in the air.

**Provenance:**
- Original procedural render by `make_abc_blocks.py` (sha256 `6ab1fdddcaaff61a…`). It sphere-traces a signed distance field in numpy, scipy and Pillow, all existing dependencies.
- The letter outlines come from locally installed **Montserrat Black (SIL OFL 1.1)**, the same family as the approved Counting numerals.
- No image service, photo, third-party artwork, account, key or spend was used. Every file's SHA-256 and source are in `manifest.json` (sha256 `f1fab733…`).

## Commands (offline)

    python3 -I art/review/qa/abcBlocks/make_abc_blocks.py art/review/flagships/alphabetVillage   # 32 PNGs, about 1 min
    python3 -I art/review/qa/abcBlocks/qa_abc_blocks.py .                                         # manifest, checker, QA, sheet

## Checked (`qa_output.txt`, `qa_results.json`; RESULT: pass)

| Check | Result |
|---|---|
| unchanged `scripts/check_flagship_candidates.py` (sha `f85f4fc9…`), `--game alphabetVillage` | exit 0; **32/32 supplied files pass**, 0 fails; manifest hashes match |
| 512×512 8-bit RGBA PNG | 32/32 |
| 24 px band and corners fully transparent (alpha 0, stricter than the checker's ≤ 8) | 32/32 |
| same scale and position for all 26 letters | one content box; block silhouettes identical (0 px differ) |
| bounce frame 00 = `abc_block_a.png` | byte-identical |
| bounce grounding | resting frames bottom at 462; airborne frames rise exactly by the stated lift (428, 400, 432) |
| colour families | 5/5 vowels green, 21/21 consonants blue (body hue) |
| deterministic rebuild | 32/32 byte-identical |
| **proposed** placement, 14 windows of `scripts/check_carwash_layout.py`, all 6 bounce frames | 14/14 each: on screen, inside safe area, inside room panel, clear of back button, star HUD, room title, exit and mode button |

**Proposed placement details:**
- The block is sized at Alphabet Village's own toddler object size from `scripts/check_village_layout.py` (96–310 pt) and bottom-centred on the room panel floor.
- Schematics are on `abc_blocks_review_sheet.png`.

## Not verified (honest gaps)

- **In-game placement:** no code loads `abc_block` yet. The placement above is a proposal on the existing layout maths, not a record of the real scene. Wiring is a separate, owner-gated change.
- **Native rendering:** no on-device or Simulator rendering, and no hosted or native build (A$0 gate).
- **Toddler legibility and tap feel:** not user-tested.
- **Reuse of the bounce:** the spec says "any one letter; reused". Whether the game shows the "A" frames or applies the motion to each letter is an integration decision.
- **Checker naming quirk (not changed):** the official checker lists the still-absent door clip as `village_door_open_0..5.png`, while the sheet says `_00..05`. It is outside this family; noted only.

## Remaining owner gate

1. Approve or reject the letter-block art: the look, the colour families and the M/W width.
2. Decide how the bounce clip is reused (A-only frames or a per-letter motion).
3. A separate wiring change to load the blocks, then native/hosted verification under the A$0 gate.
4. `village_door_open_00..05`: still absent, not started.
