"""Theme Park (`themePark`) on the shared steps kit. Exports FAILS for scripts/check_logic.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
art = ('themepark_bg', 'themepark_carousel', 'themepark_train', 'themepark_slide', 'themepark_go')
FAILS = G.run('themePark', 'Theme Park', lambda check: G.steps_game(check, 'themePark', 'ThemeParkScene', 'fun', 'ThemeParkGame.swift', ('cover_themePark',) + art, art, ('ThemeParkGame.lines[step.id]',)))
