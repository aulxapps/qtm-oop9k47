"""Artwork batch 16 (the non-character pictures of Animal Kingdom, Ocean Paradise and Number Island), through
scripts/artcheck.py, plus the chest progression: the open chest stands on the same base row, is as wide at the base as
the closed chest, stays inside the closed chest's box (the pipeline cuts `_open` pictures with that box) and shows its gold. All three games still miss their characters, so none
is checked as complete. Exports FAILS for scripts/check_logic.py."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck, gamecheck as G
CALM = {'kingdom_bg': [((0, 480, 540, 1500), 8), ((660, 420, 1000, 960), 8)], 'ocean_bg': [((120, 320, 904, 1100), 8)], 'island_bg': [((0, 560, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch16', CALM, (), min_fill=0.25)
box = {}
for n in ('obj_treasure_chest', 'obj_treasure_chest_open'):
    a = np.asarray(Image.open(os.path.join(G.ROOT, 'art/review/batch16', n + '.png')).convert('RGB')).astype(int); non = np.abs(a - artcheck.MINT).max(axis=2) > 12; ys, xs = np.where(non); low = np.where(non[800])[0]
    gold = int(((a[..., 0] > 235) & (a[..., 1] > 170) & (a[..., 2] < 150) & non)[:560].sum())
    box[n] = dict(left=int(xs.min()), top=int(ys.min()), right=int(xs.max()), base=int(ys.max()), width_at_800=int(low.max() - low.min()), gold_above_rim=gold)
c, o = box['obj_treasure_chest'], box['obj_treasure_chest_open']
if abs(c['base'] - o['base']) > 2 or abs(c['width_at_800'] - o['width_at_800']) > 4: FAILS.append(f'art batch16: the open chest must stand on the same base as the closed chest ({box})')
if o['top'] < c['top'] - 2 or o['left'] < c['left'] - 2 or o['right'] > c['right'] + 2: FAILS.append(f'art batch16: the open chest must stay inside the closed chest\'s box, as the pipeline cuts it with that box ({box})')
if not o['gold_above_rim'] >= c['gold_above_rim'] + 30000: FAILS.append(f'art batch16: the open chest must show its gold ({box})')
log = open(os.path.join(G.ROOT, 'art/incoming/LOG.md')).read().split('`obj_treasure_chest_open` →')[-1].split('\n')[0]
if 'cut off' in open(os.path.join(G.ROOT, 'art/incoming/LOG.md')).read().split('obj_treasure_chest_open.png**')[-1].split('✅')[0]: FAILS.append('art batch16: the pipeline cut part of the open chest away (see art/incoming/LOG.md)')
print('Art batch 16: ' + line + f'; chests {box}')
