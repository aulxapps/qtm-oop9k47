# Optional classic instruction replay — owner-review candidate only

Five classic learning routes: Trace Letters, Counting, Colors & Shapes, Body Parts, Feelings. Not applied to the private repository. No artwork, routes, production code paths, settings, voice assets, or existing approval changed.

All proposed additions are compiled only under DEBUG and only display if explicitly launched with `-previewClassicInstructionReplay`. Existing five game variants supply the current prompt from live state; no round resets, score changes, stale last narration, or extra speech when paused, sound/voice disabled, snapshotting, before initial setup, or within 0.8 seconds of the last repeat. Uses the existing on-device FunnyVoice teaching path, not new voice models. Existing scheduler can still make its own independent utterances; native audio sequencing must be tested.

Verified against exported eight source files: git apply --check succeeds; removing added DEBUG blocks reproduces original source exactly. This is static source validation only, not Swift compile or UI test. Proposed native tests: flag absent/present, five routes only, accessibility label, pause hides button, mute skips narration, fast taps, round advance, rotation and landscape safe area, speech overlap with scheduled prompts, exit cleanup. Do not merge or activate release behavior without owner decision.
