"""Artwork batch 48 (the twenty First 500 Words shape cards), through scripts/artcheck.py. Calm
zones follow the brief: the open floor across rows 300-950 and the plain strip below. Exports FAILS for
scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {}
FAILS, line = artcheck.run('batch48', CALM, (), min_fill=0.25)
print('Art batch 48: ' + line)
