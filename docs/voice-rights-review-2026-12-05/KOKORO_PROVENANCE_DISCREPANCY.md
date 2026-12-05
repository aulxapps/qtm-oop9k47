# Kokoro model fingerprint discrepancy (5 Dec 2026): explained, partly unauthenticated

Status: **the difference is explained; one file's hash is still unauthenticated; output rights still open.** Nothing generated with Kokoro is bundled, approved or cleared. No further models were downloaded for this update and no accounts were used. Evidence: `kokoro-release-comparison.json` (official GitHub release API data supplied by Codex, 21:33) and the updated `COMMERCIAL_AUDIO_REVIEW.md`.

| | Codex's model (its 63 supporting/event clips and the earlier Oopsy A–E and teacher auditions) | Claude's model (the 16 supporting-cast auditions in `audio/review/voice-cast-auditions/`) |
|---|---|---|
| Release | `model-files-v1.1` (published 18 Aug 2026; a re-export with a duration output, a float speed input and the vocabulary in the model metadata) | `model-files-v1.0` (published 28 Jan 2025) |
| Asset ID | 520133700 | 224414194 |
| `kokoro-v1.0.onnx` size | 325,505,369 bytes | 325,532,387 bytes |
| `kokoro-v1.0.onnx` SHA-256 | `beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a`: **equals the digest GitHub publishes for the asset** | `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5`: the older release has **no published digest**, so this hash is not authenticated (the matching size alone proves nothing) |
| `voices-v1.0.bin` | `bca610b8…fbf7d`, equals the published v1.1 digest (asset 520134664) | `bca610b8…fbf7d`: identical bytes, so the same authenticated archive |

What this means:
- The two ONNX files are **different exports from two different releases**; that explains the different sizes and hashes.
- It is **not** shown that the two files carry numerically identical weights. Do not claim it.
- Codex's model file is authenticated against the official published digest. Claude's is the official v1.0 asset by download URL, but its bytes cannot be authenticated against a published digest.
- If the supporting-cast auditions are ever chosen, re-render them with the authenticated v1.1 file (same voices archive, same recipe in `provenance.json`) before any clearance.
- The commercial output-rights question (kokoro-onnx issue #214) is unchanged: every Kokoro clip stays audition-only.
