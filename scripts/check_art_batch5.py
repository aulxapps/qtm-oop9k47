"""Artwork batch 5 (round pictures for Number Construction Site and Little Weather Scientist, bins for Little
Recycling Centre), through scripts/artcheck.py. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FAILS, line = artcheck.run('batch5', {}, ('numberConstruction', 'weatherScientist'), min_fill=0.25, min_overlap=0.92)   # thin parts (kite string, digger arm) lose a little at their soft edges
print('Art batch 5: ' + line)
