#!/usr/bin/env python3
"""Adversarial audit of the street touch-priority + resize candidate (option B + fix 2), review only, stdlib only.

Adapted copy of art/review/qa/villageStreetTopBarAdversarial/adversarial_street_audit.py @ adeb017 (that historical file
is unchanged; it is pinned to 313f367 and still reproduces the 71 resize regressions and 151 touch-circle cases).
Reads the CANDIDATE sources from <candidate_checkout> (working tree or a detached checkout of the candidate commit),
production 49326ac and the previous candidate 313f367 with `git show`. Independent of the candidate's Python mirror.
  * Bounds: back button (SwiftUI 72x72 at 14 + leading, 10 + top; 1.12 nudge), stars (5 x 44 pt at (k-2)*50 in hud),
    mode button (drawn 150x70 capsule r35 + 2.5 pt stroke; touch circle 70 pt), doors (0.42 x 0.5 houseW at
    (-0.21, 0.02) houseW on the house line), camera (screen = (world - cam) / k; refit k = max(dW/W, dH/H)).
  * streetGroundY and modeTakesTouch are evaluated by interpreting the candidate's own Swift bodies; the resize path is
    read from didChangeSize / relayoutStreetLine (genuine = from scratch; stale = no relayout; drift = from the current
    line; anything else fails closed).
  * Touch precedence and gesture semantics are checked on the live door frames for every scroll position.
Usage: python3 adversarial_touch_resize_audit.py <repo> <candidate_checkout> <out_dir>"""
import hashlib
import itertools
import json
import math
import os
import random
import re
import subprocess
import sys
from types import SimpleNamespace as NS

BASE = '49326ac4a5487c8433b36b064008bad874e7e2ce'; PREV = '313f36755ef608a87cd2da2c4cc5828af22cacb9'
P_SCENE = 'PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift'; P_LAYOUT = 'PoopMachine/Wonderverse/Logic/VillageControlsLayout.swift'
P_HOST = 'PoopMachine/Wonderverse/Library/GamePlayerView.swift'; P_KIT = 'PoopMachine/Wonderverse/Kit/WonderKit.swift'
P_WIN = 'scripts/check_carwash_layout.py'
repo, cand, out = (os.path.abspath(p) for p in sys.argv[1:4])
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
show = lambda ref, p: subprocess.check_output(['git', '-C', repo, 'show', f'{ref}:{p}'], stderr=subprocess.DEVNULL, env=ENV).decode()
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()
lines, R, FAIL = [], {}, []
def say(s=''): print(s); lines.append(s)
def need(c, what):
    if not c: FAIL.append(what)
    return bool(c)

SRC = {p: open(os.path.join(cand, p)).read() for p in (P_SCENE, P_LAYOUT, P_HOST, P_KIT, P_WIN)}
BSRC = {p: show(BASE, p) for p in (P_SCENE,)}
R['pins'] = {f'candidate:{p}': sha(t) for p, t in SRC.items()} | {f'{BASE[:7]}:{P_SCENE}': sha(BSRC[P_SCENE])}

# ---------------- 1. source facts ----------------
FACTS = {
    P_HOST: ['.padding(.leading, 14 + SafeArea.leading)', '.padding(.top, 10 + SafeArea.top)', '.frame(width: 72, height: 72)',
             '.scaleEffect(pressing ? 0.9 : (nudge ? 1.12 : 1))', 'alignment: .topLeading', '.ignoresSafeArea()', 's.scaleMode = .resizeFill'],
    P_KIT: ['func markLaidOut() { designSize = size }', 'cam.setScale(max(designSize.width / size.width, designSize.height / size.height))'],
    P_SCENE: ['door.size = CGSize(width: houseW * 0.42, height: houseW * 0.5); door.anchorPoint = .zero',
              'door.position = CGPoint(x: -houseW * 0.21, y: houseW * 0.02); door.zPosition = 2', 'n.addChild(door)',
              'n.position = CGPoint(x: CGFloat(i) * spacing, y: groundY)', 'houseW = min(W * 0.56, 340)', 'spacing = houseW * 1.18',
              'let mb = SKShapeNode(rectOf: CGSize(width: 150, height: 70), cornerRadius: 35)', 'mb.fillColor = .white; mb.strokeColor = Self.ink; mb.lineWidth = 5; mb.name = "bg"',
              'modeButton.setScale(k); modeButton.position = CGPoint(x: L.mode.x * k, y: L.mode.y * k)',
              'hud.setScale(k); hud.position = CGPoint(x: L.hud.x * k, y: L.hud.y * k)',
              's.size = CGSize(width: 44, height: 44); s.position = CGPoint(x: CGFloat(k - 2) * 50, y: 0)',
              'if built { refitForWindowChange(); relayoutStreetLine(); layoutControls() }',
              'for h in houses { h.door.parent?.position.y = groundY }',
              'guard let parent = h.door.parent, !h.door.isHidden, h.door.alpha > 0.01, parent.alpha > 0.01 else { return false }',
              'return h.door.contains(touch.location(in: parent))',
              'let p = CGPoint(x: cp.x / k, y: cp.y / k), m = CGPoint(x: modeButton.position.x / k, y: modeButton.position.y / k)',
              'let inCircle = hypot(p.x - m.x, p.y - m.y) < VillageControlsLayout.modeHitRadius',
              'let door = inCircle ? visibleDoorHouse(under: touch) : nil',
              'if VillageControlsLayout.modeTakesTouch(p, modeCentre: m, onVisibleDoor: door != nil) { toggleMode(); continue }',
              'haloDoorHouse = door', 'let haloDoor = haloDoorHouse; haloDoorHouse = nil', 'guard !moved else { return }',
              'if let h = haloDoor { openRoom(h); return }', 'panTouch = nil; haloDoorHouse = nil',
              'if let r = room, let pg = roomPlay {', 'groundScreenY: groundY / k'],
    P_LAYOUT: ['L.backButton = CGRect(x: -W / 2 + ins.left + 14, y: H / 2 - ins.top - 10 - 72, width: 72, height: 72)',
               'L.mode = CGPoint(x: W / 2 - ins.right - 12 - modeSize.width / 2, y: -H / 2 + ins.bottom + 12 + modeSize.height / 2)',
               'return rect.intersects(L.backButton.insetBy(dx: -8, dy: -8)) ? L.backButton.minY - 12 - h / 2 : H / 2 - preferredTop',
               'L.hud = CGPoint(x: 0, y: clearOfBack(hudSize.width, hudSize.height, preferredTop: max(70, ins.top + 40)))',
               'static let modeSize = CGSize(width: 150, height: 70)', 'static let modeHitRadius: CGFloat = 70', 'static let hudSize = CGSize(width: 250, height: 44)',
               'static let modeCornerRadius: CGFloat = 35, modeStrokeWidth: CGFloat = 5',
               'let r = CGRect(x: m.x - modeSize.width / 2 - s, y: m.y - modeSize.height / 2 - s, width: modeSize.width + 2 * s, height: modeSize.height + 2 * s)',
               'return CGPath(roundedRect: r, cornerWidth: modeCornerRadius + s, cornerHeight: modeCornerRadius + s, transform: nil).contains(p)']}
missing = [(p, f) for p, fs in FACTS.items() for f in fs if f not in SRC[p]]
need(not missing, f'source facts missing: {missing}')
need(not re.search(r'cam\.position\.y|street\.(position|setScale|run)', SRC[P_SCENE]), 'street or camera y moves at runtime')
need('hud.contains' not in SRC[P_SCENE] and 'touch.location(in: hud)' not in SRC[P_SCENE], 'stars take touches')
need(BSRC[P_SCENE].count('groundY = -H * 0.18') == 1, 'baseline formula not as audited')
# pre-existing production defect, recorded (not fixed here): House.node is a detached SKNode
node_bug = 'let node = SKNode()' in SRC[P_SCENE] and 'return House(index: i, body: body, door: door)' in SRC[P_SCENE] and \
           'cam.position.x = max(houses.first!.node.position.x, min(houses.last!.node.position.x, cam.position.x))' in SRC[P_SCENE]
R['preexisting_house_node_defect'] = node_bug
say(f"source facts: {sum(map(len, FACTS.values())) - len(missing)}/{sum(map(len, FACTS.values()))} asserted verbatim; stars take no touches; "
    f"pre-existing detached House.node (camera clamp pinned at x 0, street tap lookup sees x 0) still present: {node_bug}")

# resize behaviour from the scene source
def resize_mode(scene):
    dcs = 'if built { refitForWindowChange(); relayoutStreetLine(); layoutControls() }' in scene
    if not dcs:
        return 'stale' if 'if built { refitForWindowChange(); layoutControls() }' in scene else 'unknown'
    m = re.search(r'usual: (.+?)\)\n', scene[scene.index('private func relayoutStreetLine'):])
    arg = m.group(1).strip() if m else ''
    if arg == '-designSize.height * VillageControlsLayout.groundFraction / k': return 'genuine'
    if 'groundY' in arg: return 'drift'
    return 'unknown'
RMODE = resize_mode(SRC[P_SCENE]); need(RMODE == 'genuine', f'resize path {RMODE}')

# ---------------- 2. geometry ----------------
def rect_intersects(a, b): return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
def layout(W, H, ins):
    t, b, l, r = ins
    back = (-W / 2 + l + 14, H / 2 - t - 82, -W / 2 + l + 86, H / 2 - t - 10)
    pt = max(70, t + 40); rc = (-125, H / 2 - pt - 22, 125, H / 2 - pt + 22)
    hud_y = back[1] - 34 if rect_intersects(rc, (back[0] - 8, back[1] - 8, back[2] + 8, back[3] + 8)) else H / 2 - pt
    mode = (W / 2 - r - 12 - 75, -H / 2 + b + 47)
    return NS(backButton=NS(minY=back[1]), hud=NS(y=hud_y), mode=NS(y=mode[1]), back=back, hud_y=hud_y, mode_c=mode)
NUDGE = 72 * 0.12 / 2

def compile_ground(layout_src):
    consts = {k: float(v) for k, v in re.findall(r'(\w+): CGFloat = ([\d.]+)', layout_src)}
    body = layout_src[layout_src.index('static func streetGroundY'):]; body = body[body.index('{') + 1:body.index('\n    }')]
    py = []
    for ln in body.strip().splitlines():
        ln = ln.strip().replace('compute(width: W, height: H, insets: ins)', 'layout(W, H, ins)')
        ln = re.sub(r'^let ', '', ln); ln = re.sub(r'^return ', '__ret = ', ln)
        ln = re.sub(r'(\w+) \?\? (.+)$', r'(\1 if \1 is not None else \2)', ln)
        py.append(ln)
    code = compile('\n'.join(py), 'streetGroundY.swift', 'exec')
    def f(W, H, ins, houseW, usual=None):
        ns = dict(consts, W=W, H=H, ins=ins, houseW=houseW, preferred=usual, min=min, max=max, layout=layout,
                  hudSize=NS(width=250, height=44), modeSize=NS(width=150, height=70))
        exec(code, ns); return ns['__ret']
    return f
def compile_touch(layout_src):
    body = layout_src[layout_src.index('static func modeTakesTouch'):]; body = body[body.index('{') + 1:body.index('\n    }')]
    py = ['def _f(p, m, onVisibleDoor, isOnModeSurface, modeHitRadius):']
    for ln in body.strip().splitlines():
        ln = ln.strip()
        g = re.match(r'guard (.+) else \{ return (true|false) \}$', ln)
        if g: ln = f'if not ({g.group(1)}): return {g.group(2).capitalize()}'
        ln = re.sub(r'^let (\w+) = (.+), (\w+) = (.+)$', r'\1 = \2; \3 = \4', ln); ln = re.sub(r'^let ', '', ln)
        ln = ln.replace('.squareRoot()', ' ** 0.5').replace('||', ' or ').replace('&&', ' and ').replace('modeCentre: m', 'm')
        ln = re.sub(r'!(\w)', r'not \1', ln).replace('true', 'True').replace('false', 'False')
        py.append('    ' + ln)
    ns = {}; exec('\n'.join(py), ns); f = ns['_f']
    return lambda p, m, door: f(NS(x=p[0], y=p[1]), NS(x=m[0], y=m[1]), door, on_surface, 70.0)
def on_surface(p, m):
    """capsule 155 x 75 around m (150 x 70, radius 35, plus half the 5 pt stroke) - independent of CGPath."""
    p = (p.x, p.y) if hasattr(p, 'x') else p; m = (m.x, m.y) if hasattr(m, 'x') else m
    hw, hh = 77.5, 37.5; dx, dy = abs(p[0] - m[0]), abs(p[1] - m[1])
    if dx > hw or dy > hh: return False
    cx = hw - hh                                     # straight part half-width (40)
    return dx <= cx or (dx - cx) ** 2 + dy ** 2 <= hh ** 2
GROUND, TOUCH = compile_ground(SRC[P_LAYOUT]), compile_touch(SRC[P_LAYOUT])
def hw_of(W): return min(W * 0.56, 340)
def build(W, H, ins, gf=None, baseline=False):
    hw = hw_of(W); g = -H * 0.18 if baseline else (gf or GROUND)(W, H, ins, hw)
    return NS(W=W, H=H, ins=ins, hw=hw, g=g, sp=hw * 1.18, baseline=baseline, gf=gf or GROUND)
def screen_line(st, W, H, ins, mode=None, prev_world=None):
    """the street line on screen after the scene (built in st) is shown in W x H (didChangeSize semantics)."""
    k = max(st.W / W, st.H / H) if (W, H) != (st.W, st.H) else 1.0
    if st.baseline: return st.g / k, k
    mode = mode or RMODE
    if k == 1.0 and (W, H, ins) == (st.W, st.H, st.ins): return st.g, k
    if mode == 'stale': return st.g / k, k
    usual = (-st.H * 0.18) / k if mode == 'genuine' else (prev_world if prev_world is not None else st.g) / k
    return st.gf(W, H, ins, st.hw / k, usual), k
EPS = 1e-4
def assess(st, W, H, ins, mode=None):
    g, k = screen_line(st, W, H, ins, mode); L = layout(W, H, ins); hw = st.hw / k
    lo, hi = g + 0.02 * hw, g + 0.52 * hw
    return dict(line=g, door_top=hi, door_bottom=lo, back_bottom=L.back[1], stars_bottom=L.hud_y - 22, mode_top=L.mode_c[1] + 35,
                mode_circle_top=L.mode_c[1] + 70, door_w=0.42 * hw, k=k, clear_back=L.back[1] - hi, clear_back_nudged=L.back[1] - NUDGE - hi,
                clear_stars=L.hud_y - 22 - hi, clear_mode=lo - (L.mode_c[1] + 35))
def room_fits(W, H, ins, hw_s):
    L = layout(W, H, ins); top = min(L.back[1] - 8, L.hud_y - 22 - 4); return top - (L.mode_c[1] + 35 + 4) >= 0.5 * hw_s - EPS

def check_case(name, bw, sw, rows, gf=None, mode=None):
    (Wb, Hb, ib), (Ws, Hs, is_) = bw, sw
    c, b = build(Wb, Hb, ib, gf), build(Wb, Hb, ib, baseline=True)
    a, o = assess(c, Ws, Hs, is_, mode), assess(b, Ws, Hs, is_)
    p = []
    if room_fits(Ws, Hs, is_, c.hw / a['k']):
        if a['clear_back'] < 8 - EPS: p.append(f"CONTRACT: door top within 8 pt of the back button ({a['clear_back']:.2f})")
        if a['clear_back_nudged'] < -EPS: p.append('CONTRACT: door reaches the nudged back button')
        if a['clear_stars'] < 4 - EPS: p.append(f"CONTRACT: door top within 4 pt of the stars ({a['clear_stars']:.2f})")
    if a['door_top'] > o['door_top'] + EPS: p.append('REG: door top higher than production')
    if o['clear_mode'] >= 4 - EPS and a['clear_mode'] < 4 - EPS: p.append(f"REG: door within 4 pt of the drawn mode button ({a['clear_mode']:.2f}, production {o['clear_mode']:.2f})")
    if o['clear_back'] >= 8 - EPS and o['clear_stars'] >= 4 - EPS and o['clear_mode'] >= 4 - EPS and abs(a['line'] - o['line']) > EPS:
        p.append(f"CONTRACT: normal layout changed (line {o['line']:.2f} -> {a['line']:.2f})")
    if a['door_w'] < 44 - EPS and o['door_w'] >= 44 - EPS: p.append('REG: door below 44 pt where production was not')
    rows.append(dict(case=name, built=bw, shown=sw, cand={k: round(v, 3) for k, v in a.items()}, base={k: round(v, 3) for k, v in o.items()}, problems=p))
    return p

WIN = {}
exec(compile(SRC[P_WIN][SRC[P_WIN].index('WINDOWS = {'):SRC[P_WIN].index('}', SRC[P_WIN].index('WINDOWS = {')) + 1], P_WIN, 'exec'), {}, WIN)
WINDOWS = WIN['WINDOWS']; rows = []

# ---------------- 3. layout & resize coverage ----------------
se = WINDOWS['iPhone SE landscape']; ase, bse = assess(build(*se), *se), assess(build(*se, baseline=True), *se)
need(abs(bse['door_top'] - 109.3) < .05 and abs(ase['door_top'] - 91.5) < .05 and abs(ase['door_bottom'] + 78.5) < .05, 'SE landscape bounds changed')
R['se_landscape'] = dict(production=dict(door_top=round(bse['door_top'], 2), door_bottom=round(bse['door_bottom'], 2)),
                         candidate=dict(door_top=round(ase['door_top'], 2), door_bottom=round(ase['door_bottom'], 2)),
                         back_bottom=ase['back_bottom'], stars_bottom=ase['stars_bottom'], mode_drawn_top=ase['mode_top'], mode_circle_top=ase['mode_circle_top'])
p14 = [check_case(f'14:{n}', v, v, rows) for n, v in WINDOWS.items()]
pairs = [check_case(f'pair:{a}->{b}', WINDOWS[a], WINDOWS[b], rows) for a, b in itertools.permutations(WINDOWS, 2)]
PHONES = [(375, 667, 20, 0), (375, 812, 47, 34), (390, 844, 47, 34), (393, 852, 59, 34), (402, 874, 62, 34), (414, 896, 48, 34),
          (420, 912, 62, 34), (428, 926, 47, 34), (430, 932, 59, 34), (440, 956, 62, 34), (360, 780, 50, 34)]
rot = []
for w, h, t, b in PHONES:
    por, lan = (w, h, (t, b, 0, 0)), (h, w, (0, 21 if b else 0, t if t > 20 else 0, t if t > 20 else 0))
    rot += [check_case(f'portrait {por}', por, por, rows), check_case(f'landscape {lan}', lan, lan, rows),
            check_case(f'rotate {por}->{lan}', por, lan, rows), check_case(f'rotate {lan}->{por}', lan, por, rows)]
SM = [(Wd, Hd, ins) for Wd in range(320, 1377, 64) for Hd in range(375, 1377, 64) for ins in ((0, 0, 0, 0), (24, 20, 0, 0))]
sm = [check_case(f'stage {v}', v, v, rows) for v in SM]
DUO = [(390, 844, (59, 34, 0, 0)), (900, 860, (24, 20, 24, 0)), (900, 860, (24, 20, 0, 24)), (448, 860, (24, 20, 24, 0)), (860, 900, (24, 20, 0, 0))]
duo = [check_case(f'duo {a}->{b}', a, b, rows) for a, b in itertools.product(DUO, DUO)]
rng = random.Random(20261210)
BAND = [(Wd, Hd, ins) for Wd in range(320, 1377, 64) for Hd in range(345, 461, 5) for ins in ((0, 0, 0, 0), (24, 20, 0, 0))]
band = []
for _ in range(20000):
    a, b = BAND[rng.randrange(len(BAND))], BAND[rng.randrange(len(BAND))]
    b = (b[0], b[1], a[2])
    if a != b: band.append(check_case(f'band {a}->{b}', a, b, rows))
inset_changes = [check_case(f'insets {v}->{(v[0], v[1], ins2)}', v, (v[0], v[1], ins2), rows) for v in SM[::9] for ins2 in ((0, 0, 0, 0), (24, 20, 0, 0), (0, 21, 47, 47)) if ins2 != v[2]]
def crit_cases():
    out_ = []
    for W in (568, 667, 700, 874, 1024):
        for ins in ((0, 0, 0, 0), (24, 20, 0, 0)):
            for H in [h_ / 2 for h_ in range(700, 900)]:
                out_.append(check_case(f'threshold W{W} {ins} H{H}', (W, H, ins), (W, H, ins), rows))
    return out_
thr = crit_cases()
groups = dict(first14=p14, pairs182=pairs, phones_rotations=rot, stage_manager=sm, duo_fold=duo, short_band_resizes=band, safe_area_changes=inset_changes, thresholds=thr)
say('coverage: ' + '; '.join(f'{k} {len(v)} cases, problems {sum(bool(x) for x in v)}' for k, v in groups.items()))

# the 71 resize regressions of adeb017 must be gone: same class, same band, as many seeds as the historical run
reg71 = [r for r in rows if r['case'].startswith('band') and any(p.startswith('REG') for p in r['problems'])]
need(not reg71, f'{len(reg71)} resize regressions remain')
# repeated resize idempotence, both directions, no drift; scroll independence
idem = True; walks = 0
POOL = list(WINDOWS.values()) + SM[::7] + DUO + BAND[::11]
for _ in range(500):
    start = rng.choice(POOL); st = build(*start); prev = st.g
    for v in [rng.choice(POOL) for _ in range(rng.randint(2, 8))] + [start]:
        walks += 1; g, k = screen_line(st, *v, prev_world=prev); prev = g * k
    idem &= abs(prev - st.g) < 1e-9
    a1, a2 = screen_line(st, *POOL[3]), screen_line(st, *POOL[3])
    idem &= a1 == a2
need(idem, 'resize not idempotent / drifts')
say(f'resize walks: 500 seeded walks ({walks} steps): back at the build window the line is exactly the build line, no drift: {idem}; '
    f'adeb017 resize regression class (short window -> shorter): {len(reg71)} remaining')

# ---------------- 4. touch priority on live door frames ----------------
def door_rects(st, W, H, ins, camx):
    g, k = screen_line(st, W, H, ins); hw = st.hw / k
    return [((i * st.sp - camx) / k - 0.21 * hw, g + 0.02 * hw, (i * st.sp - camx) / k + 0.21 * hw, g + 0.52 * hw) for i in range(26)]
def touch_outcome(p, m, doors, rule):
    on_door = any(d[0] <= p[0] <= d[2] and d[1] <= p[1] <= d[3] for d in doors)
    in_circle = math.hypot(p[0] - m[0], p[1] - m[1]) < 70
    door_arg = on_door if in_circle else False                      # visibleDoorHouse is only asked inside the circle
    if rule(p, m, door_arg): return 'mode'
    return 'house' if on_door else 'street'
def legacy(p, m, door): return math.hypot(p[0] - m[0], p[1] - m[1]) < 70        # 313f367 / production rule
touch_rows = []; viol = []
def touch_case(name, bw, sw):
    st = build(*bw); W, H, ins = sw; L = layout(W, H, ins); m = L.mode_c
    g, k = screen_line(st, W, H, ins)
    hits = {'door_in_circle_pts': 0, 'to_house': 0, 'to_mode_on_surface': 0, 'legacy_to_mode': 0, 'circle_no_door_to_mode': 0, 'unchanged_elsewhere': 0}
    for camx in [st.sp * j / 4 for j in range(0, 101)]:              # every scroll position (quarter-spacing steps over 25 houses)
        doors = door_rects(st, W, H, ins, camx)
        for dx in range(-70, 71, 7):
            for dy in range(-70, 71, 7):
                p = (m[0] + dx, m[1] + dy); new, old = touch_outcome(p, m, doors, TOUCH), touch_outcome(p, m, doors, legacy)
                on_door = any(d[0] <= p[0] <= d[2] and d[1] <= p[1] <= d[3] for d in doors); inc = math.hypot(dx, dy) < 70; surf = on_surface(p, m)
                if surf and inc and new != 'mode': viol.append((name, 'visible mode surface lost', p))
                if inc and not on_door and new != 'mode': viol.append((name, 'circle without door lost', p))
                if inc and on_door and not surf:
                    hits['door_in_circle_pts'] += 1; hits['legacy_to_mode'] += old == 'mode'
                    if new != 'house': viol.append((name, 'door off the visible surface did not get the touch', p))
                    else: hits['to_house'] += 1
                if surf and inc: hits['to_mode_on_surface'] += 1
                if inc and not on_door: hits['circle_no_door_to_mode'] += new == 'mode'
                if not inc: hits['unchanged_elsewhere'] += new == old
    touch_rows.append(dict(case=name, **hits)); return hits
for n, v in WINDOWS.items(): touch_case(f'14:{n}', v, v)
for a, b in list(itertools.permutations(WINDOWS, 2))[::6]: touch_case(f'pair:{a}->{b}', WINDOWS[a], WINDOWS[b])
for v in SM[::13] + DUO: touch_case(f'stage/duo {v}', v, v)
for i in range(60):
    a, b = BAND[rng.randrange(len(BAND))], BAND[rng.randrange(len(BAND))]; touch_case(f'band {a}->{(b[0], b[1], a[2])}', a, (b[0], b[1], a[2]))
need(not viol, f'touch precedence violations: {viol[:3]}')
# the 151 first-layout cases of adeb017 (door art inside the 70 pt circle): reproduce with 313f367's line and check them now
prev_ground = compile_ground(show(PREV, P_LAYOUT)); cases151 = []
for r in (rows):
    if r['built'] != r['shown']: continue
    W, H, ins = r['built']; c313 = build(W, H, ins, prev_ground); bprod = build(W, H, ins, baseline=True)
    L = layout(W, H, ins)
    if c313.g + 0.02 * c313.hw < L.mode_c[1] + 70 - EPS <= bprod.g + 0.02 * bprod.hw + 2 * EPS and (W, H, ins) not in [x[0] for x in cases151]:
        cases151.append(((W, H, ins), r['case']))
c151 = []
for (v, nm) in cases151: c151.append(touch_case(f'151:{nm}', v, v))
res151 = dict(cases=len(cases151), door_points_in_circle=sum(h['door_in_circle_pts'] for h in c151), to_house_now=sum(h['to_house'] for h in c151),
              to_mode_before=sum(h['legacy_to_mode'] for h in c151))
need(res151['door_points_in_circle'] == res151['to_house_now'] and res151['to_mode_before'] == res151['door_points_in_circle'], 'touch-circle cases not all resolved')
R['touch'] = dict(cases=len(touch_rows), violations=viol[:10], adeb017_touch_circle_cases=res151)
say(f"touch priority: {len(touch_rows)} layouts x 101 scroll positions x 21x21 touch grid; violations {len(viol)}; "
    f"first layouts in this sweep where 313f367 door art enters the 70 pt circle: {res151['cases']} (a superset sweep; the historical adeb017 harness run on 313f367 gives its own 151) - "
    f"door touches off the visible mode surface: {res151['door_points_in_circle']} sampled, mode before {res151['to_mode_before']}, house now {res151['to_house_now']}")

# gesture semantics (tap / drag / cancel) on the candidate's touch state machine, mirrored from the asserted lines
def gesture(seq, on_halo_door):
    st = dict(pan=None, halo=None, moved=False, opened=None)
    for ev in seq:
        if ev == 'begin': st.update(pan='t', moved=False, halo='H' if on_halo_door else None)
        elif ev == 'move': st['moved'] = True
        elif ev == 'cancel': st.update(pan=None, halo=None)
        elif ev == 'end':
            if st['pan'] is None: continue
            st['pan'] = None; halo = st['halo']; st['halo'] = None
            if st['moved']: continue
            st['opened'] = halo or 'street-lookup'
    return st['opened']
G = {('begin', 'end'): 'H', ('begin', 'move', 'end'): None, ('begin', 'cancel', 'end'): None, ('begin', 'cancel'): None}
gok = all(gesture(s, True) == want for s, want in G.items()) and gesture(('begin', 'end'), False) == 'street-lookup'
need(gok, 'tap/drag/cancel semantics')
say(f'gesture semantics: tap on a door in the circle opens that house; drag scrolls and opens nothing; cancel clears; outside the circle unchanged: {gok}')

# ---------------- 5. tamper ----------------
LS, SS = SRC[P_LAYOUT], SRC[P_SCENE]
def suite(gf=None, mode=None, touch=None):
    rr, bad = [], 0
    for n, v in WINDOWS.items(): bad += bool(check_case(n, v, v, rr, gf, mode))
    for a, b in itertools.permutations(WINDOWS, 2): bad += bool(check_case(f'{a}->{b}', WINDOWS[a], WINDOWS[b], rr, gf, mode))
    for _ in range(3000):
        a, b = BAND[rng.randrange(len(BAND))], BAND[rng.randrange(len(BAND))]; bad += bool(check_case('b', a, (b[0], b[1], a[2]), rr, gf, mode))
    stx = build(*se, gf=gf); bad += 0 if abs(stx.g + 0.52 * stx.hw - 91.5) < .05 else 1
    if touch:
        for (v, _nm) in cases151[:40] + [(se, 'se')]:
            stv = build(*v); m = layout(*v).mode_c
            for camx in [stv.sp * j / 4 for j in range(0, 9)]:
                doors = door_rects(stv, *v, camx)
                for dx in range(-70, 71, 5):
                    for dy in range(-70, 71, 5):
                        p = (m[0] + dx, m[1] + dy)
                        if math.hypot(dx, dy) < 70:
                            od = any(d[0] <= p[0] <= d[2] and d[1] <= p[1] <= d[3] for d in doors)
                            want = 'mode' if on_surface(p, m) or not od else 'house'
                            bad += touch_outcome(p, m, doors, touch) != want
        # explicit precedence on a synthetic door covering the whole circle (real layouts keep doors >= 4 pt off the capsule,
        # so this is the only way to exercise "visible mode surface beats door art")
        m = (0.0, 0.0); doors = [(-100.0, -100.0, 100.0, 100.0)]
        for dx in range(-70, 71, 2):
            for dy in range(-70, 71, 2):
                p = (dx, dy)
                if math.hypot(dx, dy) < 70:
                    want = 'mode' if on_surface(p, m) else 'house'
                    bad += touch_outcome(p, m, doors, touch) != want
    return bad
def drift_walk(mode):
    st = build(*BAND[40]); prev = st.g; seq = [BAND[300], BAND[40], BAND[500], BAND[40]]
    for v in seq: g, k = screen_line(st, *v, mode=mode, prev_world=prev); prev = g * k
    return abs(prev - st.g) > 1e-9
T = {
    'T1 stale line (no relayout on resize)': lambda: suite(mode=resize_mode(SS.replace('relayoutStreetLine(); layoutControls() }', 'layoutControls() }'))),
    'T2 70 pt circle used as the clearance floor': lambda: suite(gf=compile_ground(LS.replace('let modeTop = L.mode.y + modeSize.height / 2 + doorModeClearance', 'let modeTop = L.mode.y + modeHitRadius + doorModeClearance').replace('static let modeHitRadius: CGFloat = 70', 'static let modeHitRadius: CGFloat = 70'))),
    'T3 sign of the usual line reversed': lambda: suite(gf=compile_ground(LS.replace('let usual = preferred ?? -H * groundFraction', 'let usual = preferred ?? H * groundFraction'))),
    'T4 resize oscillation (relayout from the current line)': lambda: int(drift_walk(resize_mode(SS.replace('usual: -designSize.height * VillageControlsLayout.groundFraction / k)', 'usual: groundY / k)'))) or resize_mode(SS.replace('usual: -designSize.height * VillageControlsLayout.groundFraction / k)', 'usual: groundY / k)')) != 'genuine'),
    'T5 door beats the visible mode surface': lambda: suite(touch=compile_touch(LS.replace('return isOnModeSurface(p, modeCentre: m) || !onVisibleDoor', 'return !onVisibleDoor'))),
    'T6 door never yields (old rule)': lambda: suite(touch=compile_touch(LS.replace('return isOnModeSurface(p, modeCentre: m) || !onVisibleDoor', 'return true'))),
    'T7 normal layout changed after resize (production line ignored)': lambda: suite(gf=compile_ground(LS.replace('let usual = preferred ?? -H * groundFraction', 'let usual = -H * groundFraction'))),
    'T8 back-button clearance removed': lambda: suite(gf=compile_ground(LS.replace('doorBackClearance: CGFloat = 8', 'doorBackClearance: CGFloat = 0'))),
}
for k_, (a_, b_) in {'T2': ('let modeTop = L.mode.y + modeSize.height / 2 + doorModeClearance', None), 'T3': ('let usual = preferred ?? -H * groundFraction', None)}.items():
    need(LS.count(a_) == 1, f'tamper anchor {k_} missing')
tam = {k: f() for k, f in T.items()}
gen = suite(touch=TOUCH)
need(gen == 0 and all(v for v in tam.values()), f'tamper: genuine {gen}, {tam}')
R['tamper'] = {'genuine_candidate_problems': gen, **{k: int(v) for k, v in tam.items()}}
say('tamper (each must be rejected): ' + '; '.join(f"{k.split(' ')[0]} {'rejected' if v else 'MISSED'} ({int(v)})" for k, v in tam.items()) + f'; genuine candidate {gen}')

# ---------------- 6. summary ----------------
cat = {k: [r for r in rows if any(p_.startswith(k) for p_ in r['problems'])] for k in ('CONTRACT', 'REG')}
need(not cat['CONTRACT'] and not cat['REG'], f"{len(cat['CONTRACT'])} contract, {len(cat['REG'])} regression cases")
imposs = sorted({r['shown'] for r in rows if r['built'] == r['shown'] and not room_fits(*r['shown'], hw_of(r['shown'][0]))}, key=lambda v: (v[1], v[0]))
R['vertical_room_impossible'] = dict(first_layout_windows=len(imposs), tallest=max((v[1] for v in imposs), default=0),
                                     examples=imposs[:6], policy='production line kept or lowered only to the drawn-mode floor; top bar not claimed clear')
R['reachability_44pt'] = dict(doors_below_44_all_preexisting=all(r['base']['door_w'] < 44 - EPS for r in rows if r['cand']['door_w'] < 44 - EPS),
                              mode_visible_surface='150 x 70 capsule always wins', back_button='SwiftUI overlay above the SpriteView')
R['matrix_14'] = [dict(window=r['case'][3:], line=(r['base']['line'], r['cand']['line']), door_top=(r['base']['door_top'], r['cand']['door_top']),
                       door_bottom=(r['base']['door_bottom'], r['cand']['door_bottom']), back=r['cand']['back_bottom'], stars=r['cand']['stars_bottom'],
                       mode_drawn_top=r['cand']['mode_top'], mode_circle_top=r['cand']['mode_circle_top'], door_w=r['cand']['door_w']) for r in rows if r['case'].startswith('14:')]
ex = [r for r in rows if r['case'] == "band (896, 390, (24, 20, 0, 0))->(1344, 385, (24, 20, 0, 0))"]
st896 = build(896, 390, (24, 20, 0, 0)); a896 = assess(st896, 1344, 385, (24, 20, 0, 0)); p896 = assess(build(896, 390, (24, 20, 0, 0), prev_ground), 1344, 385, (24, 20, 0, 0), mode='stale')
b896 = assess(build(896, 390, (24, 20, 0, 0), baseline=True), 1344, 385, (24, 20, 0, 0))
R['example_896x390_to_1344x385'] = {k: {kk: round(vv, 3) for kk, vv in d.items() if kk in ('line', 'door_top', 'door_bottom', 'mode_top', 'clear_mode', 'clear_back', 'clear_stars')}
                                    for k, d in (('production', b896), ('previous_313f367', p896), ('candidate', a896))}
say(f"896x390 -> 1344x385 (24/20): door bottom vs drawn mode top: production {b896['clear_mode']:.2f} pt, 313f367 {p896['clear_mode']:.2f} pt, candidate {a896['clear_mode']:.2f} pt; "
    f"door top {b896['door_top']:.1f} / {p896['door_top']:.1f} / {a896['door_top']:.1f}")
say(f"vertical room impossible (first layout, full-size door cannot clear both top bar and drawn mode floor): {len(imposs)} windows, tallest {R['vertical_room_impossible']['tallest']} pt")
R['cases'] = len(rows); R['fails'] = FAIL; R['result'] = 'pass' if not FAIL else 'FAIL'
say(f"RESULT: {R['result']} ({len(rows)} layout cases; {len(touch_rows)} touch layouts; {len(FAIL)} fails){'' if not FAIL else ': ' + '; '.join(map(str, FAIL[:4]))}")
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'audit_results.json'), 'w').write(json.dumps(R, indent=1, default=str) + '\n')
open(os.path.join(out, 'audit_output.txt'), 'w').write('\n'.join(lines) + '\n')
sys.exit(0 if not FAIL else 1)
