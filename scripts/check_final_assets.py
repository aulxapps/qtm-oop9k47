#!/usr/bin/env python3
"""ChatGPT's final asset list (art/review/chatgpt_game_review/final_assets.txt): every new picture and effect that is
wired into play keeps a fallback (drawn art / emoji / synthesised sound) and respects Reduce Motion and the sound gates;
pictures not yet wired are recorded with the reason in art/handoff/final_assets.json. Tampers prove each rule.
Exports FAILS for scripts/check_logic.py."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
WIRED = {
    'PoopMachine/Games/MonsterGame.swift': ['m.art(chewing ? "monster_chewing" : "monster_hungry"', 'if !drewArt {', 'Sfx.fx(.gulp, volume: 0.7, minInterval: 0.4)'],
    'PoopMachine/Games/DinoStompGame.swift': ['if !ctx.art("sensory_dino"', 'ctx.emoji("🦖"', 'c.art("obj_letter_block"', 'if effects.allow(time) { Sfx.fx(.dinoStomp'],
    'PoopMachine/Games/PeekabooGame.swift': ['Sfx.fx(.peekabooReveal, volume: 0.6, minInterval: 0.2)'],
    'PoopMachine/Games/SpaceZoomGame.swift': ['ctx.art("sensory_asteroid", at: p, size: size, rotation: calm ? 0 : t.spin', 'ctx.emoji(t.emoji == "asteroid" ? "🪐" : t.emoji, at: p, size: size, rotation: t.spin)'],
    'PoopMachine/Games/SpinningWheelGame.swift': ['if !pc.art("sensory_wheel_pointer"', 'pc.fill(tri,', 'SensoryPolish.wheelPointerBend'],
    'PoopMachine/Games/PianoGame.swift': ['let plush = ctx.artSlices("sensory_piano_bar"', 'if !plush {', 'SensoryPolish.pianoPress'],
    'PoopMachine/Engine/DrawingKit.swift': ['func artSlices(', 'guard rect.width > 2, rect.height > 2, let img = ArtImageCache.image(name)'],
    'PoopMachine/Games/FlushGame.swift': ['if !lc.art("sensory_flush_handle"', 'lc.fill(Paths.circle(.zero, 9)'],
}
FX = {'peekabooReveal': '.chime(84)', 'gulp': '.plop(2)', 'dinoStomp': '.plop(0)'}


def check(src, wk, rec):
    fails = []
    for f, rules in WIRED.items():
        for r in rules:
            if r not in src.get(f, ''): fails.append(f'{os.path.basename(f)}: missing {r!r}')
    for c, fb in FX.items():
        if f'case .{c}: return {fb}' not in wk: fails.append(f'SampleFX.{c} has no synthesised fallback')
    pics = json.load(open(R('art/review/final_assets/provenance.json')))['files']
    for n in pics:
        if not any(n in s for s in src.values()) and n not in rec.get('not_yet_wired', {}):
            fails.append(f'{n}: neither wired nor recorded as not yet wired')
    return fails


def load():
    j = R('art/handoff/final_assets.json')
    return ({f: open(R(f), encoding='utf-8').read() for f in WIRED}, open(R('PoopMachine/Wonderverse/Kit/WonderKit.swift')).read(),
            json.load(open(j)) if os.path.exists(j) else {})


def tampers(a):
    src, wk, rec = a
    s2 = dict(src); f = 'PoopMachine/Games/MonsterGame.swift'; s2[f] = s2[f].replace('if !drewArt {', 'if false {')
    s3 = dict(src); g = 'PoopMachine/Games/DinoStompGame.swift'; s3[g] = s3[g].replace('ctx.emoji("🦖"', 'ctx.emoji("x"')
    r2 = json.loads(json.dumps(rec)); r2.get('not_yet_wired', {}).pop('sensory_jelly_mint', None)
    return [('monster fallback removed', (s2, wk, rec)), ('dino fallback removed', (s3, wk, rec)),
            ('gulp fallback removed', (src, wk.replace('case .gulp: return .plop(2)', ''), rec)), ('unrecorded picture', (src, wk, r2))]


args = load()
FAILS = check(*args)
missed = [n for n, t in tampers(args) if not check(*t)]
FAILS += [f'tamper not caught: {m}' for m in missed]
if __name__ == '__main__':
    for x in FAILS: print('FAIL', x)
    print(f'final assets: {len(WIRED)} games wired, {len(tampers(args)) - len(missed)}/{len(tampers(args))} tampers caught, {len(FAILS)} fails')
    raise SystemExit(1 if FAILS else 0)
