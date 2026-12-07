#!/usr/bin/env python3
"""baby_triceratops_eat_00..07: the Dinosaur Nursery baby triceratops's eating clip (review-only candidate).

Derived from make_trike_happy.py at claude/dino-nursery-candidate-05@9eca9a9 with the same placement maths, so the
rest frame is byte-identical to baby_triceratops_happy_00 in both canvases; only the motion table (plus a chew term)
differs. DinoNurseryScene.playgroundFed plays it when the child feeds the triceratops
(ArtLoader.play("baby_triceratops_eat"), 12 fps, once, then the still is restored), so the clip must show the SAME
character as the accepted still PoopMachine/Art/Objects/obj_baby_triceratops.png (689x848, 4 px margin, accepted at
7aed325). Nothing is redrawn: every frame is a deterministic, feet-anchored mesh warp of that still (only read).
Same pipeline as candidates 01-04 (premultiplied float RGBA, 2x supersampled cubic resampling, box downsample,
straight RGB export, fully clear pixels set to 0); numpy/scipy/Pillow only; identical bytes every run.

Gentle, toddler-safe motion (0.67 s at 12 fps), complete loop (07 flows into 00) back to the exact rest pose:
  00 rest -> 01/02 head and frill dip toward the food in front of the feet, with a soft crouch -> 03 chew -> 04 open
  -> 05 chew -> 06 rising -> 07 almost at rest.
  chew   - the crown (above the eyes, horns and upper frill) squashes a few px toward the jaw; the face is translated,
           never repainted;
  frill  - follows the dip and softly draws in a few px (outside the face circle, upper half only; never grows);
  tail   - stays still while eating.

Two canvases:
  spec  (default, the candidate): 760x900, 24 px clear margin, bottom-centre (art/handoff/flagship_assets.csv).
  fit   (PROPOSAL only): the accepted still's own 689x848 / 4 px canvas at scale 1.0; frame 00 is byte-identical to the
        still, so there is no jump. Fails the CSV rule by design.
Usage: python3 make_trike_eat.py <still_png> <out_dir> [spec|fit]"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

SS = 2
# regions in the still's own pixels (measured on obj_baby_triceratops.png)
HEAD = (380.0, 300.0)                     # face centre
FACE_R, FRILL_R = 235.0, 290.0            # the frill effect ramps in between these radii (face untouched)
FRILL_LOW = (470.0, 560.0)                # frill effect fades out from y 470 to y 560 (body spots below untouched)
TAIL = (55.0, 700.0, 45.0, 50.0)          # tail centre x, y and sigma x, y
# per frame: y scale about the feet (crouch), head/frill dip px (positive = lower), frill pull-in px, tail lift px
# (kept 0 while eating), chew px (crown squashed toward the jaw)
FRAMES = [(1.000, 0, 0, 0, 0), (0.990, 14, 2, 0, 0), (0.980, 30, 4, 0, 0), (0.975, 38, 6, 0, 6),
          (0.980, 34, 3, 0, 0), (0.976, 37, 5, 0, 4), (0.985, 24, 3, 0, 0), (0.995, 8, 1, 0, 0)]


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
    to_x = lambda x: cx + (x - scx) * s0                               # still px -> rest canvas
    to_y = lambda y: feet - (b - y) * s0
    hx, hy = to_x(HEAD[0]), to_y(HEAD[1])
    tx, ty = to_x(TAIL[0]), to_y(TAIL[1])
    oy, ox = np.mgrid[0:H * SS, 0:W * SS].astype(np.float64)
    oy = (oy + 0.5) / SS; ox = (ox + 0.5) / SS
    frames = []
    for i, (sy, B, F, T, C) in enumerate(FRAMES):
        if mode == 'fit' and i == 0:
            frames.append(src.copy()); continue                         # rest pose = the accepted still, bytes as is
        k = (feet - oy) / Hc                                           # 0 at the feet, 1 at the crown (rest pose)
        head = smoothstep(0.42, 0.58, k)                               # head + frill: above the shoulders
        chew = smoothstep(0.70, 1.0, k)                                # crown only: the chew squash
        yr = feet - (feet - oy) / sy - B * head - C * chew             # crouch + dip + chew (rest-canvas coordinates)
        xr = ox.copy()
        # frill puff: sample further out along the ray from the face centre -> the frill is drawn F px inward
        dx, dy = xr - hx, yr - hy
        d = np.hypot(dx, dy) + 1e-6
        fw = smoothstep(FACE_R * s0, FRILL_R * s0, d) * smoothstep(to_y(FRILL_LOW[1]), to_y(FRILL_LOW[0]), yr)
        xr = xr + F * fw * dx / d
        yr = yr + F * fw * dy / d
        # tail wag: local vertical shift (positive T = tail drawn higher)
        tw = np.exp(-(((xr - tx) / (TAIL[2] * s0)) ** 2 + ((yr - ty) / (TAIL[3] * s0)) ** 2) / 2)
        yr = yr + T * tw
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
        im.save(os.path.join(out, f'baby_triceratops_eat_{i:02d}.png'), optimize=True)
    print(f"wrote baby_triceratops_eat_00..07 ({mode}: {info['W']}x{info['H']}, character scale {info['s0']:.4f})")
