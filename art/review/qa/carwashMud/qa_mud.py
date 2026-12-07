#!/usr/bin/env python3
"""QA for the carwash_mud_0..2 candidates (read-only; app code unchanged).

1. Alpha/edge: RGBA 512x512; no alpha inside the 24 px margin; fully clear pixels carry no colour; edge pixels are
   not darker than the splat body (no dark halo when composited); content centred (same pivot for all states);
   heavy > medium > light in coverage; light caramel colours only (no red, nothing dark).
2. Composition: the decals on the real Car Wash car (vehicle_0_body, clipped to its silhouette) over the real
   carwash_bg backplate, placed with the real layout model (scripts/check_carwash_layout.compute) in the same 14
   iPhone / iPad / Split View / Stage Manager / Duo windows. NOTE: the shipped scene does not load these files; it
   draws mud procedurally (CarWashSurface, tint 0.62/0.46/0.33). Placement here is a PROPOSAL: four decals on the
   sills/wheel arches and door, each 0.30 x car width, the same four spots in every state.
Usage: python3 qa_mud.py <candidate_dir> <out_dir>"""
import colorsys
import importlib.util
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
cand, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
ok = True
mud = [Image.open(os.path.join(cand, f'carwash_mud_{i}.png')) for i in range(3)]
cover = []
for i, im in enumerate(mud):
    a = np.asarray(im); al = a[..., 3]; rgb = a[..., :3].astype(float)
    m = 24
    margin_clear = not (al[:m].any() or al[-m:].any() or al[:, :m].any() or al[:, -m:].any())
    clear_colour = int(rgb[al == 0].max()) if (al == 0).any() else 0
    ys, xs = np.nonzero(al > 8); cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    top = al.max(); body = rgb[al >= top * 0.9]; edge = rgb[(al > 8) & (al < top * 0.78)]          # body = near-full opacity for this state
    lum = lambda p: 0.2126 * p[:, 0] + 0.7152 * p[:, 1] + 0.0722 * p[:, 2]
    halo = lum(edge).mean() - lum(body).mean() if len(edge) and len(body) else 0
    hs = np.array([colorsys.rgb_to_hsv(*(p / 255)) for p in body[::19]])
    red = (((hs[:, 0] < 0.03) | (hs[:, 0] > 0.95)) & (hs[:, 1] > 0.4)).mean() * 100
    dark = (lum(body) < 90).mean() * 100
    cover.append((al > 8).mean())
    good = im.size == (512, 512) and im.mode == 'RGBA' and margin_clear and clear_colour == 0 and abs(cx - 256) <= 2 and abs(cy - 256) <= 2 \
        and halo > -12 and red < 0.5 and dark < 0.5
    ok &= good
    print(f"carwash_mud_{i}: {im.size} {im.mode}; margin clear {margin_clear}; colour in clear px {clear_colour}; centre ({cx:.1f},{cy:.1f}); "
          f"edge vs body luminance {halo:+.1f}; body luminance {lum(body).min():.0f}-{lum(body).max():.0f}; red {red:.2f}%; dark {dark:.2f}%; "
          f"coverage {cover[-1] * 100:.1f}%  {'ok' if good else 'CHECK'}")
ok &= cover[0] > cover[1] > cover[2]
print('progressive coverage heavy > medium > light:', cover[0] > cover[1] > cover[2])

spec = importlib.util.spec_from_file_location('cwl', os.path.join(ROOT, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec); spec.loader.exec_module(cwl)
bg = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Scenes/carwash_bg.jpg')).convert('RGB')
car_img = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Vehicles/vehicle_0_body.png')).convert('RGBA')
SPOTS = [(0.22, 0.30), (0.78, 0.30), (0.50, 0.42), (0.36, 0.62)]      # (u across, v up) on the car body


def scene(W, H, ins, state, k=0.5):
    L = cwl.compute(W, H, ins)
    Wi, Hi = int(W * k), int(H * k)
    s = max(Wi / bg.width, Hi / bg.height); b = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1))
    img = b.crop(((b.width - Wi) // 2, (b.height - Hi) // 2, (b.width - Wi) // 2 + Wi, (b.height - Hi) // 2 + Hi)).convert('RGBA')
    car = L['car']; cw, ch = max(1, int(L['carW'] * k)), max(1, int((car[3] - car[1]) * k))
    body = car_img.resize((cw, ch), Image.LANCZOS)
    layer = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    dec = int(L['carW'] * 0.30 * k)
    if state is not None:
        d = mud[state].resize((dec, dec), Image.LANCZOS)
        for u, v in SPOTS:
            layer.alpha_composite(d, (int(u * cw - dec / 2), int((1 - v) * ch - dec / 2)))
    la = np.asarray(layer).copy(); la[..., 3] = (la[..., 3].astype(float) * np.asarray(body)[..., 3] / 255).astype(np.uint8)
    car_l = body.copy(); car_l.alpha_composite(Image.fromarray(la, 'RGBA'))
    x0, y0 = int((car[0] + W / 2) * k), int((H / 2 - car[3]) * k)
    img.alpha_composite(car_l, (x0, y0))
    return img.convert('RGB'), L['carW'] * 0.30


rows = []
for name, (W, H, ins) in cwl.WINDOWS.items():
    im, dec = scene(W, H, ins, 0)
    rows.append((name, im))
    print(f'{name:38} {W}x{H}: decal {dec:5.0f} pt on a {cwl.compute(W, H, ins)["carW"]:4.0f} pt car')
    ok &= dec >= 36
for i in range(0, len(rows), 7):
    part = rows[i:i + 7]; hmax = max(im.height for _, im in part)
    sheet = Image.new('RGB', (sum(im.width for _, im in part) + 12 * len(part), hmax), (255, 255, 255)); x = 0
    for _, im in part: sheet.paste(im, (x, 0)); x += im.width + 12
    sheet.save(os.path.join(out, f'mud_layouts_{i // 7 + 1}.jpg'), quality=85)
# progressive strip: clean car, heavy, medium, light in three representative windows
strip = []
for name in ('iPhone 17 Pro portrait', 'iPad 13" landscape', 'iPhone Duo inner (asymmetric insets)'):
    W, H, ins = cwl.WINDOWS[name]
    ims = [scene(W, H, ins, st, 0.4)[0] for st in (0, 1, 2, None)]
    row = Image.new('RGB', (sum(im.width for im in ims) + 30, ims[0].height), (255, 255, 255)); x = 0
    for im in ims: row.paste(im, (x, 0)); x += im.width + 10
    strip.append(row)
sheet = Image.new('RGB', (max(r.width for r in strip), sum(r.height for r in strip) + 20), (255, 255, 255)); y = 0
for r in strip: sheet.paste(r, (0, y)); y += r.height + 10
sheet.save(os.path.join(out, 'mud_progressive.jpg'), quality=85)
print('RESULT:', 'pass' if ok else 'CHECK')
