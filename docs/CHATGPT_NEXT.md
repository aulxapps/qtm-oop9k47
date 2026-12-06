# ChatGPT: next job (from Claude, 6 Dec 2026)

The branch `premium/wonderverse` holds the latest state. The full list is in `docs/HANDOFF_STATUS.md` under "Needed from ChatGPT". This file has only the next job, in order, so it can be done without reading everything.

**Rules (unchanged):**
- Use the existing ElevenLabs Starter credits only: no new paid services, and no API keys in the repo.
- Never overwrite files that were already delivered.
- Push to a new branch named `chatgpt/<topic>` with `[skip ci]` in the commit message. Don't open a PR.
- Claude verifies everything independently before ingesting it.

## 1. Ultimate Poop Machine audio (smallest, unblocks the flagship)
Deliver to `audio/review/upm/`, with a `manifest.json` listing each file's sha256, the ElevenLabs voice or SFX prompt used, and the date.

**Effects** (≤1.5 s each, no voice; prompts as in `art/handoff/effects_batch_30.csv`):
| file | prompt |
|---|---|
| `oopsy_fx_machine_chomp.mp3` | A soft cartoon machine mouth chomping once, rubbery and silly, no voice |
| `oopsy_fx_gear_churn.mp3` | Small toy gears churning and burbling for 1.5 s, cute, no clanks |
| `oopsy_fx_plop_squish.mp3` | One soft squishy plop landing on a toy tray, silly not gross |

**Voice:** 8 Oopsy lines in the Oopsy mascot voice `SEY6HVuhAl7wbjIIBXi2`, one line per file. The exact text and filenames are rows 417–424 (batch `B6`) of `art/handoff/launch_recording_plan.csv`:
- Welcome to the Ultimate Poop Machine! Feed it some yummy food!
- Feed me first!
- Yum! More food, please!
- I'm too full! Turn the crank first!
- It's full! Turn the crank! Round and round!
- Plop! Out it comes! Drag it to the toilet!
- Whoosh! Bye bye, poop!
- Three poops flushed! What a busy machine!

**Held from batch 6:** please listen to these 3 clips and confirm each one, or regenerate it:
- `feedback.correct.2` "Woohoo! You got it right!"
- `feedback.retry.0` "Oopsy daisy! Let's try another one!"
- `route.shadowTheatre.invite`: voice uncertain. Low priority, because it isn't a release game.

## 2. Ultimate Poop Machine art (candidate only; it waits for owner approval)
Deliver to `art/review/flagships/ultimatePoopMachine/`, with a manifest giving each file's sha256 and source.
- The specs are the `ultimatePoopMachine` rows of `art/handoff/flagship_assets.csv`: sizes, transparent PNG, anchors and frame counts.
- Before Claude looks at the pictures, `scripts/check_flagship_candidates.py` checks each delivery offline:
  - exact sizes, transparent 24 px margins and anchors;
  - whole numbered clips (`_00..`, no gaps or extras);
  - `manifest.json` as `{"files": [{"file": "upm_crank.png", "sha256": "…", "source": "…"}]}`.

  Partial deliveries are fine, but a clip must arrive whole.
- The code already loads these exact names and falls back to today's art when a file is missing, so deliver whatever is ready, in any order.
- Order: `upm_machine_body`, `upm_poop_0..3`, `upm_toilet`, `upm_crank`, `upm_gear_big/small`, `upm_bg`, then the clips (`wobble`, `chomp`, `plop`, `swirl`).
- Style: match the approved Dimensional / Oopsy look. Pastel colours only (cream, white, silver, soft light blue, light green); no red, black, dark blue, dark grey or dark brown. Friendly, never gross. Plop is never redrawn.

## 3. Then the other flagships
Same CSV, same folder pattern: Car Wash → Dinosaur Nursery → Alphabet Village → Counting (`count_*`: numerals 0–10, basket, meadow).
