"""Artwork batch 8 (the nine space pictures of Discover the Universe and the ten plant pictures of From Seed to
Flower), through scripts/artcheck.py, plus the growth progression: seed, sprout, bud and flower stand on the same
mound and each is taller than the one before. Exports FAILS for scripts/check_logic.py."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck, gamecheck as G
FAILS, line = artcheck.run('batch8', {}, ('discoverUniverse', 'seedToFlower'), min_fill=0.25)
tops, feet = [], []
for n in ('seed_seed', 'seed_sprout', 'seed_bud', 'seed_flower'):
    a = np.asarray(Image.open(os.path.join(G.ROOT, 'art/review/batch8', n + '.png')).convert('RGB')).astype(int); ys, xs = np.where(np.abs(a - artcheck.MINT).max(axis=2) > 12)
    tops.append(int(ys.min())); feet.append((int(ys.max()), int(xs[ys > ys.max() - 20].min()), int(xs[ys > ys.max() - 20].max())))
if not all(tops[i] - tops[i + 1] >= 60 for i in range(3)): FAILS.append(f'art batch8: the plant must grow at every stage (tops at rows {tops})')
if len(set(feet)) != 1: FAILS.append(f'art batch8: the four stages must stand on the same mound ({feet})')
print('Art batch 8: ' + line + f'; growth: tops at rows {tops} (each stage at least 60 px taller), same mound foot {feet[0]}')
