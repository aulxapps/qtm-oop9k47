"""Artwork batch 18 (Ocean Lab's eleven missing pictures and ten of Potty Adventure's eleven), through
scripts/artcheck.py. Calm zones follow the briefs. Progression: the two answer tanks are the same tank (same box,
same water), with the golden ring on the surface in one and on the bottom in the other. Ocean Lab must now have
every file; Potty Adventure still misses potty_sit, so it is not checked as complete. Exports FAILS for check_logic."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck, gamecheck as G
CALM = {'oceanlab_bg': [((262, 470, 762, 830), 8), ((0, 950, 1024, 1500), 12)], 'potty_bg': [((120, 360, 904, 900), 8), ((0, 1050, 1024, 1500), 12)]}
FAILS, line = artcheck.run('batch18', CALM, ('oceanLab',), min_fill=0.25)
t = {}
for n in ('oceanlab_float', 'oceanlab_sink'):
    a = np.asarray(Image.open(os.path.join(G.ROOT, 'art/review/batch18', n + '.png')).convert('RGB')).astype(int); non = np.abs(a - artcheck.MINT).max(axis=2) > 12; ys, xs = np.where(non)
    gold = (a[..., 0] > 235) & (a[..., 1] > 160) & (a[..., 2] < 140); gy = np.where(gold)[0]
    t[n] = dict(box=(int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), ring_row=int(gy.mean()) if len(gy) > 2000 else None, outline=non)
f, s = t['oceanlab_float'], t['oceanlab_sink']
if f['box'] != s['box'] or (f['outline'] != s['outline']).mean() > 0.001: FAILS.append(f"art batch18: the two answer tanks must be the same tank ({f['box']} / {s['box']})")
if f['ring_row'] is None or s['ring_row'] is None or not (330 <= f['ring_row'] <= 420 and 760 <= s['ring_row'] <= 860): FAILS.append(f"art batch18: the ring must float on the surface in one tank and rest on the bottom in the other (rows {f['ring_row']}, {s['ring_row']})")
print('Art batch 18: ' + line + f"; tanks share box {f['box']}, ring on row {f['ring_row']} (float) and {s['ring_row']} (sink)")
