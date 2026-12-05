"""Artwork batch 40 (nine supplied covers), through
scripts/artcheck.py with the same cover checks as every cover. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FAILS, line = artcheck.run('batch40', {}, (), min_fill=0.25)
print('Art batch 40: ' + line)
