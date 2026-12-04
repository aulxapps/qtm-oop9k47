"""Artwork batch 11 (Pattern Railway's four missing pictures and all five of Phonics Express), through
scripts/artcheck.py, plus the Pattern Railway brief: rail top on row 520 of the scenery, engine and wagon on one
baseline (row 940), wagon bed on row 560, both about 92% of the frame wide. Exports FAILS for scripts/check_logic.py."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck, gamecheck as G
CALM = {'railway_bg': [((0, 620, 1024, 1500), 8)], 'phonics_bg': [((0, 480, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch11', CALM, ('patternRailway', 'phonicsExpress'), min_fill=0.25)
R = lambda n: np.asarray(Image.open(os.path.join(G.ROOT, 'art/review/batch11', n + '.png')).convert('RGB')).astype(int)
box = {}
for n in ('railway_engine', 'railway_carriage'):
    ys, xs = np.where(np.abs(R(n) - artcheck.MINT).max(axis=2) > 12); box[n] = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    if abs(box[n][3] - 940) > 4: FAILS.append(f'art batch11: {n}: wheels must rest on row 940 (they end on row {box[n][3]})')
    if not 0.88 <= (box[n][2] - box[n][0]) / 1024 <= 0.94: FAILS.append(f'art batch11: {n}: should be about 92% of the frame wide ({(box[n][2] - box[n][0]) / 1024:.0%})')
if abs(box['railway_carriage'][1] - 560) > 4: FAILS.append(f"art batch11: railway_carriage: bed top must be on row 560 (it is on row {box['railway_carriage'][1]})")
bg = R('railway_bg'); rail = np.array([159, 124, 218]); rows = [y for y in range(480, 560) if np.abs(bg[y] - rail).max(axis=1).mean() < 40]
if not rows or abs(rows[0] - 520) > 3: FAILS.append(f'art batch11: railway_bg: rail top must be on row 520 (found {rows[:1]})')
print('Art batch 11: ' + line + f'; brief: rail top row {rows[:1]}, engine box {box["railway_engine"]}, wagon box {box["railway_carriage"]}')
