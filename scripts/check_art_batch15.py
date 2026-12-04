"""Artwork batch 15 (the non-character pictures of Train Journey and Dino Nursery), through scripts/artcheck.py, plus
the egg progression: the cracked egg stands on the same base row as the whole egg, is as wide at the base, and its
lifted top makes it taller. Both games still miss their characters, so neither is checked as complete.
Exports FAILS for scripts/check_logic.py."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck, gamecheck as G
CALM = {'train_bg': [((0, 480, 1024, 1500), 8)], 'dinonursery_bg': [((0, 480, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch15', CALM, (), min_fill=0.25)
box = {}
for n in ('obj_egg', 'obj_egg_cracked'):
    a = np.asarray(Image.open(os.path.join(G.ROOT, 'art/review/batch15', n + '.png')).convert('RGB')).astype(int); non = np.abs(a - artcheck.MINT).max(axis=2) > 12; ys, xs = np.where(non); low = np.where(non[760])[0]
    box[n] = dict(top=int(ys.min()), base=int(ys.max()), width_at_760=int(low.max() - low.min()))
e, c = box['obj_egg'], box['obj_egg_cracked']
if abs(e['base'] - c['base']) > 2 or abs(e['width_at_760'] - c['width_at_760']) > 4: FAILS.append(f'art batch15: the cracked egg must stand on the same base as the whole egg ({box})')
if not e['top'] - c['top'] >= 20: FAILS.append(f'art batch15: the cracked egg must show its top lifted ({box})')
print('Art batch 15: ' + line + f'; eggs {box}')
