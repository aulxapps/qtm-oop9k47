"""Alphabet Village street drag: the street follows the finger 1:1 on screen at every camera scale (exports FAILS).

Contract (scene .resizeFill: one view point = one scene screen point; the camera shows k = cam.xScale world points per
screen point, and k changes on live resizes):
  * a finger that has moved more than 14 SCREEN points drags the street so the world point that was under it at the
    gesture start stays under it: cam = clamp(camStart - dx_screen * k); before 14 pt nothing moves;
  * fling momentum is in world units: velocity = finger screen speed * k, so the street keeps the finger's screen speed;
    Reduce Motion drops it (unchanged);
  * a live resize during a gesture (rotation, Stage Manager, Duo fold) drops momentum, re-anchors the finger where it is
    now at the current camera (no jump, no drift) and that gesture can no longer end as a tap; a system cancel leaves
    no momentum and no tap; a second finger is ignored while one pans.
The scene's own statements (pan start, touchesMoved, rebase on resize, cancel, tick inertia) are translated and replayed
on seeded finger paths; the expected values are computed from the contract only. Tampers that must fail: missing scale,
inverse scale, scaled threshold, stale gesture anchor (no rebase), inertia in view units, momentum kept on cancel.
`--report DIR` also replays b7533b0 (the integration candidate before this fix) and writes deterministic results."""
import json
import os
import random
import re
import runpy
import subprocess
import sys
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P_SCENE = 'PoopMachine/Wonderverse/Games/AlphabetVillageScene.swift'
BEFORE = 'b7533b0d8da86161a3e3524401b7de67c415106c'
FAILS = []
_w = open(os.path.join(ROOT, 'scripts/check_carwash_layout.py')).read()
_ns = {}; exec(compile(_w[_w.index('WINDOWS = {'):_w.index('}', _w.index('WINDOWS = {')) + 1], 'windows', 'exec'), {}, _ns)
WINDOWS = _ns['WINDOWS']; N = 26; EPS = 1e-6


# ---------------- translate the scene's statements ----------------
def body(src, head, stop):
    i = src.index(head); j = src.index(stop, i); return src[i + len(head):j]
def py(stmts):
    out = []
    for ln in stmts.splitlines():
        ln = re.sub(r'//.*$', '', ln).strip()
        if not ln or ln.startswith('for touch') or ln.startswith('if let') or 'haloDoorHouse' in ln and ln.startswith('haloDoorHouse'): continue
        ln = (ln.replace('cam.position.x', 'CAMX').replace('cam.xScale', 'K').replace('CGFloat(dt)', 'DT').replace('CalmMotion.enabled', 'CALM')
                .replace('p.location(in: view)', 'FINGER').replace('touch.location(in: view)', 'FINGER').replace('p.previousLocation(in: view)', 'PREV')
                .replace('panTouch == nil', 'PANTOUCH is None').replace('room == nil', 'True').replace('panTouch = touch', 'PANTOUCH = True')
                .replace('panTouch = nil', 'PANTOUCH = None').replace('true', 'True').replace('false', 'False'))
        ln = re.sub(r';\s*haloDoorHouse = \w+', '', ln); ln = re.sub(r'^haloDoorHouse = \w+;?\s*', '', ln)
        if not ln: continue
        g = re.match(r'guard let p = panTouch else \{ return \}$', ln)
        if g: out.append('if PANTOUCH is None: return'); continue
        m = re.match(r'let (\w+) = (.+?), (\w+) = (.+)$', ln)
        if m: out.append(f'{m.group(1)} = {m.group(2)}; {m.group(3)} = {m.group(4)}'); continue
        ln = re.sub(r'^let ', '', ln)
        m = re.match(r'if (.+?) \{ (.+) \}$', ln)
        if m: out.append(f"if {m.group(1).replace(', ', ' and ')}: {m.group(2)}"); continue
        out.append(ln)
    return out
def compile_fn(lines, name):
    src = f'def {name}():\n    global CAMX, PANTOUCH, panStart, panLast, camStart, velocity, moved, now, prev, k\n' + ''.join(f'    {l}\n' for l in lines or ['pass'])
    return src

def derive(src):
    """the street's pan rules as Python, from the scene source."""
    begin = [l for l in src.splitlines() if 'panTouch = touch; panStart = touch.location(in: view)' in l]
    blk = src[src.index(begin[0]):]; blk = blk[:blk.index('haloDoorHouse = door')]
    moved_ = body(src, 'guard let p = panTouch, touches.contains(p) else { return }\n', '\n    }\n\n    override func touchesEnded')
    cancel = body(src, 'override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {\n', '\n    }')
    dcs = body(src, 'override func didChangeSize(_ oldSize: CGSize) {\n', '\n    }')
    reb = body(src, 'private func rebasePanForResize() {\n', '\n    }') if 'private func rebasePanForResize() {' in src else ''
    tick = [l for l in src.splitlines() if 'if CalmMotion.enabled { velocity = 0 }' in l or 'abs(velocity) > 1 { cam.position.x -= velocity' in l]
    code = '\n'.join([compile_fn(py(blk), 'begin'), compile_fn(py(moved_), 'move'), compile_fn(py(cancel), 'cancel'),
                      compile_fn(py(reb) if 'rebasePanForResize()' in dcs else [], 'rebase'), compile_fn(py('\n'.join(tick)), 'tick')])
    return code


class Scene:
    """the street camera driven by the translated statements; finger positions in view points (x only matters)."""
    def __init__(self, code, built):
        self.g = dict(CAMX=0.0, PANTOUCH=None, panStart=NS(x=0.0), panLast=NS(x=0.0), camStart=0.0, velocity=0.0, moved=False,
                      now=None, prev=None, k=None, K=1.0, DT=1 / 60, CALM=False, FINGER=NS(x=0.0), PREV=NS(x=0.0), NS=NS, abs=abs, max=max, min=min)
        exec(code, self.g)
        self.built = built; hw = min(built[0] * 0.56, 340); self.sp = 1.18 * hw; self.hi = (N - 1) * self.sp
        self.g['CAMX'] = 0.6 * self.sp; self.last_event = 0.0
    def clamp(self): self.g['CAMX'] = max(0.0, min(self.hi, self.g['CAMX']))
    def set_finger(self, u): self.g['PREV'] = NS(x=self.last_event); self.g['FINGER'] = NS(x=u); self.last_event = u
    def down(self, u):
        if self.g['PANTOUCH'] is not None: return False          # guard panTouch == nil: a second finger is ignored
        self.set_finger(u); self.g['begin'](); return True
    def move(self, u, dt):
        self.g['DT'] = dt; self.set_finger(u); self.g['move']()
    def up(self):
        if self.g['PANTOUCH'] is None: return None
        self.g['PANTOUCH'] = None; return 'tap' if not self.g['moved'] else None
    def cancel(self): self.g['cancel']()
    def frame(self, dt, calm):
        self.g['DT'] = dt; self.g['CALM'] = calm; self.g['tick'](); self.clamp()
    def resize(self, W, H, u_after):
        """refitForWindowChange (k), then the scene's rebase; the finger now reads u_after in the new view coordinates."""
        self.g['K'] = max(self.built[0] / W, self.built[1] / H); self.set_finger(u_after); self.g['rebase']()


class Contract:
    """what the child should see, from the contract only."""
    def __init__(self, built):
        hw = min(built[0] * 0.56, 340); self.sp = 1.18 * hw; self.hi = (N - 1) * self.sp; self.built = built
        self.cam = 0.6 * self.sp; self.k = 1.0; self.pan = False; self.v = 0.0
    def clamp(self, c): return max(0.0, min(self.hi, c))
    def down(self, u):
        if self.pan: return False
        self.pan, self.u0, self.c0, self.moved, self.v, self.ulast = True, u, self.cam, False, 0.0, u; return True
    def move(self, u, dt):
        if abs(u - self.u0) > 14: self.moved = True
        if self.moved:
            self.cam = self.c0 - (u - self.u0) * self.k                       # unclamped until the frame
            self.v = (u - self.ulast) * self.k / max(dt, 1 / 120)
        self.ulast = u
    def up(self):
        if not self.pan: return None
        self.pan = False; return None if self.moved else 'tap'
    def cancel(self): self.pan = False; self.v = 0.0
    def frame(self, dt, calm):
        if calm: self.v = 0.0
        if not self.pan and abs(self.v) > 1: self.cam -= self.v * dt; self.v *= 0.92
        self.cam = self.clamp(self.cam)
    def resize(self, W, H, u_after):
        self.k = max(self.built[0] / W, self.built[1] / H); self.v = 0.0
        if self.pan: self.u0, self.c0, self.moved, self.ulast = u_after, self.cam, True, u_after


SEQS = [((375, 667, 0), (667, 375, 0)), ((393, 852, 0), (852, 393, 0)), ((896, 390, 0), (1344, 385, 0)), ((1024, 375, 0), (640, 375, 0)),
        ((390, 844, 0), (900, 860, 0)), ((900, 860, 0), (448, 860, 0)), ((1366, 1024, 0), (1024, 1366, 0))]
DTS = (1 / 120, 1 / 60, 1 / 30, 1 / 20)


def suite(src, record=None, seed=20261210):
    code = derive(src); rng = random.Random(seed); bad = []
    st = dict(gestures=0, moves=0, frames=0, resizes_mid_gesture=0, cancels=0, second_touches=0, end_clamps=0, reversals=0)
    def same(a, b, what):
        if (a is None or b is None or isinstance(a, str)) and a != b: bad.append(f'{what}: got {a}, want {b}'); return
        if isinstance(a, (int, float)) and abs(a - b) > 1e-6: bad.append(f'{what}: got {a:.4f}, want {b:.4f}')
    builds = [(W, H) for (W, H, _) in WINDOWS.values()] + [s[0][:2] for s in SEQS]
    for bi, built in enumerate(builds):
        zooms = [built] + [s[1][:2] for s in SEQS if s[0][:2] == built] + [(int(built[0] * 1.4), built[1]), (built[0], int(built[1] * 0.8))]
        for shown in zooms:
            for calm in (False, True):
                for g_i in range(4):
                    S, C = Scene(code, built), Contract(built)
                    if shown != built: S.resize(*shown, 0.0); C.resize(*shown, 0.0)         # zoom before the gesture
                    W = shown[0]; start = rng.choice([0.0, 0.5, 0.97, rng.random()]) * C.hi
                    S.g['CAMX'] = C.cam = start
                    dt = rng.choice(DTS); u = rng.uniform(0.1, 0.9) * W; st['gestures'] += 1
                    same(S.down(u), C.down(u), 'down')
                    path = []; x = u; direction = rng.choice((-1, 1))
                    for step in range(rng.randint(3, 25)):
                        if rng.random() < 0.15: direction = -direction; st['reversals'] += 1
                        x += direction * rng.choice((0.5, 3, 9, 20, 45)); path.append(x)
                    plan = rng.choice(['release', 'release', 'cancel', 'resize', 'resize_still', 'second'])
                    for j, x in enumerate(path):
                        dt = rng.choice(DTS) if rng.random() < 0.3 else dt
                        S.move(x, dt); C.move(x, dt); st['moves'] += 1
                        if plan == 'second' and j == 1: st['second_touches'] += 1; same(S.down(x + 50), C.down(x + 50), 'second finger ignored')
                        if plan in ('resize', 'resize_still') and j == len(path) // 2:
                            other = rng.choice([s for s in SEQS]); new = other[1][:2] if other[0][:2] != shown else other[0][:2]
                            ua = rng.uniform(0.1, 0.9) * new[0]; S.resize(*new, ua); C.resize(*new, ua); st['resizes_mid_gesture'] += 1
                            if plan == 'resize_still': break
                        S.frame(dt, calm); C.frame(dt, calm); st['frames'] += 1
                        same(S.g['CAMX'], C.cam, f'{built} shown {shown} {plan} step {j} dt {dt:.4f}: camera')
                        if C.cam in (0.0, C.hi): st['end_clamps'] += 1
                    if plan == 'cancel': S.cancel(); C.cancel(); st['cancels'] += 1; same(S.up(), C.up(), 'release after cancel')
                    else: same(S.up(), C.up(), f'{plan}: release (tap?)')
                    for f in range(30):
                        S.frame(dt, calm); C.frame(dt, calm); st['frames'] += 1
                        same(S.g['CAMX'], C.cam, f'{built} shown {shown} {plan} inertia frame {f} dt {dt:.4f} calm {calm}')
                    # a fresh gesture afterwards starts from rest at the current camera
                    u2 = rng.uniform(0.1, 0.9) * (shown[0]); same(S.down(u2), C.down(u2), 'new touch'); S.move(u2 + 30, dt); C.move(u2 + 30, dt)
                    S.frame(dt, calm); C.frame(dt, calm); same(S.g['CAMX'], C.cam, 'new gesture tracks the finger'); S.up(); C.up()
    # screen-displacement identity, explicitly: content moves exactly with the finger at several zooms (unclamped)
    for k_case in ((1366, 1024), (683, 1024), (1366, 512), (2000, 1024)):
        built = (1366, 1024); S = Scene(code, built); S.resize(*k_case, 0.0); k = S.g['K']; S.g['CAMX'] = 12 * S.sp
        X = S.g['CAMX'] + (500 - k_case[0] / 2) * k              # world point under the finger
        S.down(500.0)
        for u in (520.0, 600.0, 470.0, 380.0):
            S.move(u, 1 / 60); S.frame(1 / 60, False)
            same((X - S.g['CAMX']) / k + k_case[0] / 2, u, f'zoom {k:.3f}: world point stays under the finger at {u}')
    if record is not None: record.update(stats=st)
    return bad


def tampers(src):
    def must(s, a, b):
        assert s.count(a) == 1, a; return s.replace(a, b)
    line = 'if moved { cam.position.x = camStart - (now.x - panStart.x) * k; velocity = (now.x - panLast.x) * k / max(CGFloat(dt), 1.0 / 120) }'
    return {
        'T1 missing scale': must(src, line, 'if moved { cam.position.x = camStart - (now.x - panStart.x); velocity = (now.x - panLast.x) / max(CGFloat(dt), 1.0 / 120) }'),
        'T2 inverse scale': must(src, line, 'if moved { cam.position.x = camStart - (now.x - panStart.x) / k; velocity = (now.x - panLast.x) / k / max(CGFloat(dt), 1.0 / 120) }'),
        'T3 scaled threshold': must(src, 'if abs(now.x - panStart.x) > 14 { moved = true }', 'if abs(now.x - panStart.x) > 14 * k { moved = true }'),
        'T4 stale gesture anchor (no rebase on resize)': must(src, '        if built { rebasePanForResize() }\n', ''),
        'T5 inertia in view units': must(src, line, 'if moved { cam.position.x = camStart - (now.x - panStart.x) * k; velocity = (now.x - panLast.x) / max(CGFloat(dt), 1.0 / 120) }'),
        'T6 momentum kept on cancel': must(src, 'panTouch = nil; haloDoorHouse = nil; velocity = 0', 'panTouch = nil; haloDoorHouse = nil'),
    }


SRC = open(os.path.join(ROOT, P_SCENE)).read()
rec = {}
for f in suite(SRC, rec): FAILS.append('village drag scale: ' + f)
TAMP = {}
if 'private func rebasePanForResize() {' in SRC:
    for name, s in tampers(SRC).items():
        TAMP[name] = len(suite(s))
        if not TAMP[name]: FAILS.append(f'village drag scale: tamper not caught: {name}')
else: FAILS.append('village drag scale: rebasePanForResize missing (drag scale fix not present)')
st = rec['stats']
print(f"Village street drag: {st['gestures']} seeded gestures ({st['moves']} moves, {st['reversals']} reversals, {st['end_clamps']} clamped end frames, "
      f"{st['resizes_mid_gesture']} mid-gesture resizes, {st['cancels']} cancels, {st['second_touches']} second fingers) at 4 frame times and several zooms, "
      f"Reduce Motion on/off; street follows the finger 1:1 on screen; tampers caught {sum(bool(v) for v in TAMP.values())}/{len(TAMP)}; {len(FAILS)} fails")

if __name__ == '__main__':
    for f in FAILS[:20]: print('FAIL', f)
    if '--report' in sys.argv:
        out = sys.argv[sys.argv.index('--report') + 1]; os.makedirs(out, exist_ok=True)
        before = subprocess.check_output(['git', '-C', ROOT, 'show', f'{BEFORE}:{P_SCENE}']).decode()
        bf = suite(before)
        R = dict(candidate=dict(fails=len(FAILS), stats=st), tampers=TAMP, before_b7533b0=dict(fails=len(bf), examples=bf[:10]))
        open(os.path.join(out, 'drag_scale_results.json'), 'w').write(json.dumps(R, indent=1, sort_keys=True) + '\n')
        lines = [f'candidate: {len(FAILS)} fails; stats {json.dumps(st, sort_keys=True)}', *[f'tamper {k}: {v} mismatches' for k, v in TAMP.items()],
                 f'b7533b0 (before this fix): {len(bf)} mismatches', *[f'  e.g. {x}' for x in bf[:10]]]
        open(os.path.join(out, 'drag_scale_output.txt'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
    raise SystemExit(1 if FAILS else 0)
