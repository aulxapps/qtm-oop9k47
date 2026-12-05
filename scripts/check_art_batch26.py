"""Artwork batch 26 (the sixteen non-character pictures of Little Animal Doctor and Animal Fashion Studio; their covers
show animals and are reserved for supplied art), through scripts/artcheck.py. Calm zones follow the briefs: the play
area across rows 300-950 and the plain strip below, in both sceneries. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
Z = [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)]
CALM = {'doctor_bg': Z, 'fashion_bg': Z}
FAILS, line = artcheck.run('batch26', CALM, (), min_fill=0.25)
print('Art batch 26: ' + line)
