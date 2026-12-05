# Learning narration, child name and game music (developer preview)

Owner direction, 5 Dec 2026. Everything here is **developer-only** (`-devGames`); children hear none of it until the owner approves. Voice selection (five auditions) is untouched: no recorded or generated character voice is used.

## Teach before asking (shared choice-game base)
`ChoiceGameScene` (PlayHelpers.swift) is the base of every "choose one" learning game (`QuizGameScene` and its 16 games, plus Big and Small World). With narration on, each round:
1. **Teaches** every word the child has not met this session: "This is a lion." then, slower, "Lion!", then one short true fact when there is a reviewed one (`VocabularyFacts.json`, 55 words). The card being named gently bounces in time (a gold outline only under Reduce Motion).
2. **Asks** the question.
3. **Right answer:** the game's own praise; now and then (every third right answer) a supportive line with the child's name, if a grown-up set one: "Good job, Alex! You're doing really well!"
4. **Wrong answer:** "Nearly! This one is the lion." while the right card bounces, then "Let's try again." Nothing is lost; no "wrong", "no" or "bad".
5. **Replay:** tapping the question repeats the last teaching at any time.

Letters (`teachLetter`) say the letter name, then its **sound** from IPA (`Phonics.ipa`, e.g. M → /mː/), never the name twice. Numbers count with the things ("one, two, three. Three apples!"). Colours and shapes are shown and named ("This colour is red. Red!").

**One voice at a time:** the narrator stops Phonics, the Oopsy voice and itself before every line; any Oopsy voice stops the narrator. Background music ducks to silence while anyone speaks.

**Teaching voice:** the device's own offline Australian English voice, preferring a clear female voice when installed; warm pace (0.42), single words slower (0.34). It is an original setting of the system voice and imitates no real person. Oopsy's playful reactions stay separate.

## Child's first name (grown-ups only)
Behind the parental gate (Settings → "Learning voice (preview)", developer preview only): an optional first name or nickname (letters, spaces, hyphen, apostrophe; up to 20), a switch "Use the name in praise" (**off** until turned on), and "Clear name". Stored in this device's UserDefaults only: never synced, sent, logged or used for analytics; no surname, birthday or account. Without a name, every line reads naturally.

## Background music by activity
Ten original loops (two owner packs, hashes in `audio/review/oopsy-music-preview/` and `-2/`), chosen per game in `GameMusic`:

| Loop | Games |
|---|---|
| Learning garden | numbers, colours, sizes, shopping, weather, plants, recycling |
| Puzzle curiosity | puzzles, patterns, memory, shapes, sequences, opposites |
| Adventure explorer | world travel, pirates, castle, snow |
| Ocean bubbles | ocean lab, ocean paradise, beach |
| Space starlight | space station, universe |
| Vehicle parade | car wash, trains, airport, road safety |
| Wildlife forest | Australian wildlife, animal kingdom, dinosaurs |
| Art & creativity | paint, toy, robot building, construction, fashion, dollhouse, ice cream, bakery, sand, puppets |
| Fun playground | theme park, bubbles, monsters, surprise eggs, Ultimate Poop Machine (game), farm, dragon |
| Calm care & bedtime | Feelings Village, Animal Spa, Shadow Theatre |
| **Silence** | phonics and word teaching (Alphabet Village, Phonics Express, Writing Garden, First 500 Words), read-aloud stories, quiet care routines (Animal Doctor, Potty Adventure, Healthy Habits) and games with their own music |

One loop at a time (the old one fades out fully before the next fades in), gentle level (0.35 × parent volume), follows the master sound and music switches live, pauses with the game (parent sheet, rest time), stops when the app goes to the background. Any game not listed stays silent.

## Tests
`PoopMachineTests/LearningNarrationTests.swift` (name cleaning, opt-in, local storage and clearing, developer gate, teaching lines, phonics sounds, praise frequency, warm modelling, music mapping, bundled loops, facts) and `PoopMachineUITests/LearningNarrationUITests.swift` (the grown-ups' name controls). `scripts/check_learning.py` checks the same promises on every check run. Native runs are unverified while GitHub Actions cannot start.

## Instrument sounds (developer preview)
Thirteen short synthetic approximations (owner pack, not real recordings; hashes in `audio/review/oopsy-instrument-preview/`). After an instrument is taught, the child can tap the question to hear the teaching again; the instrument's sound then plays once, after the voice has finished. Never automatic, never over a voice, sound-effects switch respected. No sound for the microphone, which is not an instrument and must never suggest recording.

## First 500 Words facts (5 Dec 2026)
With developer narration on, a deliberate tap on a First 500 Words card says the word and then its one short fact through the shared narrator; a basket drop says only the word (so the page can move on), "Say the words" reads each word with its fact, and clearing a page stops the narrator. With narration off the scene keeps the old Phonics word. Facts are looked up by the word the card shows (lowercased). `scripts/check_fact_lookup.py` (Codex) parses `WordBook.swift` and fails if any of the 500 shown words has no fact (500/500 now; `yo-yo` was the one miss), and `scripts/check_preflight.py` also fails if the scene stops speaking facts or loses the developer gate. Patch by Codex; not compiled here — native build and VoiceOver checks are still owed.

## Replay in seven playground learning games (5 Dec 2026, Codex patch)
Number Island (number flag), Phonics Express (picture), Shape Factory (empty blueprint), Writing Garden (a speaker disc in the bottom-left, outside the tracing area), Colour Lab (the bowl), Little Supermarket (the shopping-list strip) and Pattern Railway (the empty wagon) each have an explicit `replayPrompt()`: a deliberate tap or the VoiceOver "Hear it again" action repeats the **current live instruction**, no sooner than 0.8 s after the last line, never while the train/boat is moving or a letter is being traced, and without changing any game state. With developer narration on it speaks through the shared narrator (`say(current line)`; Writing Garden uses `replayLetterInstruction`, which keeps the IPA letter sound), otherwise through Phonics as before. These scenes never use `LearningNarrator.replay()`, whose saved lines could belong to another game. Phonics speech now stops the teacher narrator first (one voice at a time), and `WonderScene` stops the narrator on pause and exit. Merged by hand around the Colour Lab milestone; `scripts/check_explicit_replay.py` (Codex, 10 tests) checks the wiring (old source 0/7, now 7/7). Not compiled here: native build, VoiceOver and layout checks are still owed.
