#!/usr/bin/env python3
"""QA for the baby_triceratops_happy_00..07 candidate clip (adapted from qa_trex_happy.py at c4c7d58: triceratops egg slot k=2) (read-only; app code and art unchanged).

1. Spec (art/handoff/flagship_assets.csv row "obj_baby_longneck/trex/triceratops (exist) + clips"): names
   baby_triceratops_happy_00..07, no gap or extra frame, 760x900 RGBA PNG, 24 px clear margin, bottom-centre anchor
   (content bottom on the margin line +-4 px, centred within 3 % of the width; the official checker's rule), one canvas
   for the whole clip. The official checker does not parse this row's clip column yet, so these rules are applied
   here with its tolerances.
2. Straight alpha / edges: clear pixels carry no colour; no premultiplication fringe (edge pixels darker than any
   opaque colour) and edge luminance vs the nearest opaque pixel, compared with the accepted still; dark pixels
   (luminance < 90: the designed pupils) no more than in the still.
3. Fidelity to the accepted still obj_baby_triceratops.png: frame 00 vs the still scaled the same way (mean colour
   difference); every frame's colour histogram vs the still; frame-to-frame motion (largest content shift) and the
   return 07 -> still.
4. Placement in DinoNurseryScene over the real dinonursery_bg in the 14 windows of scripts/check_carwash_layout.py
   (iPhone, iPad, Split View, Slide Over, Stage Manager, iPhone Duo): egg/baby sprite size min(W,H)*0.17 at the
   shared obj_egg aspect, triceratops egg (k = 2) at (-0.3W + 2.2 size, -0.02H); checks on screen / inside the safe area / clear of the
   back button, the drawn nest, tub, food, ball and the other eggs, for the rest pose and every clip frame; the size
   jump when the clip starts (spec canvas vs the still) in points.
Usage: python3 qa_happy.py <clip_dir> <still_png> <out_dir> [fit_dir]"""
import importlib.util
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
clip_dir, still_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
fit_dir = sys.argv[4] if len(sys.argv) > 4 else None
os.makedirs(out, exist_ok=True)
lum = lambda p: 0.2126 * p[..., 0] + 0.7152 * p[..., 1] + 0.0722 * p[..., 2]
NAMES = [f'baby_triceratops_happy_{i:02d}' for i in range(8)]
ok = True


def stats(a):
    a = a.astype(float); al = a[..., 3]; rgb = a[..., :3]
    ys, xs = np.nonzero(al > 8)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    op = rgb[al >= 217]; edge = (al > 8) & (al < 153)
    fringe = float((lum(rgb[edge]) < lum(op).min() - 5).mean() * 100)
    _, idx = distance_transform_edt(al < 255, return_indices=True)
    rel = float(np.median(lum(rgb[edge]) - lum(rgb[idx[0], idx[1]])[edge]))
    dark = float((lum(op) < 90).mean() * 100)
    return dict(box=box, fringe=fringe, rel=rel, dark=dark, clear=int(rgb[al == 0].max(initial=0)))


still = Image.open(still_path).convert('RGBA'); S = stats(np.asarray(still))
print(f"accepted still {os.path.basename(still_path)} {still.size}: box {S['box']}; fringe {S['fringe']:.2f}%; "
      f"edge vs nearest opaque {S['rel']:+.0f}; dark (pupils) {S['dark']:.2f}%")

# ---- 1 + 2: spec and edges ----
files = sorted(f for f in os.listdir(clip_dir) if f.startswith('baby_triceratops_happy_'))
names_ok = files == [n + '.png' for n in NAMES]
print(f"names: {len(files)} files, exactly baby_triceratops_happy_00..07 with no gap/extra: {names_ok}")
ok &= names_ok
frames = [Image.open(os.path.join(clip_dir, n + '.png')) for n in NAMES]
arr = [np.asarray(f.convert('RGBA')) for f in frames]
for n, f, a in zip(NAMES, frames, arr):
    W, H = f.size; al = a[..., 3]; m = 24
    st = stats(a); l, t, r, b = st['box']
    margin = not (al[:m].any() or al[-m:].any() or al[:, :m].any() or al[:, -m:].any())
    anchor = abs(b - (H - m)) <= 4 and abs((l + r) / 2 - W / 2) <= 0.03 * W
    good = f.size == (760, 900) and f.mode == 'RGBA' and margin and anchor and st['clear'] == 0 and st['fringe'] < 1 \
        and st['rel'] >= S['rel'] - 3 and st['dark'] <= S['dark'] + 0.2
    ok &= good
    print(f"{n}: {f.size} {f.mode}; margin clear {margin}; bottom-centre (bottom {b}, centre x {(l + r) / 2:.0f}) {anchor}; "
          f"clear px colour {st['clear']}; fringe {st['fringe']:.2f}%; edge vs nearest opaque {st['rel']:+.0f}; "
          f"dark {st['dark']:.2f}%  {'ok' if good else 'CHECK'}")
same_canvas = len({f.size for f in frames}) == 1
print(f"one canvas for the clip: {same_canvas}"); ok &= same_canvas

# ---- 3: fidelity and motion ----
sb = S['box']; ref = still.crop(sb)
b0 = stats(arr[0])['box']
ref_s = np.asarray(ref.resize((b0[2] - b0[0], b0[3] - b0[1]), Image.LANCZOS)).astype(float)
f0 = arr[0][b0[1]:b0[3], b0[0]:b0[2]].astype(float)
m = (ref_s[..., 3] > 250) & (f0[..., 3] > 250)
d0 = float(np.abs(ref_s[m][:, :3] - f0[m][:, :3]).mean())
print(f"frame 00 vs the still scaled to the same box: mean colour difference {d0:.2f} levels on {m.sum()} opaque px")
ok &= d0 < 4


def hist(a):
    op = a[..., 3] > 250
    return np.histogramdd(a[op][:, :3] // 32, bins=(8, 8, 8), range=((0, 8),) * 3)[0].ravel() / op.sum()


hs = hist(np.asarray(still)); hd = [0.5 * np.abs(hist(a) - hs).sum() for a in arr]
print('palette distance to the still per frame (0 = identical colour distribution): ' + ', '.join(f'{x:.3f}' for x in hd))
ok &= max(hd) < 0.05
# motion: centroid of the upper half (head + neck) per frame, in canvas px
def head(a):
    al = a[..., 3].astype(float); H = al.shape[0]; ys, xs = np.nonzero(al > 128)
    top = ys.min(); sel = ys < top + (ys.max() - top) * 0.35
    return xs[sel].mean(), ys[sel].mean()
hp = [head(a) for a in arr]
steps = [float(np.hypot(hp[i + 1][0] - hp[i][0], hp[i + 1][1] - hp[i][1])) for i in range(7)]
print('head position (x, y) per frame: ' + ', '.join(f'({x:.0f},{y:.0f})' for x, y in hp))
print('head travel per frame step (px): ' + ', '.join(f'{s:.0f}' for s in steps) +
      f"; largest {max(steps):.0f} px; 07 vs 00 {np.hypot(hp[7][0] - hp[0][0], hp[7][1] - hp[0][1]):.0f} px (the scene then restores the still)")
ok &= max(steps) < 60
# complete loop: 07 -> 00 is a normal step (no jump), and all 8 frames are distinct
loop_step = float(np.hypot(hp[0][0] - hp[7][0], hp[0][1] - hp[7][1]))
distinct = len({a.tobytes() for a in arr}) == 8
seam = float(np.abs(arr[7].astype(int) - arr[0].astype(int))[..., :3][(arr[7][..., 3] == 255) & (arr[0][..., 3] == 255)].mean())
mids = [float(np.abs(arr[i + 1].astype(int) - arr[i].astype(int))[..., :3][(arr[i][..., 3] == 255) & (arr[i + 1][..., 3] == 255)].mean()) for i in range(7)]
print(f'loop: 07 -> 00 head step {loop_step:.0f} px (other steps {min(steps):.0f}-{max(steps):.0f} px); mean colour change 07 -> 00 {seam:.2f} '
      f'(other steps {min(mids):.2f}-{max(mids):.2f}); 8 distinct frames {distinct}')
ok &= distinct and loop_step <= max(steps) and seam <= max(mids)

# ---- 4: placement in the scene ----
spec = importlib.util.spec_from_file_location('cwl', os.path.join(ROOT, 'scripts/check_carwash_layout.py'))
cwl = importlib.util.module_from_spec(spec); spec.loader.exec_module(cwl)
bg = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Scenes/dinonursery_bg.jpg')).convert('RGB')
egg = Image.open(os.path.join(ROOT, 'PoopMachine/Art/Objects/obj_egg.png')); EAR = egg.size[0] / egg.size[1]
obj = {n: Image.open(os.path.join(ROOT, f'PoopMachine/Art/Objects/obj_{n}.png')).convert('RGBA') for n in ('leaves', 'melon', 'ball')}
other = [Image.open(os.path.join(ROOT, f'PoopMachine/Art/Objects/obj_{n}.png')).convert('RGBA') for n in ('egg', 'egg')]
def sprite(sz, ar):                      # PlayObject.init: (size * min(1.4, ar), size / max(1, ar))
    return sz * min(1.4, ar), sz / max(1, ar)
fbox = [stats(a)['box'] for a in arr]
rows, sheets = [], []
for name, (W, H, ins) in cwl.WINDOWS.items():
    L = cwl.compute(W, H, ins); safe = L['safe']; back = L['back']
    sz = min(W, H) * 0.17
    ew, eh = sprite(sz, EAR); px, py = -W * 0.3 + sz * 2.2, -H * 0.02   # triceratops egg = k 2 (the third egg)
    spr = (px - ew / 2, py - eh / 2, px + ew / 2, py + eh / 2)
    def content(box, cw, chh):
        return (spr[0] + box[0] / cw * ew, spr[3] - box[3] / chh * eh, spr[0] + box[2] / cw * ew, spr[3] - box[1] / chh * eh)
    still_c = content(S['box'], *still.size)
    clip_c = [content(b, 760, 900) for b in fbox]
    nest = (-W * 0.1 - W * 0.3, -H * 0.05 - H * 0.05, -W * 0.1 + W * 0.3, -H * 0.05 + H * 0.05)
    tub = (W * 0.12, -H * 0.43, W * 0.48, -H * 0.30)
    others = {f'egg {k}': (px + (k - 2) * sz * 1.1 - ew / 2, py - eh / 2, px + (k - 2) * sz * 1.1 + ew / 2, py + eh / 2) for k in (0, 1)}
    fsz = sz * 0.6
    foods = {}
    for i, (n, o) in enumerate([('leaves', obj['leaves']), ('melon', obj['melon']), ('leaves', obj['leaves'])]):
        w_, h_ = sprite(fsz, o.size[0] / o.size[1]); fx, fy = -W * 0.4 + i * sz * 0.7, -H * 0.3
        foods[f'{n} {i}'] = (fx - w_ / 2, fy - h_ / 2, fx + w_ / 2, fy + h_ / 2)
    bw_, bh_ = sprite(fsz, obj['ball'].size[0] / obj['ball'].size[1]); ball = (W * 0.3 - bw_ / 2, H * 0.2 - bh_ / 2, W * 0.3 + bw_ / 2, H * 0.2 + bh_ / 2)
    union = (min(c[0] for c in clip_c), min(c[1] for c in clip_c), max(c[2] for c in clip_c), max(c[3] for c in clip_c))
    in_safe = cwl.inside(union, safe); on_screen = cwl.inside(union, (-W / 2, -H / 2, W / 2, H / 2))
    hits = sorted(k for k, r in {'back button': back, 'tub': tub, 'ball': ball, **others, **foods}.items() if cwl.inter(union, r))
    on_nest = cwl.inter(union, nest)
    h_still = still_c[3] - still_c[1]; h_clip = clip_c[0][3] - clip_c[0][1]
    w_still = still_c[2] - still_c[0]; w_clip = clip_c[0][2] - clip_c[0][0]
    jump = (1 - h_clip / h_still) * 100; feet = clip_c[0][1] - still_c[1]; wjump = (1 - w_clip / w_still) * 100
    rows.append((name, W, H, sz, ew, eh, h_still, jump, feet, in_safe, on_screen, hits, on_nest, wjump, w_still))
    # preview (half scale): backdrop aspect-fill, drawn nest/tub, foods, ball, the other two eggs, triceratops at frame 04
    k = 0.5; Wi, Hi = int(W * k), int(H * k)
    s_ = max(Wi / bg.width, Hi / bg.height); bb = bg.resize((int(bg.width * s_) + 1, int(bg.height * s_) + 1))
    img = bb.crop(((bb.width - Wi) // 2, (bb.height - Hi) // 2, (bb.width - Wi) // 2 + Wi, (bb.height - Hi) // 2 + Hi)).convert('RGBA')
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    to = lambda x, y: (int((x + W / 2) * k), int((H / 2 - y) * k))
    def rect(r): (x0, y1), (x1, y0) = to(r[0], r[1]), to(r[2], r[3]); return (x0, y0, x1, y1)
    d.ellipse(rect(nest), fill=(237, 209, 158, 255), outline=(255, 255, 255, 255), width=3)
    d.rounded_rectangle(rect(tub), radius=int(40 * k), fill=(204, 235, 255, 255), outline=(255, 255, 255, 255), width=3)
    def put(im, r):
        x0, y0, x1, y1 = rect(r); img.alpha_composite(im.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
    for kk, r in others.items(): put(other[0], r)
    for kk, r in foods.items(): put(obj[kk.split()[0]], r)
    put(obj['ball'], ball)
    put(frames[4].convert('RGBA'), spr)
    d.rectangle(rect(back), outline=(90, 140, 230, 255), width=2)
    sheets.append(img.convert('RGB'))
for i in range(0, len(sheets), 7):
    part = sheets[i:i + 7]; hmax = max(im.height for im in part)
    sheet = Image.new('RGB', (sum(im.width for im in part) + 12 * len(part), hmax), (255, 255, 255)); x = 0
    for im in part: sheet.paste(im, (x, 0)); x += im.width + 12
    sheet.save(os.path.join(out, f'triceratops_happy_layouts_{i // 7 + 1}.jpg'), quality=85)
print()
for name, W, H, sz, ew, eh, hs_, jump, feet, in_safe, on_screen, hits, on_nest, wjump, ws_ in rows:
    print(f"{name:38} {W}x{H}: sprite {ew:.0f}x{eh:.0f} pt; baby {ws_:.0f}x{hs_:.0f} pt; clip start: {wjump:.1f}% narrower, {jump:.1f}% shorter, feet +{feet:.1f} pt; "
          f"all frames on screen {on_screen}, in safe area {in_safe}; overlaps {', '.join(hits) if hits else 'nothing'}"
          f"{'; stands on the drawn nest' if on_nest else ''}")
print(f"placement: on screen {sum(r[10] for r in rows)}/14, inside safe area {sum(r[9] for r in rows)}/14, "
      f"overlap-free {sum(1 for r in rows if not r[11])}/14; jump at clip start (strict canvas): {max(r[13] for r in rows):.1f}% narrower "
      f"({min(r[14] * r[13] / 100 for r in rows):.1f}-{max(r[14] * r[13] / 100 for r in rows):.1f} pt) and {max(r[7] for r in rows):.1f}% shorter "
      f"({min(r[6] * r[7] / 100 for r in rows):.1f}-{max(r[6] * r[7] / 100 for r in rows):.1f} pt)")

if fit_dir:   # proposal on the still's own canvas: no size jump
    fa = [np.asarray(Image.open(os.path.join(fit_dir, n + '.png')).convert('RGBA')) for n in NAMES]
    same0 = open(os.path.join(fit_dir, NAMES[0] + '.png'), 'rb').read() == open(still_path, 'rb').read()
    fs = [stats(a) for a in fa]
    inside = all(st['box'][0] >= 0 and st['box'][2] <= still.size[0] for st in fs)
    print(f"\nfit proposal ({still.size[0]}x{still.size[1]}, 4 px margin): frame 00 byte-identical to the still {same0}; fringe max "
          f"{max(s['fringe'] for s in fs):.2f}%; clear px colour max {max(s['clear'] for s in fs)} (frame 00 = the still's own "
          f"{S['clear']}); edge vs nearest opaque min {min(s['rel'] for s in fs):+.0f}; inside canvas {inside}; size jump 0 %")
print('RESULT:', 'pass' if ok else 'CHECK')
