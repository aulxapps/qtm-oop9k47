"""Interactive Dollhouse (`interactiveDollhouse`) on the shared steps kit. Exports FAILS for scripts/check_logic.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
def body(check):
    src = G.read('PoopMachine/Wonderverse/Logic/DollhouseGame.swift'); plans = G.parse_plans(src)
    table = lambda name: dict(re.findall(r'"(\w+)": "([^"]*)"', re.search(rf'static let {name}: \[String: String\] = \[(.*?)\]', src, re.S).group(1)))
    lines, tools, stand = table('lines'), table('tools'), table('toolStandIns')
    ev = G.steps_game(check, 'interactiveDollhouse', 'InteractiveDollhouseScene', 'fun', 'DollhouseGame.swift', ('cover_interactiveDollhouse', 'dollhouse_bg', 'dollhouse_bedroom', 'dollhouse_kitchen', 'dollhouse_bathroom', 'dollhouse_lamp', 'dollhouse_music', 'dollhouse_pot', 'dollhouse_bell', 'dollhouse_splash'), ('dollhouse_bg', 'dollhouse_bedroom', 'dollhouse_kitchen', 'dollhouse_bathroom'), ('DollhouseGame.lines[step.id]', '"dollhouse_\\(key)"'))
    check(len(plans) == 3, 'one stage picture per plan')
    for p in plans:
        for kind, sid, arg in p:
            check(lines.get(sid), f'step {sid} has no spoken line')
            if kind == 'tap': check(sid in tools and tools[sid] in stand, f'press step {sid} has no button picture')
    check(set(tools.values()) <= set(stand), 'every button picture needs a stand-in')
    return ev
FAILS = G.run('interactiveDollhouse', 'Interactive Dollhouse', body)
