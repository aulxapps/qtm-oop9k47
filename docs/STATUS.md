# Poop Machine: rolling status (branch `premium/wonderverse`)

Spend so far: **A$0**. Repo: **private**. Apple: **nothing submitted or uploaded**. CI: **paused** (no zero-cost
route verified). Native checks and internal TestFlight happen **once**, after the full agreed app is assembled
(see `docs/FINAL_BUILD.md`).

## Latest
| Commit | Verified result (local, no build) | Next task |
|---|---|---|
| (this commit) | `myLittleDragon` (My Little Dragon) built: the dragon shows a wish → only that care starts (others: gentle "not now") → feed 3 foods / play 3 games with the ball / tidy 3 toys into the box / nap 4 s → heart each → new day (feed/play order alternates); tap or carry; side layout in landscape; developer-only; manifest 16 files (1 present). Shared tools added: `scripts/gamecheck.py`, `scripts/register_game.py`. `python3 scripts/check_logic.py` passes incl. `check_dragon.py`; inventory 18 built / 45 planned. Not compiled or run natively | Dragon poses and room per `art/specs/myLittleDragon-art.md`; next build `bigSmallWorld` (LEARN), then the tracker in order |
| 9d2f368 | `patternRailway` (Pattern Railway) built: train arrives with 4 loaded wagons + 1 empty → tap or carry one of 3 choices → right one completes the train (toot, leaves after 1.8 s), wrong one goes back (0.7 s pause, hint after 2) → 5 trains = trip → new trip with new patterns; load is the 4 approved `obj_*` cut-outs; developer-only; manifest 8 files (4 present). `python3 scripts/check_logic.py` passes incl. `check_pattern.py`; inventory 17 built / 46 planned. Not compiled or run natively | Art per `art/specs/patternRailway-art.md` (cover, `railway_bg`, `railway_engine`, `railway_carriage`); next build `myLittleDragon` (FUN), `bigSmallWorld` (LEARN) |
| 3fc2330 | `littleSupermarket` (Little Supermarket) built: choose picture list → find 4 of 6 on the shelf → basket (ticks) → till → Panda scans → back to lists; side-by-side landscape; developer-only; manifest 16 files (1 present). `python3 scripts/check_logic.py` passes incl. `check_supermarket.py`; inventory 16 built / 47 planned | Art per `art/specs/littleSupermarket-art.md`; next build `myLittleDragon` (FUN), `patternRailway` (LEARN) |
| 7d7b900 | Living Storybooks cover candidate B bundled (page block, cast shadows, fold light, floor); A kept and restorable; A/B sheet in `art/review/`; still `pendingApproval` and developer-only. `check_assets.py`, `inventory.py`, `check_logic.py` pass | Owner: choose A, B or a painted cover; `obj_alligator_open` pose; next build `littleSupermarket` (LEARN), `myLittleDragon` (FUN) |
| b4d040a | `cover_livingStorybooks` composed locally from approved layers (`scripts/compose_cover_storybooks.py`), bundled as a candidate **awaiting approval** (marked `pendingApproval`; contact sheet in `art/review/`); livingStorybooks files 6/6 present, still developer-only. `check_assets.py`, `inventory.py`, `check_logic.py` pass | Owner: approve the cover or supply a painted one; `obj_alligator_open` pose; next build `littleSupermarket` (LEARN), `myLittleDragon` (FUN) |
| de2d254 | `livingStorybooks` (Living Storybooks) built with story 1 "Ant and the Big Red Apple" (6 pages: tap, carry, tap, tap, feed, The End) using only approved art; words read aloud and replayable; hint at 7 s, arrow arrives at 14 s; developer-only; manifest 5/6 (cover missing). `python3 scripts/check_logic.py` passes incl. `check_story.py`; inventory 15 built / 48 planned | `cover_livingStorybooks`; alligator open/blink poses; next build `myLittleDragon` (FUN), `littleSupermarket` (LEARN) |
| 304e45c | `littleBakery` (Little Bakery) built: choose recipe → ingredients → stir → oven → decorate → serve; side-by-side landscape layout; interrupted stir/paused bake keep progress; developer-only; manifest 20 files (0 present). `python3 scripts/check_logic.py` passes incl. `check_bakery.py`; inventory 14 built / 49 planned | Art per `art/specs/littleBakery-art.md`; next build `livingStorybooks` (LEARN), `myLittleDragon` (FUN) |
| 51550bb | `first500Words` (My First 500 Words) built: 25 groups × 20 words, shelf → four things per page (tap to hear, drag to basket) → group star; saved progress; VoiceOver actions; developer-only; manifest 503 files (3 present). `python3 scripts/check_logic.py` passes incl. `check_wordbook.py`; inventory 13 built / 50 planned | Art per `art/specs/first500Words-art.md`; next build `livingStorybooks` (LEARN), `littleBakery` (FUN) |
| 33af076 | Stable IDs for all 63 approved titles (`ApprovedCatalogue.swift`), developer-only non-playable roadmap tiles, generated `docs/INVENTORY.md` (12 built+routed+playable, 51 planned, 26 originals kept), cross-world replacement `animalSafari→animalKingdom` removed, unknown IDs can never count as asset-complete; safe-area room panel + short-window mode, ground-locked street backdrop, door/tool/chick art hooks, pose cut-outs share the base box, Reduce Motion, VoiceOver actions; art spec `art/specs/alphabet-village-and-car-wash-remaining-art.md`. `python3 scripts/check_logic.py` passes (23 result lines) | Build `first500Words` (LEARN) and `littleBakery` (FUN): need per-game design spec; art per the spec |
| e0a09fa | Car Wash QA (van + family car + workshop): fixed interrupted rinse (spray/brush/water sound now stop on cancel, not next frame), new car keeps paint tool (now soap), still finger acting at stale pre-resize spot (now refreshed per frame); 6-car repeat wash, 5 live-resize mapping pairs. `python3 scripts/check_logic.py` passes | Native Car Wash + A-room UI cases in final review |
| 8cda349 | A-room QA on supplied art (apple, aeroplane, ant, alligator): fixed cancelled-touch cleanup, tilt after rapid taps (old rule left up to 2.79 rad), objects flung out of the room, ambience not resuming after interruptions, feed-speech repetition; PlayRules + 5 native A-room UI cases prepared. `python3 scripts/check_logic.py` passes | Native A-room cases in final review; next art obj_alligator_open/blink |
| 71bd68f | vehicle_1 van integrated (measured hubs (407.5,790)/(1053,790) r134, baseline 925 vs estimate (409,794)/(1056,794)/925); paint mask now body-colour based (glass, parcels, awning, face, cheeks, lights protected); Car Wash layout from window+safe areas (14 shapes: no overlaps, hit radius ≥26.7 pt); per-wheel progress; back button in safe area; rest time now pauses premium games and silences speech; Alphabet repeat-tap and revisit rules; emoji label removed. `python3 scripts/check_logic.py` passes | Next art: obj_alligator_open / obj_alligator_blink, then village_bg |
| 4e73beb | Car Wash backplate (floor row 1180 locked to tyres, ≤0.8 pt error in 6 window shapes, live reflow without rebuild); 63-title catalogue reconciled (32+31, originals kept); Alphabet Village Explore/Sounds with true en-AU first sounds + 92 object reactions; tactile Car Wash surface. `python3 scripts/check_logic.py` passes | Next art: vehicle_1 + hub hints, obj_alligator_open/blink, village_bg |
| e00cd09 | Synthesised loop channel (water spray, scrub, dryer air, garage tone, birdsong): seamless crossfade, fades, follows parent sound/volume, silenced on pause/rest and on exit; Car Wash tool loops follow fingers; Alphabet Village birdsong | Next art from queue; expression rig spec |
| 55ce776 | Unit + UI test targets added; VoiceOver LEARN/FUN on Home; card/back identifiers; alphabet data checked against the tests (26 rooms; X uses end /ks/) | — |
| 9202fb2 | Family car layers (hubs (407,746)/(1104,746) r134, ground 881; paint excludes windows/lights/face; roof gap keyed); universal layout; asset check OK; brace balance OK | — |

## Owner-only blockers (everything else continues)
| Blocker | Affected | Next action | Evidence |
|---|---|---|---|
| No macOS/Xcode host | Compiling, tests, native review, TestFlight | Final stage only: a Mac with Xcode 27.1, or (b) below | Only connected device is Windows `aulakhz` (win32 x64) |
| Hosted macOS minutes can't be verified as free | Same as above, if a Mac isn't available | Owner checks GitHub → Settings → Billing → Actions minutes left for the month | Session's GitHub token is repo-scoped (billing API returns 403); private macOS minutes count 10× |
| Missing artwork | Child visibility of each premium game | Supply files per `art/manifest.json` (queue below) | `check_assets.py`: alphabetVillage 6/102, carWash 8/20 files, others 0 |

## Art queue (priority)
1. `obj_alligator_open`, `obj_alligator_blink`, `obj_ant_blink` · 3. `village_bg`,
`village_house_0…5` · 4. letters B–Z objects · 5. `vehicle_1…3` (send hub centres + tyre baseline with each) and wash
tools · 6. remaining 10 covers, then each game's backgrounds and objects.

## Done ✓ / Open ☐
- ✓ Homepage preserved; LEARN/FUN libraries with illustrated rooms; A-room and family car integrated
- ✓ Universal iPhone/iPad, live resize keeps game and audio; Dynamic Type; asymmetric safe areas; no device detection
- ✓ Parental controls: session limit + rest screen; gate unlock; no child purchase prompts
- ✓ Test targets ready for the final review
- ✓ Audio loop system + Car Wash and Alphabet Village beds (synthesised)
- ☐ Ambience for the other 10 premium games (assign as each is built)
- ☐ Expression rig (eyes, eyelids, mouth), eye tracking, per-part reactions (needs layered character art)
- ☐ Texture atlases and lazy loading once art volume grows
- ☐ Remaining 10 premium games' art and gameplay; full 63-title catalogue
