"""Artwork batch 6 (the ten things to sort in Little Recycling Centre), through scripts/artcheck.py.
Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FAILS, line = artcheck.run('batch6', {}, ('recyclingCentre',), min_fill=0.25)
print('Art batch 6: ' + line)
