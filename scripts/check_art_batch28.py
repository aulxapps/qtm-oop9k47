"""Artwork batch 28 (the supplied Pirate Island cover), through scripts/artcheck.py with the same cover checks as
every drawn cover. Pirate Island must now have every file. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FAILS, line = artcheck.run('batch28', {}, ('pirateIsland',), min_fill=0.25)
print('Art batch 28: ' + line)
