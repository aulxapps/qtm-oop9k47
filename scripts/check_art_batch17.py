"""Artwork batch 17 (Musical Water Park's ten missing pictures), through scripts/artcheck.py. Calm zones follow the
brief: the open floor across rows 300-950 and the plain strip below. The fountain's five jets must have five
different heights. Musical Water Park and Train Journey must now have every file. Exports FAILS for check_logic."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck, gamecheck as G
CALM = {'waterpark_bg': [((100, 320, 924, 930), 8), ((0, 1030, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch17', CALM, ('musicalWaterPark', 'trainJourney'), min_fill=0.25)
a = np.asarray(Image.open(os.path.join(G.ROOT, 'art/review/batch17/waterpark_fountain.png')).convert('RGB')).astype(int); non = np.abs(a - artcheck.MINT).max(axis=2) > 12
tops = [int(np.where(non[:, x])[0].min()) for x in (232, 372, 512, 652, 792)]
if len(set(tops)) != 5 or min(abs(p - q) for i, p in enumerate(tops) for q in tops[i + 1:]) < 30: FAILS.append(f'art batch17: waterpark_fountain: the five jets must have five clearly different heights (tops {tops})')
print('Art batch 17: ' + line + f'; fountain jet tops on rows {tops}')
