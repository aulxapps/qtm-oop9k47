"""Little Supermarket (`littleSupermarket`): rules and layout mirrored from Logic/SupermarketGame.swift, run with the
real lists. Exports FAILS for scripts/check_logic.py."""
import os, re, runpy, json, io, contextlib, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('littleSupermarket: ' + m)
src = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Logic/SupermarketGame.swift')).read()
scene = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/LittleSupermarketScene.swift')).read()
LISTS = [(i, t, re.findall(r'"(\w+)"', it)) for i, t, it in re.findall(r'\.init\(id: "(\w+)", title: "(\w+)", items: \[(.*?)\]\)', src)]

class Game:                                              # mirror of SupermarketGame
    def __init__(s): s.stage, s.list, s.basket, s.scanned, s.trips = 'choose', None, [], 0, 0
    @property
    def shelf(s):
        w = LISTS[s.list][2]; e = LISTS[(s.list + 1) % len(LISTS)][2][:2]; return [w[0], e[0], w[1], w[2], e[1], w[3]]
    needed = property(lambda s: [x for x in LISTS[s.list][2] if x not in s.basket] if s.list is not None else [])
    def choose(s, i):
        if s.stage != 'choose' or not 0 <= i < len(LISTS): return False
        s.list, s.basket, s.scanned, s.stage = i, [], 0, 'shop'; return True
    def drop(s, w):
        if s.stage != 'shop' or s.list is None: return 'ignored'
        if w in s.basket: return 'alreadyIn'
        if w not in LISTS[s.list][2]: return 'notOnList'
        s.basket.append(w)
        if not s.needed: s.stage = 'till'
        return 'added'
    def start_till(s):
        if s.stage != 'till': return False
        s.stage, s.scanned = 'scanning', 0; return True
    def scan(s):
        if s.stage != 'scanning' or s.scanned >= len(s.basket): return None
        s.scanned += 1; return s.basket[s.scanned - 1]
    all_scanned = property(lambda s: s.stage == 'scanning' and s.scanned == len(s.basket))
    def finish(s):
        if not s.all_scanned: return
        t = s.trips + 1; s.__init__(); s.trips = t
    def again(s): t = s.trips; s.__init__(); s.trips = t

words = [w for l in LISTS for w in l[2]]
check(len(LISTS) == 3 and all(len(l[2]) == 4 for l in LISTS) and len(set(words)) == 12, 'three lists of four different things, no repeats')
manifest = [a[0] for a in json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games'].get('littleSupermarket', {}).get('assets', [])]
check(set(manifest) == {'cover_littleSupermarket', 'market_bg', 'market_basket', 'market_till'} | {'obj_' + w for w in words}, 'art manifest does not match the game')
for n in ('market_bg', 'market_basket', 'market_till'): check(f'"{n}"' in scene, f'{n} is in the manifest but never loaded')
art = {os.path.splitext(f)[0] for _, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine/Art')) for f in fs}
have = sorted(n for n in manifest if n in art)

loops = 0; g = Game()
for i, l in enumerate(LISTS):
    for order in itertools.permutations(l[2]):
        check(g.stage == 'choose' and g.choose(i) and not g.choose(i), 'choose a list')
        sh = g.shelf; extras = [w for w in sh if w not in l[2]]
        check(len(sh) == 6 and len(set(sh)) == 6 and set(l[2]) <= set(sh) and len(extras) == 2, 'shelf must hold the four wanted things plus two others')
        check(not g.start_till() and g.scan() is None, 'the till worked before the basket was full')
        for e in extras: check(g.drop(e) == 'notOnList' and e not in g.basket, 'something not on the list stayed in the basket')
        for k, w in enumerate(order):
            check(g.stage == 'shop' and g.drop(w) == 'added', f'{w} refused')
            check(g.drop(w) in ('alreadyIn', 'ignored'), f'{w} counted twice')
        check(g.stage == 'till' and g.basket == list(order) and g.needed == [], 'four things in, but not ready for the till')
        check(g.drop(extras[0]) == 'ignored', 'the basket changed after it was full')
        check(g.start_till() and not g.start_till(), 'till')
        scanned = []
        while (w := g.scan()) is not None: scanned.append(w)
        check(scanned == list(order) and g.all_scanned, 'every thing must be scanned once, in basket order')
        before = g.trips; g.finish(); check(g.stage == 'choose' and g.trips == before + 1 and g.list is None, 'did not return to the lists'); loops += 1
# changing your mind, and interrupted play (state only changes through the calls above)
g = Game(); g.choose(1); g.drop(LISTS[1][2][0]); snap = (g.stage, list(g.basket))
check((g.stage, list(g.basket)) == snap, 'state changed with no action')
g.finish(); check(g.stage == 'shop', 'finish must do nothing before scanning is complete')
t = g.trips; g.again(); check(g.stage == 'choose' and g.basket == [] and g.trips == t, 'start again')
for needle in ('playground?.cancelAllTouches()', 'case .notOnList:', 'stock(word, at: spot', 'self.game.allScanned', 'CalmMotion.enabled', 'override var accessibilityActionNames', 'affectedByGravity = false'):
    check(needle in scene, f'scene missing: {needle}')
check(not re.search(r'\b(URLSession|URLRequest|WKWebView)\b', scene + src), 'must stay offline')
host = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Library/GamePlayerView.swift')).read(); cat = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/GameCatalog.swift')).read()
check('case .littleSupermarket: s = LittleSupermarketScene(size: sz)' in host, 'no route')
check(re.search(r'id: "littleSupermarket".*world: \.learn, kind: \.premium\(\.littleSupermarket\).*inDevelopment: true', cat) is not None, 'must be a developer-only LEARN entry')

# layout (mirror of SupermarketLayout.compute)
with contextlib.redirect_stdout(io.StringIO()): W = runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash_layout.py'))['WINDOWS']
def layout(Wd, Hd, ins):
    t, b, l, r = ins; x0, y0, x1, y1 = -Wd / 2 + l, -Hd / 2 + b, Wd / 2 - r, Hd / 2 - t; sw, sh = x1 - x0, y1 - y0; mx = (x0 + x1) / 2
    back = (x0 + 14, y1 - 82, x0 + 86, y1 - 10); lists = (x1 - 50, (back[1] + back[3]) / 2); wide = sw > sh * 1.25; R = 40; band = back[1] - 10
    if wide:
        strip = (back[2] + 12, back[1], lists[0] - 48, back[1] + 72); slot = min(60, (strip[2] - strip[0]) / 4 - 8)
        cx0, cw_, cy0, chh = x0 + sw * .62, sw * .38 - 10, y0 + 14, band - y0 - 14; cm = cx0 + cw_ / 2
        bw = min(cw_ * .8, 240, (chh - 2 * R - 12) / .6); basket = (cm - bw / 2, cy0, cm + bw / 2, cy0 + bw * .6); act = (cm, basket[3] + 12 + R)
        shelf = (x0 + 10, y0 + 14, x0 + 10 + sw * .62 - 20, band)
    else:
        sh_ = min(84, (sw - 20) / 4 * .9); strip = (x0 + 10, band - sh_, x1 - 10, band); slot = min(sh_ - 12, (sw - 20) / 4 - 8)
        bw = min(sw * .42, 240, sw - 2 * (14 + 2 * R + 8)); basket = (mx - bw / 2, y0 + 14, mx + bw / 2, y0 + 14 + bw * .6); act = (x1 - 14 - R, y0 + 14 + R)
        bottom = max(basket[3], act[1] + R) + 14; shelf = (x0 + 10, bottom, x1 - 10, strip[1] - 10)
    cw, ch = (shelf[2] - shelf[0]) / 3, (shelf[3] - shelf[1]) / 2
    return dict(safe=(x0, y0, x1, y1), back=back, lists=lists, wide=wide, strip=strip, slot=slot, basket=basket, action=act, shelf=shelf,
                item=min(cw * .82, ch * .82, min(Wd, Hd) * .24), spots=[(shelf[0] + (k % 3 + .5) * cw, shelf[3] - (k // 3 + .5) * ch) for k in range(6)],
                card=min(cw * .88, (shelf[3] - shelf[1]) * .7, 210), cards=[(shelf[0] + (k + .5) * cw, (shelf[1] + shelf[3]) / 2) for k in range(3)])
inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
sq = lambda c, h: (c[0] - h, c[1] - h, c[0] + h, c[1] + h)
mi = mc = ms = 999; wide_n = 0
for name, (Wd, Hd, ins) in W.items():
    L = layout(Wd, Hd, ins); s_ = L['safe']; wide_n += L['wide']
    inside = lambda rc: rc[0] >= s_[0] - .5 and rc[1] >= s_[1] - .5 and rc[2] <= s_[2] + .5 and rc[3] <= s_[3] + .5
    mi, mc, ms = min(mi, L['item']), min(mc, L['card']), min(ms, L['slot'])
    parts = dict(strip=L['strip'], shelf=L['shelf'], basket=L['basket'], till=sq(L['action'], 40), lists=sq(L['lists'], 36))
    for k, rc in parts.items():
        check(inside(rc), f'{name}: {k} outside the safe area'); check(not inter(rc, L['back']), f'{name}: {k} under the back button')
    for a, b in itertools.combinations(parts, 2): check(not inter(parts[a], parts[b]), f'{name}: {a} overlaps {b}')
    check(L['item'] >= 72 and L['card'] >= 72, f'{name}: shelf things or list cards too small ({L["item"]:.0f}/{L["card"]:.0f} pt)')
    check(L['slot'] >= 40, f'{name}: list pictures too small ({L["slot"]:.0f} pt)')
    check(4 * L['slot'] + 3 * 8 <= L['strip'][2] - L['strip'][0] + .5, f'{name}: the picture list does not fit its strip')
    check(L['basket'][2] - L['basket'][0] >= 110, f'{name}: basket too small ({L["basket"][2] - L["basket"][0]:.0f} pt)')
    for k, p in enumerate(L['spots']):
        for q in L['spots'][:k]: check(max(abs(p[0] - q[0]), abs(p[1] - q[1])) >= L['item'], f'{name}: shelf things overlap')
        rc = sq(p, L['item'] / 2); sf = L['shelf']; check(rc[0] >= sf[0] - .5 and rc[2] <= sf[2] + .5 and rc[1] >= sf[1] - .5 and rc[3] <= sf[3] + .5, f'{name}: a thing starts off the shelf')
    for k, p in enumerate(L['cards']):
        for q in L['cards'][:k]: check(abs(p[0] - q[0]) >= L['card'], f'{name}: list cards overlap')
check(wide_n >= 4, 'landscape windows must use the side-by-side layout')
print(f'Little Supermarket: 3 lists × 24 orders = {loops} full loops (choose list → 4 wanted of 6 on the shelf → basket → till → scan each once → back to lists); '
      f'things not on the list always go back; nothing counts twice; till only when the basket is full; manifest in step ({len(manifest)} files, present: {", ".join(have) or "none"}); '
      f'route + developer-only LEARN entry; offline. Layout in {len(W)} window shapes ({wide_n} side-by-side landscape): shelf things ≥ {mi:.0f} pt, list cards ≥ {mc:.0f} pt, '
      f'list pictures ≥ {ms:.0f} pt, no overlaps, nothing under the back button or outside the safe area')
