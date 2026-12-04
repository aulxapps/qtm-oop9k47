# Art for Pattern Railway (`patternRailway`)

Status: gameplay built, developer-only. 4 of 8 files present: the load on every train is the approved `obj_apple`,
`obj_ant`, `obj_aeroplane` and `obj_alligator`, so the patterns already use final art. Missing: the cover, the
scenery and the train itself (stand-ins are shown under the developer switch only). Style, palette and the mint
cut-out rule: see `alphabet-village-and-car-wash-remaining-art.md`. No text, numbers, logos or signs on anything.

| File | Size | What it is |
|---|---|---|
| `cover_patternRailway.png` | 1024×1024 RGB | Cover: a little toy train seen from the side, travelling left, three open wagons carrying apple, ant, apple (a pattern you can read at a glance). Soft hills behind. No text. |
| `railway_bg.png` | 1024×1536 RGB | Toy countryside: pale sky and soft hills in the top third, **one straight level track across the full width with its rail top on row 520**, plain grass or a cream platform below it (rows 600–1536 stay calm and uncluttered: the three choices sit there). No train, station signs or text painted in. |
| `railway_engine.png` | 1024×1024 on mint | Toy steam engine, exact side view, **facing left**, wheels resting on the bottom edge of the artwork (row ≈ 940), rounded and friendly, turquoise body with coral and gold trim, small puff-free funnel (no smoke painted in). No face needed; if it has one, eyes on the cab side. |
| `railway_carriage.png` | 1024×1024 on mint | One open-topped toy wagon, exact side view, same wheel height and baseline as the engine (row ≈ 940), low flat bed with its top edge near row 560 so a picture can stand on it, lavender with cream rim. **Empty**: the app puts the load on it. Couplings short, on both ends. |

The app draws one engine and five identical wagons in a row, each one "unit" wide, so engine and wagon should fill
about 92% of the frame width and share one baseline. The load stands on the wagon bed; the empty wagon gets a gold ring
from the app. Choice plates, progress dots and the hint glow are drawn by the app and need no art.

**Batch 11 candidates (5 Dec 2026):** the cover, scenery, engine and wagon are bundled as locally drawn candidates awaiting approval (`art/review/batch11/`). Checked against this brief: rail top on row 520, engine and wagon wheels on row 940, wagon bed on row 560, both 91% of the frame wide. File gap: none. Approval gap: those 4 files. The train is small on the cover.
