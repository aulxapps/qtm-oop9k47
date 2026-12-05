"""Artwork batch 43 (the eight non-character pictures Wildlife Discovery needed), through scripts/artcheck.py. Calm
zones follow the brief: the open floor across rows 300-950 and the plain strip below. Exports FAILS for
scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'wildlife_bg': [((100, 770, 924, 1080), 8), ((0, 1130, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch43', CALM, (), min_fill=0.25)
print('Art batch 43: ' + line)
