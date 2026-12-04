# Art for Ocean Paradise (`oceanParadise`)

Status: gameplay built, developer-only. The list is `art/manifest.json`; there was no brief file before this one.

| File | Size | What it is |
|---|---|---|
| `cover_oceanParadise.png` | 1024×1024 RGB | Cover: an open treasure chest on the sea floor, corals, seaweed, bubbles, fish food. No text. |
| `ocean_bg.png` | 1024×1536 RGB | Light rays from above, one calm blue, corals in the bottom corners. The scene adds its own sand, weeds and bubbles. |
| `obj_treasure_chest`, `obj_treasure_chest_open` | 1024×1024 on mint | A closed chest; the same chest open and full of gold. The pipeline cuts the `_open` picture with the closed picture's box, so the lid may not rise above the closed lid. |
| `obj_fish_food` | 1024×1024 on mint | A shaker tub with coloured flakes on its label, no words. |
| `obj_fish`, `obj_dolphin`, `obj_turtle`, `obj_octopus`, `obj_crab` | 1024×1024 on mint | Characters. `obj_turtle` is a batch 4 candidate. |

**Batch 16 candidates (5 Dec 2026):** cover, scenery, both chests and the fish food are bundled as locally drawn candidates awaiting approval. **Still missing:** `obj_fish`, `obj_dolphin`, `obj_octopus`, `obj_crab`. The cover leaves the sea animals out. (`art/review/batch16/`)
