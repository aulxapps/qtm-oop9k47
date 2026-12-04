"""Artwork batch 20 (the seven non-character pictures of Animal Spa and Magical Beach's eleven missing pictures),
through scripts/artcheck.py. Calm zones follow the briefs: the raised bath platform and the shelf front; the open
sand and the plain strip below. Magical Beach must now have every file; Animal Spa still misses its three pets.
Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'spa_bg': [((100, 340, 924, 920), 8), ((0, 1050, 1024, 1500), 12)], 'beach_bg': [((100, 330, 924, 950), 8), ((0, 1030, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch20', CALM, ('magicalBeach',), min_fill=0.25)
print('Art batch 20: ' + line)
