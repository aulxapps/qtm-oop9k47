#!/usr/bin/env python3
"""QA for the carwash_foam / carwash_sparkle candidates (read-only; app code unchanged).

1. Alpha/edge: 128x128 RGBA; nothing inside the 24 px margin; clear pixels carry no colour; centred (centre pivot);
   no dark premultiplication fringe (no edge pixel darker than any opaque colour in the art; designed outlines allowed); no red, nothing dark; legible against white car paint (edge contrast).
2. Composition: particles over the real car (vehicle_0_body) and real carwash_bg, placed with the real layout model
   (scripts/check_carwash_layout.compute) in the same 14 windows. Sizes follow what the scene would draw:
   foam ~ 128 pt texture x Burst scale 0.55 x 0.8 = 56 pt, sparkle ~ 128 x 0.45 x 0.7 = 40 pt, and the water drop
   r*1.4 x r*2.8 pt with r = 6..11. The drop shown is the UNCHANGED existing candidate (claude/carwash-drop-candidate
   @ 2f08c29), read only for the preview; pass its path as the third argument.
   Scene support today: CarWashScene loads carwash_drop when bundled; foam and sparkle particles are drawn by
   Burst (FXTexture bubble / SF Symbol 'sparkle', tinted), so carwash_foam / carwash_sparkle are NOT loaded yet.
Usage: python3 qa_particles.py <candidate_dir> <out_dir> <drop_png>"""
import colorsys
import importlib.util
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
cand, out, drop_path = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
ok = True
tex = {}
for name in ('carwash_foam', 'carwash_sparkle'):
    im = Image.open(os.path.join(cand, name + '.png')); tex[name] = im.convert('RGBA')
    a = np.asarray(im); al = a[..., 3]; rgb = a[..., :3].astype(float)
    m = 24
    margin_clear = not (al[:m].any() or al[-m:].any() or al[:, :m].any() or al[:, -m:].any())
    ys, xs = np.nonzero(al > 8); cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    lum = lambda p: 0.2126 * p[:, 0] + 0.7152 * p[:, 1] + 0.0722 * p[:, 2]
    solid = rgb[al > al.max() * 0.85]
    # premultiplication fringe: semi-transparent edge pixels vs the opaque pixels right next to them (within 2 px).
    # (A designed darker rim is part of the opaque art, so it is the reference, not a fringe.)
    from scipy.ndimage import binary_dilation
    edge_m = (al > 8) & (al < al.max() * 0.6); near = binary_dilation(edge_m, iterations=2) & (al > al.max() * 0.85)
    halo = lum(rgb[edge_m]).mean() - lum(rgb[near]).mean()
    # a real premultiplication fringe is darker than ANY colour in the art itself; a designed outline is not
    fringe_px = float((lum(rgb[edge_m]) < lum(rgb[al >= al.max() * 0.85]).min() - 5).mean() * 100)
    hs = np.array([colorsys.rgb_to_hsv(*(p / 255)) for p in solid[::7]])
    red = (((hs[:, 0] < 0.03) | (hs[:, 0] > 0.95)) & (hs[:, 1] > 0.4)).mean() * 100
    dark = (lum(solid) < 90).mean() * 100
    # legibility on white paint: luminance contrast of the outermost opaque ring against white (255)
    ring = rgb[(al > 200)][lum(rgb[al > 200]) < np.percentile(lum(rgb[al > 200]), 15)]
    contrast = 255 - lum(ring).mean()
    good = im.size == (128, 128) and im.mode == 'RGBA' and margin_clear and int(rgb[al == 0].max(initial=0)) == 0 and \
        abs(cx - 63.5) <= 1.5 and abs(cy - 63.5) <= 1.5 and fringe_px < 1 and red < 0.5 and dark < 0.5 and contrast >= 25
    ok &= good
    print(f'{name}: {im.size} {im.mode}; margin clear {margin_clear}; centre ({cx:.1f},{cy:.1f}); edge vs adjacent opaque {halo:+.0f}, edge px darker than any opaque colour {fringe_px:.2f}%; '
          f'solid luminance {lum(solid).min():.0f}-{lum(solid).max():.0f}; red {red:.2f}%; dark {dark:.2f}%; '
          f'darkest-rim contrast vs white paint {contrast:.0f} levels  {"ok" if good else "CHECK"}')

spec = importlib.util.spec_from_file_location('cwl', os.path.join(ROOT, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec); spec.loader.exec_module(cwl)
bg = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Scenes/carwash_bg.jpg')).convert('RGB')
car_img = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Vehicles/vehicle_0_body.png')).convert('RGBA')
drop = Image.open(drop_path).convert('RGBA')
FOAM_PT, SPARK_PT = 128 * 0.55 * 0.8, 128 * 0.45 * 0.7
rng = np.random.default_rng(7)
rows = []
for name, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins); k = 0.5
    Wi, Hi = int(W * k), int(H * k)
    s = max(Wi / bg.width, Hi / bg.height); b = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1))
    img = b.crop(((b.width - Wi) // 2, (b.height - Hi) // 2, (b.width - Wi) // 2 + Wi, (b.height - Hi) // 2 + Hi)).convert('RGBA')
    car = L['car']; cw, ch = int(L['carW'] * k), int((car[3] - car[1]) * k)
    x0, y0 = int((car[0] + W / 2) * k), int((H / 2 - car[3]) * k)
    img.alpha_composite(car_img.resize((cw, ch), Image.LANCZOS), (x0, y0))
    put = lambda t, w, h, px, py: img.alpha_composite(t.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS),
                                                       (int(px - w * k / 2), int(py - h * k / 2)))
    for i in range(5):                                   # foam on the body (soap)
        put(tex['carwash_foam'], FOAM_PT, FOAM_PT, x0 + cw * (0.15 + 0.17 * i), y0 + ch * (0.45 + 0.12 * (i % 2)))
    for i in range(4):                                   # shine above/around the car (dryer / polish / clean)
        put(tex['carwash_sparkle'], SPARK_PT, SPARK_PT, x0 + cw * (0.1 + 0.27 * i), y0 - ch * (0.05 + 0.08 * (i % 2)))
    for i in range(3):                                   # drips under the sills (existing drop candidate)
        r = 6 + 2.5 * i
        put(drop, r * 1.4, r * 2.8, x0 + cw * (0.3 + 0.2 * i), y0 + ch * 0.98)
    rows.append(img.convert('RGB'))
    print(f'{name:38} {W}x{H}: foam {FOAM_PT:.0f} pt, sparkle {SPARK_PT:.0f} pt on a {L["carW"]:.0f} pt car')
for i in range(0, len(rows), 7):
    part = rows[i:i + 7]; hmax = max(im.height for im in part)
    sheet = Image.new('RGB', (sum(im.width for im in part) + 12 * len(part), hmax), (255, 255, 255)); x = 0
    for im in part: sheet.paste(im, (x, 0)); x += im.width + 12
    sheet.save(os.path.join(out, f'particles_layouts_{i // 7 + 1}.jpg'), quality=85)
# close-up on the car at device scale (iPhone 17 Pro portrait, 1:1 points)
W, H, ins = cwl.WINDOWS['iPhone 17 Pro portrait']; L = cwl.compute(W, H, ins)
car = L['car']; cw, ch = int(L['carW']), int(car[3] - car[1])
pad = 70; crop = Image.new('RGBA', (cw + 2 * pad, ch + 2 * pad), (240, 170, 140, 255))
crop.alpha_composite(car_img.resize((cw, ch), Image.LANCZOS), (pad, pad))
for i in range(5):
    t = tex['carwash_foam'].resize((int(FOAM_PT),) * 2, Image.LANCZOS); crop.alpha_composite(t, (int(pad + cw * (0.12 + 0.17 * i)), int(pad + ch * (0.4 + 0.1 * (i % 2)))))
for i in range(4):
    t = tex['carwash_sparkle'].resize((int(SPARK_PT),) * 2, Image.LANCZOS); crop.alpha_composite(t, (int(pad + cw * (0.05 + 0.27 * i)), int(pad - SPARK_PT * 0.6 + 20 * (i % 2))))
for i in range(3):
    r = 6 + 2.5 * i; t = drop.resize((int(r * 1.4), int(r * 2.8)), Image.LANCZOS); crop.alpha_composite(t, (int(pad + cw * (0.3 + 0.2 * i)), int(pad + ch * 0.97)))
crop.convert('RGB').resize((crop.width * 2, crop.height * 2), Image.LANCZOS).save(os.path.join(out, 'particles_closeup_iphone.jpg'), quality=90)
print('RESULT:', 'pass' if ok else 'CHECK')
