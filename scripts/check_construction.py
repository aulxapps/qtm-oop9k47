"""Construction Paradise (`constructionParadise`) on the shared steps kit. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
art = ('construction_bg', 'construction_house', 'construction_tower', 'construction_bridge', 'construction_crane', 'construction_brush', 'construction_digger', 'construction_hammer')
FAILS = G.run('constructionParadise', 'Construction Paradise', lambda check: G.steps_game(check, 'constructionParadise', 'ConstructionParadiseScene', 'fun', 'ConstructionGame.swift',
              ('cover_constructionParadise',) + art, art[:4], ('ConstructionGame.lines[step.id]', 'ConstructionGame.tools[step.id]')))
