"""Line-for-line mirror of PoopMachine/Wonderverse/Logic/CarWashSurface.swift, run on the real vehicle_0 mask.
Imported by scripts/check_logic.py (exports FAILS)."""
import os, numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
def check(c, m):
    if not c: FAILS.append('carwash: ' + m)

class Surface:
    def __init__(s, cols, rows, solid):
        s.cols, s.rows, s.solid = cols, rows, solid.reshape(-1)
        n = cols * rows; s.mud, s.foam, s.wet, s.shine = (np.zeros(n, np.float32) for _ in range(4))
    def cells(s, u, v, radius):
        rv = radius * s.cols / s.rows
        c0, c1 = max(0, int((u - radius) * s.cols)), min(s.cols - 1, int((u + radius) * s.cols))
        r0, r1 = max(0, int((v - rv) * s.rows)), min(s.rows - 1, int((v + rv) * s.rows))
        out = []
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                i = r * s.cols + c
                if not s.solid[i]: continue
                du = ((c + .5) / s.cols - u) / radius; dv = ((r + .5) / s.rows - v) / rv
                d = (du * du + dv * dv) ** .5
                if d < 1: x = 1 - d; out.append((i, x * x * (3 - 2 * x)))
        return out
    def make_muddy(s, seed):
        rng = np.random.default_rng(seed); s.mud[:] = 0
        for _ in range(26):
            cu, cv = rng.random(), rng.random() ** 1.6; rad = .06 + rng.random() * .09; st = .6 + rng.random() * .4
            for i, w in s.cells(cu, cv, rad): s.mud[i] = min(1, s.mud[i] + st * w * 1.4)
        for r in range(s.rows):
            v = (r + .5) / s.rows
            for c in range(s.cols):
                i = r * s.cols + c
                if s.solid[i]: s.mud[i] = max(s.mud[i], max(0, .9 - v * 2.2))
        s.mud[~s.solid] = 0
    def apply(s, tool, u, v, radius, dt):
        ch = 0
        for i, w in s.cells(u, v, radius):
            k = w * dt
            if tool == 'soap':
                f = min(1, s.foam[i] + 3 * k); ch += f - s.foam[i]; s.foam[i] = f; s.wet[i] = min(1, s.wet[i] + .3 * k)
            elif tool == 'brush':
                rate = 2.4 if s.foam[i] > .2 else .5; m = max(0, s.mud[i] - rate * k); ch += s.mud[i] - m; s.mud[i] = m
                s.foam[i] = min(1, s.foam[i] + (.4 * k if s.foam[i] > .05 else 0))
            elif tool == 'water':
                f = max(0, s.foam[i] - 3 * k); m = max(0, s.mud[i] - (1.6 if s.foam[i] > .3 else .9) * k)
                ch += (s.foam[i] - f) + (s.mud[i] - m); s.foam[i] = f; s.mud[i] = m; s.wet[i] = min(1, s.wet[i] + 3 * k)
            elif tool == 'dryer':
                d = max(0, s.wet[i] - 3.5 * k); ch += s.wet[i] - d; s.wet[i] = d
            elif tool == 'polish':
                if s.mud[i] < .1 and s.foam[i] < .1 and s.wet[i] < .2:
                    x = min(1, s.shine[i] + 2.5 * k); ch += x - s.shine[i]; s.shine[i] = x
        if tool == 'water':
            c0, c1 = max(0, int((u - radius * .6) * s.cols)), min(s.cols - 1, int((u + radius * .6) * s.cols))
            rtop = min(s.rows - 1, int(v * s.rows))
            for r in range(rtop, -1, -1):
                k = max(0, .5 - (rtop - r) / max(1, s.rows)) * dt
                if k <= 0: break
                for c in range(c0, c1 + 1):
                    i = r * s.cols + c
                    if s.solid[i]: s.foam[i] = max(0, s.foam[i] - 1.2 * k); s.mud[i] = max(0, s.mud[i] - .35 * k); s.wet[i] = min(1, s.wet[i] + k)
        return ch
    def frac(s, ok): return ok[s.solid].mean()
    clean = property(lambda s: s.frac(s.mud < .08))
    dry = property(lambda s: s.frac((s.wet < .1) & (s.foam < .08)))
    is_clean = property(lambda s: s.clean >= .97 and s.dry >= .97)

body = np.asarray(Image.open(os.path.join(ROOT, 'PoopMachine/Art/Vehicles/vehicle_0_body.png')))
H, W = body.shape[:2]; cols = 96; rows = max(16, round(cols * H / W))
alpha = np.asarray(Image.fromarray(body[..., 3]).resize((max(1, W // 6), max(1, H // 6))))
solid = np.zeros((rows, cols), bool)
for r in range(rows):
    for c in range(cols):
        u, vtop = (c + .5) / cols, 1 - (r + .5) / rows
        solid[r, c] = alpha[min(alpha.shape[0] - 1, int(vtop * alpha.shape[0])), min(alpha.shape[1] - 1, int(u * alpha.shape[1]))] > 160

S = Surface(cols, rows, solid); S.make_muddy(11)
check(S.mud[~S.solid].max() == 0 if (~S.solid).any() else True, 'mud outside the body')
def enclosed_gap(row):      # a run of ≥8 see-through cells with bodywork on both sides
    xs = np.where(row)[0]
    if len(xs) < 2: return False
    inner = ~row[xs.min():xs.max() + 1]
    run = best = 0
    for x in inner: run = run + 1 if x else 0; best = max(best, run)
    return best >= 8
top_rows = solid[int(rows * .85):]
check(any(enclosed_gap(r) for r in top_rows), 'roof-handle gap must be see-through (no mud)')
bottom, top = S.mud.reshape(rows, cols)[:rows // 3][solid[:rows // 3]].mean(), S.mud.reshape(rows, cols)[2 * rows // 3:][solid[2 * rows // 3:]].mean()
check(bottom > top, f'mud should be heavier low down ({bottom:.2f} vs {top:.2f})')

# locality: scrubbing on the left never touches the right
before = S.mud.copy(); S.apply('soap', .2, .4, .13, .5); S.apply('brush', .2, .4, .13, .5)
right = np.arange(S.mud.size) % cols > cols * .5
check(np.allclose(before[right], S.mud[right]), 'scrub at u=0.2 changed the right half')
check(S.mud[~right].sum() < before[~right].sum(), 'scrub removed nothing')

# soap makes scrubbing faster
A = Surface(cols, rows, solid); A.make_muddy(3); B = Surface(cols, rows, solid); B.make_muddy(3)
B.apply('soap', .5, .5, .13, 1.0); m0a, m0b = A.mud.sum(), B.mud.sum()
A.apply('brush', .5, .5, .13, .3); B.apply('brush', .5, .5, .13, .3)
check((m0b - B.mud.sum()) > 3 * (m0a - A.mud.sum()), 'soapy scrubbing should be much faster')

# rinse runs down: cells below the nozzle get wet, cells well above don't
R = Surface(cols, rows, solid); R.apply('water', .5, .6, .08, .3); wet = R.wet.reshape(rows, cols)
check(wet[int(.3 * rows), cols // 2] > 0, 'rinse did not run down')
check(wet[min(rows - 1, int(.85 * rows)), cols // 2] == 0, 'rinse ran upward')

# polish only on clean, dry paint
P = Surface(cols, rows, solid); P.make_muddy(5); muddy = P.mud >= .1; P.apply('polish', .5, .5, .13, 1)
check(P.shine[muddy].max() == 0, 'polish worked on mud')

# full calm wash with scripted finger sweeps reaches clean (no timer, forgiving 97%)
F = Surface(cols, rows, solid); F.make_muddy(21); secs = 0.0
for tool, passes in (('soap', 2), ('brush', 3), ('water', 2), ('dryer', 2)):
    for _ in range(passes):
        for vv in np.linspace(.04, .96, 13):
            for uu in np.linspace(.02, .98, 24):
                F.apply(tool, uu, vv, .13, 1 / 30); secs += 1 / 30
check(F.is_clean, f'scripted wash not clean (clean {F.clean:.3f}, dry {F.dry:.3f})')
print(f'Car Wash surface: grid {cols}×{rows} on vehicle_0 mask; locality, soap boost, downward rinse, polish rule OK; '
      f'scripted wash clean={F.is_clean} after {secs:.0f} s of rubbing (clean {F.clean:.1%}, dry {F.dry:.1%})')

# evidence image: muddy car, then a scrubbed stripe
def render(s):
    m, f, w = (x.reshape(rows, cols)[::-1] for x in (s.mud, s.foam, s.wet))
    rgba = np.zeros((rows, cols, 4), np.float32)
    def over(col, a):
        a = a[..., None]; rgba[..., :3] = np.array(col) * a + rgba[..., :3] * (1 - a); rgba[..., 3:] = a + rgba[..., 3:] * (1 - a)
    over((.62, .46, .33), np.minimum(.92, m * .95)); over((.78, .9, 1), w * .28); over((1, 1, 1), np.minimum(.95, f * .9))
    rgba *= solid[::-1][..., None]
    return Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
E = Surface(cols, rows, solid); E.make_muddy(11); a = render(E)
for vv in np.linspace(.1, .9, 9): E.apply('soap', .35, vv, .1, .4); E.apply('brush', .35, vv, .1, .6)
for vv in np.linspace(.1, .9, 9): E.apply('soap', .7, vv, .1, .5)
b = render(E)
sheet = Image.new('RGBA', (W * 2 + 20, H), (240, 236, 250, 255))
for k, ov in enumerate((a, b)):
    base = Image.fromarray(body).copy(); base.alpha_composite(Image.fromarray(np.dstack([np.asarray(ov)[..., :3], (np.asarray(ov)[..., 3] * (body[..., 3] / 255)).astype(np.uint8)])))
    sheet.alpha_composite(base, (k * (W + 20), 0))
sheet.convert('RGB').resize((sheet.width // 2, sheet.height // 2)).save(os.path.join(ROOT, 'art/review/carwash_surface.png'))

# ---------- per-wheel progress on both real vehicles ----------
import json
def surface_for(n):
    body = np.asarray(Image.open(os.path.join(ROOT, f'PoopMachine/Art/Vehicles/vehicle_{n}_body.png')))
    H, W = body.shape[:2]; rows = max(16, round(96 * H / W))
    al = np.asarray(Image.fromarray(body[..., 3]).resize((max(1, W // 6), max(1, H // 6))))
    so = np.zeros((rows, 96), bool)
    for r in range(rows):
        for c in range(96):
            so[r, c] = al[min(al.shape[0] - 1, int((1 - (r + .5) / rows) * al.shape[0])), min(al.shape[1] - 1, int((c + .5) / 96 * al.shape[1]))] > 160
    return Surface(96, rows, so), json.load(open(os.path.join(ROOT, f'PoopMachine/Art/Vehicles/vehicle_{n}.json')))
def clean_frac(s, u, v, r):
    cs = s.cells(u, v, r); return 1 if not cs else sum(1 for i, _ in cs if s.mud[i] < .08) / len(cs)
for n in (0, 1, 2, 3):
    if not os.path.exists(os.path.join(ROOT, f'PoopMachine/Art/Vehicles/vehicle_{n}.json')): continue
    s, m = surface_for(n); s.make_muddy(9)
    sw, sh = m['size']
    regions = [(w['x'] / sw, (sh - w['y']) / sh, .94 * (w['r'] + 2) / sw) for w in m['wheels']]
    check(all(clean_frac(s, *rg) < .95 for rg in regions), f'vehicle_{n}: a wheel starts clean')
    u, v, r = regions[0]
    for _ in range(60): s.apply('soap', u, v, .13, 1 / 30)
    for _ in range(150): s.apply('brush', u, v, .13, 1 / 30)
    newly = [i for i, rg in enumerate(regions) if clean_frac(s, *rg) >= .95]
    check(newly == [0], f'vehicle_{n}: scrubbing the rear wheel cleaned {newly}')
    # whole-vehicle calm wash also works on this body
    F = Surface(s.cols, s.rows, s.solid.reshape(s.rows, s.cols)); F.make_muddy(4)
    for tool, passes in (('soap', 2), ('brush', 3), ('water', 2), ('dryer', 2)):
        for _ in range(passes):
            for vv in np.linspace(.04, .96, 13):
                for uu in np.linspace(.02, .98, 24): F.apply(tool, uu, vv, .13, 1 / 30)
    check(F.is_clean, f'vehicle_{n}: scripted wash not clean ({F.clean:.3f}/{F.dry:.3f})')
    print(f'vehicle_{n}: wheels at u={[round(r[0], 2) for r in regions]} — scrubbing the rear wheel celebrates only it; full wash clean={F.is_clean}')
