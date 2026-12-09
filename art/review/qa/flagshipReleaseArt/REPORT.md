# Flagship release-art gap report: production 49326ac (review only)

**Scope:** Ultimate Poop Machine, Car Wash, Dinosaur Nursery, Magical Alphabet Village and Counting Fun.

**Branch and method:**
- Branch `claude/flagship-release-art-audit`, from exact `49326ac`. Only this folder is added; no app code, art, CSV, approval or gate was changed.
- Every claim comes from git objects at pinned commits: `49326ac` plus the 82 branch heads in `refs_snapshot.json`.
- File paths and full SHA-256 values are in `release_art_gaps.csv` (277 rows) and `release_art_results.json`.
- No file was claimed without being read and hashed. No new art was made, nothing was approved, and no spend was involved.

**Already-complete evidence this builds on:**
- `docs/RELEASE25_ASSET_AUDIT.md` (7 Dec, at `13de12b`): UPM 52/52.
- The Dino handoff `176f327` (`claude/dino-nursery-full-review-handoff`): pinned refs, decisions D1–D4.

No equivalent five-game audit existed.

## Bottom line

1. **No contracted file is truly missing.** Every row in `art/handoff/flagship_assets.csv` for the five games has at least one candidate that passes the existing checker.
   - Exception: the Alphabet door clip, whose candidates exist under different (zero-padded) names; see P3.
   - Every name production code asks for is either bundled, has a passing candidate, or has an intended fallback.
2. **What blocks release is approval, not art.**
   - The four premium flagships are `inDevelopment: true`, so App Store builds hide them however complete their art is.
   - Most of their bundled art is a *candidate*, not owner-approved.
3. **The second gap is wiring.** 42 contracted stills (32 Alphabet, 7 Car Wash, 2 Dino, 1 Counting), plus their clips, are not asked for by any production code (see P2). Approving them would change nothing on screen until code integration lands.

## Per game: what production actually shows today (49326ac)

| Game | Gate | Bundled art the scene loads | Approved (`approved_baseline.json`) | Bundled but candidate (`provenance.json` / `pendingApproval`) | Wired, but not bundled |
|---|---|---|---|---|---|
| Ultimate Poop Machine | premium, inDevelopment, release scope; AssetManifest 15/15 | 2D fallbacks: `poopmachine_bg`, `machine_*` skins, `machine_crank/plop/flush`, foods, cover | 1 (`obj_apple`) | 14 of 15 manifest files pending | **all 52 `upm_*` 3D files** (no `upm_` name is bundled) |
| Car Wash | premium, inDevelopment; 20/20 | `carwash_bg`, vehicles 0–3 layered, 6 tools, cover | 8 (bg, cover, vehicles 0–1) | 8 pending (6 tools, `vehicle_2/3`). `vehicle_2/3` paint/wheel layers have no approval or provenance record | `carwash_drop` (drawn drop meanwhile) |
| Dinosaur Nursery | premium, inDevelopment; 10/10 | bg, `obj_egg`, `obj_egg_cracked`, 3 babies, foods, ball, cover | 0 | all 10 pending | 3 `dino_egg_*` eggs (tinted `obj_egg` meanwhile); 6 baby happy/eat clips (none / squash motion meanwhile) |
| Alphabet Village | premium, inDevelopment; 102/102 | `village_bg`, 6 houses, door, `village_interior`, 92 room objects, cover | 6 (incl. `village_interior`, cover) | 96 pending | none required; `village_interior_0..5` are optional per-house rooms (fall back to the approved interior; no candidate, no contract row) |
| Counting Fun | classic route, replaced by CountingAdventureScene (`replacesClassic = true`); not inDevelopment | **no art files**: drawn shapes and cartoons by design | — | — | 13 `count_*` files. Code loads them **only when `GameCatalog.showsCandidateArt`** (internal TestFlight / DEBUG), **never in App Store builds** |

No kind problems in `art/manifest.json` for the four premium games: covers are 1024×1024 RGB, backgrounds are opaque RGB and sprites/vehicles are RGBA.

## Prioritised gaps

**P0: owner decisions that gate release (not art work)**
1. **Approve, or keep developer-only, the bundled candidate sets.** The candidate counts and batch per file are in the CSV:
   - UPM: 5 files
   - Car Wash: 8 files, plus 4 unrecorded `vehicle_2/3` layers
   - Dino: 10 files
   - Alphabet: 96 files

   Then flip `inDevelopment`. Until then, App Store builds never show these games.
2. **UPM 3D set:** approve and bundle all 52 `upm_*` files. They are in production at `art/review/flagships/ultimatePoopMachine/`. The existing checker gives 52/52 pass, all four clips are whole, and the loader names match. Approving only part of the set is not enough: `PoopMachineGame.completeClip` plays a clip only when it is whole.

**P1: wired candidates waiting only for approval and bundling (code already asks by name)**
3. **Dino eggs `dino_egg_spotty/stripy/dotty`:** the handoff pins `a225b62` (3/3 pass, e.g. spotty `a540fb28…7281f`). An alternative opacity-balanced variant on `46bd3ea` also passes. The owner picks one.
4. **Dino baby clips `baby_{longneck,trex,triceratops}_{happy,eat}_00..07`:** every one has 8-frame whole versions. The handoff pins `claude/dino-nursery-candidate-01..06`. There are 4–6 alternative versions per clip (exact-contact / expression / fit proposals), and the owner picks.
   - The fit sets need the D1 size-rule decision (handoff `176f327`).
5. **`carwash_drop`:** `9659ccad…4490b` on `claude/carwash-drop-candidate` passes.
   - The alternative `0da9d3b0…6ee22` (`art/review/proposals/carwash_drop_fit/`) **fails**: its content enters the 24 px margin (box 4,8–60,120).
6. **Counting `count_bg`, `count_basket`, `count_number_1..10`:** all pass, on `124b533`, `fa53246` and `d259919`.
   - Even if approved, they cannot reach the App Store until the `showsCandidateArt` gate in `CountingAdventureScene.candidate` changes. That is an owner/code decision.

**P2: contracted art that production code never requests (needs separate code integration, then approval)**

| Game | Files | Candidates | Today the scene… |
|---|---|---|---|
| Car Wash | `carwash_mud_0..2`, `carwash_brush_roller` + `carwash_brush_spin_00..07`, `carwash_foam`, `carwash_sparkle`, `carwash_arch` | All pass; full sets on `9cd1e11` and `f34b7df` (16/16 each). The two roller versions differ: `f34b7df` is the alpha-fixed `652cc8b7…5937`; `9cd1e11` has `c20fbf79…4fbc` | uses its own particles and shapes |
| Dino | `dino_nest`, `dino_tub`, `dino_egg_wobble_00..05` | Pass (`f576884`, `3a0bd82`); wobble in 9 distinct versions | draws an ellipse and a rounded rect; egg tap is a coded rotation |
| Alphabet | `abc_block_a..z` + `abc_block_bounce_00..05` | 32/32 pass on `adbbc33` | not used |
| Alphabet | `village_door_open_00..05` | `7eee1a8` (see P3) | door is a scaleX squash |
| Counting | `count_number_0`, `count_number_pop_00..05` | Pass on `d259919` | the code only asks for n > 0 and has no pop clip |

**P3: contract and record defects (no art needed)**
7. **Door-clip naming.** The CSV row says `village_door_open_00..05`, but the production checker's `load_spec` turns `00..05` into `village_door_open_0..5`. So the `7eee1a8` frames count as "unknown" (6 supplied, 0 pass, 0 fail). Patches were proposed in `14d888f`/`bcb3b3e`; still unapplied.
8. **Baby clips are absent from the CSV contract.** The production checker reports their 8-frame sets as 0 pass, 0 fail (unrecognised). The `8a38a65` checker branch handles clip groups; not merged.
9. **One shared name for three eggs.** `dino_egg_wobble_00..05` is a single name for three different eggs (handoff D2).
10. **Missing records:** `vehicle_2/3` paint and wheel layers are bundled without an approval or provenance record. `dino_egg_{dotty,stripy}_cracked` on `0ea3ec3` are outside the CSV (the existing checker flags them).

**Optional, not release gaps:**
- `vehicle_4..7` (the code scans up to 8; 4 ship).
- `village_interior_0..5` (fall back to the approved `village_interior`, `3819f850…5018`).
- `cover_counting` (classic games use the drawn CoverFactory tile).

None of these has a contract row or a candidate. Making any of them would be new design work, which is the owner's call.

## Checks run (on the `49326ac` tree; this branch adds only this folder)

| Command | Result |
|---|---|
| `python3 art/review/qa/flagshipReleaseArt/audit_flagship_release_art.py . <out>` (×2) | byte-identical (`evidence/SHA256SUMS_run1.txt`); all 38 source pins present |
| `python3 scripts/check_flagship_candidates.py` (UPM, production) | 52 supplied, 52 pass, 0 fail, 0 to deliver |
| the same checker, imported from the production blob, on every distinct `art/review/flagships/<game>/` tree across the 82 refs (32 distinct trees) | 0 fails except `0ea3ec3` (2 names outside the CSV); unknown-name sets are noted above |
| `python3 scripts/test_flagship_candidates.py` | 13 rule groups, 0 fails |
| `python3 scripts/check_art_isolation.py` | pass: 1,096 candidate files in 55 batches, 40 approved files byte-identical |
| `python3 scripts/check_logic.py` | `OK: all logic checks passed` (`docs/INVENTORY.md` restored) |

## Native-only and owner-only gates

- **Owner-only:** approval of every candidate (bundled or review-only) and the `inDevelopment` flips.
- **Owner/code decisions:** the Counting `showsCandidateArt` gate, and the Dino D1–D4 decisions.
- **Native-only:** how the art looks on device, clip timing at 12 fps, and memory/size of the bundled sets. The app bundle is not measured here.
- Nothing was built, run, uploaded or shared.
