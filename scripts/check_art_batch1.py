"""Artwork batch 1 (candidates for five games), through scripts/artcheck.py. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
# calm zones from the briefs (x0, y0, x1, y1 in the 1024×1536 scenery) and the largest allowed spread of lightness there
CALM = {'bigsmall_bg': [((0, 80, 1024, 700), 14), ((0, 960, 1024, 1500), 8)], 'puzzle_bg': [((0, 250, 1024, 800), 9), ((0, 1090, 1024, 1500), 6)], 'shadow_bg': [((230, 190, 794, 760), 8), ((0, 880, 1024, 1500), 12)],
        'memory_bg': [((300, 430, 724, 850), 8)], 'rainbow_bg': [((300, 60, 724, 740), 12), ((0, 960, 1024, 1500), 6)]}
FAILS, line = artcheck.run('batch1', CALM, ('bigSmallWorld', 'puzzleKingdom', 'shadowTheatre', 'memoryMansion', 'musicalRainbow'))
print('Art batch 1: ' + line)
