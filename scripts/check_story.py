"""Living Storybooks (`livingStorybooks`): story table, page rules, navigation and layout mirrored from
Logic/StoryBook.swift and run on the real first story. Exports FAILS for scripts/check_logic.py."""
import os, re, runpy, json, io, contextlib, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('livingStorybooks: ' + m)
src = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Logic/StoryBook.swift')).read()
scene = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Games/LivingStorybooksScene.swift')).read()
actors = {v: (w, slot) for v, w, slot in re.findall(r'static let (\w+) = Actor\("(\w+)", \.(\w+),', src)}
title, bg = re.search(r'Story\(id: "\w+", title: "([^"]+)", background: "(\w+)"', src).groups()
PAGES = []
for text, cast, goal, hint in re.findall(r'Page\(text: "([^"]+)", cast: \[(.*?)\], goal: \.(.*?), hint: "([^"]*)"\)', src):
    g = re.match(r'(\w+)(?:\("(\w+)"(?:, to: "(\w+)")?\))?', goal).groups()
    PAGES.append(dict(text=text, cast=[actors[c.strip()][0] for c in cast.split(',')], goal=(g[0],) + tuple(x for x in g[1:] if x), hint=hint))
PATIENCE = float(re.search(r'patience: Double = (\d+)', src).group(1)); HINT = float(re.search(r'hintAfter: Double = (\d+)', src).group(1))

class State:                                             # mirror of StoryState
    def __init__(s): s.page, s.done, s.hinted, s.waited = 0, [p['goal'][0] == 'theEnd' for p in PAGES], False, 0.0
    goal = property(lambda s: PAGES[s.page]['goal']); last = property(lambda s: s.page == len(PAGES) - 1)
    can_advance = property(lambda s: not s.last and (s.done[s.page] or s.waited >= PATIENCE))
    def _c(s, met):
        if not met or s.done[s.page]: return False
        s.done[s.page] = True; return True
    def tapped(s, w): return s._c(s.goal == ('tap', w))
    def brought(s, w): return s._c(s.goal == ('bring', w))
    def fed(s, f, e): return s._c(s.goal == ('feed', f, e))
    def wait(s, dt):
        if dt <= 0 or s.done[s.page]: return False
        s.waited += min(dt, .1)
        if not s.hinted and s.waited >= HINT: s.hinted = True; return True
        return False
    def next(s):
        if not s.can_advance: return False
        s.page += 1; s.hinted = False; s.waited = 0; return True
    def previous(s):
        if s.page == 0: return False
        s.page -= 1; s.hinted = False; s.waited = 0; return True

# ---- the story itself ----
check(len(PAGES) == 6 and PAGES[-1]['goal'] == ('theEnd',) and all(p['goal'][0] != 'theEnd' for p in PAGES[:-1]), 'six pages, only the last has no action')
art = {os.path.splitext(f)[0] for _, _, fs in os.walk(os.path.join(ROOT, 'PoopMachine/Art')) for f in fs}
used = {w for p in PAGES for w in p['cast']}
check(all('obj_' + w in art for w in used) and bg in art, f'the first story must use only artwork already in the app ({sorted(used)}, {bg})')
for n, p in enumerate(PAGES):
    check(all(w in p['cast'] for w in p['goal'][1:]), f'page {n + 1}: the action needs a character that is not on the page')
    check(len(p['text']) <= 90 and len(p['text'].split()) <= 16, f'page {n + 1}: too many words for a toddler page')
    check(bool(p['hint']) == (p['goal'][0] != 'theEnd'), f'page {n + 1}: hint')
    check(len(p['cast']) <= 3, f'page {n + 1}: too many characters')
kinds = [p['goal'][0] for p in PAGES]
check({'tap', 'bring', 'feed'} <= set(kinds), 'the story should use tapping, carrying and feeding')
manifest = [a[0] for a in json.load(open(os.path.join(ROOT, 'art/manifest.json')))['games'].get('livingStorybooks', {}).get('assets', [])]
check(set(manifest) == {'cover_livingStorybooks', bg} | {'obj_' + w for w in used}, 'art manifest does not match the story')

# ---- the first story loop, played as a child would ----
def act(s):
    g = s.goal
    return {'tap': lambda: s.tapped(g[1]), 'bring': lambda: s.brought(g[1]), 'feed': lambda: s.fed(g[1], g[2])}[g[0]]()
s = State(); trail = []
while not s.last:
    check(not s.can_advance and not s.next(), f'page {s.page + 1}: next arrow before the action')
    check(not s.tapped('nobody') and not s.brought('ant') and not s.fed('ant', 'apple'), f'page {s.page + 1}: a wrong action turned the page')
    check(act(s) and not act(s), f'page {s.page + 1}: the action must count exactly once'); trail.append(s.goal[0])
    check(s.can_advance and s.next(), f'page {s.page + 1}: could not turn the page')
check(s.page == 5 and not s.next() and trail == kinds[:-1], 'did not reach The End by doing each page')
check(s.previous() and s.page == 4 and s.done[4] and s.can_advance and s.next(), 'going back and forward keeps finished pages finished')
# hint once, then the arrow arrives by itself; paused time does not count; a long gap is one small step
s = State(); hints = 0; t = 0.0
while not s.can_advance: hints += s.wait(1 / 60); t += 1 / 60; check(t < 60, 'patience never ends') if t >= 60 else None
check(hints == 1 and abs(t - PATIENCE) < .1, f'hint once and arrow after {PATIENCE:.0f} s (got {hints} hints, {t:.1f} s)')
s = State(); s.wait(600); check(abs(s.waited - .1) < 1e-9, 'a long gap (background) must count as one small step')
s = State(); check(not s.previous(), 'no page before the first')

# ---- scene wiring, return navigation, interruptions, offline ----
for needle in ('playground.cancelAllTouches()', 'override func playgroundFed', 'override func playgroundDropped', 'state.tapped(o.word)', 'L.caption.contains(p)',
               'StoryProgress.recordFinished', 'state.restart()', 'override var accessibilityActionNames', 'CalmMotion.enabled', 'SKPhysicsBody(edgeLoopFrom:'):
    check(needle in scene, f'scene missing: {needle}')
check(not re.search(r'\b(URLSession|URLRequest|WKWebView)\b', scene + src), 'must stay offline')
host = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/Library/GamePlayerView.swift')).read()
cat = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/GameCatalog.swift')).read()
check('case .livingStorybooks: s = LivingStorybooksScene(size: sz)' in host, 'no route')
check(re.search(r'id: "livingStorybooks".*world: \.learn, kind: \.premium\(\.livingStorybooks\).*inDevelopment: true', cat) is not None, 'must be a developer-only LEARN entry')
nav = open(os.path.join(ROOT, 'PoopMachine/Wonderverse/AppNav.swift')).read()
check('lastWorld = e.world' in nav and 'screen = .library(lastWorld)' in nav, 'leaving a game must return to its own library')

# ---- layout (mirror of StoryLayout.compute) ----
with contextlib.redirect_stdout(io.StringIO()): W = runpy.run_path(os.path.join(ROOT, 'scripts/check_carwash_layout.py'))['WINDOWS']
def font(text, width, height):
    f = 34
    while f > 20:
        per = max(1, math.floor(width / (f * .56))); lines = math.ceil(len(text) / per) + .4
        if lines * f * 1.25 <= height: break
        f -= 1
    return f
longest = max((p['text'] for p in PAGES), key=len)
def layout(Wd, Hd, ins):
    t, b, l, r = ins; x0, y0, x1, y1 = -Wd / 2 + l, -Hd / 2 + b, Wd / 2 - r, Hd / 2 - t; sw, sh = x1 - x0, y1 - y0
    back = (x0 + 14, y1 - 82, x0 + 86, y1 - 10); wide = sw > sh * 1.25; R = 40
    prev, nxt = (x0 + 14 + R, y0 + 14 + R), (x1 - 14 - R, y0 + 14 + R)
    if wide:
        cap = (back[2] + 12, back[1] - 10, x1 - 12, back[1] - 10 + 82)
        stage = (x0 + 2 * R + 26, y0 + 12, x1 - 2 * R - 26, cap[1] - 10)
    else:
        ch = min(max(sh * .17, 96), 160); cap = (x0 + 10, back[1] - 8 - ch, x1 - 10, back[1] - 8)
        stage = (x0 + 6, y0 + 14 + 2 * R + 12, x1 - 6, cap[1] - 10)
    stw, sth = stage[2] - stage[0], stage[3] - stage[1]
    a = min(min(Wd, Hd) * .26, stw * .27, sth * .4); sp = a * 1.25
    pos = dict(left=(stage[0] + stw * .2, stage[1] + a * .6), centre=((stage[0] + stage[2]) / 2, stage[1] + a * .6), right=(stage[0] + stw * .8, stage[1] + a * .6), sky=((stage[0] + stage[2]) / 2, stage[3] - a * .75))
    return dict(safe=(x0, y0, x1, y1), back=back, wide=wide, prev=prev, next=nxt, cap=cap, stage=stage, actor=a, pos=pos,
                spot=(stage[0] + stw * .8 - sp / 2, stage[1], stage[0] + stw * .8 + sp / 2, stage[1] + sp), font=font(longest, cap[2] - cap[0] - 28, cap[3] - cap[1] - 16))
inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
sq = lambda c, h: (c[0] - h, c[1] - h, c[0] + h, c[1] + h)
small_a = small_f = 999; wide_n = 0
for name, (Wd, Hd, ins) in W.items():
    L = layout(Wd, Hd, ins); s_ = L['safe']; wide_n += L['wide']
    inside = lambda rc: rc[0] >= s_[0] - .5 and rc[1] >= s_[1] - .5 and rc[2] <= s_[2] + .5 and rc[3] <= s_[3] + .5
    small_a = min(small_a, L['actor']); small_f = min(small_f, L['font'])
    parts = dict(caption=L['cap'], stage=L['stage'], previous=sq(L['prev'], 40), next=sq(L['next'], 40))
    for k, rc in parts.items():
        check(inside(rc), f'{name}: {k} outside the safe area'); check(not inter(rc, L['back']), f'{name}: {k} under the back button')
    for a, b in (('caption', 'stage'), ('previous', 'stage'), ('next', 'stage'), ('caption', 'previous'), ('caption', 'next'), ('previous', 'next')):
        check(not inter(parts[a], parts[b]), f'{name}: {a} overlaps {b}')
    check(L['actor'] >= 80, f'{name}: characters too small ({L["actor"]:.0f} pt)')
    f = L['font']; per = max(1, math.floor((L['cap'][2] - L['cap'][0] - 28) / (f * .56))); lines = math.ceil(len(longest) / per) + .4
    check(f >= 20 and lines * f * 1.25 <= L['cap'][3] - L['cap'][1] - 16 + .5, f'{name}: the longest page does not fit the words panel at {f} pt')
    for slot, p in L['pos'].items():
        rc = sq(p, L['actor'] / 2); st = L['stage']
        check(rc[0] >= st[0] - .5 and rc[2] <= st[2] + .5 and rc[1] >= st[1] - .5 and rc[3] <= st[3] + .5, f'{name}: the {slot} character starts outside the stage')
    check(math.dist(L['pos']['left'], L['pos']['centre']) >= L['actor'] * .98 and math.dist(L['pos']['centre'], L['pos']['right']) >= L['actor'] * .98, f'{name}: characters start on top of each other')
    check(not inter(sq(L['pos']['sky'], L['actor'] / 2), sq(L['pos']['centre'], L['actor'] / 2)), f'{name}: the aeroplane starts on top of the apple')
    sp = L['spot']; check(sp[0] >= L['stage'][0] - .5 and sp[2] <= L['stage'][2] + .5, f'{name}: glowing spot leaves the stage')
    check(not inter(sp, sq(L['pos']['centre'], L['actor'] * .35)), f'{name}: the apple starts already on the glowing spot')
print(f'Living Storybooks: "{title}" — {len(PAGES)} pages ({" → ".join(kinds)}), only artwork already in the app; played through page by page to The End; '
      f'wrong actions never turn a page, each action counts once, going back keeps pages finished; one hint at {HINT:.0f} s, arrow by itself at {PATIENCE:.0f} s, '
      f'paused time not counted; route + developer-only LEARN entry + return to own library; offline. Layout in {len(W)} window shapes ({wide_n} landscape): '
      f'characters ≥ {small_a:.0f} pt, words ≥ {small_f} pt and always fit, nothing under the back button or outside the safe area')
