"""Artwork batch 46 (the resubmitted Ice Cream Factory cover), through scripts/artcheck.py with the same cover checks as every
cover. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FAILS, line = artcheck.run('batch46', {}, (), min_fill=0.25)
print('Art batch 46: ' + line)
