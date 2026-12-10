#!/usr/bin/env python3
"""Phase 5 of the ChatGPT per-game review (art/review/chatgpt_game_review/phase5_plan.txt): the last 32 games get a
meaningful, funny, 3D reaction on their own successful action, and a calm (Reduce Motion) version. Checks, from the
sources (no build needed):

  - Logic/Phase5Polish.swift has exactly the 32 games with ChatGPT's numbers (hop, tilt, squash, duration, calm fade);
    its pose / calm-glow / effects-gate rules are mirrored and simulated here (every reaction rests afterwards, never
    exceeds ChatGPT's numbers, the gate allows at most 4 effects a second and 3 at once and drops the rest);
  - Kit/Phase5Reactions.swift restores the node exactly, never stacks reactions, keeps moving physics things in place,
    and under Reduce Motion only fades a highlight;
  - every game is wired to its existing success event: the Steps and Choice kits for the kit games, the scene's own
    success code for the custom scenes, and the draw code for Bath and Monster;
  - no new art: Phase 5 adds no picture files; art/handoff/phase5_polish.json records each game with its commit.
Tampers prove each rule fails when broken. Exports FAILS for scripts/check_logic.py."""
import json, math, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()

# ChatGPT's key numbers per game: field -> value (subset that defines each reaction)
PLAN = {
    'numberIsland': dict(hop=12, tilt=8, tilts=2, sx=1.10, sy=0.88, duration=0.4, calmFade=0.18),
    'colourLab': dict(sx=1.15, duration=0.45, calmFade=0.25, extra='bubbles'),
    'shapeFactory': dict(hop=16, tilt=6, sy=0.88, duration=0.35, calmFade=0.15),
    'littleSupermarket': dict(hop=6, tilt=12, duration=0.3, calmFade=0.15),
    'patternRailway': dict(tilt=7, tilts=3, shakeX=20, duration=0.45, calmFade=0.15),
    'numberConstruction': dict(tilt=10, shakeX=5, shakes=2, sy=0.9, duration=0.4, calmFade=0.18),
    'puzzleKingdom': dict(hop=10, tilt=8, sy=0.94, duration=0.35, calmFade=0.12),
    'shadowTheatre': dict(tilt=10, shakeX=12, sx=1.08, sy=1.08, duration=0.4, calmFade=0.2),
    'memoryMansion': dict(tilt=10, duration=0.4, calmFade=0.15, extra='flip'),
    'musicalRainbow': dict(tilts=2, sy=1.08, duration=0.35, calmFade=0.18),
    'animalOrchestra': dict(hop=12, tilt=10, tilts=2, sy=0.88, duration=0.4, calmFade=0.18),
    'buildARobot': dict(hop=8, hops=2, tilt=8, sy=0.94, duration=0.65, calmFade=0.15),
    'animalKingdom': dict(tilt=12, shakeX=10, sy=0.92, duration=0.45, calmFade=0.2),
    'oceanParadise': dict(tilt=10, shakeX=12, sy=0.9, duration=0.5, calmFade=0.2, extra='bubbles'),
    'constructionParadise': dict(hop=8, tilt=5, sy=0.9, duration=0.35, calmFade=0.18),
    'bubbleUniverse': dict(shakeX=8, sx=1.25, sy=0.8, duration=0.18, calmFade=0.15),
    'snowWonderland': dict(tilt=6, tilts=4, shakeX=10, sy=0.92, duration=0.4, calmFade=0.18),
    'miniatureAirport': dict(hop=8, tilt=6, sy=0.92, duration=0.4, calmFade=0.18),
    'interactiveDollhouse': dict(hop=6, hops=2, tilt=8, sy=0.92, duration=0.35, calmFade=0.18),
    'magicalBeach': dict(hop=12, sink=5, sy=0.9, duration=0.4, calmFade=0.2),
    'puppetTheatre': dict(hop=10, tilt=15, shakes=2, sy=0.9, duration=0.5, calmFade=0.18),
    'animalFashionStudio': dict(hop=10, tilt=12, sy=0.92, duration=0.5, calmFade=0.15),
    'robotWorkshop': dict(hop=8, tilt=10, sy=0.92, duration=0.35, calmFade=0.18),
    'pirateIsland': dict(hop=18, tilt=12, sy=0.9, duration=0.45, calmFade=0.2),
    'spaceStation': dict(hop=10, tilt=8, sy=0.92, duration=0.5, calmFade=0.18),
    'fantasyCastle': dict(hop=6, tilt=8, sy=1.10, duration=0.45, calmFade=0.2),
    'happyFarm': dict(hop=10, hops=2, tilt=8, sy=0.88, duration=0.45, calmFade=0.18),
    'musicalWaterPark': dict(sy=1.10, duration=0.4, calmFade=0.2, extra='droplets'),
    'toyWorkshop': dict(hop=12, tilt=10, sy=0.92, duration=0.5, calmFade=0.15),
    'paintStudio': dict(tilt=15, shakeX=8, duration=0.4, calmFade=0.18),
    'bath': dict(tilt=8, tilts=2, sy=0.9, duration=0.4, calmFade=0.18),
    'monster': dict(sx=1.18, duration=0.5, calmFade=0.15),
}
DEFAULTS = dict(hop=0, hops=1, sink=0, tilt=0, tilts=1, shakeX=0, shakes=0, sx=1, sy=1, duration=0.4, calmFade=0.18, extra='none')
KIT = {'StepsGameScene', 'QuizGameScene', 'ChoiceGameScene'}
# custom scenes: file -> substrings that wire the reaction to the scene's own success event
CUSTOM = {
    'numberIsland': ('PoopMachine/Wonderverse/Games/LearnGames.swift', ['if n != goal || sailing { boat.phase5React(gameID) }']),
    'colourLab': ('PoopMachine/Wonderverse/Games/LearnGames.swift', ['self.bowl.phase5React(self.gameID)']),
    'shapeFactory': ('PoopMachine/Wonderverse/Games/LearnGames.swift', ['o.physicsBody = nil\n        o.phase5React(gameID)']),
    'littleSupermarket': ('PoopMachine/Wonderverse/Games/LittleSupermarketScene.swift', ['basket.phase5React(gameID)']),
    'patternRailway': ('PoopMachine/Wonderverse/Games/PatternRailwayScene.swift', ['.run { pic.phase5React(gid) }']),
    'animalKingdom': ('PoopMachine/Wonderverse/Games/FunGames.swift', ['b.phase5React(gameID)']),
    'oceanParadise': ('PoopMachine/Wonderverse/Games/FunGames.swift', ['if PlayMilestone.seaFriends.contains(o.word) { o.phase5React(gameID) }']),
    'bath': ('PoopMachine/Games/BathGame.swift', ['t.landedAt = time', 'Phase5Polish.reactions["bath"]', 'calm ? -1 : time - t.landedAt',
                                                 'for _ in 0..<(calm ? 0 : Int(10 + 14 * power))', '0.2 * k', 'if !calm { bubbles[i].p.x']),
    'monster': ('PoopMachine/Games/MonsterGame.swift', ['ClassicArt.squash(tc, sx: 1.18, sy: 1, duration: 0.5)', 'ClassicArt.pulse(tc, amount: 0.08, count: 2, duration: 0.5)',
                                                       '1 + 0.06 *', 'max(0, 1 - (time - f.flightStart) / 0.15)', 'let chomp = calm ? 0']),
}
KIT_HOOKS = ['if Phase5Polish.reactions[gameID ?? ""] != nil { card(k)?.phase5React(gameID) }',
             'heroNode.childNode(withName: "main")?.phase5React(gameID); return']
REACTIONS_RULES = ['if CalmMotion.enabled { glow(r, round: node); return }', 'node.removeAction(forKey: key)',
                   'withKey: key', "let inPlace = node.physicsBody?.isDynamic == true", 'gate.allow(at: CACurrentMediaTime(), length: length)',
                   'node.zRotation = base.rot; node.xScale = base.sx; node.yScale = base.sy', 'max(0.05, abs(CGFloat(cos(t / flipTime * .pi))))']


def parse_table(src):
    out = {}
    for gid, body in re.findall(r'"(\w+)": \.init\(([^)]*)\)', src):
        d = dict(DEFAULTS)
        for k, v in re.findall(r'(\w+): (\.?[\w.]+)', body):
            d[k] = v.lstrip('.') if v.startswith('.') else float(v)
        out[gid] = d
    return out


# ---- mirror of the pure rules in Logic/Phase5Polish.swift ----
def pose(r, t):
    if t < 0 or t >= r['duration'] or r['duration'] <= 0: return (0, 0, 0, 1, 1)
    u = t / r['duration']; fade = 1 - u; dy = 0
    if r['sink'] > 0 and u < 0.25: dy = -r['sink'] * math.sin(u / 0.25 * math.pi)
    elif r['hop'] > 0:
        v = (u - 0.25) / 0.75 if r['sink'] > 0 else u
        dy = r['hop'] * abs(math.sin(v * max(1, r['hops']) * math.pi))
    rot = math.sin(u * r['tilts'] * 2 * math.pi) * r['tilt'] * math.pi / 180 * fade if r['tilts'] > 0 else 0
    dx = r['shakeX'] * math.sin(u * r['shakes'] * 2 * math.pi) * fade if r['shakes'] > 0 else 0
    k = math.sin(u * math.pi)
    return (dx, dy, rot, 1 + (r['sx'] - 1) * k, 1 + (r['sy'] - 1) * k)


def calm_glow(r, t):
    if t < 0 or t >= r['calmFade'] * 2 or r['calmFade'] <= 0: return 0
    return t / r['calmFade'] if t < r['calmFade'] else 1 - (t - r['calmFade']) / r['calmFade']


def gate_run(events):
    starts, out = [], []
    for t, length in events:
        starts = [(s, l) for s, l in starts if t - s < 1 or t < s + l]
        ok = sum(1 for s, _ in starts if t - s < 1) < 4 and sum(1 for s, l in starts if t < s + l) < 3
        if ok: starts.append((t, length))
        out.append(ok)
    return out


def check(table_src, kit_src, react_src, scenes, catalog_cls, files, handoff, new_pngs):
    fails = []
    table = parse_table(table_src)
    if set(table) != set(PLAN): fails.append(f'Phase5Polish table games differ: {sorted(set(table) ^ set(PLAN))}')
    if len(table) != 32: fails.append(f'expected 32 games, table has {len(table)}')
    for gid, want in PLAN.items():
        got = table.get(gid)
        if not got: continue
        for k, v in want.items():
            if (abs(got[k] - v) > 1e-9) if isinstance(v, float) or isinstance(v, int) else got[k] != v:
                fails.append(f'{gid}: {k} = {got[k]} (ChatGPT: {v})')
        # simulate: rests outside, stays within ChatGPT's numbers
        for t in (-1, got['duration'], got['duration'] + 1):
            if pose(got, t) != (0, 0, 0, 1, 1): fails.append(f'{gid}: does not rest at t={t}')
        steps = [pose(got, i / 1000) for i in range(int(got['duration'] * 1000))]
        if steps:
            if max(abs(s[2]) for s in steps) > math.radians(got['tilt']) + 1e-9: fails.append(f'{gid}: tilt exceeds {got["tilt"]}°')
            if max(s[1] for s in steps) > got['hop'] + 1e-9: fails.append(f'{gid}: hop exceeds {got["hop"]} pt')
            if min(s[1] for s in steps) < -got['sink'] - 1e-9: fails.append(f'{gid}: sinks below {got["sink"]} pt')
            if max(abs(s[0]) for s in steps) > got['shakeX'] + 1e-9: fails.append(f'{gid}: sideways exceeds {got["shakeX"]} pt')
        g = [calm_glow(got, i / 1000) for i in range(-10, int(got['calmFade'] * 2000) + 20)]
        if max(g) > 1 + 1e-9 or g[-1] != 0 or g[0] != 0: fails.append(f'{gid}: calm glow does not fade in and back out')
    # effects gate: 4 a second, 3 at once, extras dropped
    ev = [(i * 0.05, 0.4) for i in range(40)]
    res = gate_run(ev)
    for s in [x / 10 for x in range(0, 15)]:
        if sum(1 for (t, _), ok in zip(ev, res) if ok and s <= t < s + 1) > 4: fails.append('effects gate lets more than 4 a second'); break
    if 'maxEffectsPerSecond = 4' not in table_src or 'maxSimultaneousEffects = 3' not in table_src: fails.append('gate limits are not 4/s and 3 at once')
    if 'oopsyGap: Double = 8' not in table_src or 'oopsyMaxLength: Double = 0.8' not in table_src: fails.append('Oopsy limits are not 8 s / 800 ms')
    for r in REACTIONS_RULES:
        if r not in react_src: fails.append(f'Phase5Reactions.swift: missing {r!r}')
    for h in KIT_HOOKS:
        if h not in kit_src: fails.append(f'PlayHelpers.swift: kit hook missing {h!r}')
    for gid in PLAN:
        if gid in CUSTOM:
            path, rules = CUSTOM[gid]
            src = scenes.get(path, '')
            for r in rules:
                if r not in src: fails.append(f'{gid}: missing wiring {r!r}')
        else:
            sup = catalog_cls.get(gid)
            if sup not in KIT: fails.append(f'{gid}: scene superclass {sup} is not a Phase 5 kit')
    if new_pngs: fails.append(f'Phase 5 must reuse art, new pictures found: {new_pngs[:3]}')
    rec = handoff.get('games', {}) if isinstance(handoff, dict) else {}
    for gid in PLAN:
        if gid not in rec or not rec[gid].get('commit') or not rec[gid].get('tests'): fails.append(f'phase5_polish.json: {gid} not recorded')
    return fails


def superclasses():
    gpv = read('PoopMachine/Wonderverse/Library/GamePlayerView.swift')
    cls = dict(re.findall(r'case \.(\w+): s = (\w+)\(size: sz\)', gpv))
    out = {}
    for base, _, fs in os.walk(R('PoopMachine/Wonderverse/Games')):
        for f in fs:
            s = open(os.path.join(base, f), encoding='utf-8').read()
            for c, sup in re.findall(r'final class (\w+): (\w+)', s): out[c] = sup
    return {g: out.get(c) for g, c in cls.items()}


def load():
    paths = {p for p, _ in CUSTOM.values()}
    import subprocess
    try:
        new = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', '--diff-filter=A', '20bc974', '--', '*.png', '*.jpg'],
                             capture_output=True, text=True).stdout.split()
        new += subprocess.run(['git', '-C', ROOT, 'ls-files', '--others', '--exclude-standard', '--', '*.png', '*.jpg'],
                              capture_output=True, text=True).stdout.split()
    except Exception:
        new = []
    new = [n for n in new if not re.search(r'oopsy|Oopsy', n)]      # the 8 Oopsy poses are approved new art
    fa = R('art/review/final_assets/provenance.json')               # and so is ChatGPT's final asset list (final_assets.txt)
    listed = set(json.load(open(fa))['files']) if os.path.exists(fa) else set()
    new = [n for n in new if os.path.splitext(os.path.basename(n))[0] not in listed]
    new = [n for n in new if n.startswith('PoopMachine/')]                     # only bundled pictures count (review evidence is not art)
    h = R('art/handoff/phase5_polish.json')
    return (read('PoopMachine/Wonderverse/Logic/Phase5Polish.swift'), read('PoopMachine/Wonderverse/Kit/PlayHelpers.swift'),
            read('PoopMachine/Wonderverse/Kit/Phase5Reactions.swift'), {p: read(p) for p in paths}, superclasses(), None,
            json.load(open(h)) if os.path.exists(h) else {}, new)


def tampers(a):
    tbl, kit, rx, sc, cls, files, hand, new = a
    out = []
    out.append(('changed hop', (tbl.replace('"pirateIsland": .init(hop: 18', '"pirateIsland": .init(hop: 28'), kit, rx, sc, cls, files, hand, new)))
    out.append(('dropped game', (re.sub(r'\s*"paintStudio": [^\n]*', '', tbl), kit, rx, sc, cls, files, hand, new)))
    out.append(('calm moves', (tbl, kit, rx.replace('if CalmMotion.enabled { glow(r, round: node); return }', ''), sc, cls, files, hand, new)))
    out.append(('reactions stack', (tbl, kit, rx.replace('node.removeAction(forKey: key)', ''), sc, cls, files, hand, new)))
    out.append(('steps hook removed', (tbl, kit.replace('heroNode.childNode(withName: "main")?.phase5React(gameID); return', 'return'), rx, sc, cls, files, hand, new)))
    sc2 = dict(sc); p = 'PoopMachine/Games/BathGame.swift'; sc2[p] = sc2[p].replace('for _ in 0..<(calm ? 0 : Int(10 + 14 * power))', 'for _ in 0..<Int(10 + 14 * power)')
    out.append(('bath calm splashes', (tbl, kit, rx, sc2, cls, files, hand, new)))
    cls2 = dict(cls); cls2['happyFarm'] = 'PlaygroundScene'
    out.append(('unwired kit game', (tbl, kit, rx, sc, cls2, files, hand, new)))
    out.append(('gate limit raised', (tbl.replace('maxEffectsPerSecond = 4', 'maxEffectsPerSecond = 9'), kit, rx, sc, cls, files, hand, new)))
    out.append(('new art', (tbl, kit, rx, sc, cls, files, hand, ['PoopMachine/Art/Objects/obj_new_thing.png'])))
    h2 = json.loads(json.dumps(hand)); h2.get('games', {}).pop('monster', None)
    out.append(('unrecorded game', (tbl, kit, rx, sc, cls, files, h2, new)))
    return out


args = load()
FAILS = check(*args)
missed = [n for n, t in tampers(args) if not check(*t)]
FAILS += [f'tamper not caught: {m}' for m in missed]

if __name__ == '__main__':
    for f in FAILS: print('FAIL', f)
    print(f'phase 5 polish: {len(PLAN)} games, {len(tampers(args)) - len(missed)}/{len(tampers(args))} tampers caught, {len(FAILS)} fails')
    raise SystemExit(1 if FAILS else 0)
