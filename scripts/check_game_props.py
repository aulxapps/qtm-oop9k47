#!/usr/bin/env python3
"""ChatGPT per-game art, first wiring step: every premium game that has its two ChatGPT props shows them once as a
"hello" when it opens (Logic/GameProps.swift, Kit/GamePropsWelcome.swift).

Checks, from the sources (no build needed):
  - every game in GameProps.table is a PremiumGame case, and every prop is bundled in PoopMachine/Art/Objects,
    hash-locked in art/approved_baseline.json and recorded in art/owner_approvals_2026-12-10_generated.json;
  - PremiumGameHost tells each scene its gameID, and PlaygroundScene presents the hello after afterSetUp;
  - the hello cannot be touched, removes itself, honours Reduce Motion (no movement, no bare wait) and plays no sound;
  - the layout keeps every prop inside the window at sample window sizes (mirror of GameProps.slots / side).
Tampers prove each rule fails when broken. Exports FAILS for scripts/check_logic.py."""
import hashlib, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
read = lambda p: open(R(p), encoding='utf-8').read()
sha = lambda p: hashlib.sha256(open(R(p), 'rb').read()).hexdigest()


def table(src):
    body = re.search(r'static let table: \[String: \[String\]\] = \[(.*?)\n    \]', src, re.S).group(1)
    return {g: re.findall(r'"([^"]+)"', v) for g, v in re.findall(r'"(\w+)": \[([^\]]*)\]', body)}


def side(W, H): return max(90, min(200, min(W, H) * 0.2))


def slots(W, H, inset, n):
    s = side(W, H); y = -H / 2 + inset + 16 + s / 2; span = W * 0.7
    return [(0 if n == 1 else -span / 2 + span * (i + 0.5) / n, y) for i in range(n)]


def suite(props, kit, host, play, cat, base, appr):
    bad = []
    need = lambda c, m: c or bad.append('game props: ' + m)
    cases = set(re.findall(r'\b(\w+)\b', re.search(r'enum PremiumGame: String \{(.*?)\n\}', cat, re.S).group(1)))
    t = table(props)
    need(len(t) >= 25, f'only {len(t)} games have props')
    for g, names in t.items():
        need(g in cases, f'{g} is not a premium game')
        need(1 <= len(names) <= 3, f'{g}: {len(names)} props (one to three)')
        for n in names:
            p = f'PoopMachine/Art/Objects/{n}.png'
            ok = os.path.exists(R(p))
            need(ok, f'{n} is not bundled')
            need(ok and base.get(p) == sha(p), f'{n} is not hash-locked in approved_baseline')
            need(ok and appr.get(p, {}).get('sha256') == base.get(p), f'{n} has no owner approval record')
    need('s.gameID = game.rawValue' in host, 'PremiumGameHost does not tell the scene its gameID')
    need(re.search(r'afterSetUp\(\)\n\s*GamePropsWelcome\.present\(in: self\)', play) is not None, 'PlaygroundScene does not present the hello after afterSetUp')
    need('isUserInteractionEnabled = false' in kit, 'props could take touches')
    need('.removeFromParent()' in kit, 'props never leave')
    need('CalmMotion.enabled' in kit and re.search(r'calm\s*\?\s*slots\[i\]', kit) is not None, 'props move under Reduce Motion')
    need('.wait(' not in kit, 'a bare wait in the hello (use a fade hold)')
    need(not re.search(r'SoundEngine|Sfx\.|RouteAudio|\.play\(', kit), 'the hello plays a sound')
    need('ArtLoader.exists' in kit, 'missing art would not be skipped')
    for W, H, ins in [(375, 667, 0), (390, 844, 34), (430, 932, 34), (744, 1133, 20), (1366, 1024, 20), (320, 1024, 0), (1024, 320, 0)]:
        s = side(W, H)
        for x, y in slots(W, H, ins, 2):
            need(abs(x) + s / 2 <= W / 2 and y - s / 2 >= -H / 2 + ins and y + s / 2 <= H / 2, f'prop leaves a {W}×{H} window')
    return bad


def run():
    srcs = dict(props=read('PoopMachine/Wonderverse/Logic/GameProps.swift'), kit=read('PoopMachine/Wonderverse/Kit/GamePropsWelcome.swift'),
                host=read('PoopMachine/Wonderverse/Library/GamePlayerView.swift'), play=read('PoopMachine/Wonderverse/Kit/Playground.swift'),
                cat=read('PoopMachine/Wonderverse/GameCatalog.swift'), base=json.load(open(R('art/approved_baseline.json'))),
                appr=json.load(open(R('art/owner_approvals_2026-12-10_generated.json')))['files'])
    fails = suite(**srcs)
    T = {
        'not a premium game': {**srcs, 'props': srcs['props'].replace('"seedToFlower":', '"bubblePop":')},
        'unbundled prop': {**srcs, 'props': srcs['props'].replace('"obj_seedling_pot"', '"obj_missing_thing"')},
        'no gameID': {**srcs, 'host': srcs['host'].replace('s.gameID = game.rawValue', '')},
        'never presented': {**srcs, 'play': srcs['play'].replace('GamePropsWelcome.present(in: self)', '')},
        'touchable': {**srcs, 'kit': srcs['kit'].replace('isUserInteractionEnabled = false', 'isUserInteractionEnabled = true')},
        'stays': {**srcs, 'kit': srcs['kit'].replace('.removeFromParent()', '.fadeIn(withDuration: 0)')},
        'moves when calm': {**srcs, 'kit': srcs['kit'].replace('calm ? slots[i]', 'false ? slots[i]')},
        'bare wait': {**srcs, 'kit': srcs['kit'].replace('SKAction.fadeAlpha(to: 0, duration: 0.15', 'SKAction.wait(forDuration: 0.15')},
        'unapproved': {**srcs, 'base': {k: ('0' * 64 if 'obj_seedling_pot' in k else v) for k, v in srcs['base'].items()}},
    }
    for name, s in T.items():
        if not suite(**s): fails.append(f'game props: tamper "{name}" was not caught')
    t = table(srcs['props'])
    print(f'Game props: {len(t)} premium games, {sum(map(len, t.values()))} owner-approved ChatGPT props bundled and shown once on opening; {len(T)} tampers caught')
    return fails


FAILS = run()
if __name__ == '__main__':
    [print(' -', f) for f in FAILS]
    raise SystemExit(1 if FAILS else 0)
