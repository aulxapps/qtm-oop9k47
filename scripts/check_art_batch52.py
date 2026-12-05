"""Artwork batch 52 (twelve visual-differentiation scenes and covers), through scripts/artcheck.py. Calm
zones follow the brief: the open floor across rows 300-950 and the plain strip below. Exports FAILS for
scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FLOOR2 = [((100, 330, 924, 930), 8), ((0, 1030, 1024, 1500), 8)]
CALM = {'railway_bg': [((0, 620, 1024, 1500), 8)], 'phonics_bg': [((0, 480, 1024, 1500), 8)], 'train_bg': [((0, 480, 1024, 1500), 8)],
        'bubbles_bg': FLOOR2, 'poopmachine_bg': FLOOR2, 'garden_bg': [((160, 380, 864, 1200), 8)],
        'spa_bg': [((100, 340, 924, 920), 8), ((0, 1050, 1024, 1500), 12)], 'colourlab_bg': [((150, 540, 874, 850), 8), ((0, 950, 1024, 1500), 12)],
        'potty_bg': [((120, 360, 904, 900), 8), ((0, 1050, 1024, 1500), 12)]}
FAILS, line = artcheck.run('batch52', CALM, (), min_fill=0.25)
print('Art batch 52: ' + line)
