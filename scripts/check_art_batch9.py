"""Artwork batch 9 (every picture of Shape Engineering Factory), through scripts/artcheck.py. The calm zones are where
the scene draws its paper sheet and its belt. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'factory_bg': [((100, 480, 924, 980), 8), ((0, 1080, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch9', CALM, ('shapeFactory',), min_fill=0.25)
print('Art batch 9: ' + line)
