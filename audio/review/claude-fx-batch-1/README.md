# claude-fx-batch-1: three original sound-effect candidates (review only)

These are for the owner to listen to. They are **not bundled, not wired in and not approved**. The app keeps its
existing synthesised fallbacks until the owner approves them. Approved files would then go through
`scripts/ingest_effects.py` in a separate commit.

| File | For | Spec (effects_batch_30.csv) | Length |
|---|---|---|---|
| `oopsy_fx_egg_tap.wav` | each egg tap before hatching: Dinosaur Nursery eggs, Alphabet Village E-room egg | tiny soft eggshell tap-crack, single crack, ~0.3 s | 0.16 s |
| `oopsy_fx_munch.wav` | Dinosaur Nursery: a baby eats | baby dinosaur happily munching leaves, <=1 s, cute | 0.95 s (3 munches) |
| `oopsy_fx_polish_squeak.wav` | Car Wash: polishing | shiny polish squeak-squeak on a toy car, short | 0.62 s (2 squeaks + faint shine ting) |

**Listen:** play `preview_all_three.wav` (all three, 0.6 s apart) or each file on its own. `preview_spectrograms.png` shows the
waveform and spectrogram of each.

**How they were made:** all three are synthesised in `make_fx.py` from oscillators, filtered noise and envelopes, with a
fixed random seed. That means no samples, no recordings, no third-party audio, no voices, no AI model, no network and no
credits, and rerunning the script reproduces identical bytes. The SHA-256 of each file and the full provenance are in
`manifest.json`.

**Checks:**
- Every file is mono, 44.1 kHz, 16-bit PCM WAV, peak -8 dBFS.
- No clipping: 0 samples at full scale, and the flat factor is 0.
- Every file starts and ends at zero.
- No hard starts or stops inside a file: every part fades in over 2 ms and out over 10 ms.
- Every file is 1 second or shorter.

| File | RMS |
|---|---|
| Egg tap | -26.7 dBFS |
| Munch | -23.1 dBFS |
| Squeak | -21.4 dBFS |

These sit within the range of the accepted effects (-36 to -19 dBFS).

**Honest quality note:** this is careful synthesis, not recorded foley. The egg tap and the polish squeak are the
strongest of the three. The munch is soft, rhythmic and leafy, but with no voice allowed it can't sound "cute dinosaur"
in itself: it's a gentle crunch with a low cheek thump. If it doesn't land when you listen, keep the fallback or brief a
recorded/ElevenLabs version later. Nothing here has been played on a device yet.
