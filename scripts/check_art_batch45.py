"""Artwork batch 45 (the accepted supplied stage background; the calm zones for all nine are kept for resubmissions), through scripts/artcheck.py. Calm zones follow each game's brief:
where the main picture stands (or, for the village and the word room, the middle the app draws over) must stay plain.
Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
FLOOR = [((100, 330, 924, 950), 8)]
CALM = {'construction_bg': FLOOR, 'icecream_bg': FLOOR, 'sand_bg': FLOOR,
        'bakery_bg': [((200, 380, 824, 820), 8)],                       # "plain in the middle", counter edge near row 850
        'feelings_bg': [((150, 800, 874, 1080), 8)], 'next_bg': [((150, 800, 874, 1080), 8)], 'opposites_bg': [((150, 800, 874, 1080), 8)],   # plain middle under the top half
        'words_bg': [((150, 400, 874, 1150), 8)],                       # plain and uncluttered in the middle, floor line near row 1250
        'village_bg': []}                                               # houses are placed on row 1044 by the app; no calm zone in the brief
FAILS, line = artcheck.run('batch45', CALM, (), min_fill=0.25)
print('Art batch 45: ' + line)
