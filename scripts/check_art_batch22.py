"""Artwork batch 22 (the five non-character pictures of My Little Dragon and Little Supermarket's twelve missing
pictures), through scripts/artcheck.py. Calm zones follow the briefs: the middle of the den where the dragon stands
and the rug; the empty shelves. Little Supermarket must now have every file; My Little Dragon still misses the six
dragon poses. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'dragon_bg': [((212, 360, 812, 850), 8), ((160, 950, 864, 1200), 8)], 'market_bg': [((120, 480, 904, 700), 8), ((120, 770, 904, 940), 8)]}
FAILS, line = artcheck.run('batch22', CALM, ('littleSupermarket',), min_fill=0.25)
print('Art batch 22: ' + line)
