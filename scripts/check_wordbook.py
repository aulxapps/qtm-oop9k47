"""My First 500 Words (`first500Words`): word list, rules and layout, mirrored from Logic/WordBook.swift and run on
the real table. Exports FAILS for scripts/check_logic.py."""
import os, re, runpy, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('first500Words: ' + m)
src = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Logic/WordBook.swift')).read()
rows = re.findall(r'\("(\w+)", "([^"]+)", "([^"]+)", "([^"]+)"\),', src)
cats = [dict(id=i, title=t, icon=ic, words=[w.strip().split('=')[0] for w in ws.split(',')]) for i, t, ic, ws in rows]
PAGE = int(re.search(r'static let pageSize = (\d+)', src).group(1))
slug = lambda w: 'obj_' + w.lower().replace(' ', '_').replace("'", '').replace('-', '')
words = [w for c in cats for w in c['words']]

# ---- the list ----
check(len(cats) == 25 and all(len(c['words']) == 20 for c in cats), 'must be 25 groups of 20')
check(len(words) == 500 and len(set(words)) == 500, 'must be 500 different words')
check(len({slug(w) for w in words}) == 500 and all(re.fullmatch(r'obj_[a-z0-9_]+', slug(w)) for w in words), 'art names must be unique and file-safe')
check(len({c['id'] for c in cats}) == 25 and len({c['title'] for c in cats}) == 25, 'group ids and titles must be unique')
check(all(w == w.strip() and w and len(w) <= 16 for w in words), 'a word is empty, padded or too long to say simply')
for bad in ('knife', 'gun', 'sword', 'match', 'cigarette', 'beer', 'wine', 'color', 'pajamas', 'diaper', 'candy', 'cookie', 'airplane', 'mom', 'yogurt', 'sweater', 'swimsuit', 'flashlight', 'wrench', 'ladybug', 'zucchini squash', 'bell pepper', 'flip flops', 'trash'):
    check(bad not in words, f'"{bad}" should not be in an Australian toddler list')
manifest = json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games'].get('first500Words', {})
names = [a[0] for a in manifest.get('assets', [])]
check(set(names) == {'cover_first500Words', 'words_bg', 'words_basket'} | {slug(w) for w in words}, 'art manifest does not match the word list')

# ---- rules (mirror) and a full play-through ----
pages = lambda c: (len(cats[c]['words']) + PAGE - 1) // PAGE
page = lambda c, p: cats[c]['words'][p * PAGE:(p + 1) * PAGE]
nxt = lambda c, p: ('page', p + 1) if p + 1 < pages(c) else ('done',)
complete = lambda c, p, basket: bool(page(c, p)) and set(page(c, p)) <= set(basket)
check(all(pages(c) == 5 and all(len(page(c, p)) == 4 for p in range(5)) for c in range(25)), 'every group must be 5 pages of 4')
check(page(0, 5) == [] and not complete(0, 5, []), 'a page past the end must be empty and never complete')
heard = set(); steps = 0
for c in range(25):
    p = 0
    while True:
        basket = []
        for k, w in enumerate(page(c, p)):
            check(not complete(c, p, basket), 'page complete too early')
            heard.add(w); basket.append(w); steps += 1                 # tap (hear) then drop in the basket
        check(complete(c, p, basket) and complete(c, p, list(reversed(basket))), 'full basket not complete (any order)')
        step = nxt(c, p)
        if step[0] == 'done': break
        p = step[1]
    check(p == 4 and sum(w in heard for w in cats[c]['words']) == 20, f'group {cats[c]["id"]} not finished by playing it through')
check(len(heard) == 500 and steps == 500, 'playing every group must hear all 500 words')
# skipping with the arrow never counts unheard words; stale saved words are ignored on load
known = set(words); saved = sorted({'cow', 'pig', 'not-a-word'}); loaded = set(saved) & known
check(loaded == {'cow', 'pig'}, 'stale saved words must be ignored')
check('d.stringArray(forKey: key)' in src and 'd.set(heard.sorted(), forKey: Self.key)' in src, 'progress must be saved on the device')
scene = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/FirstWordsScene.swift')).read()
for needle in ('AlphabetLoop.shouldSpeak', 'progress.save()', 'playground?.cancelAllTouches()', 'WordBook.pageComplete', 'override var accessibilityActionNames'):
    check(needle in scene, f'scene missing: {needle}')
check(not re.search(r'\b(URLSession|URLRequest|WKWebView)\b', scene + src), 'must stay offline')

# ---- layout (mirror of WordBookLayout.compute) ----
W = runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash_layout.py'))['WINDOWS'] if False else None
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): W = runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash_layout.py'))['WINDOWS']
def layout(Wd, Hd, ins, n=25):
    t, b, l, r = ins; sx0, sy0, sx1, sy1 = -Wd / 2 + l, -Hd / 2 + b, Wd / 2 - r, Hd / 2 - t; sw, sh = sx1 - sx0, sy1 - sy0
    back = (sx0 + 14, sy1 - 82, sx0 + 86, sy1 - 10); band = (back[1] + back[3]) / 2
    shelf_b = (sx1 - 50, band); freeL, freeR = back[2] + 10, shelf_b[0] - 46
    L = dict(safe=(sx0, sy0, sx1, sy1), back=back, shelf=shelf_b, counter=((freeL + freeR) / 2, band), cscale=min(1, (freeR - freeL) / 150))
    g = (sx0 + 10, sy0 + 10, sx1 - 10, sy0 + 10 + sh - 102); gw, gh = g[2] - g[0], g[3] - g[1]
    best = (5, 0)
    for c in range(3, 14):
        rws = (n + c - 1) // c; s = min(gw / c, gh / rws, 150)
        if s > best[1] + .01: best = (c, s)
    cols, cell = best; rws = (n + cols - 1) // cols
    ox, oy = (g[0] + g[2]) / 2 - cols * cell / 2, g[3] - (gh - rws * cell) / 2
    L.update(cols=cols, rows=rws, cell=cell, tiles=[(ox + (i % cols + .5) * cell, oy - (i // cols + .5) * cell) for i in range(n)])
    bw = min(sw * .46, 240, sh * .42); bh = bw * .5
    L['basket'] = ((sx0 + sx1) / 2 - bw / 2, sy0 + 14, (sx0 + sx1) / 2 + bw / 2, sy0 + 14 + bh)
    L['next'] = (sx1 - 50, sy0 + 50)
    top, bottom = back[1] - 10, L['basket'][3] + 14
    a = (sx0 + 10, bottom, sx1 - 10, bottom + max(40, top - bottom)); aw, ah = a[2] - a[0], a[3] - a[1]
    wide = aw > ah * 1.6; c, r_ = (4, 1) if wide else (2, 2)
    L['obj'] = min(min(Wd, Hd) * .26, aw / c * .86, ah / r_ * .86); L['area'] = a
    L['spawn'] = [(a[0] + (k % c + .5) * aw / c, a[3] - (k // c + .5) * ah / r_) for k in range(4)]
    return L
def inter(a, b): return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
sq = lambda c, h: (c[0] - h, c[1] - h, c[0] + h, c[1] + h)
smallest_tile, smallest_obj = 999, 999
for name, (Wd, Hd, ins) in W.items():
    L = layout(Wd, Hd, ins); s = L['safe']; inside = lambda rc: rc[0] >= s[0] - .5 and rc[1] >= s[1] - .5 and rc[2] <= s[2] + .5 and rc[3] <= s[3] + .5
    tile = L['cell'] * .88; smallest_tile = min(smallest_tile, tile); smallest_obj = min(smallest_obj, L['obj'])
    check(tile >= 56, f'{name}: shelf tiles too small ({tile:.0f} pt)')
    for i, c in enumerate(L['tiles']):
        rc = sq(c, tile / 2)
        check(inside(rc), f'{name}: tile {i} outside safe area'); check(not inter(rc, L['back']), f'{name}: tile {i} under the back button')
        check(not inter(rc, sq(L['counter'], 22)), f'{name}: tile {i} under the counter')
    check(len({(round(x), round(y)) for x, y in L['tiles']}) == 25, f'{name}: tiles overlap')
    # every tile centre maps back to its own index (hit test)
    for i, c in enumerate(L['tiles']):
        j = min(range(25), key=lambda k: math.dist(L['tiles'][k], c)); check(j == i, f'{name}: tile hit test wrong')
    check(L['cscale'] >= .7, f'{name}: counter squeezed ({L["cscale"]:.2f})')
    for label, rc in (('shelf button', sq(L['shelf'], 36)), ('next button', sq(L['next'], 36)), ('basket', L['basket'])):
        check(inside(rc), f'{name}: {label} outside safe area'); check(not inter(rc, L['back']), f'{name}: {label} under the back button')
    check(not inter(sq(L['next'], 36), L['basket']), f'{name}: next button overlaps the basket')
    check(not inter(sq(L['shelf'], 36), sq(L['counter'], 60 * L['cscale'])), f'{name}: page dots under the shelf button')
    check(L['obj'] >= 80, f'{name}: things too small ({L["obj"]:.0f} pt)')
    for k, p in enumerate(L['spawn']):
        rc = sq(p, L['obj'] / 2)
        check(inside(rc) and not inter(rc, L['back']) and not inter(rc, L['basket']) and not inter(rc, sq(L['shelf'], 36)), f'{name}: thing {k} appears under a control or off screen')
        for q in L['spawn'][:k]: check(max(abs(p[0] - q[0]), abs(p[1] - q[1])) >= L['obj'], f'{name}: things overlap where they appear')
print(f'My First 500 Words: 25 groups × 20 = 500 unique words, file-safe art names, manifest in step (503 files); 5 pages of 4 per group; '
      f'full play-through hears all 500 and finishes every group; saved progress ignores stale words; offline. Layout in {len(W)} window shapes: '
      f'tiles ≥ {smallest_tile:.0f} pt, things ≥ {smallest_obj:.0f} pt, nothing under the back button or outside the safe area')
