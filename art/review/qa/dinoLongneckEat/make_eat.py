#!/usr/bin/env python3
"""baby_longneck_eat_00..07: the Dinosaur Nursery longneck's eating clip (review-only candidate).

DinoNurseryScene plays it on the hatched longneck when the child feeds it (ArtLoader.play("baby_longneck_eat"),
12 fps, once, then the still is restored), so the clip must show the SAME character as the accepted still
PoopMachine/Art/Objects/obj_baby_longneck.png (accepted at 7aed325). Nothing is redrawn: every frame is a
deterministic, feet-anchored mesh warp of that still (the file is only read). Gentle, toddler-safe motion
(0.67 s at 12 fps), and a complete loop (frame 07 flows into frame 00):
  00 rest -> 01/02 the head dips toward the food -> 03 munch -> 04 chew -> 05 munch -> 06 rising -> 07 almost at rest.
"Munch" is a small vertical squash of the head only (jaw line to crown); the mouth and face are not repainted.
The head moves down and slightly toward the body only, so no frame needs more room than the rest pose.
Maths as in claude/dino-nursery-candidate-01's make_happy.py: premultiplied float RGBA, 2x supersampled cubic
resampling, box downsample, straight (un-premultiplied) RGB export, fully clear pixels set to 0.
numpy/scipy/Pillow only; deterministic (identical bytes every run).

Two canvases:
  spec  (default, the candidate): 760x900, 24 px clear margin, bottom-centre (art/handoff/flagship_assets.csv);
        the character is scaled by 0.9365 to fit, exactly as baby_longneck_happy at dc28765.
  fit   (PROPOSAL only): the accepted still's own 764x900 / 4 px canvas at scale 1.0; frame 00 is byte-identical to
        the still, so the clip starts and ends without a size jump. Fails the CSV rule by design.
Usage: python3 make_eat.py <still_png> <out_dir> [spec|fit]"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

SS = 2
# per frame: x scale, y scale (about the feet), sideways shift of the head in canvas px (negative = toward the body),
# head dip in px (positive = lower), munch = head squash in px (crown moves down, jaw line stays)
FRAMES = [(1.000, 1.000, 0, 0, 0), (1.000, 0.990, -6, 28, 0), (1.000, 0.980, -12, 56, 0), (1.000, 0.975, -14, 66, 7),
          (1.000, 0.980, -14, 60, 0), (1.000, 0.976, -13, 65, 5), (1.000, 0.985, -10, 42, 0), (1.000, 0.995, -4, 16, 0)]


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
        s0 = min((W - 2 * M - 4) / (r - l), (H - 2 * M - 4) / (b - t))   # 2 px inside the margin (cubic spread)
        cx, feet = W / 2, H - M - 2
    else:
        W, H = src.size
        s0, cx, feet = 1.0, scx, b                                     # identical placement to the still
    Hc = (b - t) * s0
    oy, ox = np.mgrid[0:H * SS, 0:W * SS].astype(np.float64)
    oy = (oy + 0.5) / SS; ox = (ox + 0.5) / SS
    frames = []
    for i, (sx, sy, A, B, C) in enumerate(FRAMES):
        if mode == 'fit' and i == 0:
            frames.append(src.copy()); continue                         # rest pose = the accepted still, bytes as is
        k = (feet - oy) / Hc                                           # 0 at the feet, 1 at the crown (rest pose)
        w = smoothstep(0.40, 1.0, k) ** 2                              # neck + head follow the dip
        hz = smoothstep(0.80, 1.0, k)                                  # head only: the munch squash
        yr = feet - (feet - oy) / sy - B * w - C * hz
        xr = cx + (ox - cx - A * w) / sx
        sy_ = (yr - feet) / s0 + b - 0.5
        sx_ = (xr - cx) / s0 + scx - 0.5
        ch = [map_coordinates(pm[..., c], [sy_, sx_], order=3, mode='constant', cval=0.0) for c in range(4)]
        a = np.clip(ch[3], 0, 255)
        rgb = np.dstack([np.clip(ch[c], 0, a) for c in range(3)])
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
        assert im.size == (info['W'], info['H'])
        im.save(os.path.join(out, f'baby_longneck_eat_{i:02d}.png'), optimize=True)
    print(f"wrote baby_longneck_eat_00..07 ({mode}: {info['W']}x{info['H']}, character scale {info['s0']:.4f})")
