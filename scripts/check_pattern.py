"""Pattern Railway (`patternRailway`): rules, pacing and layout mirrored from Logic/PatternGame.swift, run with the
real rule table. Exports FAILS for scripts/check_logic.py."""
import os, re, runpy, json, io, contextlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('patternRailway: ' + m)
src = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Logic/PatternGame.swift')).read()
scene = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/PatternRailwayScene.swift')).read()
CARGO = re.findall(r'"(\w+)"', re.search(r'static let cargo = \[(.*?)\]', src).group(1))
RULES = [[int(x) for x in r.split(',')] for r in re.findall(r'^\s+\[([\d, ]+)\],', src, re.M)]
WRONG_PAUSE = float(re.search(r'wrongPause: Double = ([\d.]+)', src).group(1))
RIGHT_PAUSE = float(re.search(r'correctPause: Double = ([\d.]+)', src).group(1))
HINT = int(re.search(r'hintAfterWrong = (\d+)', src).group(1))
M = (1 << 64) - 1

class SplitMix:                                          # mirror of SplitMix (Logic/CarWashSurface.swift)
    def __init__(s, seed): s.s = (seed + 0x9E3779B97F4A7C15) & M
    def next(s):
        s.s = (s.s + 0x9E3779B97F4A7C15) & M; z = s.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M; z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M
        return z ^ (z >> 31)
    def unit(s): return (s.next() >> 11) / float(1 << 53)

def train(trip, index):                                  # mirror of PatternGame.train(trip:index:)
    rng = SplitMix((trip * 1000 + index + 7) & M)
    def shuffled(a):
        a = list(a)
        for i in range(len(a) - 1, 0, -1):
            j = int(rng.unit() * (i + 1)); a[i], a[j] = a[j], a[i]
        return a
    kinds = shuffled(CARGO); seq = [kinds[k] for k in RULES[index % len(RULES)]]; ans = seq[-1]
    others = [k for k in kinds if k != ans][:2]
    return seq[:-1], ans, shuffled([ans] + others)

class Game:                                              # mirror of PatternGame
    def __init__(s): s.trip = s.index = s.wrong = s.done = 0; s.solved = False; s.ready = 0.0
    train = property(lambda s: train(s.trip, s.index))
    hint = property(lambda s: not s.solved and s.wrong >= HINT)
    def choose(s, w, now):
        shown, ans, ch = s.train
        if s.solved or now < s.ready or w not in ch: return 'ignored'
        if w == ans: s.solved = True; s.ready = now + RIGHT_PAUSE; return 'correct'
        s.wrong += 1; s.ready = now + WRONG_PAUSE; return 'hint' if s.hint else 'tryAgain'
    def advance(s, now):
        if not s.solved or now < s.ready: return 'wait'
        s.solved = False; s.wrong = 0; s.ready = now
        if s.index + 1 < len(RULES): s.index += 1; return 'nextTrain'
        s.index = 0; s.trip += 1; s.done += 1; return 'tripDone'

check(len(CARGO) == 4 and len(set(CARGO)) == 4 and len(RULES) == 5 and all(len(r) == 5 for r in RULES), 'four kinds of load, five rules of five wagons')
for r in RULES:
    check(r[4] in r[:4], f'rule {r}: the answer must already be on the train')
    check(max(r) < len(CARGO) and len(set(r)) >= 2, f'rule {r}: needs at least two different things')
    # the answer must be the only continuation: the rule is periodic with a period that the four shown wagons pin down
    periods = [p for p in (2, 3, 4) if all(r[i] == r[i - p] for i in range(p, 4))]
    check(any(r[4] == r[4 - p] for p in periods[:1]), f'rule {r}: the answer does not continue the shortest repeat')
check(RULES[0][:4] == [0, 1, 0, 1], 'the first train must be the easiest pattern (A B A B)')
check(0.4 <= WRONG_PAUSE <= 1.2 and 1.2 <= RIGHT_PAUSE <= 3, 'pacing out of the calm range')

manifest = [a[0] for a in json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games'].get('patternRailway', {}).get('assets', [])]
check(set(manifest) == {'cover_patternRailway', 'railway_bg', 'railway_engine', 'railway_carriage'} | {'obj_' + w for w in CARGO}, 'art manifest does not match the game')
for n in ('railway_bg', 'railway_engine', 'railway_carriage'): check(f'"{n}"' in scene, f'{n} is in the manifest but never loaded')
art = {os.path.splitext(f)[0] for _, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine/Art')) for f in fs}
have = sorted(n for n in manifest if n in art)
check(all('obj_' + w in art for w in CARGO), 'every load on the trains must be approved bundled art')

# every train of 40 trips
seen = set(); positions = [0, 0, 0]
for trip in range(40):
    for i in range(len(RULES)):
        shown, ans, ch = train(trip, i); seen.add((tuple(shown), ans))
        check(train(trip, i) == (shown, ans, ch), 'the same trip and train must give the same train')
        check(len(shown) == 4 and len(ch) == 3 and len(set(ch)) == 3 and ans in ch, f'trip {trip} train {i}: needs four loaded wagons and three different choices with the answer')
        r = RULES[i]; kinds = {}
        for k, w in zip(r, shown + [ans]): check(kinds.setdefault(k, w) == w, f'trip {trip} train {i}: does not follow its rule')
        check(len(set(kinds.values())) == len(kinds), f'trip {trip} train {i}: two kinds look the same')
        check(all(c in CARGO for c in ch), 'unknown choice'); positions[ch.index(ans)] += 1
check(len(seen) >= 40, f'trains repeat too much ({len(seen)} different in 200; 60 are possible)')
check(min(positions) >= 40, f'the answer sits in one place too often {positions}')
check([train(0, i) for i in range(5)] != [train(1, i) for i in range(5)], 'a new trip must bring new trains')

# play: pacing, hint, repeat
g = Game(); now = 0.0; loops = 0
for trip in range(12):
    for i in range(len(RULES)):
        shown, ans, ch = g.train; wrongs = [c for c in ch if c != ans]
        check(g.advance(now) == 'wait', 'the train left before it was finished')
        check(g.choose('banana', now) == 'ignored' and g.wrong == 0, 'something that is not a choice counted')
        if (trip + i) % 3 == 0:                          # two wrong choices first: pause, then the hint
            check(g.choose(wrongs[0], now) == 'tryAgain' and not g.hint, 'first wrong choice')
            check(g.choose(ans, now + WRONG_PAUSE / 2) == 'ignored' and not g.solved, 'mashing got through the pause after a wrong choice')
            now += WRONG_PAUSE
            check(g.choose(wrongs[1], now) == 'hint' and g.hint, f'no hint after {HINT} wrong choices'); now += WRONG_PAUSE
        check(g.choose(ans, now) == 'correct' and g.solved and not g.hint, 'the right choice was refused')
        check(g.choose(ans, now + 5) == 'ignored' and g.choose(wrongs[0], now + 5) == 'ignored', 'a finished train accepted another choice')
        check(g.advance(now + RIGHT_PAUSE - 0.05) == 'wait', 'the finished train left too soon')
        now += RIGHT_PAUSE; step = g.advance(now)
        check(g.wrong == 0 and not g.solved, 'the next train did not start fresh')
        check(step == ('tripDone' if i == len(RULES) - 1 else 'nextTrain'), f'wrong step after train {i}: {step}')
        loops += 1
    check(g.index == 0 and g.trip == trip + 1 and g.done == trip + 1, 'a finished trip must start a new one')
# interruption: nothing changes without a call; time passing alone never solves or advances
g = Game(); snap = (g.trip, g.index, g.wrong, g.solved); check(g.advance(999) == 'wait' and (g.trip, g.index, g.wrong, g.solved) == snap, 'time alone advanced the game')

for needle in ('playground?.cancelAllTouches()', 'case .tryAgain(let hint):', 'case .ignored:', 'game.advance(at: t)', 'game.choose(o.word, at: t)', 'CalmMotion.enabled',
               'override var accessibilityActionNames', 'affectedByGravity = false', 'c.object.holder == nil', 'guard !moving', 'slotTarget.clear()', 'Sfx.fx(.trainWhistle)'):
    check(needle in scene, f'scene missing: {needle}')
check('.wait(forDuration' not in scene, 'pacing must come from the scene clock (PatternGame), not from separate timers')
check(not re.search(r'\b(URLSession|URLRequest|WKWebView)\b', scene + src), 'must stay offline')
host = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Library/GamePlayerView.swift')).read(); cat = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/GameCatalog.swift')).read()
check('case .patternRailway: s = PatternRailwayScene(size: sz)' in host, 'no route')
check(re.search(r'id: "patternRailway".*world: \.learn, kind: \.premium\(\.patternRailway\).*inDevelopment: true', cat) is not None, 'must be a developer-only LEARN entry')

# layout (mirror of PatternLayout.compute)
with contextlib.redirect_stdout(io.StringIO()): W = runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash_layout.py'))['WINDOWS']
def layout(Wd, Hd, ins):
    t, b, l, r = ins; x0, y0, x1, y1 = -Wd / 2 + l, -Hd / 2 + b, Wd / 2 - r, Hd / 2 - t; sw = x1 - x0; mx = (x0 + x1) / 2
    back = (x0 + 14, y1 - 82, x0 + 86, y1 - 10); fl, fr = back[2] + 10, x1 - 10
    band = back[1] - 10; room = band - y0 - 28
    u = min((sw - 16) / 6, 130, room * .36); c = min((sw - 20) / 3 * .82, 140, room * .40)
    ty = band - u * .75 - 6; xs = mx - u * 3
    wag = [(xs + u * (k + 1.5), ty) for k in range(5)]; cy = y0 + 20 + c / 2; gap = min((sw - 20) / 3, c * 1.35)
    last = wag[4]
    return dict(safe=(x0, y0, x1, y1), back=back, progress=((fl + fr) / 2, (back[1] + back[3]) / 2), pscale=min(1, (fr - fl) / 150), u=u, c=c, band=band,
                engine=(xs + u * .5, ty), wagons=wag, choices=[(mx + (k - 1) * gap, cy) for k in range(3)],
                slot=(last[0] - u * .8, last[1] - u * .9, last[0] + u * .8, last[1] + u))
inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
sq = lambda p, h: (p[0] - h, p[1] - h, p[0] + h, p[1] + h)
mu = mc = 999
for name, (Wd, Hd, ins) in W.items():
    L = layout(Wd, Hd, ins); s_ = L['safe']; u, c = L['u'], L['c']; mu, mc = min(mu, u), min(mc, c)
    inside = lambda rc: rc[0] >= s_[0] - .5 and rc[1] >= s_[1] - .5 and rc[2] <= s_[2] + .5 and rc[3] <= s_[3] + .5
    # the whole train: engine + five wagons, with the load standing 0.40u + 0.33u above the wagon centre
    tr = (L['engine'][0] - u / 2, L['engine'][1] - u / 2, L['wagons'][4][0] + u / 2, L['engine'][1] + u * .75)
    check(inside(tr), f'{name}: the train is outside the safe area'); check(not inter(tr, L['back']), f'{name}: the train is under the back button')
    check(tr[3] <= L['band'] + .5, f'{name}: the load reaches into the header')
    cards = [sq(p, c / 2) for p in L['choices']]
    for k, rc in enumerate(cards):
        check(inside(rc), f'{name}: choice {k} outside the safe area'); check(not inter(rc, L['back']), f'{name}: choice {k} under the back button')
        check(rc[3] + 8 <= tr[1], f'{name}: choice {k} touches the train'); check(not inter(rc, L['slot']), f'{name}: choice {k} starts inside the empty wagon')
        if k: check(rc[0] >= cards[k - 1][2] + 4, f'{name}: choices overlap')
    # carried to the empty wagon, a choice (radius 0.42 × 0.78c) stays inside the playground's area (top = H/2 − 90)
    check(L['wagons'][4][1] + c * .78 * .42 <= Hd / 2 - 90, f'{name}: a choice cannot reach the empty wagon')
    check(c >= 76, f'{name}: choices too small ({c:.0f} pt)'); check(u >= 48, f'{name}: wagons too small ({u:.0f} pt)')
    sl = L['slot']; w4 = L['wagons'][4]
    check(sl[0] < w4[0] < sl[2] and sl[1] < w4[1] + u * .4 < sl[3] and sl[2] - sl[0] >= 76, f'{name}: the empty wagon is not a comfortable place to drop')
    # the star under the dots (after a first finished trip) must stay clear of the load
    check(L['progress'][1] - 26 * L['pscale'] - 11 >= tr[3], f'{name}: the trip star sits on the train')
    dots = (L['progress'][0] - 61 * L['pscale'], L['progress'][1] - 9, L['progress'][0] + 61 * L['pscale'], L['progress'][1] + 9)
    check(inside(dots) and not inter(dots, L['back']) and L['pscale'] >= .6, f'{name}: the progress dots do not fit beside the back button')
print(f'Pattern Railway: {len(RULES)} rules × 40 trips = 200 trains ({len(seen)} different), each follows its rule with one right answer among three different choices '
      f'(answer position spread {positions}); {loops} trains played over 12 trips: wrong choice pauses {WRONG_PAUSE}s (mashing ignored), hint after {HINT} wrong, '
      f'finished train waits {RIGHT_PAUSE}s then leaves, 5 trains → trip done → new trip; all load is approved art; manifest in step ({len(manifest)} files, present: {", ".join(have) or "none"}); '
      f'route + developer-only LEARN entry; offline. Layout in {len(W)} window shapes: choices ≥ {mc:.0f} pt, wagons ≥ {mu:.0f} pt, train above choices, '
      f'nothing under the back button or outside the safe area')
