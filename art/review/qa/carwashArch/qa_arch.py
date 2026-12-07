#!/usr/bin/env python3
"""QA for the carwash_arch candidate (read-only; app code unchanged).

1. Alpha/edge: 1536x1024 RGBA; nothing inside the 24 px margin; clear pixels carry no colour; horizontally centred;
   feet on the bottom margin line; transparent opening (the middle 60 % x 55 % box fully clear apart from the drops);
   no edge pixel darker than any opaque colour (no premultiplication fringe); no red, nothing dark.
2. Composition: the arch in FRONT of the real car (vehicle_0_body) over the real carwash_bg, using the real layout
   model (scripts/check_carwash_layout.compute) in the same 14 windows. Proposed placement (the scene does not load
   this file): centred on the car, feet on the car's ground line, width 1.44 x car width so the car fits between the
   pillars. Checked per window: the car between the pillars and under the nozzles; the visible parts (pillars, beam)
   not covering the back button, tools, paint pots, drive button or guide; how much of each pillar is on screen.
Usage: python3 qa_arch.py <candidate_dir> <out_dir>"""
import colorsys
import importlib.util
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
cand, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
arch = Image.open(os.path.join(cand, 'carwash_arch.png'))
a = np.asarray(arch); al = a[..., 3]; rgb = a[..., :3].astype(float)
lum = lambda p: 0.2126 * p[..., 0] + 0.7152 * p[..., 1] + 0.0722 * p[..., 2]
m = 24
margin_clear = not (al[:m].any() or al[-m:].any() or al[:, :m].any() or al[:, -m:].any())
ys, xs = np.nonzero(al > 8)
cx = (xs.min() + xs.max()) / 2; foot = ys.max()
open_box = al[460:990, 300:1236]                      # below the drops, between the pillars
opaque = rgb[al >= 240]
edge = (al > 8) & (al < 150)
fringe = (lum(rgb[edge]) < lum(opaque).min() - 5).mean() * 100
hs = np.array([colorsys.rgb_to_hsv(*(p / 255)) for p in opaque[::53]])
red = (((hs[:, 0] < 0.03) | (hs[:, 0] > 0.95)) & (hs[:, 1] > 0.4)).mean() * 100
dark = (lum(opaque) < 90).mean() * 100
ok = arch.size == (1536, 1024) and arch.mode == 'RGBA' and margin_clear and int(rgb[al == 0].max(initial=0)) == 0 and \
    abs(cx - 767.5) <= 2 and 996 <= foot <= 999 and int(open_box.max()) == 0 and fringe < 1 and red < 0.5 and dark < 0.5
print(f'carwash_arch: {arch.size} {arch.mode}; margin clear {margin_clear}; centre x {cx:.1f}; feet at y {foot}; opening clear {int(open_box.max()) == 0}; '
      f'fringe px {fringe:.2f}%; opaque luminance {lum(opaque).min():.0f}-{lum(opaque).max():.0f}; red {red:.2f}%; dark {dark:.2f}%  {"ok" if ok else "CHECK"}')

# visible-part boxes in canvas px (from the generator): pillars + feet + caps, beam + nozzles
PARTS = {'left pillar': (31, 42, 233, 999), 'right pillar': (1303, 42, 1505, 999), 'beam': (44, 42, 1492, 262), 'nozzles+drops': (296, 250, 1240, 440)}
INNER_X = (208, 1328)        # pillar inner edges
NOZZLE_BOTTOM = 316          # lowest nozzle pixel; drops below it may fall onto the roof

spec = importlib.util.spec_from_file_location('cwl', os.path.join(ROOT, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec); spec.loader.exec_module(cwl)
bg = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Scenes/carwash_bg.jpg')).convert('RGB')
car_img = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Vehicles/vehicle_0_body.png')).convert('RGBA')
rows = []
for name, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins); car = L['car']; carH = car[3] - car[1]
    A = L['carW'] * 1.44; k = A / 1536                  # points per canvas px
    ax0, ay0 = (car[0] + car[2]) / 2 - A / 2, car[1] - (1023 - 998) * k     # feet on the ground line
    to_pt = lambda r: (ax0 + r[0] * k, ay0 + (1023 - r[3]) * k, ax0 + r[2] * k, ay0 + (1023 - r[1]) * k)
    parts = {n: to_pt(r) for n, r in PARTS.items()}
    inner = (ax0 + INNER_X[0] * k, ax0 + INNER_X[1] * k)
    car_fits = inner[0] <= car[0] and car[2] <= inner[1] and car[3] <= ay0 + (1023 - NOZZLE_BOTTOM) * k
    obstacles = {'back button': L['back'], 'drive': (L['drive'][0] - 105, L['drive'][1] - 40, L['drive'][0] + 105, L['drive'][1] + 40)}
    for i, (x, y) in enumerate(L['tools']): obstacles[f'tool {i}'] = (x - L['hit'], y - L['hit'], x + L['hit'], y + L['hit'])
    for i, (x, y) in enumerate(L['pots']): obstacles[f'pot {i}'] = (x - 34, y - 34, x + 34, y + 34)
    if L.get('guide'): obstacles['guide'] = L['guide']
    hits = sorted({o for n, r in parts.items() for o, rr in obstacles.items() if cwl.inter(r, rr)})
    on = lambda r: max(0.0, min(r[2], W / 2) - max(r[0], -W / 2)) / (r[2] - r[0])
    vis_l, vis_r = on(parts['left pillar']), on(parts['right pillar'])
    rows.append((name, W, H, L, A, car_fits, hits, vis_l, vis_r, ax0, ay0, k))
    print(f"{name:38} {W}x{H}: arch {A:4.0f} pt; car between pillars and under nozzles {car_fits}; pillars on screen "
          f"{vis_l * 100:3.0f}% / {vis_r * 100:3.0f}%; covers {', '.join(hits) if hits else 'no control'}")

# contact sheets
sheets = []
for name, W, H, L, A, car_fits, hits, vl, vr, ax0, ay0, k in rows:
    s = 0.5; Wi, Hi = int(W * s), int(H * s)
    sc = max(Wi / bg.width, Hi / bg.height); b = bg.resize((int(bg.width * sc) + 1, int(bg.height * sc) + 1))
    img = b.crop(((b.width - Wi) // 2, (b.height - Hi) // 2, (b.width - Wi) // 2 + Wi, (b.height - Hi) // 2 + Hi)).convert('RGBA')
    car = L['car']; cw, ch = int(L['carW'] * s), int((car[3] - car[1]) * s)
    img.alpha_composite(car_img.resize((cw, ch), Image.LANCZOS), (int((car[0] + W / 2) * s), int((H / 2 - car[3]) * s)))
    aw, ah = int(A * s), int(A * s * 1024 / 1536)
    img.alpha_composite(arch.resize((aw, ah), Image.LANCZOS), (int((ax0 + W / 2) * s), int((H / 2 - (ay0 + 1023 * k)) * s)))
    sheets.append(img.convert('RGB'))
for i in range(0, len(sheets), 7):
    part = sheets[i:i + 7]; hmax = max(im.height for im in part)
    sheet = Image.new('RGB', (sum(im.width for im in part) + 12 * len(part), hmax), (255, 255, 255)); x = 0
    for im in part: sheet.paste(im, (x, 0)); x += im.width + 12
    sheet.save(os.path.join(out, f'arch_layouts_{i // 7 + 1}.jpg'), quality=85)
print('RESULT (asset):', 'pass' if ok else 'CHECK')
print(f"composition: car fits in {sum(r[5] for r in rows)}/14; covers no control in {sum(1 for r in rows if not r[6])}/14; "
      f"both pillars fully on screen in {sum(1 for r in rows if r[7] > 0.99 and r[8] > 0.99)}/14")
