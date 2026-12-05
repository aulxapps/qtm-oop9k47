"""Artwork batch 38 (the fifteen non-character pictures Build a Robot and Robot Workshop needed), through scripts/artcheck.py. Calm
zones follow the brief: the open floor across rows 300-950 and the plain strip below. Exports FAILS for
scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'robot_bg': [((100, 330, 924, 950), 8), ((0, 1040, 1024, 1500), 8)], 'workshop_bg': [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch38', CALM, (), min_fill=0.25)
print('Art batch 38: ' + line)
