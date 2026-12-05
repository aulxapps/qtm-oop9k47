"""Artwork batch 47 (eight locally drawn stage backgrounds), through scripts/artcheck.py with the briefs' calm zones.
Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FLOOR = [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)]
CALM = {'construction_bg': FLOOR, 'icecream_bg': FLOOR, 'sand_bg': FLOOR,
        'bakery_bg': [((200, 380, 824, 820), 8)], 'next_bg': [((150, 780, 874, 1100), 8)], 'opposites_bg': [((150, 800, 874, 1120), 8)],
        'words_bg': [((150, 400, 874, 1150), 8)], 'village_bg': [((0, 1060, 1024, 1280), 8)]}
FAILS, line = artcheck.run('batch47', CALM, (), min_fill=0.25)
print('Art batch 47: ' + line)
