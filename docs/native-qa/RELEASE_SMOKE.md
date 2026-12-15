# Release smoke: what it proves, and the one remaining native check

The all-89 interaction tests (`CatalogueByIDUITests`, the per-game UI tests and the game tracker) run the **Debug** product with the DEBUG-only `-devGames` and `-unlockAll` switches. Before this check, the real internal product (Release + `OOPSY_INTERNAL`) was compiled but never launched.

## Automated (same no-sign verification run, iPhone and iPad)

- **Build.** `release_internal_build` builds with the `PoopMachineReleaseSmoke` scheme: `build-for-testing -configuration Release`, with `OOPSY_INTERNAL` passed on the command line, its own DerivedData and `CODE_SIGNING_ALLOWED=NO`.
  - That scheme contains only the app and the UI-test runner, so the app is not built for `@testable` unit tests.
- **Run.** `release_smoke_iphone` and `release_smoke_ipad` run `test-without-building -configuration Release` from that DerivedData. They pass `TEST_RUNNER_OOPSY_RELEASE_SMOKE=1` and run only `ReleaseSmokeUITests`:
  1. `testApprovedHomeIsTheDefault`: the Oopsy home, with doors and Oopsy, is the first screen, and the old home is absent.
  2. `testLockedByDefaultAndDebugSwitchesHaveNoEffect`: with no plan, an original game (`counting`) and a premium game (`carWash`) both stop at "This game is locked". With `-unlockAll YES -devGames YES`, `abc` is still locked, because those switches are compiled out of Release. An unknown route stays on the home.
  3. `testCatalogueIs42LearnAnd47Fun`: each library's lazy grid is scrolled to collect every `game.*` identifier, and the result must equal the 42 LEARN and 47 FUN release ids exactly.
- **Evidence.** These checks count only if all three tests **Passed** in that run's xcresult: a skipped test is not a pass. `write_verification_record.py` and `release_gate.py` require both devices.
- **Offline wiring proof.** `scripts/check_release_smoke.py` (part of `check_logic.py`) checks the scheme, the commands, the evidence, the record and the gate. It also checks that 42 + 47 is truly what the internal build shows: the list matches `ReleaseScope`, originals are not hidden, and all 63 premium games are asset-complete. Finally, it checks that the app has no production unlock override.

## Remaining native check: the unlocked path of the Release product (not automated)

No unlock override was added to the product. The StoreKit fixture is not used for UI tests here, for two reasons:
- Xcode's command-line tools do not reliably sync `.storekit` files to the simulator on newer runtimes (FB22237318).
- A purchase must go through the parental gate.

The in-process `StoreKitFixtureTests` cover the entitlement rules (Debug). The unlocked path of the actual internal product is checked once, by hand, in the internal TestFlight build:

1. On an iPhone and an iPad (sandbox Apple ID), open the app: Home, then LEARN. A game is locked.
2. Grown-ups (3-second hold), then the parental gate, then buy the internal tester unlock (free in the TestFlight sandbox).
3. Open one LEARN game and one FUN game. Each must play and return to its own library.
4. Force quit and relaunch: still unlocked. Restore Purchases on a second device unlocks it too.
5. Record the device, build number, Apple ID type (sandbox) and the result in `docs/native-qa/`.
