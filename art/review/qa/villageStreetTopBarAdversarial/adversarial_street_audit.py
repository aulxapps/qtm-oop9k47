#!/usr/bin/env python3
"""Adversarial audit of the Alphabet Village street/top-bar layout candidate (claude/village-street-topbar-fix @ 313f367).

Review only; stdlib only; offline; deterministic. Nothing in the repo is written except this folder's outputs.
Independence: the candidate's Python mirror (scripts/check_village_street_layout.py) is NOT imported. Every bound is
derived here from the Swift/SwiftUI source at the pinned commits, each fragment asserted verbatim:
  * back button  GamePlayerView: 72x72, .padding(.leading, 14 + SafeArea.leading), .padding(.top, 10 + SafeArea.top),
                 topLeading in a full-window ZStack (.ignoresSafeArea) -> SwiftUI y-down, converted to scene y-up;
                 tap nudge .scaleEffect(1.12) about its centre;
  * stars        five 44x44 sprites at x = (k-2)*50 in `hud`, placed by layoutControls at L.hud*k under cam.setScale(k);
  * mode button  150x70 shape at L.mode (drawn) and the touch circle hypot(..)/cam.xScale < modeHitRadius (70 pt),
                 checked in touchesBegan BEFORE the street pan / house tap;
  * doors        makeHouse: node at (i*spacing, groundY) in `street` (origin), door anchor .zero, size (0.42, 0.5)*houseW,
                 position (-0.21, 0.02)*houseW; house tap zone in touchesEnded: |dx| < 0.55 houseW,
                 groundY-20 < y < groundY+1.3 houseW;
  * camera       built: position (house0.x + 0.6 spacing, 0), scale 1, designSize = build size; pans change only x,
                 clamped to [house0.x, house25.x]; didChangeSize = refitForWindowChange (scale max(dW/W, dH/H)) +
                 layoutControls; screen = (world - cam.position) / scale (SpriteKit camera, y up, origin = view centre).
The candidate's streetGroundY is evaluated by interpreting its own Swift body (extracted from the source), so source
mutations (tamper cases) are evaluated exactly the same way. Fails closed on any discrepancy.
Usage: python3 adversarial_street_audit.py <repo> <out_dir>"""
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

CAND = '313f36755ef608a87cd2da2c4cc5828af22cacb9'; BASE = '49326ac4a5487c8433b36b064008bad874e7e2ce'
P_SCENE = 'PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift'; P_LAYOUT = 'PoopMachine/Wonderverse/Logic/VillageControlsLayout.swift'
P_HOST = 'PoopMachine/Wonderverse/Library/GamePlayerView.swift'; P_KIT = 'PoopMachine/Wonderverse/Kit/WonderKit.swift'
P_WIN = 'scripts/check_carwash_layout.py'; P_SAFE = 'PoopMachine/Wonderverse/Library/LibraryView.swift'
repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
show = lambda ref, p: subprocess.check_output(['git', '-C', repo, 'show', f'{ref}:{p}'], stderr=subprocess.DEVNULL, env=ENV).decode()
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()
lines, R, FAIL = [], {}, []
def say(s=''): print(s); lines.append(s)
def need(cond, what):
    if not cond: FAIL.append(what)
    return bool(cond)

SRC = {p: show(CAND, p) for p in (P_SCENE, P_LAYOUT, P_HOST, P_KIT, P_WIN, P_SAFE)}
BSRC = {p: show(BASE, p) for p in (P_SCENE, P_LAYOUT)}
R['pins'] = {f'{CAND[:7]}:{p}': sha(t) for p, t in SRC.items()} | {f'{BASE[:7]}:{p}': sha(t) for p, t in BSRC.items()}

# ---------------- 1. runtime facts asserted verbatim in the source ----------------
FACTS = {
    P_HOST: ['.padding(.leading, 14 + SafeArea.leading)', '.padding(.top, 10 + SafeArea.top)', '.frame(width: 72, height: 72)',
             '.scaleEffect(pressing ? 0.9 : (nudge ? 1.12 : 1))', 'alignment: .topLeading', '.ignoresSafeArea()', 's.scaleMode = .resizeFill'],
    P_SCENE: ['camera = cam', 'addChild(street)', 'n.position = CGPoint(x: CGFloat(i) * spacing, y: groundY)',
              'door.size = CGSize(width: houseW * 0.42, height: houseW * 0.5); door.anchorPoint = .zero',
              'door.position = CGPoint(x: -houseW * 0.21, y: houseW * 0.02); door.zPosition = 2',
              'houseW = min(W * 0.56, 340)', 'spacing = houseW * 1.18',
              'groundY = VillageControlsLayout.streetGroundY(width: W, height: H,',
              'insets: .init(top: SafeArea.top, bottom: SafeArea.bottom, left: SafeArea.leading, right: SafeArea.trailing),',
              'cam.position = CGPoint(x: houses[0].node.position.x + spacing * 0.6, y: 0)',
              'if built { refitForWindowChange(); layoutControls() }',
              'if !built, size.width > 10 { build(); built = true; markLaidOut() }',
              'modeButton.setScale(k); modeButton.position = CGPoint(x: L.mode.x * k, y: L.mode.y * k)',
              'hud.setScale(k); hud.position = CGPoint(x: L.hud.x * k, y: L.hud.y * k)',
              's.size = CGSize(width: 44, height: 44); s.position = CGPoint(x: CGFloat(k - 2) * 50, y: 0)',
              'let mb = SKShapeNode(rectOf: CGSize(width: 150, height: 70), cornerRadius: 35)',
              'if hypot(cp.x - modeButton.position.x, cp.y - modeButton.position.y) / cam.xScale < VillageControlsLayout.modeHitRadius { toggleMode(); continue }',
              'if let h = houses.first(where: { abs($0.node.position.x - local.x) < houseW * 0.55 && local.y > groundY - 20 && local.y < groundY + houseW * 1.3 }) {',
              'cam.position.x = max(houses.first!.node.position.x, min(houses.last!.node.position.x, cam.position.x))',
              'hud.alpha = 0'],
    P_KIT: ['func markLaidOut() { designSize = size }', 'cam.setScale(max(designSize.width / size.width, designSize.height / size.height))'],
    P_LAYOUT: ['L.backButton = CGRect(x: -W / 2 + ins.left + 14, y: H / 2 - ins.top - 10 - 72, width: 72, height: 72)',
               'L.mode = CGPoint(x: W / 2 - ins.right - 12 - modeSize.width / 2, y: -H / 2 + ins.bottom + 12 + modeSize.height / 2)',
               'let rect = CGRect(x: -w / 2, y: H / 2 - preferredTop - h / 2, width: w, height: h)',
               'return rect.intersects(L.backButton.insetBy(dx: -8, dy: -8)) ? L.backButton.minY - 12 - h / 2 : H / 2 - preferredTop',
               'L.hud = CGPoint(x: 0, y: clearOfBack(hudSize.width, hudSize.height, preferredTop: max(70, ins.top + 40)))',
               'static let modeSize = CGSize(width: 150, height: 70)', 'static let modeHitRadius: CGFloat = 70',
               'static let hudSize = CGSize(width: 250, height: 44)'],
    P_SAFE: ['static var top: CGFloat { window?.safeAreaInsets.top ?? 44 }', 'static var bottom: CGFloat { window?.safeAreaInsets.bottom ?? 20 }']}
missing = [(p, f) for p, fs in FACTS.items() for f in fs if f not in SRC[p]]
need(not missing, f'source facts missing: {missing}')
cam_writes = sorted(set(re.findall(r'cam\.position(?:\.(\w))? *[-+]?=', SRC[P_SCENE])))
need(cam_writes == ['', 'x'], f'camera writes other than position(x, 0) / position.x: {cam_writes}')
need(not re.search(r'cam\.position\.y|street\.(position|setScale|run)', SRC[P_SCENE]), 'street or camera y moves at runtime')
need(BSRC[P_SCENE].count('groundY = -H * 0.18') == 1 and 'houseW = min(W * 0.56, 340)' in BSRC[P_SCENE], 'baseline formulas not as audited')
R['source_facts'] = {'asserted': sum(len(v) for v in FACTS.values()), 'missing': missing, 'camera_writes': cam_writes}
say(f"source facts @ {CAND[:7]}: {R['source_facts']['asserted'] - len(missing)}/{R['source_facts']['asserted']} asserted verbatim; camera writes only position(x, y: 0) and position.x: {cam_writes == ['', 'x']}")

# ---------------- 2. independent geometry (scene y up, origin = view centre) ----------------
def rect_intersects(a, b):   # CGRect.intersects: positive-area overlap
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
def layout(W, H, ins):
    t, b, l, r = ins
    back = (-W / 2 + l + 14, H / 2 - t - 82, -W / 2 + l + 86, H / 2 - t - 10)
    pt = max(70, t + 40); rc = (-125, H / 2 - pt - 22, 125, H / 2 - pt + 22)
    hud_y = back[1] - 12 - 22 if rect_intersects(rc, (back[0] - 8, back[1] - 8, back[2] + 8, back[3] + 8)) else H / 2 - pt
    mode = (W / 2 - r - 12 - 75, -H / 2 + b + 12 + 35)
    return NS(backButton=NS(minY=back[1]), hud=NS(y=hud_y), mode=NS(y=mode[1]), back=back, hud_y=hud_y, mode_c=mode)
def back_from_swiftui(W, H, ins):
    """GamePlayerView: topLeading padding in SwiftUI points (y down) -> scene y up (origin centre)."""
    t, b, l, r = ins; x0, y0_down = 14 + l, 10 + t
    return (x0 - W / 2, H / 2 - (y0_down + 72), x0 + 72 - W / 2, H / 2 - y0_down)
NUDGE = 72 * (1.12 - 1) / 2                      # 4.32 pt beyond each edge while nudged

def candidate_fn(layout_src):
    """compile streetGroundY from the Swift source text (tampering = editing that text)."""
    consts = {k: float(v) for k, v in re.findall(r'(\w+): CGFloat = ([\d.]+)', layout_src)}
    body = layout_src[layout_src.index('static func streetGroundY'):]
    body = body[body.index('{') + 1:body.index('\n    }')]
    py = []
    for ln in body.strip().splitlines():
        ln = ln.strip().replace('compute(width: W, height: H, insets: ins)', 'layout(W, H, ins)')
        ln = re.sub(r'^let ', '', ln); ln = re.sub(r'^return ', '__ret = ', ln)
        py.append(ln)
    code = compile('\n'.join(py), 'streetGroundY.swift', 'exec')
    def f(W, H, ins, houseW):
        ns = dict(consts, W=W, H=H, ins=ins, houseW=houseW, min=min, max=max, layout=layout,
                  hudSize=NS(width=250, height=44), modeSize=NS(width=150, height=70))
        exec(code, ns); return ns['__ret']
    return f
GROUND = candidate_fn(SRC[P_LAYOUT])
def house_w(W): return min(W * 0.56, 340)
def build(W, H, ins, ground_fn=None, baseline=False):
    hw = house_w(W); g = -H * 0.18 if baseline else (ground_fn or GROUND)(W, H, ins, hw)
    return NS(W=W, H=H, ins=ins, hw=hw, g=g, sp=hw * 1.18, camx=0.6 * hw * 1.18)
def shown(st, W, H, ins, camx=None):
    """screen-space bounds after the scene (built `st`) is shown in a W x H window (didChangeSize: refit + controls)."""
    k = max(st.W / W, st.H / H) if (W, H) != (st.W, st.H) else 1.0
    cx = st.camx if camx is None else camx
    L = layout(W, H, ins); back = back_from_swiftui(W, H, ins)
    door = lambda i: ((i * st.sp - 0.21 * st.hw - cx) / k, (st.g + 0.02 * st.hw) / k, (i * st.sp + 0.21 * st.hw - cx) / k, (st.g + 0.52 * st.hw) / k)
    tapzone = lambda i: ((i * st.sp - 0.55 * st.hw - cx) / k, (st.g - 20) / k, (i * st.sp + 0.55 * st.hw - cx) / k, (st.g + 1.3 * st.hw) / k)
    stars = (-122, L.hud_y - 22, 122, L.hud_y + 22)
    mode = (L.mode_c[0] - 75, L.mode_c[1] - 35, L.mode_c[0] + 75, L.mode_c[1] + 35)
    return NS(k=k, L=L, back=back, stars=stars, mode=mode, mode_hit=(L.mode_c, 70.0), door=door, tapzone=tapzone,
              door_band=((st.g + 0.02 * st.hw) / k, (st.g + 0.52 * st.hw) / k), door_w=0.42 * st.hw / k)

# ---------------- 3. invariants ----------------
EPS = 1e-4   # pt; one tolerance for every geometric comparison (far below a pixel)
def assess(st, W, H, ins, base_st=None):
    s = shown(st, W, H, ins); lo, hi = s.door_band
    out = dict(door_top=hi, door_bottom=lo, back_bottom=s.back[1], back_bottom_nudged=s.back[1] - NUDGE, stars_bottom=s.stars[1],
               mode_top=s.mode[3], mode_hit_top=s.L.mode_c[1] + 70, door_w=s.door_w,
               clear_back=s.back[1] - hi, clear_back_nudged=s.back[1] - NUDGE - hi, clear_stars=s.stars[1] - hi, clear_mode=lo - s.mode[3])
    return out
def room_fits(W, H, ins, st):   # can a full-size door sit between top bar (8 / 4 pt) and mode (4 pt) at all?
    s = shown(st, W, H, ins); top = min(s.back[1] - 8, s.L.hud_y - 22 - 4); return top - (s.mode[3] + 4) >= 0.5 * st.hw / s.k - EPS

def check_case(name, built_w, shown_w, rows, ground_fn=None, strict=True):
    """built in built_w, shown in shown_w. Problems are tagged:
       CONTRACT  first layout (built == shown) misses the candidate's own promise (8 / 4 / 4 pt, unchanged normal layout)
       REG       the candidate is worse than the baseline on some control (a regression)
       RESIZE    after a live resize the promise is not met, but the candidate is no worse than the baseline"""
    (Wb, Hb, ib), (Ws, Hs, is_) = built_w, shown_w
    c = build(Wb, Hb, ib, ground_fn); b = build(Wb, Hb, ib, baseline=True)
    a, o = assess(c, Ws, Hs, is_), assess(b, Ws, Hs, is_)
    first = built_w == shown_w; tag = 'CONTRACT' if first else 'RESIZE'
    p = []
    fits = room_fits(Ws, Hs, is_, c)
    if fits and strict:
        if a['clear_back'] < 8 - EPS: p.append(f"{tag}: door top within 8 pt of the back button ({a['clear_back']:.2f})")
        if a['clear_back_nudged'] < 0 - EPS: p.append(f'{tag}: door reaches the nudged back button')
        if a['clear_stars'] < 4 - EPS: p.append(f"{tag}: door top within 4 pt of the stars ({a['clear_stars']:.2f})")
    if a['door_top'] > o['door_top'] + EPS: p.append('REG: door top higher than baseline')
    if o['clear_mode'] >= 4 - EPS and a['clear_mode'] < 4 - EPS: p.append(f"REG: door now within 4 pt of the drawn mode button ({a['clear_mode']:.2f}, baseline {o['clear_mode']:.2f})")
    ob = assess(b, Wb, Hb, ib)                       # 'normal' is decided where the street line is computed: the build window
    if ob['clear_back'] >= 8 - EPS and ob['clear_stars'] >= 4 - EPS and abs(c.g - b.g) > EPS: p.append(f'CONTRACT: normal layout changed (line {b.g:.2f} -> {c.g:.2f})')
    if a['door_w'] < 44 - EPS and o['door_w'] >= 44 - EPS: p.append('REG: door below 44 pt where baseline was not')
    rows.append(dict(case=name, built=built_w, shown=shown_w, fits=fits, cand={k: round(v, 3) for k, v in a.items()},
                     base={k: round(v, 3) for k, v in o.items()}, line=(round(b.g, 3), round(c.g, 3)), problems=p))
    return [x for x in p if not x.startswith('RESIZE')]

WIN = {}
exec(compile(SRC[P_WIN][SRC[P_WIN].index('WINDOWS = {'):SRC[P_WIN].index('}', SRC[P_WIN].index('WINDOWS = {')) + 1], P_WIN, 'exec'), {}, WIN)
WINDOWS = WIN['WINDOWS']
rows = []

# 3a. sign / Y-axis proof on the reported case
se = WINDOWS['iPhone SE landscape']; sb, sc = build(*se, baseline=True), build(*se)
ab, ac = assess(sb, *se), assess(sc, *se)
back_sw = back_from_swiftui(*se); back_lay = layout(*se).back
ydown = lambda y, H=se[1]: H / 2 - y
sign_ok = (abs(ab['door_top'] - 109.3) < 0.05 and abs(ac['door_top'] - 91.5) < 0.05 and ac['clear_back'] > ab['clear_back'] and ac['clear_stars'] > ab['clear_stars']
           and ydown(ac['door_top']) > ydown(ab['door_top']) and ydown(ab['back_bottom']) < ydown(ac['door_top']) and back_sw == back_lay)
need(sign_ok, 'Y-axis / sign proof failed')
R['sign_proof'] = dict(window='iPhone SE landscape 667x375 (0,0,0,0)', door_top_scene_y_up=(round(ab['door_top'], 2), round(ac['door_top'], 2)),
                       door_top_swiftui_y_down=(round(ydown(ab['door_top']), 2), round(ydown(ac['door_top']), 2)),
                       back_button_scene=[round(v, 2) for v in back_sw], back_bottom_swiftui_y_down=round(ydown(back_sw[1]), 2),
                       clearance_back=(round(ab['clear_back'], 2), round(ac['clear_back'], 2)), clearance_stars=(round(ab['clear_stars'], 2), round(ac['clear_stars'], 2)),
                       swiftui_back_equals_layout_model=back_sw == back_lay, ok=sign_ok)
say(f"sign proof (SE landscape): door top {ab['door_top']:.1f} -> {ac['door_top']:.1f} (scene y up) = {ydown(ab['door_top']):.1f} -> {ydown(ac['door_top']):.1f} pt from the top (SwiftUI y down); "
    f"back button bottom {ydown(back_sw[1]):.1f} pt from the top; clearance to back {ab['clear_back']:.1f} -> {ac['clear_back']:.1f}, to stars {ab['clear_stars']:.1f} -> {ac['clear_stars']:.1f}; "
    f"SwiftUI back button == layout model: {back_sw == back_lay}; OK {sign_ok}")

# 3b. the 14 reviewed windows (first layout) + every pair (both resize directions)
p14 = {n: check_case(f'14:{n}', v, v, rows) for n, v in WINDOWS.items()}
pairs = {f'{a}->{b}': check_case(f'pair:{a}->{b}', WINDOWS[a], WINDOWS[b], rows) for a, b in itertools.permutations(WINDOWS, 2)}
changed = [n for n in WINDOWS if abs(build(*WINDOWS[n]).g - build(*WINDOWS[n], baseline=True).g) > EPS]
say(f"14 windows: problems {sum(bool(v) for v in p14.values())}; changed line only in {changed}; 182 resize pairs (both directions): problems {sum(bool(v) for v in pairs.values())}")

# 3c. window classes: phones both orientations (real iOS 26 sizes), iPad / Stage Manager, Duo fold / unfold, safe areas
PHONES = [(375, 667, 20, 0), (375, 812, 47, 34), (390, 844, 47, 34), (393, 852, 59, 34), (402, 874, 62, 34), (414, 896, 48, 34),
          (420, 912, 62, 34), (428, 926, 47, 34), (430, 932, 59, 34), (440, 956, 62, 34), (360, 780, 50, 34)]
cls = {'phone portrait': [], 'phone landscape': [], 'rotation': [], 'stage manager': [], 'stage manager resize': [], 'duo': [], 'duo fold': []}
for w, h, t, b in PHONES:
    por, lan = (w, h, (t, b, 0, 0)), (h, w, (0, 21 if b else 0, t if t > 20 else 0, t if t > 20 else 0))
    cls['phone portrait'].append(check_case(f'portrait {por}', por, por, rows)); cls['phone landscape'].append(check_case(f'landscape {lan}', lan, lan, rows))
    cls['rotation'] += [check_case(f'rotate {por}->{lan}', por, lan, rows), check_case(f'rotate {lan}->{por}', lan, por, rows)]
SM = [(Wd, Hd, ins) for Wd in range(320, 1377, 64) for Hd in range(375, 1377, 64) for ins in ((0, 0, 0, 0), (24, 20, 0, 0))]
for v in SM: cls['stage manager'].append(check_case(f'stage {v}', v, v, rows))
for i in range(0, len(SM), 3):
    a, b = SM[i], SM[(i * 7919 + 13) % len(SM)]
    if a != b: cls['stage manager resize'] += [check_case(f'stage {a}->{b}', a, b, rows), check_case(f'stage {b}->{a}', b, a, rows)]
DUO = [(390, 844, (59, 34, 0, 0)), (900, 860, (24, 20, 24, 0)), (900, 860, (24, 20, 0, 24)), (448, 860, (24, 20, 24, 0)), (860, 900, (24, 20, 0, 0))]
for v in DUO: cls['duo'].append(check_case(f'duo {v}', v, v, rows))
for a, b in itertools.permutations(DUO, 2): cls['duo fold'].append(check_case(f'duo {a}->{b}', a, b, rows))
say('classes: ' + '; '.join(f'{k} {len(v)} cases, problems {sum(bool(x) for x in v)}' for k, v in cls.items()))

# 3d. thresholds around the short-window branch and the mode floor (bisection; continuity)
def crit(W, ins, which):
    def f(H):
        st_b = build(W, H, ins, baseline=True); s = shown(st_b, W, H, ins)
        top = min(s.back[1] - 8, s.L.hud_y - 22 - 4)
        return (st_b.g + 0.52 * st_b.hw) - top if which == 'top' else (top - 0.52 * st_b.hw) - (s.mode[3] + 4 - 0.02 * st_b.hw)
    lo, hi = 300.0, 1400.0
    if (f(lo) > 0) == (f(hi) > 0): return None
    for _ in range(80):
        m = (lo + hi) / 2
        if (f(m) > 0) == (f(lo) > 0): lo = m
        else: hi = m
    return (lo + hi) / 2
thr = []
for W in (568, 667, 700, 812, 874, 932, 1024, 1376):
    for ins in ((0, 0, 0, 0), (0, 21, 47, 47), (0, 21, 62, 62), (24, 20, 0, 0)):
        for which in ('top', 'mode'):
            Hc = crit(W, ins, which)
            if Hc is None: continue
            gs = {}
            for d in (-1.0, -0.5, -0.01, -1e-6, 0.0, 1e-6, 0.01, 0.5, 1.0):
                H = Hc + d; gs[d] = build(W, H, ins).g
                thr.append(check_case(f'threshold {which} W{W} {ins} H{H:.6f}', (W, H, ins), (W, H, ins), rows))
            jumps = [abs(gs[b_] - gs[a_]) - 1.0 * abs(b_ - a_) for a_, b_ in zip(sorted(gs), sorted(gs)[1:])]   # Lipschitz: |dg| <= |dH| (slopes 0.18 / 0.5)
            need(max(jumps) <= 1e-6, f'discontinuity at {which} threshold W{W} {ins} H*={Hc:.4f}')
say(f"thresholds: {len(thr)} cases at +-1, 0.5, 0.01, 1e-6 pt around each branch point; problems {sum(bool(x) for x in thr)}; line continuous across every branch: {not any('discontinuity' in f for f in FAIL)}")

# 3e. repeated resize idempotence, camera scale/translation, horizontal scrolling, nudge, 44-pt reachability
rng = random.Random(20261209); idem = True; scroll_ok = True; walks = 0
POOL = list(WINDOWS.values()) + SM[::7] + DUO
for _ in range(400):
    start = rng.choice(POOL); st = build(*start); path = [rng.choice(POOL) for _ in range(rng.randint(2, 7))] + [start]
    for v in path: walks += 1; _ = shown(st, *v)
    back_home = shown(st, *start); first = shown(st, *start)
    idem &= back_home.door_band == first.door_band and back_home.k == 1.0
    for camx in (0.0, st.camx, st.sp * 3.3, st.sp * 25):                    # anywhere in the clamped scroll range
        scroll_ok &= shown(st, *start, camx=camx).door_band == first.door_band
need(idem, 'repeated resize not idempotent'); need(scroll_ok, 'horizontal scrolling changes the vertical door band')
nudge_ok = all(r['cand']['clear_back_nudged'] >= -EPS for r in rows if r['fits'] and not r['problems'] and r['case'].startswith('14:'))
need(nudge_ok, 'nudged back button reaches a door')
# every door slides across the whole screen width at some scroll position -> any vertical-band overlap is a real overlap
st_se = build(*se); xs = [shown(st_se, *se, camx=c).door(5)[0] for c in (st_se.sp * 0, st_se.sp * 25)]
sweep_ok = min(xs) <= -se[0] / 2 and max(xs) >= se[0] / 2
need(sweep_ok, 'scroll range does not carry doors across the screen')
reach = [r for r in rows if r['cand']['door_w'] < 44 - EPS]
say(f"resize walks: 400 seeded walks ({walks} steps), return-to-start identical: {idem}; camera x scroll never moves doors vertically: {scroll_ok}; "
    f"doors sweep the full width: {sweep_ok}; nudge (4.32 pt) covered by the 8 pt clearance: {nudge_ok}; cases with doors < 44 pt: {len(reach)} (all pre-existing: {all(r['base']['door_w'] < 44 - EPS for r in reach)})")

# 3f. seeded fuzz: realistic live resizes (iPad / Stage Manager windows keep their insets) and arbitrary stress pairs
fz_real, fz_any = [], []
for i in range(1500):
    ins = rng.choice([(0, 0, 0, 0), (24, 20, 0, 0)])
    a = (round(rng.uniform(320, 1376), 3), round(rng.uniform(375, 1376), 3), ins); b = (round(rng.uniform(320, 1376), 3), round(rng.uniform(375, 1376), 3), ins)
    fz_real += [check_case(f'real {a}', a, a, rows), check_case(f'real resize {a}->{b}', a, b, rows)]
for i in range(1000):
    W = rng.choice([rng.uniform(320, 1400), rng.uniform(560, 960)]); H = rng.choice([rng.uniform(340, 1400), rng.uniform(360, 460)])
    ins = rng.choice([(0, 0, 0, 0), (20, 0, 0, 0), (24, 20, 0, 0), (0, 21, 47, 47), (0, 21, 62, 62), (59, 34, 0, 0), (24, 20, 24, 0), (0, 21, 0, 59)])
    v = (round(W, 3), round(H, 3), ins); u = (round(rng.uniform(320, 1400), 3), round(rng.uniform(340, 1400), 3), ins)
    fz_any += [check_case(f'stress {v}', v, v, rows), check_case(f'stress resize {v}->{u}', v, u, rows)]
BAND = [(Wd, Hd, ins) for Wd in range(320, 1377, 64) for Hd in range(375, 461, 5) for ins in ((0, 0, 0, 0), (24, 20, 0, 0))]
fz_band = []
for i in range(20000):                                   # short iPad / Stage Manager windows resized among themselves (same insets)
    a = BAND[rng.randrange(len(BAND))]; b = BAND[rng.randrange(len(BAND))]
    if b[2] != a[2]: b = (b[0], b[1], a[2])
    if a != b: fz_band.append(check_case(f'band resize {a}->{b}', a, b, rows))
say(f'seeded fuzz (seed 20261209): realistic iPad windows + resizes {len(fz_real)} cases, contract/regression problems {sum(bool(x) for x in fz_real)}; '
    f'short-window band resizes {len(fz_band)} cases, problems {sum(bool(x) for x in fz_band)}; '
    f'arbitrary stress {len(fz_any)} cases, contract/regression problems {sum(bool(x) for x in fz_any)}')

# ---------------- 4. findings beyond the candidate's own contract ----------------
F = {}
hit = [r for r in rows if r['shown'] == r['built'] and r['cand']['door_bottom'] < r['cand']['mode_hit_top'] - EPS and r['base']['door_bottom'] >= r['base']['mode_hit_top'] - EPS]
F['mode_touch_circle'] = dict(
    claim='the candidate keeps doors 4 pt above the DRAWN mode button (150x70) but touchesBegan takes any touch within 70 pt of its centre first',
    first_layout_cases_where_candidate_newly_puts_door_art_inside_the_touch_circle=len(hit),
    examples=[(r['case'], round(r['cand']['door_bottom'], 1), round(r['cand']['mode_hit_top'], 1), round(r['base']['door_bottom'], 1)) for r in hit[:4]],
    impact='taps on the lowest few pt of a door scrolled to the bottom-right toggle the mode instead of opening the house; the house tap zone itself '
           '(groundY-20 ...) already overlapped that circle at the baseline, so this is a visual/touch mismatch on the door art, not a new unreachable control')
tz = [r for r in rows if r['case'].startswith('14:')]
F['house_tap_zone'] = dict(claim='doors are not hit-tested: touchesEnded opens a house anywhere in |dx| < 0.55 houseW, groundY-20 < y < groundY+1.3 houseW',
                           note='so the candidate is a VISUAL separation of door art from the top bar; the house tap zone (and the house roof / window peek art) still '
                                'reaches under the top bar on iPhone SE landscape at baseline and candidate alike (tap zone top '
                                f"{(sc.g + 1.3 * sc.hw):.1f} pt vs screen top {se[1] / 2:.1f}); the SwiftUI back button sits above the SpriteView and still wins its own taps")
F['runtime_dependencies_not_modelled'] = [
    'SafeArea.* is read from the key window when build() runs (didMove, size.width > 10); with no key window it falls back to top 44 / bottom 20, and a build '
    'during a transient size or before the window has its final insets fixes groundY from those values (camera refit later only rescales)',
    'build-time size: designSize is whatever size the scene had at its first didMove; the SpriteView may present at an intermediate size during a transition',
    'Stage Manager / Split View inset values and minimum window heights are assumed from the 14 reviewed windows, not measured',
    'hud is invisible at first (alpha 0) and fades in later; the stars clearance applies whenever it shows',
    'SpriteKit camera transform (screen = (world - camera) / scale, camera children counter-scaled by setScale(k)) is standard SpriteKit behaviour, not executed here']
R['findings'] = F
say(f"finding: drawn-vs-touch mode button: {len(hit)} first-layout cases where the candidate moves door art into the 70 pt mode touch circle (e.g. {F['mode_touch_circle']['examples'][:1]})")

# ---------------- 5. tamper: mutated candidate sources must be rejected ----------------
LS = SRC[P_LAYOUT]
TAMPER = {
    'T1 sign of the usual line reversed': ('let usual = -H * groundFraction', 'let usual = H * groundFraction'),
    'T2 offset direction reversed (door top added)': ('topBar - doorTopFraction * houseW', 'topBar + doorTopFraction * houseW'),
    'T3 back-button clearance removed': ('doorBackClearance: CGFloat = 8', 'doorBackClearance: CGFloat = 0'),
    'T4 stars clearance removed': ('doorStarsClearance: CGFloat = 4', 'doorStarsClearance: CGFloat = 0'),
    'T5 mode clearance removed': ('doorModeClearance: CGFloat = 4', 'doorModeClearance: CGFloat = 0'),
    'T6 normal layout changed (0.18 -> 0.17)': ('groundFraction: CGFloat = 0.18', 'groundFraction: CGFloat = 0.17'),
    'T7 mode floor dropped (no max)': ('return max(min(usual, topBar - doorTopFraction * houseW), min(usual, modeTop - doorBottomFraction * houseW))',
                                       'return min(usual, topBar - doorTopFraction * houseW)'),
    'T8 lowers every window by 1 pt': ('let usual = -H * groundFraction', 'let usual = -H * groundFraction - 1'),
}
def run_suite(ground_fn):
    rr, bad = [], 0
    for n, v in WINDOWS.items(): bad += bool(check_case(n, v, v, rr, ground_fn))
    for a, b in itertools.permutations(WINDOWS, 2): bad += bool(check_case(f'{a}->{b}', WINDOWS[a], WINDOWS[b], rr, ground_fn))
    for v in SM[::5] + DUO: bad += bool(check_case(str(v), v, v, rr, ground_fn))
    for w, h, t, b in PHONES: bad += bool(check_case(f'{w}x{h}', (h, w, (0, 21 if b else 0, t if t > 20 else 0, t if t > 20 else 0)), (h, w, (0, 21 if b else 0, t if t > 20 else 0, t if t > 20 else 0)), rr, ground_fn))
    for W_ in (700, 1024):                                  # the band where each clearance binds (top inset >= 7 pt: back button)
        for H_ in range(376, 431, 3):
            for ins_ in ((24, 20, 0, 0), (0, 0, 0, 0)): bad += bool(check_case(f'band {W_}x{H_} {ins_}', (W_, H_, ins_), (W_, H_, ins_), rr, ground_fn))
    sb_ = build(*se, ground_fn=ground_fn); bad += 0 if abs((sb_.g + 0.52 * sb_.hw) - 91.5) < 0.05 else 1
    return bad
tam = {}
for k, (a, b) in TAMPER.items():
    assert LS.count(a) == 1, k
    tam[k] = run_suite(candidate_fn(LS.replace(a, b)))
# T9 oscillation: a didChangeSize that also re-derives the street line must be rejected by the source facts (unmodelled resize path)
osc = SRC[P_SCENE].replace('if built { refitForWindowChange(); layoutControls() }', 'if built { refitForWindowChange(); groundY = -groundY; layoutControls() }')
tam['T9 oscillating resize (groundY flips on every didChangeSize)'] = int('if built { refitForWindowChange(); layoutControls() }' not in osc)
genuine = run_suite(GROUND)
tamper_ok = genuine == 0 and all(v > 0 for v in tam.values())
need(tamper_ok, f'tamper not detected or genuine candidate failing: genuine {genuine}, {tam}')
R['tamper'] = {'genuine_candidate_problems': genuine, **tam}
say('tamper (each must be rejected): ' + '; '.join(f"{k.split(' ')[0]} {'rejected' if v else 'MISSED'} ({v})" for k, v in tam.items()) + f'; genuine candidate problems {genuine}')

# ---------------- 6. summary ----------------
cat = {k: [r for r in rows if any(p_.startswith(k) for p_ in r['problems'])] for k in ('CONTRACT', 'REG', 'RESIZE')}
resize_pre = [r for r in cat['RESIZE'] if abs(r['line'][0] - r['line'][1]) < EPS]
R['candidate_verdict'] = {
    'first_layout_contract_breaches': len(cat['CONTRACT']), 'regressions_vs_baseline': len(cat['REG']),
    'regression_examples': [(r['case'], [p_ for p_ in r['problems'] if p_.startswith('REG')]) for r in cat['REG'][:6]],
    'resize_shortfalls': len(cat['RESIZE']), 'resize_shortfalls_identical_to_baseline': len(resize_pre),
    'resize_shortfalls_improved_but_not_cleared': len(cat['RESIZE']) - len(resize_pre),
    'resize_examples': [(r['case'], r['problems']) for r in cat['RESIZE'][:4]]}
regs = cat['REG']
if regs:
    cmv = [r['cand']['clear_mode'] for r in regs]
    R['candidate_verdict']['regression_class'] = dict(
        what='door bottom closer than 4 pt to the DRAWN mode button after a live resize (baseline kept >= 4 pt)',
        count=len(regs), all_after_resize=all(r['built'] != r['shown'] for r in regs),
        all_to_a_shorter_window=all(r['shown'][1] < r['built'][1] for r in regs),
        all_built_with_lowered_line=all(abs(r['line'][0] - r['line'][1]) > EPS for r in regs),
        built_heights=[round(min(r['built'][1] for r in regs), 1), round(max(r['built'][1] for r in regs), 1)],
        shown_heights=[round(min(r['shown'][1] for r in regs), 1), round(max(r['shown'][1] for r in regs), 1)],
        worst_clearance_pt=round(min(cmv), 3), actual_overlaps=sum(c < 0 for c in cmv),
        cause='streetGroundY runs once at build; didChangeSize only rescales the camera, so a street lowered for a short window keeps its line when the '
              'window gets shorter still, and the new (higher) mode button meets the lowered doors')
need(not cat['CONTRACT'], f"{len(cat['CONTRACT'])} first-layout contract breaches")
R['cases'] = len(rows)
R['matrix_14'] = [dict(window=r['case'][3:], line=r['line'], door_top=(r['base']['door_top'], r['cand']['door_top']), back_bottom=r['cand']['back_bottom'],
                       stars_bottom=r['cand']['stars_bottom'], mode_top=r['cand']['mode_top'], mode_touch_top=r['cand']['mode_hit_top'],
                       door_bottom=(r['base']['door_bottom'], r['cand']['door_bottom']), door_w=r['cand']['door_w']) for r in rows if r['case'].startswith('14:')]
v = R['candidate_verdict']
say(f"CANDIDATE: first-layout contract breaches {v['first_layout_contract_breaches']}; regressions vs baseline {v['regressions_vs_baseline']} "
    f"(e.g. {v['regression_examples'][:2]}); resize shortfalls {v['resize_shortfalls']} "
    f"({v['resize_shortfalls_identical_to_baseline']} identical to baseline, {v['resize_shortfalls_improved_but_not_cleared']} improved but not cleared)")
if regs:
    rc = R['candidate_verdict']['regression_class']
    say(f"REGRESSION CLASS (confirmed): {rc['count']} cases, all after a live resize to a shorter window from a street lowered at build "
        f"({rc['all_after_resize']}, {rc['all_to_a_shorter_window']}, {rc['all_built_with_lowered_line']}); built H {rc['built_heights']}, shown H {rc['shown_heights']}; "
        f"worst door-to-drawn-mode clearance {rc['worst_clearance_pt']} pt, actual overlaps {rc['actual_overlaps']}")
R['fails'] = FAIL; R['result'] = 'pass' if not FAIL else 'FAIL'
say(f"AUDIT RESULT: {R['result']} (harness consistency: source facts, sign proof, thresholds, idempotence, tamper detection; {len(rows)} cases; {len(FAIL)} fails)"
    f"{'' if not FAIL else ': ' + '; '.join(FAIL[:5])}")
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'audit_results.json'), 'w').write(json.dumps(R, indent=1, default=str) + '\n')
open(os.path.join(out, 'audit_output.txt'), 'w').write('\n'.join(lines) + '\n')
sys.exit(0 if not FAIL else 1)
