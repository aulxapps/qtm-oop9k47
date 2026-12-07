# Flagship checker: grouped clip notation (review-only QA change)

Branch `claude/flagship-checker-clip-groups` from `premium/wonderverse@49326ac`. Only these files changed:
- `scripts/check_flagship_candidates.py`
- `scripts/test_flagship_candidates.py`
- this evidence folder

App code, approved Home/stills, `art/handoff/flagship_assets.csv`, source branches and production assets are untouched.

## The bug
The Dinosaur Nursery row reads:
- path: `obj_baby_longneck/trex/triceratops (exist) + clips`
- clip column: `baby_longneck|baby_trex|baby_triceratops + _happy_00..07 and _eat_00..07 (8 f each)`

The parser skipped both path parts (`(exist)` and `clips`), then `continue`d before reading the clip column. Its clip regex can't read the grouped form anyway.

So the row expected **nothing**. Any baby clip frame was only a NOTE ("not in flagship_assets.csv"), and a wrong, partial or malformed baby clip could never fail.

## The change (minimal, fail-closed)
- **`clip_groups()`** reads exactly `sprite|sprite|… + _suffix_NN..MM and _suffix_NN..MM (comment)`. It expands to one clip per sprite and suffix, on the row's pixel canvas (here 760×900), in the row's folder.
  - The six Dinosaur Nursery clips become 48 expected frames.
  - Like other clip frames, each frame is checked for canvas, PNG/RGBA, clear margin and non-emptiness, and for no gaps, no extras, delivered whole and the manifest SHA-256.
- **Fail-closed parsing:** a clip cell that contains a frame range neither notation can read now stops the check with `ValueError`, instead of silently expecting nothing. This covers a bad range, a reversed range, a duplicate sprite, a duplicate clip, an unknown joiner and a missing underscore. A simple clip on a row with no base sprite is refused the same way.
  - Descriptive cells without a range (`(rotated in code)`, `6 f`) are unchanged.
- **Fail-closed names:** an unknown file named after a sprite that has grouped clips (e.g. `baby_longneck_happy_00 copy.png`, `baby_longneck_dance_00.png`) now fails instead of being a note. This applies only to grouped sprites, so other games' behaviour cannot change.

## Evidence

**Unchanged behaviour** (`snapshot_checker.py`, comparison in `before_after_comparison.txt`):
- The parsed spec of every other game (alphabetVillage, carWash, counting, ultimatePoopMachine) is identical.
- The full `run()` JSON is identical on the real candidate sets: UPM (`premium/wonderverse`, 52/52 pass), Car Wash (`f34b7df`, 16/16) and counting tiles (`d259919`, 17/17).
- Dinosaur Nursery keeps its 11 previous entries and gains exactly the 48 baby clip frames.

**Real candidate** `dc28765`, strict set: before, 0 pass and 8 notes; after, **8 pass and 0 fail**. The passes are `baby_longneck_happy_00..07.png`.

**Tests** (`red_green_tests.txt`): rule group 14 uses synthetic temporary fixtures only.
- Real-sheet expansion and the 48 names.
- Complete clip: 8 pass, the other 5 clips listed missing. All six clips: 48 pass.
- Missing frame. Unexpected frames: frame 08, a stray copy, an unlisted clip of a grouped sprite.
- Duplicate spelling.
- Wrong size, wrong mode, margin breach, undecodable file.
- Seven malformed notations and a clip without a base sprite, all raising. Descriptive cells still accepted.
- Results: **21 failures against the original checker, 0 against this one.** `check_logic.py` passes in full ("OK: all logic checks passed"; flagship preflight 14 rule groups, 0 fails). Art isolation passes.

**Fit proposal** (`fit_exception_report.py`, output in `fit_exception_report_output.txt`): the default checker gives **0 pass, 8 fail**, each frame "is 764x900, expected 760x900".
- The report also shows the margin exception: 4 px on every side where the CSV needs 24, with feet 4 px above the edge where the CSV needs 24 ± 4.
- Frame 00 is byte-identical to the accepted still.
- The checker does **not** permit the fit set: there is no flag, allowance or relaxed rule. The exception is documented only for the owner's review decision. The fit set is preferred for review (no size jump); the strict set remains the CSV-compliant alternative.

## Not covered (unchanged)
- `dino_egg_wobble_00..05 (6 f per egg)` is still read as one 6-frame clip on the egg canvas, as before. "Per egg" is ambiguous in the sheet, and changing it would alter existing behaviour.
- Clip frames are not anchor-checked, as before; frames move.
