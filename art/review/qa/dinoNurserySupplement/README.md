# Dinosaur Nursery review supplement (documentation and offline evidence only)

Branch `claude/dino-nursery-review-supplement`, based on `premium/wonderverse` @ `49326ac`. Docs-only: it adds `art/review/qa/dinoNurserySupplement/` and nothing else.

It supplements `claude/dino-nursery-consolidated-qa` @ `686dbdc` (six-clip QA) and `claude/dino-nursery-full-review-handoff` @ `176f327` (decisions D1–D7) with everything reviewed since.

**Nothing here adopts a canvas, approves art, merges, edits production or generates assets.** Rebuild:

    python3 art/review/qa/dinoNurserySupplement/build_supplement.py . art/review/qa/dinoNurserySupplement

The build is offline after `git fetch` and takes about 20 s. It writes `supplement.json` and `build_output.txt`, which back every number below.

## 1. Pinned refs (33; all matched their remote heads at build time)
| branch | commit |
|---|---|
| `premium/wonderverse` | `49326ac4a5487c8433b36b064008bad874e7e2ce` |
| `claude/flagship-checker-clip-groups` | `8a38a65cb542d9010216f4f0619c57b61772ff6e` |
| `claude/handoff-flagship-spec-resolution` | `2bc34b2d2492e654edcb88e4fcacd3a1f385b9d6` |
| `claude/dino-nursery-consolidated-qa` | `686dbdc7df63390106e68f1bdec113c5d2086d6b` |
| `claude/dino-nursery-full-review-handoff` | `176f3275ce6c1013dbda8b50a4437557cceceb39` |
| `chatgpt/dino-eggs-tier1` | `a225b62f77f2e0c8bbcdab35161027c326a94cea` |
| `claude/dino-eggs-opacity-balance-review` | `46bd3ea2676711c6d556fc70f7fb466ee764151f` |
| `claude/dino-egg-cracked-candidate` | `a1c23b28700df48c3eb0946f344c01648263c385` |
| `claude/dino-egg-cracked-variants` | `0ea3ec3bb5acacc7973cab811a3581f53925978d` |
| `claude/dino-egg-wobble-candidate` | `edb03a18a41e10d7e5bc6450d608b24f9d2e913a` |
| `chatgpt/dino-egg-wobble-exact-anchor-qa` | `20cafd3fa9b160bac8334e4f5091d5fde574848d` |
| `claude/dino-egg-wobble-exact-anchor` | `9d20d0e131c298414901d6997039c8ef088dfd4c` |
| `chatgpt/dino-nest-tier1` | `f576884281f4aaa5954cd946f8731ef0b39d3df6` |
| `chatgpt/dino-nest-adaptive-sizing` | `b52af97b6a3e439cda9661998ac3851edffbb689` |
| `claude/dino-nest-art-integration-candidate` | `f6ebc91db8af8fc17a80a4a3a26821d445daa34e` |
| `chatgpt/dino-tub-tier1` | `3a0bd8259206d0dd4d066a78c53be0eabac1b0c9` |
| `claude/dino-tub-art-integration-candidate` | `928b86c52b633660f33b6bb57337917895d54574` |
| `claude/dino-nursery-candidate-01` | `dc287650ab5d014e9830c7788d1ac81285b3c5e2` |
| `claude/dino-longneck-happy-exact-contact` | `1ef66150ec9c2cda6918880078b224b06d392bf7` |
| `claude/dino-longneck-happy-expression` | `df24787bd7e42398fac9dba378d273c6314e0007` |
| `claude/dino-nursery-candidate-02` | `065f90145f56dae0bac7ff77bf98de208e555a05` |
| `claude/dino-nursery-candidate-03` | `c4c7d58a71c4cde4ad02adec782ce5bac45e5675` |
| `claude/dino-trex-happy-exact-contact` | `88e2513ee7a84e99a3b3e4e5a18b4081ea8f0d76` |
| `claude/dino-trex-happy-expression` | `713b25c658ff5088888b3e2c344fece966fdc993` |
| `chatgpt/trex-expression-manifest-audit` | `df531f96ecb942246d970929fb42d65c252ae234` |
| `claude/trex-expression-audit-hardening` | `84b328877319fdec1e528145dae661239df24096` |
| `claude/dino-nursery-candidate-04` | `046ed101d116dea8ba3197258f519e120fa79d20` |
| `claude/dino-nursery-candidate-05` | `9eca9a954fbdeb942108973ebe6e947888961598` |
| `claude/dino-trike-happy-exact-contact` | `ac487e364f36b851735d484862e77c0d386ea8f3` |
| `claude/dino-trike-happy-expression` | `84144ce6360739eee27ca7e556d1424b6e2279dd` |
| `claude/dino-nursery-candidate-06` | `e0efe07b7aecac6e1936d37d7fb560d1596fb7be` |
| `claude/dino-trike-eat-exact-contact` | `fb156cec641b3ce7953db70111c14427e3d3efce` |
| `claude/fx-candidates-batch-1` | `279a8f777ee9705e253d1cdbb2e793c1ef326d7a` |

## 2. Production runtime art vs review-only candidates
In production `49326ac`, **0 Dinosaur Nursery assets are approved**.
- All 10 bundled Dino Nursery assets are `pendingApproval` in `art/manifest.json`, and none is in `art/approved_baseline.json`.
- The game is `inDevelopment: true`, so it is developer-only.
- The bundled baby stills (accepted as candidates at 7aed325) are therefore **bundled-but-pending**, not approved art.
- Everything in sections 3–4 is a **review-only candidate** on its own branch and is not bundled. The exceptions are the nest and tub integration candidates, which bundle their art only on their own branches.

| asset | kind | bundled file | pending approval | in approved baseline |
|---|---|---|---|---|
| `cover_dinoNursery` | cover | `PoopMachine/Art/Covers/cover_dinoNursery.jpg` | yes | no |
| `dinonursery_bg` | background | `PoopMachine/Art/Scenes/dinonursery_bg.jpg` | yes | no |
| `obj_egg` | sprite | `PoopMachine/Art/Objects/obj_egg.png` | yes | no |
| `obj_egg_cracked` | sprite | `PoopMachine/Art/Objects/obj_egg_cracked.png` | yes | no |
| `obj_baby_longneck` | sprite | `PoopMachine/Art/Objects/obj_baby_longneck.png` | yes | no |
| `obj_baby_trex` | sprite | `PoopMachine/Art/Objects/obj_baby_trex.png` | yes | no |
| `obj_baby_triceratops` | sprite | `PoopMachine/Art/Objects/obj_baby_triceratops.png` | yes | no |
| `obj_leaves` | sprite | `PoopMachine/Art/Objects/obj_leaves.png` | yes | no |
| `obj_melon` | sprite | `PoopMachine/Art/Objects/obj_melon.png` | yes | no |
| `obj_bubble_tub` | sprite | `PoopMachine/Art/Objects/obj_bubble_tub.png` | yes | no |

## 3. Candidate sets: manifests vs actual files, and exact planted contact measured from pixels
"exact" counts moving frames whose (lowest visible row, first x, last x, pixel count; alpha > 8) equals frame 00. All 32 folder manifests match their files.

| character | clip | stage | set | ref | canvas | manifest | frame 00 = still | frame-00 contact | exact |
|---|---|---|---|---|---|---|---|---|---|
| longneck | happy | original | spec | `dc28765` | 760x900 | ok | no | [873, 228, 269, 42] | 2/7 |
| longneck | happy | original | fit | `dc28765` | 764x900 | ok | yes | [895, 225, 253, 20] | 0/7 |
| longneck | happy | contact-repaired | spec | `1ef6615` | 760x900 | ok | no | [873, 228, 269, 42] | 7/7 |
| longneck | happy | contact-repaired | fit | `1ef6615` | 764x900 | ok | yes | [895, 225, 253, 20] | 7/7 |
| longneck | happy | expression | spec | `df24787` | 760x900 | ok | no | [873, 228, 269, 42] | 7/7 |
| longneck | happy | expression | fit | `df24787` | 764x900 | ok | yes | [895, 225, 253, 20] | 7/7 |
| longneck | eat | original | spec | `065f901` | 760x900 | ok | no | [873, 228, 269, 42] | 1/7 |
| longneck | eat | original | fit | `065f901` | 764x900 | ok | yes | [895, 225, 253, 20] | 0/7 |
| trex | happy | original | spec | `c4c7d58` | 760x900 | ok | no | [873, 310, 361, 22] | 1/7 |
| trex | happy | original | fit | `c4c7d58` | 610x884 | ok | yes | [879, 232, 285, 21] | 0/7 |
| trex | happy | contact-repaired | spec | `88e2513` | 760x900 | ok | no | [873, 310, 361, 22] | 7/7 |
| trex | happy | contact-repaired | fit | `88e2513` | 610x884 | ok | yes | [879, 232, 285, 21] | 7/7 |
| trex | happy | expression | spec | `713b25c` | 760x900 | ok | no | [873, 310, 361, 22] | 7/7 |
| trex | happy | expression | fit | `713b25c` | 610x884 | ok | yes | [879, 232, 285, 21] | 7/7 |
| trex | eat | original | spec | `046ed10` | 760x900 | ok | no | [873, 310, 361, 22] | 1/7 |
| trex | eat | original | fit | `046ed10` | 610x884 | ok | yes | [879, 232, 285, 21] | 0/7 |
| triceratops | happy | original | spec | `9eca9a9` | 760x900 | ok | no | [873, 369, 384, 8] | 3/7 |
| triceratops | happy | original | fit | `9eca9a9` | 689x848 | ok | yes | [843, 334, 348, 7] | 0/7 |
| triceratops | happy | contact-repaired | spec | `ac487e3` | 760x900 | ok | no | [873, 369, 384, 8] | 7/7 |
| triceratops | happy | contact-repaired | fit | `ac487e3` | 689x848 | ok | yes | [843, 334, 348, 7] | 7/7 |
| triceratops | happy | expression | spec | `84144ce` | 760x900 | ok | no | [873, 369, 384, 8] | 7/7 |
| triceratops | happy | expression | fit | `84144ce` | 689x848 | ok | yes | [843, 334, 348, 7] | 7/7 |
| triceratops | eat | original | spec | `e0efe07` | 760x900 | ok | no | [873, 369, 384, 8] | 1/7 |
| triceratops | eat | original | fit | `e0efe07` | 689x848 | ok | yes | [843, 334, 348, 7] | 0/7 |
| triceratops | eat | contact-repaired | spec | `fb156ce` | 760x900 | ok | no | [873, 369, 384, 8] | 7/7 |
| triceratops | eat | contact-repaired | fit | `fb156ce` | 689x848 | ok | yes | [843, 334, 348, 7] | 7/7 |
| egg_spotty | wobble | original | spotty | `edb03a1` | 640x820 | ok | yes | [795, 287, 337, 51] | 0/5 |
| egg_spotty | wobble | exact-anchor | spotty | `9d20d0e` | 640x820 | ok | yes | [795, 287, 337, 51] | 5/5 |
| egg_stripy | wobble | original | stripy | `edb03a1` | 640x820 | ok | yes | [795, 312, 326, 12] | 0/5 |
| egg_stripy | wobble | exact-anchor | stripy | `9d20d0e` | 640x820 | ok | yes | [795, 312, 326, 12] | 5/5 |
| egg_dotty | wobble | original | dotty | `edb03a1` | 640x820 | ok | yes | [795, 292, 345, 54] | 0/5 |
| egg_dotty | wobble | exact-anchor | dotty | `9d20d0e` | 640x820 | ok | yes | [795, 292, 345, 54] | 5/5 |

**Contact summary.**
- Exact in every latest happy set (longneck, T-rex and triceratops, repaired and expression), the triceratops eat repair, and all three exact-anchor egg wobbles.
- **Not yet repaired:** longneck eat (`065f901`: spec 1/7, fit 0/7) and T-rex eat (`046ed10`: spec 1/7, fit 0/7).

Single assets (eggs, cracked states, nest, tub):

| asset | ref | path | size | margins L,T,R,B | sha256 | manifest |
|---|---|---|---|---|---|---|
| dino_egg_spotty | `a225b62` | `art/review/flagships/dinoNursery/dino_egg_spotty.png` | 640x820 | [24, 29, 24, 24] | `a540fb28d66e…` | ok |
| dino_egg_stripy | `a225b62` | `art/review/flagships/dinoNursery/dino_egg_stripy.png` | 640x820 | [68, 147, 68, 24] | `49f1b824dc0b…` | ok |
| dino_egg_dotty | `a225b62` | `art/review/flagships/dinoNursery/dino_egg_dotty.png` | 640x820 | [24, 45, 24, 24] | `1e7e99cb041b…` | ok |
| obj_egg_cracked (spotty) | `a1c23b2` | `art/review/flagships/dinoNursery/obj_egg_cracked.png` | 640x820 | [24, 28, 24, 24] | `bb9b8dd38404…` | ok |
| dino_egg_stripy_cracked | `0ea3ec3` | `art/review/flagships/dinoNursery/dino_egg_stripy_cracked.png` | 640x820 | [68, 146, 68, 24] | `c83f17f6ca2b…` | ok |
| dino_egg_dotty_cracked | `0ea3ec3` | `art/review/flagships/dinoNursery/dino_egg_dotty_cracked.png` | 640x820 | [24, 44, 24, 24] | `86059bf2cab5…` | ok |
| dino_nest | `f576884` | `art/review/flagships/dinoNursery/dino_nest.png` | 1536x512 | [171, 24, 171, 24] | `d42a234f1f59…` | ok |
| dino_nest (bundled in candidate) | `f6ebc91` | `PoopMachine/Art/Sprites/dino_nest.png` | 1536x512 | [171, 24, 171, 24] | `d42a234f1f59…` | n/a (bundled path) |
| dino_tub | `3a0bd82` | `art/review/flagships/dinoNursery/dino_tub.png` | 1024x768 | [27, 268, 27, 29] | `65255e76b554…` | ok |
| dino_tub (bundled in candidate) | `928b86c` | `PoopMachine/Art/Sprites/dino_tub.png` | 1024x768 | [27, 268, 27, 29] | `65255e76b554…` | n/a (bundled path) |

The nest and tub copies bundled in the integration candidates are byte-identical to the reviewed art (`f576884`, `3a0bd825`).

## 4. Recorded QA results and 14-window layout outcomes
| ref | results file | result | checks |
|---|---|---|---|
| `1ef6615` | `dinoLongneckHappyExactContact/results.json` | pass | 15/15 |
| `df24787` | `dinoLongneckHappyExpression/results.json` | pass | 22/22 |
| `88e2513` | `dinoTrexHappyExactContact/results.json` | pass | 15/15 |
| `713b25c` | `dinoTrexHappyExpression/results.json` | pass | 22/22 |
| `ac487e3` | `dinoTrikeHappyExactContact/results.json` | pass | 18/18 |
| `84144ce` | `dinoTrikeHappyExpression/results.json` | pass | 22/22 |
| `fb156ce` | `dinoTrikeEatExactContact/results.json` | pass | 18/18 |
| `a1c23b2` | `dinoEggCracked/results.json` | pass | 16/16 |
| `0ea3ec3` | `dinoEggCrackedVariants/results.json` | pass | 25/25 |
| `9d20d0e` | `dinoEggWobble/results.json` | pass | 11/11 |
| `9d20d0e` | `dinoEggWobbleExactAnchor/exact_anchor_result.json` | pass | - |
| `f6ebc91` | `dinoNestArtIntegration/results.json` | pass | 11/11 |
| `928b86c` | `dinoTubArtIntegration/results.json` | pass | 15/15 |
| `686dbdc` | `dinoNurseryConsolidated/results.json` | pass | 11/11 |

14 adaptive windows (iPhone, iPad, iPhone Duo), as recorded by each clip's original QA:

| clip | ref | recorded placement |
|---|---|---|
| longneck happy (repaired) | `1ef6615` | on screen 14/14, inside safe area 14/14, overlap-free 14/14; size jump at clip start 6.3-6.3%, 3.4-10.9 pt |
| longneck happy (expression) | `df24787` | on screen 14/14, inside safe area 14/14, overlap-free 14/14; size jump at clip start 6.3-6.3%, 3.4-10.9 pt |
| trex happy (repaired) | `88e2513` | on screen 14/14, inside safe area 14/14, overlap-free 14/14; jump at clip start (strict canvas): 22.3% narrower (9.4-30.4 pt) and 4.9% shorter (2.7-8.5 pt) |
| trex happy (expression) | `713b25c` | on screen 14/14, inside safe area 14/14, overlap-free 14/14; jump at clip start (strict canvas): 22.3% narrower (9.4-30.4 pt) and 4.9% shorter (2.7-8.5 pt) |
| trex eat (original) | `046ed10` | on screen 14/14, inside safe area 14/14, overlap-free 14/14; jump at clip start (strict canvas): 22.3% narrower (9.4-30.4 pt) and 4.9% shorter (2.7-8.5 pt) |
| triceratops happy (repaired) | `ac487e3` | on screen 14/14, inside safe area 14/14, overlap-free 14/14; jump at clip start (strict canvas): 8.4% narrower (3.6-11.5 pt) and 4.9% shorter (2.6-8.5 pt) |
| triceratops happy (expression) | `84144ce` | on screen 14/14, inside safe area 14/14, overlap-free 14/14; jump at clip start (strict canvas): 8.4% narrower (3.6-11.5 pt) and 4.9% shorter (2.6-8.5 pt) |
| triceratops eat (repaired) | `fb156ce` | on screen 14/14, inside safe area 14/14, overlap-free 14/14; jump at clip start (strict canvas): 8.4% narrower (3.6-11.5 pt) and 4.9% shorter (2.6-8.5 pt) |

The longneck eat clip and the pre-repair originals were placed by the six-clip consolidated QA `686dbdc` (pass).

## 5. Unchanged checker 8a38a65 on the latest set of every clip (extracted copies)
| clip | stage | set | pass | fail | first fail |
|---|---|---|---|---|---|
| longneck happy | expression | spec | 8 | 0 | - |
| longneck happy | expression | fit | 0 | 8 | baby_longneck_happy_00.png: is 764x900, expected 760x900 |
| longneck eat | original | spec | 8 | 0 | - |
| longneck eat | original | fit | 0 | 8 | baby_longneck_eat_00.png: is 764x900, expected 760x900 |
| trex happy | expression | spec | 8 | 0 | - |
| trex happy | expression | fit | 0 | 8 | baby_trex_happy_00.png: is 610x884, expected 760x900 |
| trex eat | original | spec | 8 | 0 | - |
| trex eat | original | fit | 0 | 8 | baby_trex_eat_00.png: is 610x884, expected 760x900 |
| triceratops happy | expression | spec | 8 | 0 | - |
| triceratops happy | expression | fit | 0 | 8 | baby_triceratops_happy_00.png: is 689x848, expected 760x900 |
| triceratops eat | contact-repaired | spec | 8 | 0 | - |
| triceratops eat | contact-repaired | fit | 0 | 8 | baby_triceratops_eat_00.png: is 689x848, expected 760x900 |

- Every strict 760×900 set passes 8/8.
- Every fit set is rejected 8/8 **by design** (size only).
- Not validated by the checker:
  - the face-layer files (`*_layers/expr_01..07`);
  - the per-egg wobble folders (the sheet's shared name `dino_egg_wobble_00..05`);
  - the three cracked-egg files (the sheet marks `obj_egg_cracked` as "(exists)"; the per-egg names are not in the sheet).

  Each is covered by its own QA (section 4).

## 6. Canvas jump and the least disruptive choice per clip
The jump is how much the character shrinks when frame 00 of a strict clip replaces the still in the same sprite node. It is recomputed here from pixels and equals handoff D1.

| character | still canvas | strict canvas | strict: narrower | strict: shorter | fit |
|---|---|---|---|---|---|
| longneck | 764x900 | 760x900 | 5.86% | 6.28% | 0 % |
| trex | 610x884 | 760x900 | 22.27% | 4.92% | 0 % |
| triceratops | 689x848 | 760x900 | 8.41% | 4.88% | 0 % |

**The sheet conflicts with itself:** the baby row asks for `760x900` *and* "same canvas as the stills". The stills are 764×900, 610×884 and 689×848. Only the fit sets satisfy the second clause.

**Recommendation (traceable; not adopted): the fit set for every baby clip.** It is the least disruptive option:
- frame 00 is byte-identical to the bundled still, so there is no size jump;
- the still is not re-canvassed (an earlier owner instruction);
- no node-scaling code is needed;
- exact contact and all 14 layouts already pass.

| clip | review this set | its exact contact | before adoption |
|---|---|---|---|
| longneck happy | expression fit `df24787` (or repaired fit `1ef6615` without expression) | 7/7 | sheet exception; expression approval optional |
| longneck eat | fit `065f901` | 0/7 | **contact repair first**, then sheet exception |
| T-rex happy | expression fit `713b25c` (or repaired fit `88e2513`) | 7/7 | sheet exception (the strict 22.3% squeeze was ruled unacceptable) |
| T-rex eat | fit `046ed10` | 0/7 | **contact repair first**, then sheet exception |
| triceratops happy | expression fit `84144ce` (or repaired fit `ac487e3`) | 7/7 | sheet exception |
| triceratops eat | repaired fit `fb156ce` | 7/7 | sheet exception |

**Limits of this recommendation.**
- Fit sets fail the current 760×900 / 24 px CSV rule. Adopting them needs an owner-approved sheet exception (or a correction of the self-conflicting row) plus a checker rule. Their margin is 4 px, the stills' own, rather than 24 px.
- The alternative, strict sets plus node-size compensation in code, keeps the CSV unchanged but needs app code and native verification.
- Neither option is done here.

## 7. Remaining-art checklist against the flagship sheet (`2bc34b2`)
The sheet has 4 Dinosaur Nursery rows. `load_spec` (8a38a65) expands them to 59 names; the extra row items are listed separately.

| sheet item | required | best review candidate | status | still open |
|---|---|---|---|---|
| `dino_egg_spotty/stripy/dotty.png` | 3 × 640×820 | `a225b62` (opacity-balanced alternative `46bd3ea`) | review-only, checker pass | owner approval; choose original vs balanced |
| `dino_egg_wobble_00..05` (6 f per egg) | 18 frames | exact-anchor `9d20d0e` | 18/18 exact anchor, QA pass | per-egg filename mapping (sheet name ambiguous); clip playback vs coded rotation (D3); approval |
| `obj_egg_cracked.png (exists)` | cracked stage | spotty `a1c23b2`, stripy/dotty `0ea3ec3` | bundled file is the flat batch15 drawing (pending); premium per-egg states review-only | spec addendum for per-egg cracked names; checker rule; approval |
| `obj_baby_*` stills | exist | bundled (7aed325) | bundled-but-pending | approval |
| `baby_*_happy_00..07` | 3 × 8 | expression / repaired fits (section 6) | exact contact 7/7; strict 8/8 on checker | canvas decision; expression opt-in; approval |
| `baby_*_eat_00..07` | 3 × 8 | triceratops repaired `fb156ce`; longneck `065f901`, T-rex `046ed10` | triceratops exact; **longneck and T-rex eat not contact-repaired** | 2 contact repairs; canvas decision; approval |
| `dino_nest.png` | 1536×512 | art `f576884`, integration `f6ebc91` | QA pass, pending | approval; native build/UI check |
| `dino_tub.png` | 1024×768 | art `3a0bd82`, integration `928b86c` (chained on the nest candidate) | QA pass, pending | approval; native build/UI check; small tub in short-wide windows accepted as a layout decision |
| `oopsy_fx_munch` (effect) | ≤ 2 s sound | `claude/fx-candidates-batch-1` (`audio/review/claude-fx-batch-1/oopsy_fx_munch.wav`) | review-only, not bundled (named in `release/audio_budget.json`) | audio review/approval and ingest |

## Unresolved owner decisions
1. **Canvas** for the six baby clips: fit (recommended) vs strict plus code compensation. Includes fixing the self-conflicting sheet row.
2. **Approval** of any Dinosaur Nursery art: currently 0 approved.
3. **Optional expression layers** (longneck / T-rex / triceratops happy): accept or keep the repaired clips without them.
4. **Egg wobble** file naming and clip playback vs the coded rotation.
5. **Per-egg cracked states:** spec addendum and naming.
6. **Original vs opacity-balanced eggs.**
7. **Munch effect** review.
8. **Native and hosted gates:** no build, simulator, UI test, device run or TestFlight has been done (hosted CI paused at A$0).

Next non-owner step that needs no decision: exact-contact repairs for the longneck eat and T-rex eat clips, using the same post-process method (`fb156ce`).
