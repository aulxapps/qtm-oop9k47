"""My Little Dragon (`myLittleDragon`): care rules, pacing and layout mirrored from Logic/DragonCare.swift.
Exports FAILS for scripts/check_logic.py."""
import os, re, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G
FAILS = []
def check(c, m):
    if not c: FAILS.append('myLittleDragon: ' + m)
src = G.read('PoopMachine/Wonderverse/Logic/DragonCare.swift'); scene = G.read('PoopMachine/Wonderverse/Games/MyLittleDragonScene.swift')
words = lambda name: re.findall(r'"(\w+)"', re.search(rf'static let {name} = \[(.*?)\]', src).group(1))
FOODS, TOYS = words('foods'), words('toys')
PLAYS = int(re.search(r'playsToHappy = (\d+)', src).group(1))
PAUSE = float(re.search(r'reactionPause: Double = ([\d.]+)', src).group(1)); REST = float(re.search(r'restTime: Double = ([\d.]+)', src).group(1))
def order(day): return (['feed', 'play'] if day % 2 == 0 else ['play', 'feed']) + ['tidy', 'rest']

class Care:                                              # mirror of DragonCare
    def __init__(s): s.day = s.step = s.plays = s.days = 0; s.mode = 'idle'; s.done = []; s.ready = s.until = 0.0
    wish = property(lambda s: order(s.day)[s.step])
    def start(s, c, now):
        if s.mode != 'idle': return 'busy'
        if c != s.wish: return 'notNow'
        s.done, s.plays, s.ready = [], 0, now; s.mode = {'feed': 'feeding', 'play': 'playing', 'tidy': 'tidying', 'rest': 'resting'}[c]
        if c == 'rest': s.until = now + REST
        return 'started'
    def _fin(s): s.mode = 'idle'; s.step += 1; return 'finished'
    def feed(s, f, now):
        if s.mode != 'feeding' or now < s.ready or f not in FOODS or f in s.done: return 'ignored'
        s.done.append(f); s.ready = now + PAUSE; return s._fin() if len(s.done) == len(FOODS) else 'more'
    def play(s, now):
        if s.mode != 'playing' or now < s.ready: return 'ignored'
        s.plays += 1; s.ready = now + PAUSE; return s._fin() if s.plays == PLAYS else 'more'
    def tidy(s, toy):
        if s.mode != 'tidying' or toy not in TOYS or toy in s.done: return 'ignored'
        s.done.append(toy); return s._fin() if len(s.done) == len(TOYS) else 'more'
    def wake(s, now):
        if s.mode != 'resting' or now < s.until: return False
        s.mode = 'idle'; s.step = 0; s.day += 1; s.days += 1; s.done = []; s.plays = 0; return True

check(len(FOODS) == 3 and len(TOYS) == 3 and len(set(FOODS + TOYS)) == 6 and PLAYS == 3, 'three foods, three toys, three games')
check(0.3 <= PAUSE <= 1.2 and 3 <= REST <= 8, 'pacing out of the calm range')
check(order(0)[:2] != order(1)[:2] and all(order(d)[2:] == ['tidy', 'rest'] and set(order(d)) == {'feed', 'play', 'tidy', 'rest'} for d in range(6)), 'every day needs all four cares, tidy then rest last')
m, have = G.standard(check, 'myLittleDragon', 'MyLittleDragonScene', 'fun', scene, src,
                     {'cover_myLittleDragon', 'dragon_bg', 'dragon_box', 'dragon_moon'} | {'dragon_' + p for p in ('front', 'laugh', 'surprised', 'sleepy', 'wave', 'shy')} | {'obj_' + w for w in FOODS + TOYS},
                     ('dragon_bg', 'dragon_box', 'dragon_moon'),
                     ('playground?.cancelAllTouches()', 'case .notNow:', 'case .busy:', 'care.wake(at: t)', 'care.feed(word, at: t)', 'care.play(at: t)', 'care.tidy(word)', 'CalmMotion.enabled',
                      'override var accessibilityActionNames', 'affectedByGravity = false', 'i.object.holder == nil', 'CharacterNode.available("dragon")', 'target.clear()'))
kit = G.read('PoopMachine/Wonderverse/Kit/CharacterNode.swift')
for pose in ('laugh', 'surprised', 'sleepy', 'wave', 'shy'): check(re.search(rf'case .*\b{pose}\b', kit) is not None and f'.{pose}' in scene, f'dragon pose {pose} is in the manifest but not used')
check('.wait(forDuration: DragonCare' not in scene and 'restTime' not in scene.replace('DragonCare.restTime on', ''), 'the nap must be timed by the rules on the scene clock')

# play: 10 days, every order of foods and toys; mashing, wrong buttons, early waking
c = Care(); now = 0.0; days = 0
for (fo, to) in itertools.islice(itertools.product(itertools.permutations(FOODS), itertools.permutations(TOYS)), 0, 36, 4):
    for step, wish in enumerate(order(c.day)):
        check(c.mode == 'idle' and c.wish == wish and c.step == step, 'wrong wish')
        for other in ('feed', 'play', 'tidy', 'rest'):
            if other != wish: check(c.start(other, now) == 'notNow' and c.mode == 'idle', f'{other} started while the dragon wished for {wish}')
        check(c.feed(FOODS[0], now) == 'ignored' and c.play(now) == 'ignored' and c.tidy(TOYS[0]) == 'ignored' and not c.wake(now + 99), 'something counted outside its care')
        check(c.start(wish, now) == 'started' and c.start(wish, now) == 'busy' and c.start('rest', now) == 'busy', 'a care must start once and not be interrupted')
        if wish == 'feed':
            for k, f in enumerate(fo):
                check(c.feed('sock', now) == 'ignored', 'the dragon ate something that is not food')
                r = c.feed(f, now); check(r == ('finished' if k == 2 else 'more'), f'bite {k}: {r}')
                if k < 2:
                    check(c.feed(fo[k + 1], now + PAUSE / 2) == 'ignored', 'mashing skipped the munch'); check(c.feed(f, now + PAUSE) == 'ignored', 'one food eaten twice')
                now += PAUSE
        elif wish == 'play':
            for k in range(PLAYS):
                r = c.play(now); check(r == ('finished' if k == PLAYS - 1 else 'more'), f'game {k}: {r}')
                if k < PLAYS - 1: check(c.play(now + PAUSE / 2) == 'ignored', 'mashing skipped the reaction')
                now += PAUSE
        elif wish == 'tidy':
            for k, toy in enumerate(to):
                check(c.tidy(FOODS[0]) == 'ignored', 'food went in the toy box')
                r = c.tidy(toy); check(r == ('finished' if k == 2 else 'more'), f'toy {k}: {r}'); check(c.tidy(toy) == 'ignored', 'one toy tidied twice')
        else:
            check(c.mode == 'resting' and not c.wake(now + REST - 0.05), 'the dragon woke too early')
            check(c.feed(FOODS[0], now) == 'ignored' and c.play(now) == 'ignored' and c.start('feed', now) == 'busy', 'the nap was disturbed')
            now += REST; d = c.day; check(c.wake(now) and not c.wake(now), 'the dragon did not wake once'); check(c.day == d + 1 and c.step == 0 and c.mode == 'idle', 'no new day')
            days += 1
        if wish != 'rest': check(c.mode == 'idle' and c.step == step + 1, f'{wish} did not finish')
check(c.days == days == 9, f'days played {days}')

# layout (mirror of DragonLayout.compute)
def layout(Wd, Hd, ins):
    s = G.safe(Wd, Hd, ins); x0, y0, x1, y1 = s; sw, sh = x1 - x0, y1 - y0; mx = (x0 + x1) / 2; back = G.back_button(s)
    fl, fr = back[2] + 10, x1 - 10; band = back[1] - 10; wide = sw > sh * 1.25
    if wide:
        r = min(44, (band - y0 - 34) / 4); colW = 4 * r + 34; cx = x1 - colW / 2; cy = (band + y0) / 2
        btn = [(cx + (k % 2 - .5) * (2 * r + 10), cy + (.5 - k // 2) * (2 * r + 10)) for k in range(4)]
        st = (x0 + 10, y0 + 12, x0 + 10 + sw - colW - 14, band)
    else:
        r = min(44, (sw - 28) / 8); gap = min((sw - 16 - 8 * r) / 3, 28); bx = mx - (8 * r + 3 * gap) / 2 + r
        btn = [(bx + k * (2 * r + gap), y0 + 12 + r) for k in range(4)]; fl_ = y0 + 12 + 2 * r + 12; st = (x0 + 10, fl_, x1 - 10, band)
    w, h = st[2] - st[0], st[3] - st[1]; cell = w / 3; fh = min(h * .40, 150); item = min(cell * .82, fh * .86, 120)
    spots = [(st[0] + (k + .5) * cell, st[1] + fh / 2) for k in range(3)]
    up = (st[0], st[1] + fh, st[2], st[3]); uw, uh = w, h - fh; umx = (up[0] + up[2]) / 2
    dh = min(uh * .92, uw * .46, 320); feet = (umx, up[1] + (uh - dh) / 2); side = (uw - dh) / 2
    bs = min(side * .8, dh * .5, 96); bub = (umx - dh / 2 - side / 2, feet[1] + dh - bs / 2)
    bw = min(side * .88, dh * .62, 170); bxc = umx + dh / 2 + side / 2; box = (bxc - bw / 2, feet[1], bxc + bw / 2, feet[1] + bw * .8)
    return dict(safe=s, back=back, hearts=((fl + fr) / 2, (back[1] + back[3]) / 2), hs=min(1, (fr - fl) / 110), wide=wide, btn=btn, r=r, stage=st, item=item, spots=spots,
                dh=dh, dragon=(feet[0] - dh / 2, feet[1], feet[0] + dh / 2, feet[1] + dh), bubble=G.sq(bub, bs / 2), bs=bs, box=box, band=band, floor_top=st[1] + fh)
W = G.windows(); mr = mi = md = mb = 999; wide_n = 0
for name, (Wd, Hd, ins) in W.items():
    L = layout(Wd, Hd, ins); s = L['safe']; wide_n += L['wide']; mr, mi, md, mb = min(mr, L['r']), min(mi, L['item']), min(md, L['dh']), min(mb, L['box'][2] - L['box'][0])
    parts = {f'button {k}': G.sq(p, L['r']) for k, p in enumerate(L['btn'])}
    parts.update(dragon=L['dragon'], bubble=L['bubble'], box=L['box'])
    parts.update({f'spot {k}': G.sq(p, L['item'] / 2) for k, p in enumerate(L['spots'])})
    for k, rc in parts.items():
        check(G.inside(rc, s), f'{name}: {k} outside the safe area'); check(not G.inter(rc, L['back']), f'{name}: {k} under the back button'); check(rc[3] <= L['band'] + .5, f'{name}: {k} reaches into the header')
    for a, b in itertools.combinations(parts, 2): check(not G.inter(parts[a], parts[b]), f'{name}: {a} overlaps {b}')
    check(2 * L['r'] >= 72, f'{name}: care buttons too small ({2 * L["r"]:.0f} pt)'); check(L['item'] >= 72, f'{name}: food and toys too small ({L["item"]:.0f} pt)')
    check(L['dh'] >= 110, f'{name}: dragon too small ({L["dh"]:.0f} pt)'); check(L['bs'] >= 44, f'{name}: wish bubble too small ({L["bs"]:.0f} pt)')
    drop = (L['box'][0] - 18, L['box'][1] - 18, L['box'][2] + 18, L['box'][3] + 18)
    check(drop[2] - drop[0] >= 96, f'{name}: toy box too small to drop into ({drop[2] - drop[0]:.0f} pt)')
    for k, p in enumerate(L['spots']):
        check(not (drop[0] <= p[0] <= drop[2] and drop[1] <= p[1] <= drop[3]), f'{name}: a toy starts inside the box')
        check(not (L['dragon'][0] <= p[0] <= L['dragon'][2] and L['dragon'][1] <= p[1] <= L['dragon'][3]), f'{name}: food starts at the dragon')
    check(L['dragon'][3] <= Hd / 2 - 90, f'{name}: food cannot be carried to the dragon (outside the play area)')
    hrt = (L['hearts'][0] - 46 * L['hs'], L['hearts'][1] - 34 * L['hs'], L['hearts'][0] + 46 * L['hs'], L['hearts'][1] + 12)
    check(G.inside(hrt, s) and not G.inter(hrt, L['back']) and L['hs'] >= .6 and hrt[1] >= L['band'], f'{name}: the hearts do not fit beside the back button')
check(wide_n >= 4, 'landscape windows must use the side layout')
print(f'My Little Dragon: 9 days played (36 cares; feed/play order alternates, tidy then rest last): only the wished care starts, a care cannot be interrupted, each food and toy counts once, '
      f'mashing waits {PAUSE}s between bites and games, the nap lasts {REST:.0f}s and cannot be cut short, waking starts a new day; manifest in step ({len(m)} files, present: {", ".join(have) or "none"}); '
      f'route + developer-only FUN entry; offline. Layout in {len(W)} window shapes ({wide_n} landscape side layouts): care buttons ≥ {2 * mr:.0f} pt, food/toys ≥ {mi:.0f} pt, dragon ≥ {md:.0f} pt, '
      f'toy box ≥ {mb:.0f} pt (+18 pt drop margin), no overlaps, nothing under the back button or outside the safe area')
