"""Pirate Discovery Island (`pirateIsland`) on the shared steps kit. Exports FAILS for scripts/check_logic.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
def body(check):
    src = G.read('PoopMachine/Wonderverse/Logic/PirateGame.swift'); plans = G.parse_plans(src)
    table = lambda name: dict(re.findall(r'"(\w+)": "([^"]*)"', re.search(rf'static let {name}: \[String: String\] = \[(.*?)\]', src, re.S).group(1)))
    lines, tools, stand = table('lines'), table('tools'), table('toolStandIns')
    ev = G.steps_game(check, 'pirateIsland', 'PirateIslandScene', 'fun', 'PirateGame.swift', ('cover_pirateIsland', 'pirate_bg', 'pirate_ship', 'pirate_island', 'pirate_chest', 'pirate_wind', 'pirate_oar', 'pirate_digging', 'pirate_cheer'), ('pirate_bg', 'pirate_ship', 'pirate_island', 'pirate_chest'), ('PirateGame.lines[step.id]', '"pirate_\\(key)"'))
    check(len(plans) == 3, 'one stage picture per plan')
    for p in plans:
        for kind, sid, arg in p:
            check(lines.get(sid), f'step {sid} has no spoken line')
            if kind == 'tap': check(sid in tools and tools[sid] in stand, f'press step {sid} has no button picture')
    check(set(tools.values()) <= set(stand), 'every button picture needs a stand-in')
    return ev
FAILS = G.run('pirateIsland', 'Pirate Discovery Island', body)
