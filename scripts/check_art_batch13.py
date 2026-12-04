"""Artwork batch 13 (the six Car Wash tool pictures), through scripts/artcheck.py, plus the brief: each tool fills
70-88% of the frame (the brief asks about 78%) and the sponge is left-right symmetrical. Exports FAILS for check_logic."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck, gamecheck as G
FAILS, line = artcheck.run('batch13', {}, (), min_fill=0.25)
span = {}
for n in ('obj_soap_bottle', 'obj_sponge', 'obj_hose_nozzle', 'obj_blower', 'obj_polish_cloth', 'obj_paint_bucket'):
    a = np.asarray(Image.open(os.path.join(G.ROOT, 'art/review/batch13', n + '.png')).convert('RGB')).astype(int); non = np.abs(a - artcheck.MINT).max(axis=2) > 12; ys, xs = np.where(non)
    span[n] = float(round(max(xs.max() - xs.min(), ys.max() - ys.min()) / 1024, 2))
    if not 0.70 <= span[n] <= 0.88: FAILS.append(f'art batch13: {n}: should fill about 78% of the frame ({span[n]:.0%})')
    if n == 'obj_sponge' and (non != non[:, ::-1]).mean() > 0.002: FAILS.append('art batch13: obj_sponge: must be left-right symmetrical')
print('Art batch 13: ' + line + f'; frame share {span}')
