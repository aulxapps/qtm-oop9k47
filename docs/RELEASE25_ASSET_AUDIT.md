# Release 25: UPM candidate verification and asset/audio audit (offline)

Run 7 Dec 2026, local tools only. No billing, no hosted job, no TestFlight upload, no external generation or
credits, no new dependencies. App code, approved Home, icon, 25-game allowlist and gates are unchanged.

## Refs (pinned)

| What | Ref |
|---|---|
| `premium/wonderverse` head audited | `13de12b` (13de12b9fe08ce66b8068e6c925534e6ae1c9a52) |
| `chatgpt/upm-art-26` | `502dd85` (26 sprites + `upm_bg.jpg`) |
| `chatgpt/upm-wobble-art` (parent `502dd85`) | `bb13c99` (adds `upm_machine_wobble_00..11`) |
| Earlier review candidates already on head | mechanics `deca9a2`, lid/handle `55b8a56`, body `9881eff` (via `b6d3041`) |
| Merge on `premium/wonderverse` (review only, `[skip ci]`) | `7c03fa6` |

The two ChatGPT branches touch only `art/review/flagships/ultimatePoopMachine/`. Nothing under
`PoopMachine/`, `project.yml`, gates or approvals changed. The branch manifest is a superset of head's: all
14 earlier entries are present with the same SHA-256.

## UPM candidate QA: 52 of 52 pass

| Check | Result |
|---|---|
| `scripts/check_flagship_candidates.py` (exact canvases, RGBA/opaque JPG, 24 px clear margin, anchors, clip continuity, manifest SHA-256, duplicate/unknown names, no approved file replaced) | **52 supplied, 52 pass, 0 fail, 0 still to deliver** |
| `scripts/test_flagship_candidates.py` (synthetic fixtures, 12 rule groups) | 0 fails |
| Manifest re-hash (independent) | 52 entries, 0 mismatches |
| Loader names (`UltimatePoopMachineScene` / `PoopMachineGame`) | every name the code asks for is delivered: `upm_bg`, `upm_machine_body`, `upm_hopper_lid`, `upm_gear_big/small`, `upm_crank`, `upm_flush_handle`, `upm_toilet`, `upm_poop_0..3` (`k % 4`) |
| Whole-clip validator (`PoopMachineGame.clipFrames` + `completeClip`) | wobble 12/12, chomp 8/8, plop 8/8, swirl 12/12: every clip is complete, so `playClip` will play it |
| `scripts/check_art_isolation.py` | passes (review files not bundled, 40 approved files byte-identical) |

Frame-to-frame review (mean absolute RGBA difference between frames):
- **Wobble:** frame `00` is byte-identical to `upm_machine_body`, and `06` is a near-rest re-render (0.71 from the body). The loop is symmetric: `01=05`, `02=04`, `07=11`, `08=10`. The jump from 11 back to 00 is 3.16, the same size as a normal step, so the loop plays without a visible jump.
- **Chomp:** opens then closes symmetrically. `00=07=upm_hopper_lid` and `03=04` (a held open frame).
- **Plop:** squash and stretch, with `00=07`. Frame `00` differs from `upm_poop_0` by 2.18, a re-render.
- **Swirl:** the toilet body stays fixed and only the water swirl changes (about 0.23 per step), and it loops back to frame 00.

Repeated frames are flagged as NOTE only (held frames), not failures. **No candidate is malformed.** Contact sheets
were inspected: all are on palette (white/cream, soft blue/green), there is no text, and there is no third-party IP.

**Status:** the art is review-only. It is not bundled and not approved. Showing it to children still needs the owner's
approval, then a separate bundling commit.

## Audit of the 25 release games

Full table: `art/handoff/release25_asset_audit.csv`. Reproduce with `python3 scripts/audit_release25_assets.py`.

**Pictures (AssetManifest):** 346 of 346 files are bundled, so nothing is missing. 21 are owner-approved and **325 are
candidates awaiting approval**. Internal TestFlight is fine (the owner's decision); public release needs approval.

**Placeholders that are live today** (the app asks for a name that isn't bundled, so a drawn or emoji fallback shows):

| Game | Names the code asks for | Shown instead |
|---|---|---|
| ultimatePoopMachine | `upm_*` (all 52) | 2D candidate set and drawn parts. **Delivered in review; needs approval + bundling** |
| dinoNursery | `dino_egg_spotty/stripy/dotty` | shared egg with three tints |
| carWash | `carwash_drop` | drawn water drop |
| counting (Counting Adventure) | `count_bg`, `count_basket`, `count_number_0..10` | original vector cartoons and drawn shapes |

**Procedural visuals with no picture files:** counting (classic visuals), colorsShapes, colorSort, shapeCatcher,
animalSafari, bodyParts, feelings. They use the original generated palette and cartoon characters. There is no 3D spec for
these yet. A spec is an owner/ChatGPT design decision, so no filenames are invented here.

**Effects that fall back to synthesis** (the clip isn't bundled):

| Game | Missing clip | File the code expects |
|---|---|---|
| dinoNursery | munch, egg tap | `oopsy_fx_munch`, `oopsy_fx_egg_tap` |
| alphabetVillage | egg tap (E room) | `oopsy_fx_egg_tap` |
| carWash | polish squeak | `oopsy_fx_polish_squeak` |

**Voice:** 57 of the 165 unrecorded lines are used by release games (52 teacher, 5 Oopsy; 458 characters). The full,
prioritised list is `art/handoff/release25_voice_todo.csv`:
1. Two HELD shared feedback lines (re-listen or regenerate): `feedback.correct.2`, `feedback.retry.0`.
2. Shape Catcher's three reactions (Oopsy).
3. 52 object words used by release games. Alphabet Village alone uses 33, then Ocean Lab, Little Supermarket and so on.

Until recorded, every line plays as en-AU device speech.

## Next original 3D batch: `art/handoff/next_3d_batch.csv`

144 files, all with exact filenames from `flagship_assets.csv`. Each row has its canvas, anchor, clip, bundle folder,
format rules and purpose.

| Tier | Meaning | Files |
|---|---|---|
| 1 | **The app already asks for these.** They replace a live placeholder as soon as they're approved. | 17: `carwash_drop` 64x128, `dino_egg_dotty/spotty/stripy` 640x820 (bottom-centre), `count_basket` 1024x768, `count_bg.jpg` 2048x3072, `count_number_0..10` 512x512 |
| 2 | Specified stills that need a small wiring change | 35: Car Wash arch/brush/foam/mud/sparkle, `abc_block_a..z`, `dino_nest`, `dino_tub` |
| 3 | Animation frames for the tier-1/2 stills | 92: brush spin 8, `abc_block_bounce` 6, `village_door_open` 6, dino egg wobble 3x6, baby happy/eat 3x16, `count_number_pop` 6 |

Rules for every row: pre-rendered 3D in the approved glossy soft-toy/enamel style, sRGB, a transparent PNG with a 24 px
clear margin (scenes as opaque JPG q90), on the owner palette, original work only. Deliver to
`art/review/flagships/<game>/` with a `manifest.json` (SHA-256 per file) on a `chatgpt/*` branch. Never write
straight into `PoopMachine/Art`.

## Commands used (portable)

```
python3 scripts/check_flagship_candidates.py            # 52 supplied, 52 pass
python3 scripts/test_flagship_candidates.py             # 0 fails
python3 scripts/check_art_isolation.py                  # passes
python3 scripts/audit_release25_assets.py               # writes the three CSVs above
python3 scripts/check_logic.py && python3 scripts/rc_preflight.py
```
