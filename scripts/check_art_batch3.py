"""Artwork batch 3 (cover and scenery candidates for Number Construction Site, Little Weather Scientist and Little
Recycling Centre), through scripts/artcheck.py. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'numcon_bg': [((0, 420, 1024, 620), 6), ((0, 720, 1024, 1500), 8)], 'weather_bg': [((330, 240, 694, 600), 8), ((0, 900, 1024, 1500), 12)], 'recycling_bg': [((100, 400, 924, 720), 8), ((0, 920, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch3', CALM, ())
print('Art batch 3: ' + line)
