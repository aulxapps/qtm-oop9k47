"""Artwork batch 10 (every picture of Writing Garden and Colour Lab), through scripts/artcheck.py. The calm zones are
where the scenes draw the big letter, the bowl and the cards. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'garden_bg': [((160, 380, 864, 1200), 8)], 'colourlab_bg': [((150, 540, 874, 850), 8), ((0, 950, 1024, 1500), 12)]}
FAILS, line = artcheck.run('batch10', CALM, ('writingGarden', 'colourLab'), min_fill=0.25)
print('Art batch 10: ' + line)
