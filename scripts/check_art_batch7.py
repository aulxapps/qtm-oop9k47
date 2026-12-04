"""Artwork batch 7 (cover and scenery candidates for Discover the Universe and From Seed to Flower), through
scripts/artcheck.py. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'universe_bg': [((200, 320, 824, 740), 8), ((0, 900, 1024, 1500), 8)], 'seed_bg': [((260, 200, 764, 580), 8), ((0, 900, 1024, 1500), 12)]}
FAILS, line = artcheck.run('batch7', CALM, ())
print('Art batch 7: ' + line)
