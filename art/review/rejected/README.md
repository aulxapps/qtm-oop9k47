# Rejected owner-supplied pictures (kept for the record only)

Not bundled, not listed in the manifest, not used by any game or check. Do not move them into `art/incoming`.

| File | sha256 | Why rejected (5 Dec 2026) |
|---|---|---|
| `obj_giraffe_v1.png` | `a97971ecafe605270cd2c1563a1c719028e5f8571905d40056e3053cdc0ed2b8` | cut-out filled 49.5% of its box (minimum 50%) |
| `obj_kangaroo_v1.png` | `72e9eb9cb4b3f5d6fb0019341c4c57a2d1ba67d0d1f3c57d9bcc9913c05b7052` | cut-out filled 49.6% of its box (minimum 50%) |
| `obj_kangaroo_v2.png` | `e5db0a5539c5237381d398dba5947a225bb7c13d8f180db0f72e60702f7f1cfd` | identity: round ears and a round bear-like face; only the pouch and tail say kangaroo. The technical look-only inspection passed (subject 46%, estimated box fill 83%); it was not ingested. |

## cover_animalDoctor (supplied 5 Dec 2026), rejected
`cover_animalDoctor_supplied_2026-12-05.png`, 1254×1254 RGB, sha256 `b5cde7ec45013420883dad052019e7545f9432b29ecb5c2e333b243c91e44107`.
The existing cover check failed: the library shows covers in a 0.9-wide box, cutting 51 px (at 1024) from each side,
and that strip must be quiet (lightness spread ≤ 34). The left strip holds the bright window and the pot plant
(spread 38). Nothing was cropped or changed and the threshold is unchanged. A resubmission should keep the outer ~6 %
on both sides plain (soft wall), with the window and plant moved inwards.
