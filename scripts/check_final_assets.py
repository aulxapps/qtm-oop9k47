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
    'PoopMachine/Games/JellyGame.swift': ['if let i = blobs.lastIndex(where: { distance($0.c, p) < $0.r * 1.15 && $0.heldBy == nil })',   # touch area unchanged
                                          'let skin = Self.skin(for: b.swatch)', 'if ArtImageCache.has(skin.topping) {', 'ctx.stroke(outline(b, scale: 0.86)',
                                          'let top = Self.topPose(c: b.c, r: b.r, offs: b.offs)', 'rotation: top.tilt, scaleY: top.stretch)',
                                          '// Eyes look at the finger', 'boings.allow(time)', 'calm ? min(amount, SensoryPolish.jellyCalmDent)'],
    'PoopMachine/Games/PianoGame.swift': ['let plush = ctx.artSlices("sensory_piano_bar"', 'if !plush {', 'SensoryPolish.pianoPress'],
    'PoopMachine/Engine/DrawingKit.swift': ['func artSlices(', 'guard rect.width > 2, rect.height > 2, let img = ArtImageCache.image(name)'],
    'PoopMachine/Games/FlushGame.swift': ['if !lc.art("sensory_flush_handle"', 'lc.fill(Paths.circle(.zero, 9)'],
}
FX = {'peekabooReveal': '.chime(84)', 'gulp': '.plop(2)', 'dinoStomp': '.plop(0)'}


N = 28
def top_pose(c, r, offs):
    import math
    n = len(offs); k = n * 3 // 4
    def pt(i):
        th = i / n * 2 * math.pi; rr = r + offs[i % n]
        return (c[0] + math.cos(th) * rr, c[1] + math.sin(th) * rr)
    a, b = pt(k - 1), pt(k + 1)
    return pt(k), math.atan2(b[1] - a[1], b[0] - a[0]), max(0.8, min(1.2, (r + offs[k]) / r))


def check(src, wk, rec):
    fails = []
    import math, hashlib, random
    p, tilt, st = top_pose((0, 0), 80, [0] * N)
    if abs(p[0]) > 1e-6 or abs(p[1] + 80) > 1e-6 or abs(tilt) > 1e-6 or st != 1: fails.append('jelly topping is not on the top point at rest')
    rnd = random.Random(7)
    for _ in range(300):
        offs = [rnd.uniform(-40, 40) for _ in range(N)]
        _, t, s = top_pose((0, 0), 80, offs)
        if not (0.8 <= s <= 1.2) or abs(t) > math.pi: fails.append('jelly topping stretch/tilt out of bounds'); break
    base = json.load(open(R('art/approved_baseline.json'))); pv = json.load(open(R('art/review/final_assets/provenance.json')))['files']
    for n in ('mint', 'peach', 'lavender'):
        rel = f'PoopMachine/Art/Objects/jelly_topping_{n}.png'
        if not os.path.exists(R(rel)) or base.get(rel) != hashlib.sha256(open(R(rel), 'rb').read()).hexdigest(): fails.append(f'{rel}: not pinned')
        dp = pv.get(f'jelly_topping_{n}', {}).get('derived_from', '')
        if dp != f'PoopMachine/Art/Objects/sensory_jelly_{n}.png' or base.get(dp) is None: fails.append(f'jelly_topping_{n}: not derived from the approved picture')
        if f'"jelly_topping_{n}"' not in src.get('PoopMachine/Games/JellyGame.swift', ''): fails.append(f'jelly_topping_{n}: not used')
    for f, rules in WIRED.items():
        for r in rules:
            if r not in src.get(f, ''): fails.append(f'{os.path.basename(f)}: missing {r!r}')
    for c, fb in FX.items():
        if f'case .{c}: return {fb}' not in wk: fails.append(f'SampleFX.{c} has no synthesised fallback')
    pics = json.load(open(R('art/review/final_assets/provenance.json')))['files']
    for n in pics:
        if not any(n in s for s in src.values()) and n not in rec.get('not_yet_wired', {}) and n not in rec.get('wired', {}):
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
    r2 = json.loads(json.dumps(rec)); r2.get('not_yet_wired', {}).pop('sensory_sound_shaker', None)
    s4 = dict(src); j = 'PoopMachine/Games/JellyGame.swift'; s4[j] = s4[j].replace('distance($0.c, p) < $0.r * 1.15', 'distance($0.c, p) < $0.r * 0.6')
    s5 = dict(src); s5[j] = s5[j].replace('// Eyes look at the finger', '// eyes removed')
    return [('jelly touch area changed', (s4, wk, rec)), ('jelly eyes removed', (s5, wk, rec)), ('monster fallback removed', (s2, wk, rec)), ('dino fallback removed', (s3, wk, rec)),
            ('gulp fallback removed', (src, wk.replace('case .gulp: return .plop(2)', ''), rec)), ('unrecorded picture', (src, wk, r2))]


args = load()
FAILS = check(*args)
missed = [n for n, t in tampers(args) if not check(*t)]
FAILS += [f'tamper not caught: {m}' for m in missed]
if __name__ == '__main__':
    for x in FAILS: print('FAIL', x)
    print(f'final assets: {len(WIRED)} games wired, {len(tampers(args)) - len(missed)}/{len(tampers(args))} tampers caught, {len(FAILS)} fails')
    raise SystemExit(1 if FAILS else 0)
