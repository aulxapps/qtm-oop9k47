#!/usr/bin/env python3
"""Consolidated QA for the complete Car Wash candidate inventory (read-only; app code and art unchanged).

1. Alpha/edge for all 16 candidate files: canvas and RGBA per art/handoff/flagship_assets.csv; nothing inside the
   24 px margin; fully clear pixels carry no colour; no premultiplication fringe (edge pixels darker than any opaque
   colour in the same image); no red; nothing dark; pivots (roller + spin frames centred and identical in box,
   mud states share one centre, foam/sparkle centred, arch bottom-centre).
2. One composition per window over the real carwash_bg and vehicle_0_body in the 14 windows of
   scripts/check_carwash_layout.py. The backplate is placed with the same maths as CarWashScene.layoutBackplate
   (floor row 1180 on the car's ground line, keep-arch zoom, blurred side fill), so the PAINTED rollers and arch
   appear where the app really shows them. Candidate layers use the proposals from each group's own QA:
     rollers: beside the car (A) or behind it (B), as qa_roller_layouts.py;
     mud_0: four decals 0.30 x car width on the sills/arches/door, clipped to the car;
     foam 56 pt, sparkle 40 pt, drop r*1.4 x r*2.8 pt (r 6..11), as the scene sizes them;
     arch: in front of the car, 1.44 x car width, feet on the ground line, as qa_arch.py.
   Reported per window: controls each overlay layer would cover; candidate rollers vs the painted rollers; the
   candidate arch vs the painted arch; how much of each candidate is on screen.
Usage: python3 qa_full.py <candidate_dir> <out_dir>"""
import colorsys
import importlib.util
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_dilation

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
cand, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
lum = lambda p: 0.2126 * p[..., 0] + 0.7152 * p[..., 1] + 0.0722 * p[..., 2]

SPEC = {'carwash_arch': (1536, 1024), 'carwash_brush_roller': (512, 768), 'carwash_drop': (64, 128),
        'carwash_foam': (128, 128), 'carwash_sparkle': (128, 128)}
SPEC.update({f'carwash_brush_spin_{i:02d}': (512, 768) for i in range(8)})
SPEC.update({f'carwash_mud_{i}': (512, 512) for i in range(3)})

# ---------- 1. alpha / edge ----------
asset_ok = True
boxes = {}
for name, size in sorted(SPEC.items()):
    im = Image.open(os.path.join(cand, name + '.png'))
    a = np.asarray(im.convert('RGBA')); al = a[..., 3]; rgb = a[..., :3].astype(float)
    m = 24
    margin = not (al[:m].any() or al[-m:].any() or al[:, :m].any() or al[:, -m:].any())
    clear_colour = int(rgb[al == 0].max(initial=0))
    ys, xs = np.nonzero(al > 8); box = (xs.min(), ys.min(), xs.max(), ys.max()); boxes[name] = box
    opaque = rgb[al >= al.max() * 0.85]
    edge = (al > 8) & (al < al.max() * 0.6)
    fringe = float((lum(rgb[edge]) < lum(opaque).min() - 5).mean() * 100) if edge.any() else 0.0
    hs = np.array([colorsys.rgb_to_hsv(*(p / 255)) for p in opaque[::max(1, len(opaque) // 4000)]])
    red = float((((hs[:, 0] < 0.03) | (hs[:, 0] > 0.95)) & (hs[:, 1] > 0.4)).mean() * 100)
    dark = float((lum(opaque) < 90).mean() * 100)
    good = im.size == size and im.mode == 'RGBA' and margin and clear_colour == 0 and fringe < 1 and red < 0.5 and dark < 0.5
    asset_ok &= good
    print(f'{name:24} {im.size[0]}x{im.size[1]} {im.mode}: margin clear {margin}; clear px colour {clear_colour}; '
          f'fringe {fringe:.2f}%; red {red:.2f}%; dark {dark:.2f}%; box {box}  {"ok" if good else "CHECK"}')

def centre(b): return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
piv = []
rc = centre(boxes['carwash_brush_roller'])
piv.append(('roller centred (centre pivot)', abs(rc[0] - 255.5) <= 2 and abs(rc[1] - 383.5) <= 2, f'{rc}'))
# rotating bristles move the side silhouette a few px; what must not move is the axis (box centre) and the caps (top/bottom)
sb = [boxes[f'carwash_brush_spin_{i:02d}'] for i in range(8)]
spin_same = all(abs(centre(b)[0] - rc[0]) <= 3 and b[1] == boxes['carwash_brush_roller'][1] and b[3] == boxes['carwash_brush_roller'][3] for b in sb)
piv.append(('spin frames: axis centre within 3 px and caps on the same rows (no jitter)', spin_same,
            f'side edges vary {min(b[0] for b in sb)}-{max(b[0] for b in sb)} / {min(b[2] for b in sb)}-{max(b[2] for b in sb)} px'))
mc = [centre(boxes[f'carwash_mud_{i}']) for i in range(3)]
piv.append(('mud states share one centre (+-3 px)', max(abs(c[j] - mc[0][j]) for c in mc for j in (0, 1)) <= 3, f'{mc}'))
for n in ('carwash_foam', 'carwash_sparkle'):
    c = centre(boxes[n]); piv.append((f'{n} centred', abs(c[0] - 63.5) <= 1.5 and abs(c[1] - 63.5) <= 1.5, f'{c}'))
ab = boxes['carwash_arch']
piv.append(('arch bottom-centre (centre x, feet on margin line)', abs(centre(ab)[0] - 767.5) <= 2 and 996 <= ab[3] <= 999, f'{ab}'))
spin = [np.asarray(Image.open(os.path.join(cand, f'carwash_brush_spin_{i:02d}.png'))) for i in range(8)]
distinct = len({s.tobytes() for s in spin}) == 8
piv.append(('8 distinct spin frames; frame 00 = roller still', distinct and
            np.array_equal(spin[0], np.asarray(Image.open(os.path.join(cand, 'carwash_brush_roller.png')))), ''))
for n, okp, d in piv:
    asset_ok &= okp
    print(f'pivot/clip: {n}: {okp} {d}')
print('RESULT (assets):', 'pass' if asset_ok else 'CHECK')

# ---------- 2. composition ----------
spec = importlib.util.spec_from_file_location('cwl', os.path.join(ROOT, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec); spec.loader.exec_module(cwl)
bg = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Scenes/carwash_bg.jpg')).convert('RGB')
car_img = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Vehicles/vehicle_0_body.png')).convert('RGBA')
T = {n: Image.open(os.path.join(cand, n + '.png')).convert('RGBA') for n in SPEC}
TW, TH = bg.size; GROUND, ARCH_TOP = 1180, 330
# painted features of carwash_bg, in source pixels (x0, y0 top, x1, y1)
PAINTED = {'painted left roller': (105, 450, 228, 862), 'painted right roller': (795, 450, 918, 862),
           'painted arch + door': (200, 240, 825, 905)}
ARCH_PARTS = {'left pillar': (31, 42, 233, 999), 'right pillar': (1303, 42, 1505, 999), 'beam': (44, 42, 1492, 262),
              'nozzles+drops': (296, 250, 1240, 440)}
RA = 768 / 512; rb = boxes['carwash_brush_roller']; fill_w = (rb[2] - rb[0] + 1) / 512


def backplate(W, H, gy_scene):
    """CarWashScene.layoutBackplate: returns scale, centre y, blur scale (or None)."""
    gy = TH * GROUND / TH; arch_top = TH * ARCH_TOP / TH
    vertical = max((H / 2 - gy_scene) / gy, (gy_scene + H / 2) / (TH - gy))
    cover = max(W / TW, vertical)
    keep = max((H / 2 - gy_scene) / (gy - arch_top), 0.6 * W / TW)
    sc = max(vertical, min(cover, keep)) * 1.005
    return sc, gy_scene + (gy - TH / 2) * sc, (cover * 1.02 if TW * sc < W - 1 else None)


def area(r): return max(0.0, r[2] - r[0]) * max(0.0, r[3] - r[1])
def overlap(a, b): return area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))
def onscreen(r, W, H): return overlap(r, (-W / 2, -H / 2, W / 2, H / 2)) / max(1e-6, area(r))


rows, sheets = [], []
for name, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins); car = L['car']; carW = L['carW']; carH = car[3] - car[1]
    sc, bpy, blur = backplate(W, H, L['ground'])
    src = lambda r: ((r[0] - TW / 2) * sc, bpy + (TH / 2 - r[3]) * sc, (r[2] - TW / 2) * sc, bpy + (TH / 2 - r[1]) * sc)
    painted = {k: src(r) for k, r in PAINTED.items()}
    controls = {'back button': L['back'], 'drive': (L['drive'][0] - 105, L['drive'][1] - 40, L['drive'][0] + 105, L['drive'][1] + 40)}
    for i, (x, y) in enumerate(L['tools']): controls[f'tool {i}'] = (x - L['hit'], y - L['hit'], x + L['hit'], y + L['hit'])
    for i, (x, y) in enumerate(L['pots']): controls[f'pot {i}'] = (x - 34, y - 34, x + 34, y + 34)
    if L.get('guide'): controls['guide'] = L['guide']
    # rollers (proposal from qa_roller_layouts.py)
    obst = list(controls.values()); placed = None
    for s in [1.15, 1.0, 0.9, 0.8, 0.7, 0.6]:
        h = carH * s; w = h / RA; vis = w * fill_w
        if vis < 44: break
        rs = [((car[2] if sd > 0 else car[0]) + sd * 0.2 * vis - vis / 2, car[1], (car[2] if sd > 0 else car[0]) + sd * 0.2 * vis + vis / 2, car[1] + h) for sd in (-1, 1)]
        if all(cwl.inside(r, L['safe']) for r in rs) and not any(cwl.inter(r, o) for r in rs for o in obst):
            placed = ('beside', w, h, rs); break
    if not placed:
        for s in [1.30, 1.15, 1.0, 0.9, 0.8]:
            h = carH * s; w = h / RA; vis = w * fill_w
            rs = [(sd * carW * 0.36 - vis / 2, car[1], sd * carW * 0.36 + vis / 2, car[1] + h) for sd in (-1, 1)]
            if all(cwl.inside(r, L['safe']) for r in rs) and not any(cwl.inter(r, o) for r in rs for o in obst) and vis >= 44:
                placed = ('behind', w, h, rs); break
    # arch (proposal from qa_arch.py)
    A = carW * 1.44; k = A / 1536; ax0 = (car[0] + car[2]) / 2 - A / 2; ay0 = car[1] - (1023 - 998) * k
    aparts = {n: (ax0 + r[0] * k, ay0 + (1023 - r[3]) * k, ax0 + r[2] * k, ay0 + (1023 - r[1]) * k) for n, r in ARCH_PARTS.items()}
    arch_hits = sorted({c for p in aparts.values() for c, rr in controls.items() if cwl.inter(p, rr)})
    # sparkles drawn just above the roof (Burst at the car's half-height / clean celebration)
    spark_zone = (car[0], car[3], car[2], car[3] + 40 * 1.2)
    spark_hits = sorted(c for c, rr in controls.items() if cwl.inter(spark_zone, rr))
    # duplication with painted features
    pr = [painted['painted left roller'], painted['painted right roller']]
    pr_vis = [onscreen(r, W, H) for r in pr]
    pr_hidden_by_car = [overlap(r, car) / max(1e-6, area(r)) for r in pr]
    roller_dup = [max(overlap(r, p) / max(1e-6, area(r)) for p in pr) for r in placed[3]] if placed else []
    pa = painted['painted arch + door']
    arch_over_painted = max(overlap(aparts['beam'], pa) / area(aparts['beam']), 0)
    pillar_on_painted_roller = max(overlap(aparts[s], p) / area(aparts[s]) for s in ('left pillar', 'right pillar') for p in pr)
    rows.append(dict(name=name, W=W, H=H, placed=placed, arch_hits=arch_hits, spark_hits=spark_hits, pr_vis=pr_vis,
                     pr_car=pr_hidden_by_car, roller_dup=roller_dup, arch_over=arch_over_painted, pil_roll=pillar_on_painted_roller,
                     pillars=(onscreen(aparts['left pillar'], W, H), onscreen(aparts['right pillar'], W, H)),
                     pillars_x=tuple(max(0.0, min(p[2], W / 2) - max(p[0], -W / 2)) / (p[2] - p[0]) for p in (aparts['left pillar'], aparts['right pillar'])),
                     beam_top_cut=aparts['beam'][3] > H / 2,
                     blur=blur is not None, painted_arch_vis=onscreen(pa, W, H)))
    # ---- render (half scale) ----
    s2 = 0.5; Wi, Hi = int(W * s2), int(H * s2)
    to_px = lambda x, y: (int(round((x + W / 2) * s2)), int(round((H / 2 - y) * s2)))
    img = Image.new('RGBA', (Wi, Hi), (224, 242, 255, 255))
    def put_bg(scale, blurred):
        bw, bh = max(1, int(TW * scale * s2)), max(1, int(TH * scale * s2))
        b = bg.resize((bw, bh), Image.LANCZOS)
        if blurred: b = b.filter(ImageFilter.GaussianBlur(11))
        x0, y0 = to_px(-TW * scale / 2, (bpy if not blurred else L['ground'] + (GROUND - TH / 2) * scale) + TH * scale / 2)
        img.paste(b.convert('RGBA'), (x0, y0))
    if blur: put_bg(blur, True)
    put_bg(sc, False)
    def put(t, r):
        x0, y0 = to_px(r[0], r[3]); w, h = max(1, int((r[2] - r[0]) * s2)), max(1, int((r[3] - r[1]) * s2))
        img.alpha_composite(t.resize((w, h), Image.LANCZOS), (x0, y0))
    if placed:
        _, w, h, rs = placed
        for r in rs:
            cx = (r[0] + r[2]) / 2; put(T['carwash_brush_roller'], (cx - w / 2, r[1], cx + w / 2, r[1] + h))
    # car + mud clipped to the car
    carlayer = Image.new('RGBA', (Wi, Hi), (0, 0, 0, 0))
    cx0, cy0 = to_px(car[0], car[3]); cw, ch = max(1, int(carW * s2)), max(1, int(carH * s2))
    body = car_img.resize((cw, ch), Image.LANCZOS); carlayer.alpha_composite(body, (cx0, cy0))
    mud = Image.new('RGBA', (Wi, Hi), (0, 0, 0, 0)); md = carW * 0.30
    for u, v in ((0.2, 0.18), (0.8, 0.18), (0.5, 0.45), (0.33, 0.62)):
        mx, my = car[0] + carW * u, car[1] + carH * v
        mud.alpha_composite(T['carwash_mud_0'].resize((max(1, int(md * s2)),) * 2, Image.LANCZOS), to_px(mx - md / 2, my + md / 2))
    mask = Image.new('L', (Wi, Hi), 0); mask.paste(body.getchannel('A'), (cx0, cy0))
    mud.putalpha(Image.fromarray((np.asarray(mud.getchannel('A'), float) * np.asarray(mask, float) / 255).astype(np.uint8)))
    carlayer.alpha_composite(mud); img.alpha_composite(carlayer)
    F, S = 128 * 0.55 * 0.8, 128 * 0.45 * 0.7
    for i in range(4):
        fx, fy = car[0] + carW * (0.2 + 0.2 * i), car[1] + carH * (0.5 + 0.1 * (i % 2)); put(T['carwash_foam'], (fx - F / 2, fy - F / 2, fx + F / 2, fy + F / 2))
    for i in range(3):
        r = 6 + 2.5 * i; dx, dy = car[0] + carW * (0.3 + 0.2 * i), car[1] + carH * 0.06
        put(T['carwash_drop'], (dx - r * 0.7, dy - r * 1.4, dx + r * 0.7, dy + r * 1.4))
    for i in range(4):
        sx, sy = car[0] + carW * (0.12 + 0.25 * i), car[3] + 18 + 14 * (i % 2); put(T['carwash_sparkle'], (sx - S / 2, sy - S / 2, sx + S / 2, sy + S / 2))
    put(T['carwash_arch'], (ax0, ay0, ax0 + A, ay0 + 1024 * k))
    d = ImageDraw.Draw(img)                     # controls drawn on top, as in the scene (z 300)
    for c, r in controls.items():
        x0, y0 = to_px(r[0], r[3]); x1, y1 = to_px(r[2], r[1])
        if c.startswith('tool'): d.ellipse((x0, y0, x1, y1), outline=(90, 140, 230, 255), width=2)
        elif c.startswith('pot'): continue          # pots only show with the paint tool
        else: d.rectangle((x0, y0, x1, y1), outline=(90, 140, 230, 255), width=2)
    sheets.append(img.convert('RGB'))

for i in range(0, len(sheets), 7):
    part = sheets[i:i + 7]; hmax = max(im.height for im in part)
    sheet = Image.new('RGB', (sum(im.width for im in part) + 12 * len(part), hmax), (255, 255, 255)); x = 0
    for im in part: sheet.paste(im, (x, 0)); x += im.width + 12
    sheet.save(os.path.join(out, f'full_layouts_{i // 7 + 1}.jpg'), quality=85)

print()
for r in rows:
    pl = r['placed']
    roll = f"rollers {pl[0]} ({', '.join(f'{v * 100:.0f}%' for v in r['roller_dup'])} on the painted rollers)" if pl else 'rollers NO ROOM'
    print(f"{r['name']:38} {r['W']}x{r['H']}: painted rollers on screen {r['pr_vis'][0] * 100:3.0f}%/{r['pr_vis'][1] * 100:3.0f}%, "
          f"behind the car {r['pr_car'][0] * 100:3.0f}%/{r['pr_car'][1] * 100:3.0f}%; {roll}; "
          f"arch beam over painted arch {r['arch_over'] * 100:3.0f}%, pillars over painted rollers {r['pil_roll'] * 100:3.0f}%; "
          f"arch pillars on screen {r['pillars'][0] * 100:3.0f}%/{r['pillars'][1] * 100:3.0f}%; "
          f"arch covers {', '.join(r['arch_hits']) or 'no control'}; sparkles near {', '.join(r['spark_hits']) or 'no control'}; "
          f"blurred side fill {r['blur']}")
n = len(rows)
print(f"\nSUMMARY: rollers beside the car {sum(1 for r in rows if r['placed'] and r['placed'][0] == 'beside')}/{n}, behind "
      f"{sum(1 for r in rows if r['placed'] and r['placed'][0] == 'behind')}/{n}, no room {sum(1 for r in rows if not r['placed'])}/{n}; "
      f"candidate rollers overlap painted rollers (>10%) in {sum(1 for r in rows if r['roller_dup'] and max(r['roller_dup']) > 0.10)}/{n}; "
      f"painted rollers at least half on screen in {sum(1 for r in rows if min(r['pr_vis']) >= 0.5)}/{n}; "
      f"arch covers a control in {sum(1 for r in rows if r['arch_hits'])}/{n} (guide in {sum(1 for r in rows if 'guide' in r['arch_hits'])}); "
      f"arch beam overlaps the painted arch in {sum(1 for r in rows if r['arch_over'] > 0.10)}/{n}; "
      f"both arch pillars fully on screen {sum(1 for r in rows if min(r['pillars']) > 0.99)}/{n} "
      f"(horizontally {sum(1 for r in rows if min(r['pillars_x']) > 0.99)}/{n}; beam cut by the top edge in {sum(1 for r in rows if r['beam_top_cut'])}/{n}); "
      f"sparkle zone touches a control in {sum(1 for r in rows if r['spark_hits'])}/{n}")
