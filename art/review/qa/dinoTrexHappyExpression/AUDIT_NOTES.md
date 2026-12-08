# Manifest audit: run, cross-check and hardening (review QA only)

Branch `claude/trex-expression-audit-hardening`, based on `chatgpt/trex-expression-manifest-audit` @ `df531f96ecb942246d970929fb42d65c252ae234`. That base is the expression pack `713b25c` plus `independent_manifest_audit.py`.

## 1. Run on a clean disposable checkout (offline)
`git worktree add --detach /tmp/audit_wt df531f9`, then `python3 -I art/review/qa/dinoTrexHappyExpression/independent_manifest_audit.py .` (Python 3.13.18). Result:

    PASS: 4 manifests, 30 PNG hashes, 1 generator hash, 22 recorded checks, 2 result sets   (exit 0)

## 2. Independent cross-check (separate code: hashlib + Pillow/numpy)
- **Manifests:** all four match their folders exactly, with no extra or missing files, and all 30 PNG SHA-256 values match.
- **Generator:** a single generator hash (`9851c08f…cfd7`) in all four manifests, equal to `make_trex_expression.py`.
- **`results.json`:** result pass, 22/22 checks; its frame and layer hash maps equal the files.
- **Base pinning:** every frame's `base_sha256` equals the real repaired frame in the tree, and both frame 00s are byte-identical to the repaired frames.
- **Contact tuples, measured from pixels in all 8 frames:** spec `[873, 310, 361, 22]` and fit `[879, 232, 285, 21]`, both equal to `results.json`.

## 3. Tamper tests (`audit_tamper_tests.py`, temporary copies only)

| test | expected | original auditor (df531f9) | hardened auditor |
|---|---|---|---|
| T0 untouched copy | PASS | PASS | PASS |
| T1 byte flip in a spec frame | FAIL | FAIL | FAIL |
| T2 byte flip in a fit layer | FAIL | FAIL | FAIL |
| T3 results.json contact value changed | FAIL | FAIL | FAIL |
| T4 generator edited | FAIL | FAIL | FAIL |
| T5 a results.json check marked failed | FAIL | FAIL | FAIL |
| T6 stray extra PNG in a frame folder | FAIL | **PASS (missed)** | FAIL |
| T7 repaired base frame 00 changed | FAIL | **PASS (missed)** | FAIL |
| T8 frame 00 edited, manifest sha256/base_sha256 and results rehashed | FAIL | **PASS (missed)** | FAIL |
| T9 spec frame 05 feet widened 10 px, manifest and results rehashed | FAIL | **PASS (missed)** | FAIL |

No false failure was found. The original auditor has **four weak checks**, each of which can pass when the books are kept consistent:
- **(T6)** It derives the inventory from the manifest and never lists the folder.
- **(T7)** It never compares `base_sha256` with the real repaired file.
- **(T8)** Its frame 00 identity check compares two fields of the same manifest, so it is self-referential.
- **(T9)** It reads the contact tuple from `results.json` and never measures it from the PNG.

## 4. Hardening (this branch: auditor and QA notes only)
`independent_manifest_audit.py` stays **stdlib-only**. It adds:
- an exact folder inventory;
- `base_sha256` checked against the repaired files, and frame 00 bytes against the repaired frame 00;
- per-frame exact contact measured from pixels, using a small zlib + PNG-filter decoder (8-bit RGBA, non-interlaced).

The decoder **fails closed** on anything else; this was checked with an RGB PNG and with an interlaced header. It agrees with Pillow on all 16 frames. A full run takes about 6 s.

Results on the real tree: **PASS** (`4 manifests (exact folders), 30 PNG hashes, 16 base pins to repaired files, 2 frame-00 byte copies, 16 measured contact tuples, 1 generator hash, 22 recorded checks, 2 result sets`). Tamper suite: 10/10 as expected (`audit_tamper_tests_output.txt`).

## Limits
- The auditor proves consistency and contact. It does not re-derive the art: a tamper that regenerates frames with a modified but rehashed generator and updates every record would need the full `verify_expression.py` (numpy/scipy) to catch.
- The tamper harness needs Pillow/numpy only to re-encode edited PNGs; the auditor itself needs none.
- Nothing else changed: no assets, expression pack, ChatGPT branch, app source, production, canvas, homepage or tests.
