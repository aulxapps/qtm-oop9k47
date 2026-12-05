"""Artwork batch 41 (three supplied covers: Squishy Monster Land, Happy Farm, Puppet Theatre), through
scripts/artcheck.py with the same cover checks as every cover. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FAILS, line = artcheck.run('batch41', {}, (), min_fill=0.25)
print('Art batch 41: ' + line)
