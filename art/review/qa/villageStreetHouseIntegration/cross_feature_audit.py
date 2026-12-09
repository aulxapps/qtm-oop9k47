#!/usr/bin/env python3
"""Cross-feature audit of the Alphabet Village integration candidate: tracked house containers (53a0d57) together with
the short-window street line, door-vs-mode touch priority and resize recompute (313f367 + a432abf). Review only, stdlib.

The EXPECTED behaviour is an independent contract written here (rendered street + drawn controls + the stated rules);
the CANDIDATE behaviour is derived from the Swift source of the tree under test (House binding, street-line body,
modeTakesTouch body, resize path, halo/cancel lines) and replayed on the same seeded sequences. Every variant must
match the contract exactly; the tampers (either fix dropped, detached node, stale resize, drifting resize, old
circular priority, shared node) must not.
Usage: python3 cross_feature_audit.py <repo> <out_dir>"""
import json
import math
import os
import random
import re
import subprocess
import sys
from types import SimpleNamespace as NS

repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
P_SCENE = 'PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift'; P_LAYOUT = 'PoopMachine/Wonderverse/Logic/VillageControlsLayout.swift'
REFS = dict(production='49326ac4a5487c8433b36b064008bad874e7e2ce', house_only='53a0d57ca49267f87566a565979679b3fcfb8f3d',
            street_only='a432abfb24c982c16c90fe91d8ca115fdd1ecc86')
show = lambda ref, p: subprocess.check_output(['git', '-C', repo, 'show', f'{ref}:{p}'], stderr=subprocess.DEVNULL).decode()
N, EPS = 26, 1e-6
WIN = {}
_w = open(os.path.join(repo, 'scripts/check_carwash_layout.py')).read()
exec(compile(_w[_w.index('WINDOWS = {'):_w.index('}', _w.index('WINDOWS = {')) + 1], 'windows', 'exec'), {}, WIN)
WINDOWS = WIN['WINDOWS']


# ---------------- contract (independent of the source under test) ----------------
def layout(W, H, ins):
    t, b, l, r = ins
    back = (-W / 2 + l + 14, H / 2 - t - 82, -W / 2 + l + 86, H / 2 - t - 10)
    pt = max(70, t + 40); hud = (-125, H / 2 - pt - 22, 125, H / 2 - pt + 22)
    hits = hud[0] < back[2] + 8 and back[0] - 8 < hud[2] and hud[1] < back[3] + 8 and back[1] - 8 < hud[3]
    hud_y = back[1] - 34 if hits else H / 2 - pt
    return NS(back_bottom=back[1], stars_bottom=hud_y - 22, mode=(W / 2 - r - 12 - 75, -H / 2 + b + 47))
def contract_line(W, H, ins, hw, usual):
    """street line in screen points: usual, lowered only so door tops clear back-8 / stars-4, never below mode top+4."""
    L = layout(W, H, ins); top = min(L.back_bottom - 8, L.stars_bottom - 4); floor_ = L.mode[1] + 35 + 4
    return max(min(usual, top - 0.52 * hw), min(usual, floor_ - 0.02 * hw))
def on_capsule(p, m):
    dx, dy = abs(p[0] - m[0]), abs(p[1] - m[1])
    return dx <= 77.5 and dy <= 37.5 and (dx <= 40 or (dx - 40) ** 2 + dy ** 2 <= 37.5 ** 2)


class Contract:
    """what a child should get: the rendered street, the drawn controls and the agreed precedence."""
    tracked, resize, rule = 'container', 'genuine', 'priority'


# ---------------- candidate derived from source ----------------
def compile_fn(layout_src, name, args):
    body = layout_src[layout_src.index(f'static func {name}'):]; body = body[body.index('{') + 1:body.index('\n    }')]
    py = [f'def _f({args}):']
    for ln in body.strip().splitlines():
        ln = ln.strip().replace('compute(width: W, height: H, insets: ins)', 'L_(W, H, ins)')
        g = re.match(r'guard (.+) else \{ return (true|false) \}$', ln)
        if g: ln = f'if not ({g.group(1)}): return {g.group(2).capitalize()}'
        ln = re.sub(r'^let (\w+) = (.+), (\w+) = (.+)$', r'\1 = \2; \3 = \4', ln); ln = re.sub(r'^let ', '', ln)
        ln = re.sub(r'(\w+) \?\? (.+)$', r'(\1 if \1 is not None else \2)', ln)
        ln = ln.replace('.squareRoot()', ' ** 0.5').replace('||', ' or ').replace('&&', ' and ').replace('modeCentre: m', 'm')
        ln = re.sub(r'!(\w)', r'not \1', ln).replace('true', 'True').replace('false', 'False')
        py.append('    ' + ln)
    consts = {k: float(v) for k, v in re.findall(r'(\w+): CGFloat = ([\d.]+)', layout_src)}
    def L_(W, H, ins):
        L = layout(W, H, ins)
        return NS(backButton=NS(minY=L.back_bottom), hud=NS(y=L.stars_bottom + 22), mode=NS(y=L.mode[1]))
    ns = dict(consts, L_=L_, min=min, max=max, hudSize=NS(width=250, height=44), modeSize=NS(width=150, height=70),
              isOnModeSurface=lambda p, m: on_capsule((p.x, p.y), (m.x, m.y)))
    exec('\n'.join(py), ns); return ns['_f']


def derive(scene, lay):
    cls = scene[scene.index('private final class House {'):]; cls = cls[:cls.index('\n    }\n')]
    ret = re.search(r'return House\(index: ([^,]+), (?:node: ([^,]+), )?body: body, door: door\)', scene)
    if 'let node = SKNode()' in cls: tracked = 'detached'
    elif 'let node: SKNode' in cls and ret and ret.group(2): tracked = 'container' if ret.group(2).strip() == 'n' else 'shared'
    else: tracked = 'unknown'
    if 'groundY = VillageControlsLayout.streetGroundY(' in scene:
        g = compile_fn(lay, 'streetGroundY', 'W, H, ins, houseW, preferred=None')
        first = lambda W, H, ins, hw: g(W, H, ins, hw)
    else: first = lambda W, H, ins, hw: -H * 0.18; g = None
    dcs = re.search(r'override func didChangeSize\(_ oldSize: CGSize\) \{(.*?)\n    \}', scene, re.S).group(1)
    if 'relayoutStreetLine()' in dcs:
        arg = re.search(r'usual: (.+?)\)\n', scene[scene.index('private func relayoutStreetLine'):]).group(1).strip()
        resize = 'genuine' if arg == '-designSize.height * VillageControlsLayout.groundFraction / k' else 'drift' if 'groundY' in arg else 'unknown'
    else: resize = 'stale'
    rebuild = 'build()' in dcs
    if 'VillageControlsLayout.modeTakesTouch(p, modeCentre: m, onVisibleDoor: door != nil)' in scene:
        mt = compile_fn(lay, 'modeTakesTouch', 'p, m, onVisibleDoor')
        rule = lambda p, m, door: mt(NS(x=p[0], y=p[1]), NS(x=m[0], y=m[1]), door)
    else: rule = lambda p, m, door: math.hypot(p[0] - m[0], p[1] - m[1]) < 70
    halo = 'haloDoorHouse = door' in scene and 'if let h = haloDoor { openRoom(h); return }' in scene
    halo_cancel = 'panTouch = nil; haloDoorHouse = nil' in scene
    moves_parent = 'for h in houses { h.door.parent?.position.y = groundY }' in scene
    return NS(tracked=tracked, first=first, g=g, resize=resize, rebuild=rebuild, rule=rule, halo=halo, halo_cancel=halo_cancel,
              moves_parent=moves_parent, summary=dict(tracked=tracked, resize=resize, rebuild=rebuild, halo=halo, halo_cancel=halo_cancel,
                                                     priority='modeTakesTouch' in scene, street_line='streetGroundY' in scene))


# ---------------- the street ----------------
class Street:
    def __init__(self, v, built, contract):
        Wb, Hb, ib = built; self.v, self.c = v, contract; self.built = built
        self.hw = min(Wb * 0.56, 340); self.sp = 1.18 * self.hw
        self.cont = [dict(id=i, x=i * self.sp, y=0.0) for i in range(N)]          # rendered containers (world)
        if contract: self.line = contract_line(Wb, Hb, ib, self.hw, -Hb * 0.18)
        else: self.line = v.first(Wb, Hb, ib, self.hw)
        for c in self.cont: c['y'] = self.line
        tr = 'container' if contract else v.tracked
        self.nodes = [self.cont[i] if tr == 'container' else (dict(id=f'd{i}', x=0.0, y=0.0) if tr == 'detached' else self.cont[0] if tr == 'shared' else None)
                      for i in range(N)]
        self.house_count = N
        self.W, self.H, self.ins, self.k = Wb, Hb, ib, 1.0
        self.cam = self.nodes[0]['x'] + 0.6 * self.sp; self.vel = 0.0; self.clamp()
        self.halo = None; self.pan = False; self.moved = False

    def clamp(self): self.cam = max(self.nodes[0]['x'], min(self.nodes[-1]['x'], self.cam))

    def resize(self, W, H, ins):
        Wb, Hb, _ = self.built; self.W, self.H, self.ins = W, H, ins
        self.k = k = max(Wb / W, Hb / H) if (W, H) != (Wb, Hb) else 1.0
        if self.c: s = contract_line(W, H, ins, self.hw / k, -Hb * 0.18 / k) if k != 1.0 or ins != self.built[2] else self.line_build()
        else:
            mode = self.v.resize
            if mode == 'stale': s = self.line / k
            elif mode == 'genuine': s = self.v.g(W, H, ins, self.hw / k, -Hb * 0.18 / k) if self.v.g else -Hb * 0.18 / k
            elif mode == 'drift': s = self.v.g(W, H, ins, self.hw / k, self.line / k)
            else: s = float('nan')
            if self.v.rebuild: self.house_count += N
        self.line = s * k
        if self.c or self.v.moves_parent:
            for c in self.cont: c['y'] = self.line

    def line_build(self):
        Wb, Hb, ib = self.built; return contract_line(Wb, Hb, ib, self.hw, -Hb * 0.18)

    # rendered geometry in screen points
    def door_rect(self, i):
        c = self.cont[i]; x = (c['x'] - self.cam) / self.k; y = c['y'] / self.k; hw = self.hw / self.k
        return (x - 0.21 * hw, y + 0.02 * hw, x + 0.21 * hw, y + 0.52 * hw)
    def door_under(self, p):
        for i in range(N):
            r = self.door_rect(i)
            if r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]: return i
        return None
    def zone_under(self, p):
        for i in range(N):
            c = self.cont[i]; x = (c['x'] - self.cam) / self.k
            if abs(x - p[0]) < 0.55 * self.hw / self.k and (c['y'] - 20) / self.k < p[1] < (c['y'] + 1.3 * self.hw) / self.k: return i
        return None
    def mode_c(self): return layout(self.W, self.H, self.ins).mode

    def begin(self, p):
        m = self.mode_c(); inc = math.hypot(p[0] - m[0], p[1] - m[1]) < 70
        if self.c:
            door = self.door_under(p) if inc else None
            if inc and (on_capsule(p, m) or door is None): return 'mode'
        else:
            door = self.door_under(p) if inc and self.v.halo else None
            if self.v.rule(p, m, door is not None): return 'mode'
        self.pan, self.moved = True, False; self.halo = door; self.start = p
        return None

    def move(self, dx):
        if abs(dx) > 14: self.moved = True
        if self.moved: self.cam = self.cam0 - dx if hasattr(self, 'cam0') else self.cam

    def end(self, p):
        if not self.pan: return None
        self.pan = False; halo = self.halo; self.halo = None
        if self.moved: return None
        if halo is not None: return halo
        lx, ly = self.cam + p[0] * self.k, p[1] * self.k
        for i in range(N):
            if abs(self.nodes[i]['x'] - lx) < self.hw * 0.55 and self.line - 20 < ly < self.line + self.hw * 1.3: return i
        return None

    def cancel(self):
        self.pan = False
        if self.c or self.v.halo_cancel: self.halo = None

    def tap(self, p, drag=0.0, cancel=False):
        r = self.begin(p)
        if r: return r
        self.cam0 = self.cam
        if drag: self.move(drag); self.clamp()
        if cancel: self.cancel(); return None
        return self.end(p)

    def expected_tap(self, p, drag=0.0, cancel=False):
        """contract: visible capsule -> mode; circle + door art -> that house; circle -> mode; house zone -> house."""
        m = self.mode_c(); inc = math.hypot(p[0] - m[0], p[1] - m[1]) < 70
        if inc and on_capsule(p, m): return 'mode'
        if inc and self.door_under(p) is None: return 'mode'
        if cancel or abs(drag) > 14: return None
        if inc: return self.door_under(p)
        return self.zone_under(p)

    def tick(self, calm, frames=60):
        for _ in range(frames):
            if calm: self.vel = 0
            if not self.pan and abs(self.vel) > 1: self.cam -= self.vel / 60; self.vel *= 0.92
            self.clamp()
    def centred(self): return min(range(N), key=lambda j: (abs(self.nodes[j]['x'] - self.cam), j))
    def visible_centre(self): return min(range(N), key=lambda j: (abs(self.cont[j]['x'] - self.cam), j))
    def vo(self, d):
        i = max(0, min(N - 1, self.centred() + d)); self.vel = 0; self.cam = self.nodes[i]['x']; self.clamp(); return i
    def quest(self):
        c = int(math.floor(self.cam / self.sp + 0.5)); return list(range(max(0, c - 3), min(N - 1, c + 3) + 1))


# ---------------- scenarios ----------------
SEQ = {
    'phone rotations': [((375, 667, (20, 0, 0, 0)), (667, 375, (0, 0, 0, 0))), ((393, 852, (59, 34, 0, 0)), (852, 393, (0, 21, 59, 59))),
                        ((440, 956, (62, 34, 0, 0)), (956, 440, (0, 21, 62, 62)))],
    'stage manager': [((896, 390, (24, 20, 0, 0)), (1344, 385, (24, 20, 0, 0))), ((700, 420, (24, 20, 0, 0)), (1024, 700, (24, 20, 0, 0))),
                      ((1024, 375, (0, 0, 0, 0)), (640, 375, (0, 0, 0, 0)))],
    'duo fold': [((390, 844, (59, 34, 0, 0)), (900, 860, (24, 20, 24, 0))), ((900, 860, (24, 20, 0, 24)), (448, 860, (24, 20, 24, 0)))],
}


def run(v, record=None, seed=20261210):
    """every check compares the variant with the contract on identical inputs; returns (mismatches, stats)."""
    rng = random.Random(seed); bad = []; st = dict(scroll=0, taps=0, edge_taps=0, drag_cancel=0, vo=0, quests=0, resize_steps=0, calm_pairs=0)
    def same(a, b, what):
        if a != b and not (isinstance(a, float) and isinstance(b, float) and abs(a - b) < EPS): bad.append(f'{what}: got {a}, want {b}')
    builds = list(WINDOWS.values()) + [a for s in SEQ.values() for a, _ in s]
    for bw in builds:
        S, E = Street(v, bw, False), Street(v, bw, True)
        # identities and A-Z scroll / bounds
        same(len({id(n) for n in S.nodes}), N, f'{bw}: distinct tracked nodes')
        same([n is c for n, c in zip(S.nodes, S.cont)], [True] * N, f'{bw}: tracked node is the rendered container')
        same(round(S.cam, 6), round(E.cam, 6), f'{bw}: first-frame camera')
        for target in (-1e6, 1e6, 7.3 * E.sp):
            S.cam = E.cam = target; S.clamp(); E.clamp(); st['scroll'] += 1; same(round(S.cam, 6), round(E.cam, 6), f'{bw}: camera clamp {target}')
        same(round(S.line, 6), round(E.line, 6), f'{bw}: first-layout street line')
        # resize sequences (and for plain windows a short-window round trip) - line, identities, taps after each
        seqs = [s for ss in SEQ.values() for s in ss if s[0] == bw] or [(bw, (bw[0], max(345, bw[1] - 40), bw[2]))]
        for a, b in seqs:
            for step in [b, a, b, a, b, a]:
                S.resize(*step); E.resize(*step); st['resize_steps'] += 1
                same(round(S.line, 6), round(E.line, 6), f'{bw}: line after resize to {step}')
                same(S.house_count, N, f'{bw}: houses after resize')
                same(len({id(n) for n in S.nodes}), N, f'{bw}: tracked identities after resize')
                same([round(c['y'], 6) for c in S.cont], [round(E.line, 6)] * N, f'{bw}: containers on the line after resize')
                for _ in range(6):
                    S.cam = E.cam = rng.uniform(0, (N - 1) * E.sp)
                    p = (rng.uniform(-step[0] / 2, step[0] / 2), rng.uniform(-step[1] / 2, step[1] / 2))
                    st['taps'] += 1; same(S.tap(p), E.expected_tap(p), f'{bw}->{step}: tap {p}')
            same(round(S.line, 6), round(E.line_build(), 6), f'{bw}: line back at the build window (no drift)')
        S.resize(*bw); E.resize(*bw)
        # taps, edges and door-vs-mode precedence at several camera offsets / scales
        for k_case in (bw, (bw[0], max(345, bw[1] - 30), bw[2]), (int(bw[0] * 1.3), bw[1], bw[2])):
            S.resize(*k_case); E.resize(*k_case); m = E.mode_c()
            for i in rng.sample(range(N), 6):
                for cam in (E.cont[i]['x'] - m[0] * E.k, E.cont[i]['x'], E.cont[i]['x'] + rng.uniform(-E.sp, E.sp)):
                    S.cam = E.cam = cam; S.clamp(); E.clamp()
                    pts = [(m[0] + 70 * math.cos(a) * f, m[1] + 70 * math.sin(a) * f) for a in [j * math.pi / 12 for j in range(24)] for f in (0.9999, 1.0001)]
                    pts += [(m[0] + 40 + 37.5 * math.cos(a) * f, m[1] + 37.5 * math.sin(a) * f) for a in [j * math.pi / 8 - math.pi / 2 for j in range(9)] for f in (0.999, 1.001)]
                    pts += [(m[0] + dx, m[1] + 37.5 * f) for dx in (-30, 0, 30) for f in (0.999, 1.001)]
                    r = E.door_rect(i); pts += [((r[0] + r[2]) / 2, r[1] + 0.5), ((r[0] + r[2]) / 2, r[1] - 0.5), (r[0] + 0.5, r[1] + 3), (r[2] - 0.5, r[1] + 3)]
                    cx = (E.cont[i]['x'] - E.cam) / E.k; y = (E.line + 0.3 * E.hw) / E.k
                    pts += [(cx + o * E.hw / E.k, y) for o in (0.549, -0.549, 0.551, -0.551, 0.59, -0.59)]
                    for p in pts:
                        st['edge_taps'] += 1; same(S.tap(p), E.expected_tap(p), f'{k_case} cam {cam:.1f}: edge tap {tuple(round(q, 2) for q in p)}')
                    for p in pts[::5]:
                        for drag, cancel in ((10, False), (15, False), (0, True), (40, True)):
                            st['drag_cancel'] += 1; S.cam = E.cam = cam; S.clamp(); E.clamp()
                            want = E.expected_tap(p, drag, cancel)
                            same(S.tap(p, drag, cancel), want, f'{k_case}: drag {drag} cancel {cancel} at {p}')
                            if want != "mode" and drag > 14: E.cam = max(0.0, min((N - 1) * E.sp, E.cam - drag))   # the pan moved the (clamped) camera
                            same(round(S.cam, 6), round(E.cam, 6), f'{k_case}: camera after drag {drag}')
                            # a cancelled door touch must not open on the next empty tap
                            same(S.tap((0, E.H / 2 - 1)), E.expected_tap((0, E.H / 2 - 1)), f'{k_case}: tap after cancel')
        S.resize(*bw); E.resize(*bw)
        # Reduce Motion: inertia stops, touch selection identical
        for _ in range(4):
            c0 = rng.uniform(0, (N - 1) * E.sp)
            for calm in (False, True):
                S.cam = E.cam = c0; S.vel = E.vel = -1800.0; S.tick(calm); E.tick(calm)
                same(round(S.cam, 6), round(E.cam, 6), f'{bw}: inertia calm={calm}')
                if calm: same(round(S.cam, 6), round(c0, 6), f'{bw}: Reduce Motion inertia')
            p = (rng.uniform(-bw[0] / 2, bw[0] / 2), rng.uniform(-bw[1] / 2, bw[1] / 2)); st['calm_pairs'] += 1
            S.cam = E.cam = c0; a1 = S.tap(p); S.cam = c0; S.vel = 99; S.tick(True, 1); S.cam = c0; a2 = S.tap(p)
            same(a1, a2, f'{bw}: Reduce Motion changed touch selection'); same(a1, E.expected_tap(p), f'{bw}: calm tap')
        # VoiceOver and guided quests follow the visible house
        S.cam = E.cam = rng.uniform(0, (N - 1) * E.sp); S.clamp(); E.clamp()
        same(S.centred(), E.visible_centre(), f'{bw}: VoiceOver centred')
        for d in [1] * 4 + [-1] * 6 + [1] * 30:
            st['vo'] += 1; i = S.vo(d); same((i, round(S.cam, 6)), (i, round(E.cont[i]['x'], 6)), f'{bw}: VoiceOver step lands on its house')
        for _ in range(5):
            S.cam = E.cam = rng.uniform(0, (N - 1) * E.sp); st['quests'] += 1
            c = E.visible_centre(); same(S.quest(), list(range(max(0, c - 3), min(N - 1, c + 3) + 1)), f'{bw}: quest options')
    # explicit precedence on a synthetic door covering the whole circle (real layouts keep doors >= 4 pt off the capsule)
    m = (0.0, 0.0)
    for dx in range(-70, 71, 2):
        for dy in range(-70, 71, 2):
            p = (float(dx), float(dy))
            if math.hypot(dx, dy) >= 70: continue
            st['precedence'] = st.get('precedence', 0) + 1
            if v.halo: same(bool(v.rule(p, m, True)), on_capsule(p, m), f'door over the whole circle at {p}')
            else: same('mode', 'house' if not on_capsule(p, m) else 'mode', f'no door priority at {p}')
            same(bool(v.rule(p, m, False)), True, f'circle without a door at {p}')
    if record is not None: record.update(stats=st)
    return bad, st


def variant(scene, lay): return derive(scene, lay)
cur = {p: open(os.path.join(repo, p)).read() for p in (P_SCENE, P_LAYOUT)}
V = {'integration candidate': (cur[P_SCENE], cur[P_LAYOUT])}
for name, ref in REFS.items(): V[f'{name} {ref[:7]}'] = (show(ref, P_SCENE), show(ref, P_LAYOUT))
S_, L_ = cur[P_SCENE], cur[P_LAYOUT]
def must(src, a, b):
    assert src.count(a) == 1, a; return src.replace(a, b)
V['tamper: detached node restored'] = (must(must(must(S_, '        let node: SKNode\n', '        let node = SKNode()\n'),
    'init(index: Int, node: SKNode, body: SKSpriteNode, door: SKSpriteNode) { self.index = index; self.node = node; self.body = body; self.door = door }',
    'init(index: Int, body: SKSpriteNode, door: SKSpriteNode) { self.index = index; self.body = body; self.door = door }'),
    'return House(index: i, node: n, body: body, door: door)', 'return House(index: i, body: body, door: door)'), L_)
V['tamper: one node for every house'] = (must(S_, 'return House(index: i, node: n, body: body, door: door)', 'return House(index: i, node: street, body: body, door: door)'), L_)
V['tamper: stale resize geometry'] = (must(S_, 'if built { refitForWindowChange(); relayoutStreetLine(); layoutControls() }', 'if built { refitForWindowChange(); layoutControls() }'), L_)
V['tamper: drifting resize (from the current line)'] = (must(S_, 'usual: -designSize.height * VillageControlsLayout.groundFraction / k)', 'usual: groundY / k)'), L_)
V['tamper: old circular priority'] = (S_, must(L_, 'return isOnModeSurface(p, modeCentre: m) || !onVisibleDoor', 'return true'))
V['tamper: door beats the visible capsule'] = (S_, must(L_, 'return isOnModeSurface(p, modeCentre: m) || !onVisibleDoor', 'return !onVisibleDoor'))

R = {}; lines = []
for name, (sc, la) in V.items():
    v = variant(sc, la); rec = {}; bad, st = run(v, rec)
    R[name] = dict(derived=v.summary, mismatches=len(bad), examples=bad[:4], stats=st)
    lines.append(f"{name}: {'MATCHES the contract' if not bad else f'{len(bad)} mismatches'}  derived {json.dumps(v.summary, sort_keys=True)}")
    if bad: lines.append(f'    e.g. {bad[0]}')
ok = R['integration candidate']['mismatches'] == 0 and all(r['mismatches'] for n, r in R.items() if n != 'integration candidate')
R['result'] = 'pass' if ok else 'FAIL'
lines.append(f"stats (each variant): {json.dumps(R['integration candidate']['stats'], sort_keys=True)}")
lines.append(f"RESULT: {R['result']} (candidate matches the contract; every dropped fix and tamper is rejected)")
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'cross_feature_results.json'), 'w').write(json.dumps(R, indent=1, sort_keys=True) + '\n')
open(os.path.join(out, 'cross_feature_output.txt'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines)); sys.exit(0 if ok else 1)
