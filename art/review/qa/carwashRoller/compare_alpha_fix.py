#!/usr/bin/env python3
"""Before/after evidence for the roller alpha-export fix (read-only).

Compares the corrected roller group (this branch) with the original candidate (claude/carwash-roller-candidate
@ f41f5d0, read with `git show`, never modified) and checks that ONLY soft edge pixels changed:
  - same files, canvas, mode; alpha channel byte-identical;
  - RGB byte-identical on every opaque pixel more than 1 px inside the outline (the whole design);
  - changed pixels lie only on the outline: soft pixels (0 < alpha < 255), or outline pixels whose 3x3 supersample
    alpha rounds to 255 but includes a partly covered sample (these may move by at most 1 level); clear pixels
    still carry no colour;
  - edge pixels no longer darker than the art (the stricter fringe test from claude/carwash-full-candidate-qa @ 9cd1e11):
    edge luminance vs the nearest opaque pixels, before and after;
  - frame identity: still == spin_00, 8 distinct frames, loop: the interior frame k -> k+1 difference images
    (07 -> 00 included) are byte-identical to f41f5d0's.
Writes roller_alpha_before_after.png (4x zoom of one edge on a light floor colour and on the app's sky blue).
Usage: python3 compare_alpha_fix.py <fixed_dir> <out_dir>"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt

fixed, out = sys.argv[1], sys.argv[2]
SRC = 'f41f5d0'
NAMES = ['carwash_brush_roller'] + [f'carwash_brush_spin_{i:02d}' for i in range(8)]
lum = lambda p: 0.2126 * p[..., 0] + 0.7152 * p[..., 1] + 0.0722 * p[..., 2]
ok = True


def old_img(n):
    data = subprocess.check_output(['git', 'show', f'{SRC}:art/review/flagships/carWash/{n}.png'])
    import io
    return Image.open(io.BytesIO(data))


def near_opaque_lum(a):
    """For every pixel, luminance of the nearest fully opaque pixel."""
    al = a[..., 3]; rgb = a[..., :3].astype(float)
    _, idx = distance_transform_edt(al < 255, return_indices=True)
    return lum(rgb[idx[0], idx[1]])


olds, news = {}, {}
for n in NAMES:
    o, f = old_img(n), Image.open(os.path.join(fixed, n + '.png'))
    olds[n], news[n] = np.asarray(o), np.asarray(f)
    A, B = olds[n].astype(int), news[n].astype(int)
    same_shape = o.size == f.size == ((512, 768)) and o.mode == f.mode == 'RGBA'
    alpha_same = np.array_equal(A[..., 3], B[..., 3])
    outline = binary_dilation(A[..., 3] < 255, iterations=1)          # soft/clear px and the opaque ring touching them
    interior = (A[..., 3] == 255) & ~outline
    rgb_opaque_same = np.array_equal(A[interior][:, :3], B[interior][:, :3])
    changed = np.any(A[..., :3] != B[..., :3], axis=2)
    ring = changed & (A[..., 3] == 255)
    ring_max = int(np.abs(A[..., :3] - B[..., :3]).max(axis=2)[ring].max(initial=0))
    only_soft = bool(np.all(outline[changed])) and ring_max <= 1
    clear_ok = int(B[..., :3][B[..., 3] == 0].max(initial=0)) == 0
    soft = (A[..., 3] > 0) & (A[..., 3] < 255)
    edge = (A[..., 3] > 8) & (A[..., 3] < 255 * 0.6)
    ref_o, ref_n = near_opaque_lum(A), near_opaque_lum(B)
    d_old = (lum(A[..., :3].astype(float)) - ref_o)[edge]; d_new = (lum(B[..., :3].astype(float)) - ref_n)[edge]
    op_min = lum(B[..., :3][B[..., 3] >= 255 * 0.85].astype(float)).min()
    fr_old = float((lum(A[..., :3][edge].astype(float)) < lum(A[..., :3][A[..., 3] >= 255 * .85].astype(float)).min() - 5).mean() * 100)
    fr_new = float((lum(B[..., :3][edge].astype(float)) < op_min - 5).mean() * 100)
    good = same_shape and alpha_same and rgb_opaque_same and only_soft and clear_ok and fr_new < 1
    ok &= good
    print(f'{n:24} canvas/mode same {same_shape}; alpha identical {alpha_same}; interior RGB identical '
          f'{rgb_opaque_same} ({interior.sum()} px); changed: {(changed & soft).sum()} of {soft.sum()} soft px + {ring.sum()} outline px at alpha 255 '
          f'(max {ring_max} level), all on the outline {only_soft}; clear px colourless {clear_ok}; '
          f'edge lum vs nearest opaque: median {np.median(d_old):+.0f} -> {np.median(d_new):+.0f}; '
          f'fringe {fr_old:.2f}% -> {fr_new:.2f}%  {"ok" if good else "CHECK"}')

# frame identity and loop (the generator also asserts render(PERIOD) == frame 00 within 2 levels)
same_still = np.array_equal(news['carwash_brush_roller'], news['carwash_brush_spin_00'])
distinct = len({news[n].tobytes() for n in NAMES[1:]}) == 8
seq = [f'carwash_brush_spin_{i:02d}' for i in range(8)]
def inner(d, x):
    m = (d[x][..., 3] == 255) & ~binary_dilation(d[x][..., 3] < 255, iterations=1)
    return m
loop_same = True; step_new = []
for i in range(8):
    a_, b_ = seq[i], seq[(i + 1) % 8]
    m = inner(olds, a_) & inner(olds, b_)
    dn = news[a_].astype(int)[m] - news[b_].astype(int)[m]; do = olds[a_].astype(int)[m] - olds[b_].astype(int)[m]
    loop_same &= np.array_equal(dn, do); step_new.append(round(float(np.abs(dn).mean()), 2))
ok &= same_still and distinct and loop_same
print(f'frames: still == spin_00 {same_still}; 8 distinct {distinct}; interior frame-to-frame difference images (incl. 07->00) '
      f'identical to f41f5d0 {loop_same} (mean step {step_new})')

# before/after edge zoom
o, f = old_img('carwash_brush_roller').convert('RGBA'), Image.open(os.path.join(fixed, 'carwash_brush_roller.png')).convert('RGBA')
crop = (40, 300, 160, 420); tiles = []
for floor in ((250, 214, 196, 255), (224, 242, 255, 255)):
    for im in (o, f):
        b = Image.new('RGBA', im.size, floor); b.alpha_composite(im)
        tiles.append(b.crop(crop).resize((360, 360), Image.NEAREST))
sheet = Image.new('RGB', (4 * 360 + 3 * 10, 360), (255, 255, 255))
for i, t in enumerate(tiles): sheet.paste(t.convert('RGB'), (i * 370, 0))
sheet.save(os.path.join(out, 'roller_alpha_before_after.png'))
print('before/after zoom: [floor colour: before | after] [app sky blue: before | after] -> roller_alpha_before_after.png')
print('RESULT:', 'pass (only outline pixels changed; design identical)' if ok else 'CHECK')
