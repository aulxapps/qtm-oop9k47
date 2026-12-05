"""Artwork batch 25 (Pirate Island's eleven non-character pictures; the parrot cover is reserved for supplied art),
through scripts/artcheck.py. Calm zones follow the brief: the open sea across rows 300-950 and the plain strip below.
Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'pirate_bg': [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch25', CALM, (), min_fill=0.25)
print('Art batch 25: ' + line)
