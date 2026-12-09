# Adversarial audit: Dino Nursery fit-canvas decision packet (e188c51)

This report audits `claude/dino-fit-canvas-decision-packet` at `e188c51569e4a544580441fbebe7a0e7b5ab39c6`. It is review-only and A$0. It does **not** modify, approve or adopt the packet, any variant, the rule or the art.

**Result: 40 cases. 35 ok, 2 limitations, 3 unclaimed gaps, 0 defects.**

## Method

- **Harness:** `audit_packet.py` (sha256 `0c7d4026…`), stdlib plus Pillow, which is an existing dependency. It is offline and reads only exact commit objects with `git show` / `git ls-tree`, with lazy fetch disabled.
- **Disposable packet:** the harness extracts the 14 packet files from e188c51 into a temp folder. Every tamper case runs on a fresh copy, and the temp folder is deleted at the end.
- **Independence:** the packet's generator is not imported. Every fact is re-derived from:
  - the 72 pinned source frames;
  - the f3477f2 pin registry (`32395713…`), checker (`a9c1a0ec…`) and committed results;
  - the 49326ac stills;
  - the packet's documented sheet geometry.

  The generator runs only as a subprocess, to rebuild the packet the way its own `--check` does.
- **Command** (run twice, outputs byte-identical):

  ```
  python3 -I art/review/qa/dinoFitCanvasDecisionPacketAudit/audit_packet.py . <out_dir>
  ```

- **Detectors:**

  | Kind | Detectors |
  |---|---|
  | Packet-own | manifest sheet hashes; byte comparison with a fresh e188c51 rebuild (what its `--check` does, including extra `.png`/`.json`/`.txt` files); hashes and figures quoted in the README |
  | Independent | inventory; manifest (parsed with a duplicate-key-rejecting parser); source pins; clip facts; checker re-run; committed results; expression pairs; PNG chunks; geometry; region; mask; label palette; transparent background; Pillow/FreeType environment; language scan |

## Verification of the untouched packet (V0–V10: all ok)

| ID | Check | Result |
|---|---|---|
| V0 | no detector fires | 171/171 pasted regions byte-equal to their sources |
| V1 | 9 clips / 72 frames match the f3477f2 pins and the bytes at each ref | true |
| V2 | 8 ordered frames + manifest at each ref (`git ls-tree`) | true |
| V3 | frame 00 = still | 9/9 |
| V4 | exact contact | 72/72 frames |
| V5 | 0% jump | 9/9 |
| V6 | 14-window layout records | 9/9 |
| V7 | f3477f2 checker re-run with pins | 9/9 exit 0 |
| V8 | expression = repaired-only + layer, byte-exact; changes only under the layer alpha; base hashes pair | true |
| V9 | e188c51 generator run twice: byte-identical to each other and to all 11 committed outputs | true |
| V10 | no recommendation/selection/approval wording in the README, build log, manifest strings or sheet labels | true |

**Pixel fidelity:**
- The 171 regions are 147 source regions plus 24 derived evidence masks.
- Each was compared as raw RGBA, including the RGB of fully transparent pixels. That rules out any resize, recolour or crop of the frames.
- Each contact strip is full width and covers the still's contact row − 23 down to the last row, taken from the named frame.
- Every pixel outside labels and pastes is (0,0,0,0).
- Label strips are opaque and contain only cream/ink blend colours.
- The PNGs carry only IHDR, IDAT and IEND chunks.

## Tamper cases (disposable copies)

| ID | Tamper | Packet-own detection | Independent detection | Class |
|---|---|---|---|---|
| T1 | sheet pixel edit, manifest not rehashed | file-hash, rebuild, README | region | ok |
| T2 | same edit, manifest rehashed consistently | rebuild, README | region | ok |
| T3 | RGB of a fully transparent pixel changed (invisible), rehashed | rebuild, README | region | ok |
| T4 | trex_eat ↔ triceratops_eat sheets swapped, rehashed | rebuild, README | geometry | ok |
| T5 | sheet renamed (manifest key renamed) | file-hash, rebuild, README | inventory, manifest | ok |
| T6 | frame pasted 1 px off (cropped), rehashed | rebuild, README | region | ok |
| T7 | frame resized to 99%, rehashed | rebuild, README | region | ok |
| T8 | contact strip cropped by 1 row, rehashed | rebuild, README | region | ok |
| T9 | two contact strips swapped (provenance), rehashed | rebuild, README | region | ok |
| T10 | caption text changed in the same cream/ink palette, rehashed | rebuild, README | none (no OCR, see L2) | ok |
| T11 | label painted a foreign colour, rehashed | rebuild, README | label | ok |
| T12 | evidence mask pixel added, rehashed | rebuild, README | mask | ok |
| T13 | background pixel alpha set to 1, rehashed | rebuild, README | background | ok |
| T14 | manifest source commit changed | rebuild, README | source-pin | ok |
| T15 | manifest frame sha256 changed | rebuild, README | source-pin | ok |
| T16 | sheet missing | file-hash, rebuild | inventory | ok |
| T17 | duplicate manifest entry (wrong first, right last) | rebuild, README | manifest | ok |
| T18 | manifest Pillow changed to 12.0.0 | rebuild, README | env | ok |
| T19 | manifest FreeType changed to 2.13.2 | rebuild, README | env | ok |
| T20 | manifest status rewritten to recommend/approve | rebuild, README | language, manifest | ok |
| T21 | README gains a recommendation sentence | **none** | language | gap |
| T22 | README gains a neutral sentence | **none** | none | gap |
| T23 | generator edited (comment) | README hash only | none | ok |
| T24 | extra unlisted `.png` | rebuild | inventory | ok |
| T25 | sheet re-encoded at another zlib level (same pixels), rehashed | rebuild, README | none (pixels equal) | ok |
| T26 | nondeterministic rebuild (same pixels, different bytes) | rebuild | n/a | ok |
| T27 | extra unlisted `notes.md` | **none** | inventory | gap |

**Notes:**
- **README detection depends on quoted hashes.** Packet-own detection of manifest edits (T14–T20) works only because the README quotes the manifest's hash. The manifest itself is not self-hashed.
- **The generator is covered only by the README.** `packet_manifest.json` records the generator's path but not its hash; the only packet-own guard is the hash quoted in the README (T23).

## Unclaimed gaps (the packet never claims these; recorded, not defects)

- **T21/T22: the README is unhashed.** No packet artefact hashes `README.md`, so wording added to it, including a recommendation, is caught only by git history or this audit's language scan.
- **T27: other file types are invisible to `--check`.** The packet's `--check` only compares `.png`/`.json`/`.txt` files, so an extra file of another type goes unnoticed.

## Limitations

- **L1:** rebuild determinism could only be checked under the installed Pillow 13.0.0 / FreeType 2.14.3. The packet itself documents that label rasterisation is version-dependent. Frame regions are verified independently of label rendering.
- **L2:** this audit does no OCR. Caption wording is verified through rebuild bytes and the README's sheet hashes (T10), not read independently.
- **Language scan:** it is lexical and runs per line. Negated phrasing and owner-decision items such as "Adopt or reject…" or "Approve or reject…" are deliberately allowed.

## Harness self-corrections during development (recorded for transparency)

- **Language scan masking:** the first scan treated the manifest's text fields as one JSON line, so the owner-decision wording masked an injected "recommended and approved" status (T20). Each string is now scanned separately, and T20 is detected.
- **`--check` emulation:** the first emulation of the packet's `--check` ignored extra files. It now mirrors e188c51 exactly, so an extra `.png` is detected (T24) and an extra `.md` is not (T27).
- **Sentence-level scanning:** this flagged "Adoption would need a separate sheet-row…", the second sentence of owner decision 1. Scanning per line keeps that item's context. It was a false positive, not a packet defect.

## Outputs

| File | sha256 |
|---|---|
| `audit_output.txt` | `66bd66e9b5f0951f8215022b74300d1344b306ecc0dc70bb745963bb6ec3c2ff` |
| `audit_results.json` | `bdcb89f9dc9abc1e12c4b1deaf3777da17c253b58a38caa42c66dfd70c65e8c2` |

Two full runs gave byte-identical `audit_output.txt` and `audit_results.json`.

## Preserved

The following were not modified:
- e188c51, f3477f2 and every existing branch;
- the source art, the rule and the pins;
- the production app and the homepage;
- the authoritative sheet;
- the flagship checker.

No integration, merge, approval, build, user test, TestFlight, dependency, key, billing or spend was involved.
