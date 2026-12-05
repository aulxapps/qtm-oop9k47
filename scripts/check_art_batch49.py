"""Artwork batch 49 (24 non-character Opposites and What Happens Next pairs), through scripts/artcheck.py. Calm
zones follow the brief: the open floor across rows 300-950 and the plain strip below. Exports FAILS for
scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {}
FAILS, line = artcheck.run('batch49', CALM, (), min_fill=0.25)
print('Art batch 49: ' + line)
