"""Mirror of PoopMachine/Wonderverse/Logic/PrototypeGames.swift (the three developer-only prototypes: Dot-to-Dot,
Finger Maze, Heavy and Light). Reads the picture, maze, weight and round tables from the Swift file itself, mirrors
the rules and layouts line for line, and proves them across the 14 window shapes. Also proves the prototypes stay
out of the approved catalogue and are shown only behind both developer switches. Exports FAILS for check_logic.py."""
import os, re, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamecheck as G

FAILS = []
def check(c, m):
    if not c: FAILS.append('prototypes: ' + m)

src = G.read('PoopMachine/Wonderverse/Logic/PrototypeGames.swift')
pts = lambda s: [(float(a), float(b)) for a, b in re.findall(r'p\(([\d.]+), ([\d.]+)\)', s)]
const = lambda name: float(re.search(rf'static let {name}(?:: \w+)? = ([\d.]+)', src).group(1))

PICTURES = []
for word, body in re.findall(r'DotPicture\("(\w+)", \[(.*?)\](?:,\s*fill: \[.*?\])?\)', src, re.S): PICTURES.append((word, pts(body)))
MAZES = [(toy, home, pts(body)) for toy, home, body in re.findall(r'MazePath\("(\w+)", "(\w+)", \[(.*?)\]\)', src)]
WEIGHTS = {k: int(v) for k, v in re.findall(r'"(\w+)": (\d+)', re.search(r'static let weights: \[String: Int\] = \[(.*?)\]', src, re.S).group(1))}
ROUNDS = re.findall(r'BalanceRound\("(\w+)", "(\w+)"\)', src)

# ---------------- shared canvas ----------------
def canvas(W, H, ins):
    t, b, l, r = ins
    safe = (-W / 2 + l, -H / 2 + b, W / 2 - r, H / 2 - t)               # x0, y0, x1, y1
    sw, sh = safe[2] - safe[0], safe[3] - safe[1]
    back = (safe[0] + 14, safe[3] - 82, safe[0] + 86, safe[3] - 10)
    midx, midy = (safe[0] + safe[2]) / 2, (safe[1] + safe[3]) / 2
    full = min(sw - 32, sh - 32, 640)
    if midx - full / 2 >= back[2] + 12: side, center = full, (midx, midy)
    else:
        top = back[1] - 10; side = min(sw - 32, top - safe[1] - 32, 640); center = (midx, (safe[1] + top) / 2)
    return dict(safe=safe, back=back, side=side, center=center)
def at(c, u): return (c['center'][0] + (u[0] - 0.5) * c['side'], c['center'][1] + (u[1] - 0.5) * c['side'])
dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; l2 = dx * dx + dy * dy; u = 0 if l2 == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return dist(p, (a[0] + dx * u, a[1] + dy * u))
def segs_dist(a, b, c, d):
    return min(seg_dist(a, c, d), seg_dist(b, c, d), seg_dist(c, a, b), seg_dist(d, a, b))

check(len(PICTURES) == 6 and [len(d) for _, d in PICTURES] == sorted(len(d) for _, d in PICTURES), 'six dot pictures, easiest (fewest dots) first')
check(len(MAZES) == 5 and len(ROUNDS) == 10, 'five mazes and ten weighing rounds')
for needle in ('let full = min(c.safe.width - 32, c.safe.height - 32, 640)', 'L.dotRadius = min(28, max(18, L.canvas.side * 0.045))', 'L.hitRadius = max(34, L.dotRadius * 1.7)',
               'L.corridor = min(52, max(30, L.canvas.side * 0.075))', 'L.arm = s * 0.34', 'L.hang = s * 0.16', 'L.itemSize = min(max(s * 0.22, 64), 130)', 'L.pivot = CGPoint(x: c.x, y: c.y + s * 0.16)',
               'y: c.y - s * 0.38)'):
    check(needle in src, f'layout formula changed without its mirror: {needle}')

# ---------------- Dot-to-Dot ----------------
class Dots:
    per, pause, hint = int(const('picturesPerSet')), const('celebratePause'), const('hintAfter')
    def __init__(s): s.index = 0; s.next = 0; s.fin = None; s.last = 0; s.sets = 0
    pic = property(lambda s: PICTURES[s.index % len(PICTURES)])
    def touch(s, k, t):
        if s.fin is not None or k is None: return 'none'
        if k != s.next: return 'notYet' if k > s.next else 'none'
        s.next += 1; s.last = t
        if s.next == len(s.pic[1]): s.fin = t; return 'finished'
        return 'joined'
    def advance(s, t):
        if s.fin is None or t - s.fin < s.pause: return 'wait'
        s.index += 1; s.next = 0; s.fin = None; s.last = t
        if s.index % s.per == 0: s.sets += 1; return 'setDone'
        return 'next'
def dot_layout(W, H, ins):
    c = canvas(W, H, ins); r = min(28, max(18, c['side'] * 0.045)); return c, r, max(34, r * 1.7)
def dot_at(c, hit, pic, q):
    ds = [(i, dist(at(c, u), q)) for i, u in enumerate(pic[1])]; i, d = min(ds, key=lambda x: x[1]); return i if d <= hit else None

g = Dots(); t = 0.0; c, r, hit = dot_layout(402, 874, (62, 34, 0, 0))
for n in range(13):
    pic = g.pic; dots = [at(c, u) for u in pic[1]]
    check(g.touch(dot_at(c, hit, pic, dots[-1]), t) == ('notYet' if len(dots) > 1 else 'joined'), 'a later dot first is a gentle "not yet"')
    for k, q in enumerate(dots):
        t += 0.5; res = g.touch(dot_at(c, hit, pic, q), t)
        check(res == ('finished' if k == len(dots) - 1 else 'joined'), f'{pic[0]}: dot {k} joins in order ({res})')
        if k == 0: check(g.touch(dot_at(c, hit, pic, q), t) == 'none', 'touching a joined dot again is ignored')
    check(g.advance(t + Dots.pause - 0.01) == 'wait', 'the finished picture is enjoyed before the next')
    t += Dots.pause + 0.001; res = g.advance(t); check(res == ('setDone' if (n + 1) % Dots.per == 0 else 'next'), f'advance after picture {n} ({res})')
check(g.sets == 2, 'two sets of six after twelve pictures')

# ---------------- Finger Maze ----------------
def length(p): return sum(dist(a, b) for a, b in zip(p, p[1:]))
def point_at(s, p):
    left = max(0, s)
    for a, b in zip(p, p[1:]):
        l = dist(a, b)
        if left <= l and l > 0: u = left / l; return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        left -= l
    return p[-1]
def nearest(q, p, lo, hi):
    best = (lo, float('inf')); cum = 0
    for a, b in zip(p, p[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; l2 = dx * dx + dy * dy; l = math.sqrt(l2)
        u = min(1, max(0, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / l2)) if l2 > 0 else 0
        s = min(hi, max(lo, cum + u * l)); cc = point_at(s, p); gap = dist(q, cc)
        if gap < best[1]: best = (s, gap)
        cum += l
    return best
class Maze:
    per, pause, step, back = int(const('mazesPerSet')), const('celebratePause'), const('stepFactor'), const('backFactor')
    def __init__(s): s.index = 0; s.progress = 0; s.fin = None; s.sets = 0
    def drag(s, q, p, corr, t):
        if s.fin is not None: return 'none'
        total = length(p); sv, gap = nearest(q, p, max(0, s.progress - corr * s.back), min(total, s.progress + corr * s.step))
        if gap > corr: return 'waiting'
        s.progress = sv
        if s.progress >= total - corr * 0.5: s.progress = total; s.fin = t; return 'home'
        return 'moved'
    def advance(s, t):
        if s.fin is None or t - s.fin < s.pause: return 'wait'
        s.index += 1; s.progress = 0; s.fin = None
        if s.index % s.per == 0: s.sets += 1; return 'setDone'
        return 'next'
def maze_layout(W, H, ins):
    c = canvas(W, H, ins); corr = min(52, max(30, c['side'] * 0.075)); return c, corr, corr * 2.4

m = Maze(); t = 0.0; c, corr, _ = maze_layout(390, 844, (59, 34, 0, 0))
for n, (toy, home, up) in enumerate(MAZES * 2):
    pp = [at(c, u) for u in up]; total = length(pp)
    check(m.drag(pp[-1], pp, corr, t) == 'waiting', f'{toy}: jumping straight to the home does nothing')
    off = (pp[0][0] + corr * 3, pp[0][1] + corr * 3) if seg_dist((pp[0][0] + corr * 3, pp[0][1] + corr * 3), pp[0], pp[1]) > corr else (pp[0][0], pp[0][1] - corr * 3)
    check(m.drag(off, pp, corr, t) == 'waiting', f'{toy}: a finger off the path leaves the toy waiting')
    s, res = 0.0, 'moved'
    while res == 'moved':
        s += corr * 0.8; t += 0.03; res = m.drag(point_at(s, pp), pp, corr, t)
    check(res == 'home', f'{toy}: following the path brings it home ({res})')
    check(m.advance(t + Maze.pause - 0.01) == 'wait', 'the toy is enjoyed at home before the next maze')
    t += Maze.pause + 0.001; res = m.advance(t); check(res == ('setDone' if (n + 1) % Maze.per == 0 else 'next'), f'advance after maze {n}')
check(m.sets == 2, 'two sets of five after ten mazes')

# ---------------- Heavy and Light ----------------
class Bal:
    per, wrongp, rightp, hintw = int(const('roundsPerSet')), const('wrongPause'), const('correctPause'), int(const('hintAfterWrong'))
    k, mx = const('tiltPerUnit'), const('maxTilt')
    def __init__(s): s.index = 0; s.left = s.right = None; s.wrongs = 0; s.solved = None; s.block = 0; s.sets = 0
    rnd = property(lambda s: ROUNDS[s.index % len(ROUNDS)])
    heavy = property(lambda s: s.rnd[0] if WEIGHTS[s.rnd[0]] > WEIGHTS[s.rnd[1]] else s.rnd[1])
    def tilt(s):
        d = (WEIGHTS.get(s.right, 0) if s.right else 0) - (WEIGHTS.get(s.left, 0) if s.left else 0); return min(s.mx, max(-s.mx, d * s.k))
    def place(s, w, left):
        if s.solved is not None or w not in s.rnd or w in (s.left, s.right): return False
        if left:
            if s.left is not None: return False
            s.left = w
        else:
            if s.right is not None: return False
            s.right = w
        return True
    def choose(s, w, t):
        if s.left is None or s.right is None or s.solved is not None or t < s.block or w not in s.rnd: return 'ignored'
        if w == s.heavy: s.solved = t; return 'correct'
        s.wrongs += 1; s.block = t + s.wrongp; return 'hint' if s.wrongs >= s.hintw else 'try'
    def advance(s, t):
        if s.solved is None or t - s.solved < s.rightp: return 'wait'
        s.index += 1; s.left = s.right = None; s.wrongs = 0; s.solved = None; s.block = 0
        if s.index % s.per == 0: s.sets += 1; return 'setDone'
        return 'next'

for a, b in ROUNDS: check(a in WEIGHTS and b in WEIGHTS and abs(WEIGHTS[a] - WEIGHTS[b]) >= 2, f'{a}/{b}: the heavy one must be clear (weights differ by 2 or more)')
check(len({(min(a, b), max(a, b)) for a, b in ROUNDS}) == len(ROUNDS), 'no weighing pair repeats')
check(sum(WEIGHTS[a] > WEIGHTS[b] for a, b in ROUNDS) not in (0, len(ROUNDS)), 'the heavy thing is not always on the same side of the tray')
g = Bal(); t = 0.0
for n in range(10):
    a, b = g.rnd; light = b if g.heavy == a else a
    check(g.choose(a, t) == 'ignored', 'no answer before both things are on the scale')
    check(g.place(a, True) and not g.place(b, True) and not g.place(a, False), 'one thing per pan, each thing once')
    check(g.tilt() < 0, 'one thing on an empty scale tips it to that side')
    check(g.place(b, False), 'second thing on the other pan')
    check((g.tilt() > 0) == (g.heavy == b) and abs(g.tilt()) >= 0.1, 'the heavy side goes down, clearly')
    check(g.choose(light, t) == 'try' and g.choose(g.heavy, t + 0.1) == 'ignored', 'a wrong tap is gentle and briefly paused')
    t += Bal.wrongp + 0.001; check(g.choose(light, t) == 'hint', 'the heavy one is shown after two wrong taps')
    t += Bal.wrongp + 0.001; check(g.choose(g.heavy, t) == 'correct', 'tapping the heavy one solves the round')
    check(g.advance(t + Bal.rightp - 0.01) == 'wait', 'the answer is enjoyed before the next round')
    t += Bal.rightp + 0.001; res = g.advance(t); check(res == ('setDone' if (n + 1) % Bal.per == 0 else 'next'), f'advance after round {n}')
check(g.sets == 2, 'two sets of five after ten rounds')

def bal_layout(W, H, ins):
    c = canvas(W, H, ins); s, (cx, cy) = c['side'], c['center']
    return dict(c=c, arm=s * 0.34, hang=s * 0.16, panw=s * 0.30, item=min(max(s * 0.22, 64), 130), pivot=(cx, cy + s * 0.16), tray=[(cx - s * 0.24, cy - s * 0.38), (cx + s * 0.24, cy - s * 0.38)])
def pan(L, side, tilt): return (L['pivot'][0] + side * L['arm'] * math.cos(tilt), L['pivot'][1] - side * L['arm'] * math.sin(tilt) - L['hang'])

# ---------------- layouts across the 14 windows ----------------
inside = lambda q, s, m=0: s[0] + m <= q[0] <= s[2] - m and s[1] + m <= q[1] <= s[3] - m
under_back = lambda q, rad, bk: bk[0] - rad < q[0] < bk[2] + rad and bk[1] - rad < q[1] < bk[3] + rad
facts = {}
for wname, (W, H, ins) in G.windows().items():
    c, r, hit = dot_layout(W, H, ins)
    check(c['side'] >= 240, f'{wname}: play area too small ({c["side"]:.0f})')
    for word, up in PICTURES:
        q = [at(c, u) for u in up]
        check(all(inside(x, c['safe'], hit) and not under_back(x, hit, c['back']) for x in q), f'{wname}: {word} dot targets must sit inside the safe area and clear of the back button')
        check(min(dist(a, b) for i, a in enumerate(q) for b in q[i + 1:]) >= 2 * hit + 4, f'{wname}: {word} dot targets overlap')
    check(hit >= 34, f'{wname}: dot targets must be at least 68 pt across')
    c, corr, toy = maze_layout(W, H, ins)
    for toyw, home, up in MAZES:
        pp = [at(c, u) for u in up]
        check(all(inside(x, c['safe'], corr) and not under_back(x, corr, c['back']) for x in pp), f'{wname}: {toyw} path must stay inside the safe area and clear of the back button')
        segs = list(zip(pp, pp[1:])); gaps = [segs_dist(*segs[i], *segs[j]) for i in range(len(segs)) for j in range(i + 2, len(segs))]
        check(not gaps or min(gaps) >= 2 * corr + 8, f'{wname}: {toyw} path runs too close to itself ({min(gaps):.0f} < {2 * corr + 8:.0f})')
    check(corr >= 30, f'{wname}: the path must be at least 60 pt wide')
    L = bal_layout(W, H, ins); s = L['c']['safe']; mx = Bal.mx
    for side in (-1, 1):
        for tl in (-mx, 0, mx):
            q = pan(L, side, tl); check(inside((q[0] - L['panw'] / 2, q[1] - L['item'] * 0.1), s) and inside((q[0] + L['panw'] / 2, q[1] + L['item']), s), f'{wname}: a pan or its load leaves the safe area')
            check(not under_back((q[0], q[1] + L['item'] * 0.5), L['item'] / 2, L['c']['back']), f'{wname}: a pan sits under the back button')
        low = pan(L, side, mx * side)
        check(low[1] - 10 > max(y for _, y in L['tray']) + L['item'] / 2, f'{wname}: a low pan hits the tray')
    check(all(inside(q, s, L['item'] / 2) for q in L['tray']), f'{wname}: tray things leave the safe area')
    check(dist(*L['tray']) >= L['item'] + 20, f'{wname}: the two tray things overlap')
    check(L['item'] >= 64, f'{wname}: things on the scale must be at least 64 pt')
    facts[wname] = (round(c['side']), round(hit), round(corr), round(L['item']))

# ---------------- kept out of the approved catalogue ----------------
cat, host, lib, proto = (G.read(f) for f in ('PoopMachine/Wonderverse/GameCatalog.swift', 'PoopMachine/Wonderverse/Library/GamePlayerView.swift',
                                              'PoopMachine/Wonderverse/Library/LibraryView.swift', 'PoopMachine/Wonderverse/Prototypes/PrototypeCatalog.swift'))
check('static var showsPrototypes: Bool { GameCatalog.showsInDevelopment && UserDefaults.standard.bool(forKey: "devPrototypes") }' in proto, 'prototypes need both developer switches')
check('guard showsPrototypes else { return [] }' in proto, 'no prototype tiles without the switches')
check('kind: .prototype(' not in cat and ('case .prototype: return false' in cat or 'var isFree: Bool { false }' in cat), 'prototypes are not in the approved catalogue and never child-visible')
check('if case .prototype = e.kind { return false }' in cat, 'isChildVisible refuses prototypes')
check(len(re.findall(r'kind: \.premium\(', cat)) == 63, 'the approved catalogue still has exactly 63 premium games')
check('case .prototype(let game):' in host and 'PrototypeGameHost(game: game, paused: paused)' in host, 'prototype route')
check('PrototypeCatalog.entries(for: world)' in lib, 'prototype tiles in the library (switches only)')
for scene in ('DotToDotScene', 'FingerMazeScene', 'BalanceScene'): check(f'final class {scene}: PlaygroundScene' in G.read('PoopMachine/Wonderverse/Prototypes/PrototypeScenes.swift'), f'{scene} missing')
check(not re.search(r'\b(URLSession|URLRequest|WKWebView)\b', src + proto + G.read('PoopMachine/Wonderverse/Prototypes/PrototypeScenes.swift')), 'prototypes must stay offline')

line = (f'Prototypes (developer-only): Dot-to-Dot {len(PICTURES)} pictures, Finger Maze {len(MAZES)} mazes, Heavy and Light {len(ROUNDS)} rounds; rules played through twice; '
        f'layouts proved on {len(facts)} windows (play area {min(v[0] for v in facts.values())}–{max(v[0] for v in facts.values())} pt, dot targets ≥ {min(v[1] for v in facts.values()) * 2} pt, '
        f'path ≥ {min(v[2] for v in facts.values()) * 2} pt wide, scale things ≥ {min(v[3] for v in facts.values())} pt); kept out of the 63-game catalogue')
if __name__ == '__main__':
    print(line); [print(' -', f) for f in FAILS]; sys.exit(1 if FAILS else 0)
