"""Artwork batch 21 (the eight non-character pictures of Surprise Egg Kingdom and Healthy Habits' twelve missing
pictures), through scripts/artcheck.py. Calm zones follow the briefs: the open floor and the strip below; the clean
counter and the cupboard front. The three giant eggs must stand in the same nest (same foot, same outline from row
800 down). Healthy Habits and Number Island must now have every file; Surprise Egg Kingdom still misses its three
surprises. Exports FAILS for scripts/check_logic.py."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck, gamecheck as G
CALM = {'eggs_bg': [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)], 'habits_bg': [((100, 340, 924, 920), 8), ((0, 1050, 1024, 1500), 12)]}
FAILS, line = artcheck.run('batch21', CALM, ('healthyHabits', 'numberIsland'), min_fill=0.25)
nest = {}
for n in ('eggs_golden', 'eggs_spotted', 'eggs_striped'):
    a = np.asarray(Image.open(os.path.join(G.ROOT, 'art/review/batch21', n + '.png')).convert('RGB')).astype(int); non = np.abs(a - artcheck.MINT).max(axis=2) > 12; ys, xs = np.where(non); nest[n] = (non[800:], (int(xs.min()), int(xs.max()), int(ys.max()), int(ys.min())))
ref = nest['eggs_golden']
for n, (low, box) in nest.items():
    if (low != ref[0]).mean() > 0.001 or box != ref[1]: FAILS.append(f'art batch21: {n}: the three giant eggs must stand in the same nest ({box} against {ref[1]})')
print('Art batch 21: ' + line + f'; the three eggs share one nest, box {ref[1]}')
