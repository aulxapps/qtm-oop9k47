"""Artwork batch 2 (candidates for Around the World and Miniature Airport), through scripts/artcheck.py.
Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'world_bg': [((360, 320, 664, 620), 8), ((0, 960, 1024, 1500), 10)], 'airport_bg': [((0, 360, 1024, 940), 8), ((0, 980, 1024, 1500), 6)]}
FAILS, line = artcheck.run('batch2', CALM, (), min_fill=0.3)
print('Art batch 2: ' + line)
