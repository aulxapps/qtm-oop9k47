#!/usr/bin/env python3
"""Opaque-shell, size-balanced review candidates of the three repaired Dinosaur Nursery egg stills.

Source: the exact repaired stills on chatgpt/dino-eggs-tier1 @ a225b62 (read with `git show`; never changed):
  art/review/flagships/dinoNursery/dino_egg_{spotty,stripy,dotty}.png   640x820 RGBA, bottom-centre, 24 px margin.
Measured on those stills (2026-12-08): every shell interior is slightly translucent (alpha 245-254, never 255);
stripy is a visibly smaller egg (content 504x649 px vs spotty 592x767 and dotty 592x751) and carries a soft, pale
contact shadow under its base (alpha about 20-210) that is not part of the shell.

What this changes (and nothing else):
  1. stripy only: one uniform scale about the bottom-centre so its content height equals the mean of spotty and dotty
     (proportions kept; bottom stays on the 24 px line; still centred). Premultiplied, Lanczos resampling, straight
     alpha export.
  2. all three: shell made solid. Every pixel with alpha >= SOLID (240) becomes alpha 255; pixels below 240 keep their
     alpha exactly: the antialiased outline ramp and stripy's soft contact shadow stay as they were.
     RGB is not changed (straight alpha), so the pastel 3D shading and patterns are untouched.
     Fully clear pixels keep colour 0.
numpy/scipy/Pillow only; deterministic (identical bytes every run).
Usage: python3 make_eggs_opaque_balanced.py <repo> <out_dir>"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

SRC = 'a225b62'
EGGS = ['spotty', 'stripy', 'dotty']
W, H, M = 640, 820, 24
SOLID = 240


def load(repo, egg):
    b = subprocess.check_output(['git', '-C', repo, 'show', f'{SRC}:art/review/flagships/dinoNursery/dino_egg_{egg}.png'])
    return np.asarray(Image.open(io.BytesIO(b)).convert('RGBA')).astype(np.float64)


def box(a):
    ys, xs = np.nonzero(a[..., 3] > 8)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def rescale_bottom_centre(a, s):
    """Uniform scale s about the content's bottom-centre; premultiplied Lanczos; returns straight RGBA float."""
    l, t, r, b = box(a)
    al = a[..., 3:4] / 255
    pm = np.concatenate([a[..., :3] * al, a[..., 3:4]], axis=2)
    crop = pm[t:b, l:r]
    nw, nh = int(round((r - l) * s)), int(round((b - t) * s))
    chans = [np.asarray(Image.fromarray(crop[..., c].astype(np.float32), 'F').resize((nw, nh), Image.LANCZOS)) for c in range(4)]
    big = np.clip(np.dstack(chans), 0, None)
    big[..., 3] = np.clip(big[..., 3], 0, 255)
    big[..., :3] = np.minimum(big[..., :3], big[..., 3:4])                # premultiplied colour never exceeds alpha
    out = np.zeros_like(pm)
    cx = (l + r) / 2
    x0 = int(round(cx - nw / 2)); y0 = b - nh
    assert x0 >= M and x0 + nw <= W - M and y0 >= M, 'scaled egg would breach the 24 px margin'
    out[y0:b, x0:x0 + nw] = big
    alpha = out[..., 3]
    rgb = np.where(alpha[..., None] > 1e-3, out[..., :3] / np.maximum(alpha[..., None], 1e-3) * 255, 0)
    return np.dstack([rgb, alpha])


def make(repo):
    src = {e: load(repo, e) for e in EGGS}
    heights = {e: box(a)[3] - box(a)[1] for e, a in src.items()}
    target_h = (heights['spotty'] + heights['dotty']) / 2
    s = target_h / heights['stripy']
    res = {}
    for e in EGGS:
        a = rescale_bottom_centre(src[e], s) if e == 'stripy' else src[e].copy()
        a = a.round().clip(0, 255)
        a[..., 3] = np.where(a[..., 3] >= SOLID, 255, a[..., 3])          # solid shell; outline ramp + shadow unchanged
        o = a.astype(np.uint8)
        o[o[..., 3] == 0, :3] = 0
        assert not (o[:M, :, 3].any() or o[-M:, :, 3].any() or o[:, :M, 3].any() or o[:, -M:, 3].any()), f'{e}: margin'
        buf = io.BytesIO(); Image.fromarray(o, 'RGBA').save(buf, format='PNG', optimize=True)
        res[e] = buf.getvalue()
    return res, dict(heights=heights, target_h=target_h, stripy_scale=s)


if __name__ == '__main__':
    repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    res, info = make(repo)
    for e, b in res.items():
        open(os.path.join(out, f'dino_egg_{e}.png'), 'wb').write(b)
    print(f"source content heights {info['heights']}; target {info['target_h']:.1f} px; stripy uniform scale {info['stripy_scale']:.4f}; "
          f"shells solid at alpha >= 240")
