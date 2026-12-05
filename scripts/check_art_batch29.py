"""Artwork batch 29 (the supplied Animal Fashion Studio cover), through scripts/artcheck.py with the same cover checks as
every drawn cover. Animal Fashion Studio must now have every file. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FAILS, line = artcheck.run('batch29', {}, ('animalFashionStudio',), min_fill=0.25)
print('Art batch 29: ' + line)
