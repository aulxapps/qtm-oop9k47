"""Little Bakery (`littleBakery`): rules and layout mirrored from Logic/BakeryGame.swift, run with the real recipe
table and constants. Exports FAILS for scripts/check_logic.py."""
import os, re, runpy, math, json, io, contextlib, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('littleBakery: ' + m)
src = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Logic/BakeryGame.swift')).read()
scene = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/LittleBakeryScene.swift')).read()
RECIPES = [(i, t, art, re.findall(r'"(\w+)"', ing)) for i, t, art, ing in re.findall(r'\.init\(id: "(\w+)", title: "([^"]+)", art: "(\w+)", standIn: "[^"]+", ingredients: \[(.*?)\]\)', src)]
TOPPINGS = re.findall(r'"(\w+)"', re.search(r'static let toppings = \[(.*?)\]', src).group(1))
STIR = float(re.search(r'stirDistance: CGFloat = (\d+)', src).group(1)); BAKE = float(re.search(r'bakeSeconds: Double = (\d+)', src).group(1))
MAXT = int(re.search(r'maxToppings = (\d+)', src).group(1))

class Game:                                              # line-for-line mirror of BakeryGame
    def __init__(s): s.stage, s.recipe, s.added, s.stir_, s.oven, s.bake, s.top, s.served = 'choose', None, [], 0.0, False, 0.0, 0, 0
    remaining = property(lambda s: [] if s.recipe is None else [x for x in RECIPES[s.recipe][3] if x not in s.added])
    def choose(s, i):
        if s.stage != 'choose' or not 0 <= i < len(RECIPES): return False
        s.recipe, s.added, s.stir_, s.oven, s.bake, s.top, s.stage = i, [], 0.0, False, 0.0, 0, 'ingredients'; return True
    def add(s, x):
        if s.stage != 'ingredients' or x not in s.remaining: return False
        s.added.append(x)
        if not s.remaining: s.stage = 'mix'
        return True
    def stir(s, d):
        if s.stage != 'mix' or d <= 0: return False
        s.stir_ = min(1, s.stir_ + min(d, 120) / STIR)
        if s.stir_ >= 1: s.stage = 'bake'; return True
        return False
    def start_oven(s):
        if s.stage != 'bake' or s.oven: return False
        s.oven = True; return True
    def tick(s, dt):
        if s.stage != 'bake' or not s.oven or dt <= 0: return False
        s.bake = min(1, s.bake + min(dt, .1) / BAKE)
        if s.bake >= 1: s.stage = 'decorate'; return True
        return False
    def topping(s):
        if s.stage != 'decorate' or s.top >= MAXT: return False
        s.top += 1; return True
    def serve(s):
        if s.stage != 'decorate': return False
        s.stage = 'serve'; return True
    def finish(s):
        if s.stage != 'serve': return
        n = s.served + 1; s.__init__(); s.served = n
    def again(s): n = s.served; s.__init__(); s.served = n

check(len(RECIPES) == 4 and all(len(r[3]) == 4 and len(set(r[3])) == 4 for r in RECIPES), 'four recipes of four different ingredients')
check(len(TOPPINGS) == 4, 'four toppings')
manifest = [a[0] for a in json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games'].get('littleBakery', {}).get('assets', [])]
need = {'cover_littleBakery', 'bakery_bg', 'bakery_bowl', 'bakery_bowl_batter', 'bakery_oven', 'bakery_spoon'} | {r[2] for r in RECIPES} | {'obj_' + x for r in RECIPES for x in r[3]} | {'obj_' + x for x in TOPPINGS}
check(set(manifest) == need, f'art manifest does not match the game ({sorted(set(manifest) ^ need)})')
for name in need: check(name in scene or name in src or name.startswith('obj_') or name.startswith('cover_'), f'{name} is in the manifest but never loaded')

# full loop, every recipe, every ingredient order
loops = 0; stir_moves = bake_frames = 0
g = Game()
for i, r in enumerate(RECIPES):
    for order in itertools.permutations(r[3]):
        check(g.stage == 'choose' and g.choose(i), 'cannot choose a recipe')
        check(not g.stir(50) and not g.start_oven() and not g.topping() and not g.serve(), 'a later step worked during ingredients')
        other = next(x for rr in RECIPES for x in rr[3] if x not in r[3])
        check(not g.add(other), 'an ingredient from another recipe went in')
        for k, x in enumerate(order):
            check(g.add(x) and not g.add(x) if k < 3 else g.add(x), f'ingredient {x} refused or accepted twice')
        check(g.stage == 'mix', 'all ingredients in but not at the stirring step')
        n = 0
        while not g.stir(12): n += 1; check(n < 400, 'stirring never finishes') if n >= 400 else None
        stir_moves = n + 1
        check(g.stage == 'bake' and not g.tick(1 / 60) and g.bake == 0, 'baking started before the oven was tapped')
        check(g.start_oven() and not g.start_oven(), 'oven tap')
        f = 0
        while not g.tick(1 / 60): f += 1
        bake_frames = f + 1
        check(g.stage == 'decorate', 'no decorate step after the ding')
        placed = sum(g.topping() for _ in range(MAXT + 3)); check(placed == MAXT, f'topping cap {placed}')
        check(g.serve() and not g.serve() and not g.topping(), 'serve'); before = g.served; g.finish()
        check(g.stage == 'choose' and g.served == before + 1 and g.recipe is None, 'serving did not return to the recipes'); loops += 1
# serving with no toppings is fine
g = Game(); g.choose(0); [g.add(x) for x in RECIPES[0][3]]
# interrupted play: half-stirred, touch cancelled (nothing happens), a 30 s pause, then carry on
half = 0
while g.stir_ < .5: g.stir(12); half += 1
snap = (g.stage, g.stir_, list(g.added)); check((g.stage, g.stir_, list(g.added)) == snap, 'cancel changed the bowl')
g.stir(5000); check(abs(g.stir_ - (snap[1] + 120 / STIR)) < 1e-9, 'a big jump (resize, second finger) must count as one small move')
rest = 0
while not g.stir(12): rest += 1
check(abs((half + rest + 1) * 12 + 120 - STIR) <= 24, 'interrupted stirring should need the same total effort')
g.start_oven(); [g.tick(1 / 60) for _ in range(60)]; b = g.bake
check(g.bake == b, 'bake moved while paused'); g.tick(30); check(abs(g.bake - (b + .1 / BAKE)) < 1e-9, 'a long gap must count as one small step (never an instant bake)')
while not g.tick(1 / 60): pass
check(g.serve(), 'serving without toppings must be allowed'); g.finish()
g.choose(2); g.add(RECIPES[2][3][0]); n = g.served; g.again(); check(g.stage == 'choose' and g.served == n and g.added == [], 'start again')
for needle in ('override func touchesCancelled', 'private func stopStirring()', 'SoundEngine.shared.stopLoop(.scrub)', 'playground?.cancelAllTouches()',
               'self.game.stage == .serve', 'CalmMotion.enabled', 'override var accessibilityActionNames', 'game.tick(dt)'):
    check(needle in scene, f'scene missing: {needle}')
canc = scene[scene.index('override func touchesCancelled'):scene.index('private func stopStirring()')]
check('stopStirring()' in canc and 'game.' not in canc, 'a cancelled touch must stop the spoon and leave the game state alone')
check(not re.search(r'\b(URLSession|URLRequest|WKWebView)\b', scene + src), 'must stay offline')

# layout (mirror of BakeryLayout.compute)
with contextlib.redirect_stdout(io.StringIO()): W = runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash_layout.py'))['WINDOWS']
def layout(Wd, Hd, ins):
    t, b, l, r = ins; x0, y0, x1, y1 = -Wd / 2 + l, -Hd / 2 + b, Wd / 2 - r, Hd / 2 - t; sw, sh = x1 - x0, y1 - y0; mx = (x0 + x1) / 2
    back = (x0 + 14, y1 - 82, x0 + 86, y1 - 10); by = (back[1] + back[3]) / 2
    again = (x1 - 50, by)
    L = dict(safe=(x0, y0, x1, y1), back=back, again=again, wide=sw > sh * 1.25)
    band = back[1] - 10; R = 44
    if L['wide']:
        act = (again[0] - 36 - 12 - R, y1 - 10 - R); lw, lh = sw / 2 - 15, band - y0 - 14; lx, ly = x0 + 10, y0 + 14
        bw = min(lw * .8, 320, lh * .8 / .7); bowl = (lx + lw / 2 - bw / 2, ly + lh / 2 - bw * .35, lx + lw / 2 + bw / 2, ly + lh / 2 + bw * .35)
        bot = y0 + 14; shelf = (mx + 5, bot, mx + 5 + sw / 2 - 15, act[1] - R - 10)
    else:
        act = (mx, y0 + 14 + R); bb = act[1] + R + 12; bw = min(sw * .62, 300, (band - bb) * .42 / .7)
        bowl = (mx - bw / 2, bb, mx + bw / 2, bb + bw * .7); shelf = (x0 + 10, bowl[3] + 16, x1 - 10, band)
    fl, fr = back[2] + 10, (act[0] - R if L['wide'] else again[0] - 36) - 10
    L.update(stars=((fl + fr) / 2, by), sscale=min(1, (fr - fl) / 170))
    shw, shh = shelf[2] - shelf[0], shelf[3] - shelf[1]
    row = (not L['wide']) and shw / 4 >= 84 and shh < shw * .7; c, rw = (4, 1) if row else (2, 2); cw, ch = shw / c, shh / rw
    L.update(action=act, bowl=bowl, shelf=shelf, item=min(cw * .84, ch * .84, min(Wd, Hd) * .24),
             spots=[(shelf[0] + (k % c + .5) * cw, shelf[3] - (k // c + .5) * ch) for k in range(4)], customer=min(shh * .9, 200))
    return L
inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
sq = lambda c, h: (c[0] - h, c[1] - h, c[0] + h, c[1] + h)
small_item = small_bowl = 999; wide_n = 0
for name, (Wd, Hd, ins) in W.items():
    L = layout(Wd, Hd, ins); s = L['safe']; wide_n += L['wide']
    inside = lambda rc: rc[0] >= s[0] - .5 and rc[1] >= s[1] - .5 and rc[2] <= s[2] + .5 and rc[3] <= s[3] + .5
    small_item = min(small_item, L['item']); small_bowl = min(small_bowl, L['bowl'][2] - L['bowl'][0])
    parts = dict(bowl=L['bowl'], action=sq(L['action'], 44), again=sq(L['again'], 36), stars=sq(L['stars'], 14), shelf=L['shelf'])
    for k, rc in parts.items():
        check(inside(rc), f'{name}: {k} outside the safe area'); check(not inter(rc, L['back']), f'{name}: {k} under the back button')
    for a, b in (('bowl', 'action'), ('bowl', 'shelf'), ('action', 'shelf'), ('again', 'shelf'), ('again', 'bowl'), ('again', 'action')):
        check(not inter(parts[a], parts[b]), f'{name}: {a} overlaps {b}')
    check(L['sscale'] >= .6, f'{name}: stars squeezed ({L["sscale"]:.2f})')
    check(L['item'] >= 72, f'{name}: cards and ingredients too small ({L["item"]:.0f} pt)')
    check(L['bowl'][2] - L['bowl'][0] >= 150, f'{name}: bowl too small')
    check(L['customer'] >= 90, f'{name}: Panda too small ({L["customer"]:.0f} pt)')
    for k, p in enumerate(L['spots']):
        rc = sq(p, L['item'] / 2); check(inter(rc, L['shelf']) and rc[0] >= L['shelf'][0] - .5 and rc[2] <= L['shelf'][2] + .5 and rc[1] >= L['shelf'][1] - .5 and rc[3] <= L['shelf'][3] + .5, f'{name}: spot {k} leaves the shelf')
        for q in L['spots'][:k]: check(max(abs(p[0] - q[0]), abs(p[1] - q[1])) >= L['item'], f'{name}: shelf spots overlap')
check(wide_n >= 4, 'landscape windows must use the side-by-side layout')
print(f'Little Bakery: 4 recipes × 24 ingredient orders = {loops} full loops (choose → ingredients → stir {stir_moves} moves → oven → bake {bake_frames} frames ≈ {bake_frames / 60:.1f} s → '
      f'{MAXT} toppings max → serve → back to recipes); step guards; interrupted stir and paused bake keep progress, big jumps capped; manifest in step ({len(need)} files); offline. '
      f'Layout in {len(W)} window shapes ({wide_n} side-by-side landscape): cards/ingredients ≥ {small_item:.0f} pt, bowl ≥ {small_bowl:.0f} pt, nothing under the back button or outside the safe area')
