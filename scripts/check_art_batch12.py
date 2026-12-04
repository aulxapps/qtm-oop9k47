"""Artwork batch 12 (Theme Park's seven missing pictures and all ten of Wonder Machine), through scripts/artcheck.py.
Calm zones: the open paved circle and the path of the fairground; the open wall (rows 300-950 of the shared brief)
and the floor strip of the laboratory. The three rides must stand on the bottom edge. Exports FAILS for check_logic."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck, gamecheck as G
CALM = {'themepark_bg': [((230, 400, 794, 850), 8), ((0, 1030, 1024, 1500), 8)], 'machine_bg': [((100, 330, 924, 930), 8), ((0, 1030, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch12', CALM, ('themePark', 'wonderMachine'), min_fill=0.25)
feet = {}
for n in ('themepark_carousel', 'themepark_train', 'themepark_slide'):
    a = np.asarray(Image.open(os.path.join(G.ROOT, 'art/review/batch12', n + '.png')).convert('RGB')).astype(int); ys, xs = np.where(np.abs(a - artcheck.MINT).max(axis=2) > 12); feet[n] = int(ys.max())
    if not 940 <= feet[n] <= 984: FAILS.append(f'art batch12: {n}: the ride must stand on the bottom edge (it ends on row {feet[n]})')
print('Art batch 12: ' + line + f'; rides end on rows {feet}')
