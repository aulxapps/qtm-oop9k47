# Art pipeline (supplied ChatGPT artwork → app assets)

All tools are free, run locally on CPU, and use commercially-permitted models:

| Step | Tool | Licence |
|---|---|---|
| 4× upscale | Real-ESRGAN x4plus (`upscale.py`, via `spandrel`) | BSD-3 |
| Object cut-outs | Segment Anything ViT-B ONNX (`samx.py`: box + point prompts, edge-aware refine) | Apache-2.0 |
| Background repair / extension | LaMa big-lama (`build_layers.py`, `outpaint.py`) | Apache-2.0 |
| Character sheets → poses | `cut_sheet.py` (auto-detects every pose, SAM cut, hole fill, trims) | — |

Usage:

```bash
python3 upscale.py RealESRGAN_x4plus.pth sheet.png sheet_x4.png
python3 cut_sheet.py sheet.png sheet_x4.png out/ panda      # → out/panda_01.png … + panda.json
```

Homepage: `build_layers.py` cuts the characters/props listed in `boxes.json` + `points.json`,
repairs the background behind them (LaMa), and writes `layout.json`, from which
`PoopMachine/Wonderverse/HomeLayout.swift` is generated. `outpaint.py` makes the taller iPhone background.

Bundled art lives in `PoopMachine/Art/` and is loaded by name with `ArtLoader` — dropping in a file
with the expected name (e.g. `cover_carWash.jpg`, `vehicle_0.png`, `village_house_3.png`,
`library_learn.jpg`) replaces the interim procedural art with no code changes.
