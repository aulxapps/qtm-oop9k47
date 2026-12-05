# Kokoro model fingerprint discrepancy (5 Dec 2026)

Status: **open, unresolved**. Nothing generated with Kokoro is bundled, approved or cleared. No further models were fetched for this report and no accounts were used.

| | Codex review (`COMMERCIAL_AUDIO_REVIEW.md`, 5 Dec) | Claude download (5 Dec, about 20:30 Adelaide / 10:00 UTC) |
|---|---|---|
| Source stated | kokoro-onnx GitHub release assets ("give SHA-256 values that exactly match") | `https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx` |
| Release identifier | not recorded beyond "release assets" | tag `model-files-v1.0` |
| `kokoro-v1.0.onnx` SHA-256 | `beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a` | `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5` (325,532,387 bytes) |
| `voices-v1.0.bin` SHA-256 | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` (28,214,398 bytes): **identical** |
| `kokoro-v1.0.int8.onnx` | not used | `6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb` (92,361,271 bytes; downloaded, not used) |
| Wrapper | kokoro-onnx 0.6.1 (MIT) | kokoro-onnx 0.6.1 (MIT), installed with pip |
| Used for | Oopsy A–E and teacher auditions | the 16 supporting-cast auditions in `audio/review/voice-cast-auditions/` (recorded in its `provenance.json`) |

## What the release page shows now (read-only, 5 Dec)
The `model-files-v1.0` release page is dated 28 Jan (no year shown) and describes `kokoro-v1.0.onnx` only as an optimised f32 export (about 310 MB, which matches the 325,532,387 bytes downloaded). The page itself shows **no SHA-256 values**, its asset list did not load, and it shows no notice that an asset was replaced. A separate listing of the project's releases describes re-exported models with an added duration output; which release that text belongs to was not confirmed.

## Still unverified
1. Which exact file and release Codex hashed as `beb0d184…`, and where it saw the matching published SHA-256.
2. Whether the `model-files-v1.0` asset was replaced after release, or whether the two hashes come from different releases (for example a later re-export).
3. Whether both ONNX files carry the same Apache-2.0 weights (the shared, identical voice archive suggests the same model family but does not prove identical weights).
4. The open upstream question on commercial rights to generated output (kokoro-onnx issue #214) is unchanged by this report.

## Effect
Until 1–3 are settled the audition clips must record which ONNX hash made them (they do), and no clip from either file may be cleared or shipped. Resolving it needs either Codex's original download record or the release's published asset digests; no new model download is needed for that.
