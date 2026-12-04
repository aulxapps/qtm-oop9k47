"""Artwork batch 19 (potty_sit, ten pictures of Bubble Universe, the eight non-character pictures of Animal
Orchestra), through scripts/artcheck.py. Calm zones follow the briefs: the open lawn and the plain grass below; the
empty bandstand floor and the lawn below. Potty Adventure must now have every file. Bubble Universe (obj_fish) and
Animal Orchestra (the three groups of players) still miss characters. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artcheck
CALM = {'bubbles_bg': [((100, 330, 924, 930), 8), ((0, 1030, 1024, 1500), 8)], 'orchestra_bg': [((100, 340, 924, 930), 8), ((0, 1030, 1024, 1500), 8)]}
FAILS, line = artcheck.run('batch19', CALM, ('pottyAdventure', 'dinoNursery'), min_fill=0.25)
print('Art batch 19: ' + line)
