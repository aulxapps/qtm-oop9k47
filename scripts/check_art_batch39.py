"""Artwork batch 39 (the twenty-two non-character pictures Paint Studio and Toy Workshop needed), through scripts/artcheck.py. Calm
zones follow the brief: the open floor across rows 300-950 and the plain strip below. Exports FAILS for
scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'paint_bg': [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)], 'toyshop_bg': [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch39', CALM, (), min_fill=0.25)
print('Art batch 39: ' + line)
