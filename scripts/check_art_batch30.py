"""Artwork batch 30 (the seven pictures Ultimate Poop Machine still needed; Plop reused from the approved homepage
art, not redrawn), through scripts/artcheck.py. Ultimate Poop Machine must now have every file. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {}   # machine_bg belongs to batch 12 and is checked there
FAILS, line = artcheck.run('batch30', CALM, ('ultimatePoopMachine',), min_fill=0.25)
print('Art batch 30: ' + line)
