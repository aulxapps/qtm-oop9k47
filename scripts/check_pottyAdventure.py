"""Potty Training Adventure (`pottyAdventure`) on the shared steps kit. Exports FAILS for scripts/check_logic.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
def body(check):
    src = G.read('PoopMachine/Wonderverse/Logic/PottyGame.swift'); plans = G.parse_plans(src)
    table = lambda name: dict(re.findall(r'"(\w+)": "([^"]*)"', re.search(rf'static let {name}: \[String: String\] = \[(.*?)\]', src, re.S).group(1)))
    lines, tools, stand = table('lines'), table('tools'), table('toolStandIns')
    ev = G.steps_game(check, 'pottyAdventure', 'PottyAdventureScene', 'learn', 'PottyGame.swift', ('cover_pottyAdventure', 'potty_bg', 'potty_little', 'potty_big', 'potty_sit', 'potty_wait', 'potty_flush'), ('potty_bg', 'potty_little', 'potty_big'), ('PottyGame.lines[step.id]', '"potty_\\(key)"'))
    check(len(plans) == 2, 'one stage picture per plan')
    for p in plans:
        for kind, sid, arg in p:
            check(lines.get(sid), f'step {sid} has no spoken line')
            if kind == 'tap': check(sid in tools and tools[sid] in stand, f'press step {sid} has no button picture')
    check(set(tools.values()) == set(stand), 'button pictures and their stand-ins must match')
    return ev
FAILS = G.run('pottyAdventure', 'Potty Training Adventure', body)
