"""Artwork batch 24 (Interactive Dollhouse's twelve missing pictures), through scripts/artcheck.py. Calm zones follow the
brief: the open floor across rows 300-950 and the plain strip below. Interactive Dollhouse must now have every file.
Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'dollhouse_bg': [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch24', CALM, ('interactiveDollhouse',), min_fill=0.25)
print('Art batch 24: ' + line)
