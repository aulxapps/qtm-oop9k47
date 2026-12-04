# Poop Machine: rolling status (branch `premium/wonderverse`)

Spend so far: **A$0**. Repo: **private**. Apple: **nothing submitted or uploaded**. CI: **paused** (no zero-cost
route verified). Native checks and internal TestFlight happen **once**, after the full agreed app is assembled
(see `docs/FINAL_BUILD.md`).

## Latest
| Commit | Verified result (local, no build) | Next task |
|---|---|---|
| (this batch) | Car Wash backplate (floor row 1180 locked to tyres, ≤0.8 pt error in 6 window shapes, live reflow without rebuild); 63-title catalogue reconciled (32+31, originals kept); Alphabet Village Explore/Sounds with true en-AU first sounds + 92 object reactions; tactile Car Wash surface. `python3 scripts/check_logic.py` passes | Next art: vehicle_1 + hub hints, obj_alligator_open/blink, village_bg |
| e00cd09 | Synthesised loop channel (water spray, scrub, dryer air, garage tone, birdsong): seamless crossfade, fades, follows parent sound/volume, silenced on pause/rest and on exit; Car Wash tool loops follow fingers; Alphabet Village birdsong | Next art from queue; expression rig spec |
| 55ce776 | Unit + UI test targets added; VoiceOver LEARN/FUN on Home; card/back identifiers; alphabet data checked against the tests (26 rooms; X uses end /ks/) | — |
| 9202fb2 | Family car layers (hubs (407,746)/(1104,746) r134, ground 881; paint excludes windows/lights/face; roof gap keyed); universal layout; asset check OK; brace balance OK | — |

## Owner-only blockers (everything else continues)
| Blocker | Affected | Next action | Evidence |
|---|---|---|---|
| No macOS/Xcode host | Compiling, tests, native review, TestFlight | Final stage only: a Mac with Xcode 27.1, or (b) below | Only connected device is Windows `aulakhz` (win32 x64) |
| Hosted macOS minutes can't be verified as free | Same as above, if a Mac isn't available | Owner checks GitHub → Settings → Billing → Actions minutes left for the month | Session's GitHub token is repo-scoped (billing API returns 403); private macOS minutes count 10× |
| Missing artwork | Child visibility of each premium game | Supply files per `art/manifest.json` (queue below) | `check_assets.py`: alphabetVillage 6/100, carWash 3/14, others 0 |

## Art queue (priority)
1. `vehicle_1` 1536×1024 mint, side view facing right (send hub centres + tyre baseline) · 2. `obj_alligator_open`, `obj_alligator_blink`, `obj_ant_blink` · 3. `village_bg`,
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
