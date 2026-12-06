#!/usr/bin/env python3
"""Visual QA for the count_number candidates (read-only): colour (no red, nothing dark), distinct digits,
clip completeness, and how the tile fits CountingAdventureScene on phone, tablet and Duo window sizes.
The fit model copies the scene exactly: numberLabel.fontSize = min(96, 0.12 H); the sprite is 1.4 x fontSize
square at L.number = (0, H/2 - 52); items live below CountingAdventure.layout's maxY = H/2 - 98."""
import colorsys
import os
import sys

import numpy as np
from PIL import Image

D = sys.argv[1]
names = [f'count_number_{n}' for n in range(11)]
info, ok = {}, True
for n in names + [f'count_number_pop_{k:02d}' for k in range(6)]:
    im = Image.open(os.path.join(D, n + '.png')); a = np.asarray(im)[..., 3]; rgb = np.asarray(im)[..., :3].astype(float)
    ys, xs = np.nonzero(a > 8)
    solid = rgb[a > 200]
    lum = 0.2126 * solid[:, 0] + 0.7152 * solid[:, 1] + 0.0722 * solid[:, 2] if len(solid) else np.array([255.0])
    hs = np.array([colorsys.rgb_to_hsv(*(p / 255)) for p in solid[::29]]) if len(solid) else np.zeros((1, 3))
    red = (((hs[:, 0] < 0.04) | (hs[:, 0] > 0.94)) & (hs[:, 1] > 0.35)).mean() * 100
    info[n] = dict(box=(xs.min(), ys.min(), xs.max() + 1, ys.max() + 1), lum_min=lum.min(), lum_p1=np.percentile(lum, 1), red=red, mask=a > 128)
    bad = red > 0.5 or np.percentile(lum, 1) < 90
    ok &= not bad
    print(f"{n:22} box {info[n]['box']}  solid luminance 1st pct {np.percentile(lum, 1):5.0f} (min {lum.min():3.0f})  red-hue {red:4.2f}%  {'CHECK' if bad else 'ok'}")
# distinct shapes: every pair of digit silhouettes differs in at least 25% of their union
worst = min((((info[a]['mask'] ^ info[b]['mask']).sum() / (info[a]['mask'] | info[b]['mask']).sum(), a, b)
             for i, a in enumerate(names) for b in names[i + 1:]))
print(f'most similar pair: {worst[1]} vs {worst[2]}: {worst[0] * 100:.0f}% of their union differs')
ok &= worst[0] > 0.25
# fit across windows (points); Duo sizes are assumptions for a dual-screen iPhone, labelled as such
# (width, height, top safe-area inset). The game host ignores the safe area, so the scene spans the whole window.
sizes = {'iPhone SE 375x667': (375, 667, 20), 'iPhone 16 393x852': (393, 852, 59), 'iPhone 16 Pro Max 440x956': (440, 956, 62),
         'iPhone landscape 852x393': (852, 393, 0), 'iPad mini 744x1133': (744, 1133, 24), 'iPad 13" landscape 1376x1032': (1376, 1032, 24),
         'iPad Split View narrow 320x1032': (320, 1032, 24), 'Duo outer (assumed) 340x740': (340, 740, 44), 'Duo inner (assumed) 820x900': (820, 900, 32)}
print('\nfit (content box of the tallest tile, in points; scene y up from centre):')
top_frac = min(info[n]['box'][1] for n in names) / 512; bot_frac = max(info[n]['box'][3] for n in names) / 512
for label, (w, h, safe) in sizes.items():
    fs = min(96, h * 0.12); side = fs * 1.4; cy = h / 2 - 52
    top = cy + side * (0.5 - top_frac); bottom = cy + side * (0.5 - bot_frac)
    digit = side * (bot_frac - top_frac)
    items_top = h / 2 - 98
    from_top = h / 2 - top
    print(f"  {label:32} numeral {digit:5.1f} pt tall; top {from_top:5.1f} pt below the window top (safe area {safe} pt)"
          f"{'  UNDER STATUS BAR / ISLAND by %.0f pt' % (safe - from_top) if from_top < safe else ''}; bottom {bottom - items_top:+5.1f} pt vs items area top")
print('\nRESULT:', 'pass' if ok else 'CHECK')
