#!/usr/bin/env python3
"""baby_longneck_happy_00..07: the Dinosaur Nursery longneck's happy reaction clip (review-only candidate).

The clip must show the SAME character as the accepted still PoopMachine/Art/Objects/obj_baby_longneck.png (commit
7aed325), because DinoNurseryScene plays it on that very sprite (ArtLoader.play("baby_longneck_happy"), 12 fps, once,
then restores the still). So nothing is redrawn: every frame is a deterministic, feet-anchored mesh warp of the
accepted still (the still file itself is only read). Motion, at 12 fps (0.67 s):
  00 rest -> 01 happy crouch -> 02 rising, neck starts to swing -> 03/04 neck swings toward the body with a little
  head nod -> 05 swinging back -> 06 small bounce -> 07 almost at rest (the scene then restores the still).
The neck swing only moves the upper body (smoothstep from 45 % to 100 % of the height), toward the body (left), and
squash only narrows, so no frame needs more room than the rest pose.
Maths: premultiplied float RGBA, 2x supersampled cubic resampling, box downsample, then un-premultiplied (straight
RGB) with fully clear pixels set to 0. numpy/scipy/Pillow only; deterministic (identical bytes every run).

Two canvases are written:
  spec  (default): 760x900, 24 px clear margin, bottom-centre anchor (art/handoff/flagship_assets.csv). The still is
        764x900 with a 4 px margin, so the character is scaled by 0.9418 to fit; see README for the size jump.
  fit:  764x900, 4 px margin, scale 1.0: frame 00 is byte-identical to the accepted still (proposal only).
Usage: python3 make_happy.py <still_png> <out_dir> [spec|fit]"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

SS = 2
# per frame: x scale, y scale (both about the feet), neck swing at the top in canvas px (negative = toward the body),
# head nod in canvas px (positive = head lower)
FRAMES = [(1.000, 1.000, 0, 0), (1.000, 0.920, 0, 0), (0.990, 0.965, -24, 2), (1.000, 1.000, -52, 10),
          (1.000, 0.980, -64, 14), (1.000, 0.990, -36, 6), (1.000, 0.965, -10, 0), (1.000, 0.995, -2, 0)]


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def build(still_path, mode):
    src = Image.open(still_path).convert('RGBA')
    s = np.asarray(src).astype(np.float64)
    al = s[..., 3] / 255
    pm = np.dstack([s[..., :3] * al[..., None], al * 255])            # premultiplied
    ys, xs = np.nonzero(s[..., 3] > 8)
    l, t, r, b = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1        # content box, exclusive right/bottom
    scx = (l + r) / 2
    if mode == 'spec':
        W, H, M = 760, 900, 24
        s0 = min((W - 2 * M - 4) / (r - l), (H - 2 * M - 4) / (b - t))   # 2 px inside the margin: cubic resampling spreads ~1 px
        cx, feet = W / 2, H - M - 2
    else:
        W, H = src.size
        s0, cx, feet = 1.0, scx, b                                     # identical placement to the still
    Hc = (b - t) * s0
    oy, ox = np.mgrid[0:H * SS, 0:W * SS].astype(np.float64)
    oy = (oy + 0.5) / SS; ox = (ox + 0.5) / SS                          # output pixel centres
    frames = []
    for i, (sx, sy, A, B) in enumerate(FRAMES):
        if mode == 'fit' and i == 0:
            frames.append(src.copy()); continue                         # rest pose = the accepted still, bytes as is
        k = (feet - oy) / Hc
        w = smoothstep(0.45, 1.0, k) ** 2
        yr = feet - (feet - oy) / sy - B * w
        xr = cx + (ox - cx - A * w) / sx
        sy_ = (yr - feet) / s0 + b - 0.5                               # back to still pixel coordinates (centres)
        sx_ = (xr - cx) / s0 + scx - 0.5
        ch = [map_coordinates(pm[..., c], [sy_, sx_], order=3, mode='constant', cval=0.0) for c in range(4)]
        a = np.clip(ch[3], 0, 255)
        rgb = np.dstack([np.clip(ch[c], 0, a) for c in range(3)])      # premultiplied colour never exceeds alpha
        sm = np.dstack([rgb, a]).reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
        alpha = sm[..., 3]
        out_rgb = np.where(alpha[..., None] > 1e-3, sm[..., :3] / np.maximum(alpha[..., None], 1e-3) * 255, 0)
        out = np.dstack([out_rgb, alpha]).round().clip(0, 255).astype(np.uint8)
        out[out[..., 3] == 0, :3] = 0
        frames.append(Image.fromarray(out, 'RGBA'))
    return frames, dict(W=W, H=H, s0=s0)


if __name__ == '__main__':
    still, out = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else 'spec'
    os.makedirs(out, exist_ok=True)
    frames, info = build(still, mode)
    for i, im in enumerate(frames):
        a = np.asarray(im)[..., 3]
        if mode == 'spec':
            m = 24
            assert not (a[:m].any() or a[-m:].any() or a[:, :m].any() or a[:, -m:].any()), f'frame {i}: margin'
        else:
            assert im.size == (info['W'], info['H'])
        im.save(os.path.join(out, f'baby_longneck_happy_{i:02d}.png'), optimize=True)
    print(f"wrote baby_longneck_happy_00..07 ({mode}: {info['W']}x{info['H']}, character scale {info['s0']:.4f})")
