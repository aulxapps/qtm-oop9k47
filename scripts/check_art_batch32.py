"""Artwork batch 32 (the twelve pictures Space Station still needed), through scripts/artcheck.py. Calm zones follow
the brief: the open floor across rows 300-950 and the plain strip below. Space Station must now have every file.
Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'station_bg': [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch32', CALM, ('spaceStation',), min_fill=0.25)
print('Art batch 32: ' + line)
