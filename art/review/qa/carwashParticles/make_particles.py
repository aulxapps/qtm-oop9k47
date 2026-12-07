#!/usr/bin/env python3
"""Original carwash_foam.png + carwash_sparkle.png particle candidates for OOPSY Car Wash (review only).

  carwash_foam.png     128x128: a cheerful little cluster of four glossy soap-foam bubbles (cream-white bodies, a soft
                       sky-blue / lilac iridescent rim so they read on the white car, crisp specular glints)
  carwash_sparkle.png  128x128: a glossy four-point twinkle star in butter yellow with a white core, a cream inner rim
                       and a thin soft-gold outline (reads on the white car, the pink floor and the purple door),
                       plus two tiny round twinkles

Drawn entirely from maths (sphere and star height fields, diffuse + specular light from the top left, 8x supersampled,
premultiplied downsampling). No image service, photos or third-party art; numpy + Pillow only (already used by the
repo). Deterministic: identical bytes every run. Both are centred on their canvas (centre pivot) with every pixel
outside the 24 px margin fully clear. The water drop of this group is NOT made here: it already exists as a
candidate on claude/carwash-drop-candidate (2f08c29) and is reused unchanged.
Spec (art/handoff/flagship_assets.csv): carwash_foam.png / carwash_drop.png / carwash_sparkle.png, 128x128 / 64x128 /
128x128, sRGB transparent PNG (RGBA), trimmed with 24 px clear margin; particle textures (foam, water drop, shine).
Usage: python3 make_particles.py <out_dir>"""
import os
import sys

import numpy as np
from PIL import Image

S, SS, MARGIN = 128, 8, 24
N = S * SS
LIGHT = np.array([-0.5, -0.6, 0.62]); LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0]); HALF /= np.linalg.norm(HALF)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / SS + 0.5 / SS        # canvas pixel coordinates


def over(dst, src):
    (c0, a0), (c1, a1) = dst, src
    a = a1 + a0 * (1 - a1)
    pm = c1 * a1[..., None] + c0 * a0[..., None] * (1 - a1[..., None])
    return pm / np.maximum(a, 1e-6)[..., None], a


def finish(img, path):
    c, a = img
    pm = np.dstack([c * a[..., None], a])
    small = pm.reshape(S, SS, S, SS, 4).mean(axis=(1, 3))
    al = small[..., 3]
    rgb = np.where(al[..., None] > 1e-4, small[..., :3] / np.maximum(al[..., None], 1e-4), 0)
    out = np.dstack([rgb, al * 255]).round().clip(0, 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    m = MARGIN
    assert not (out[:m, :, 3].any() or out[-m:, :, 3].any() or out[:, :m, 3].any() or out[:, -m:, 3].any()), path
    Image.fromarray(out, 'RGBA').save(path, optimize=True)


def bubble(cx, cy, r):
    """One glossy foam bubble: soft cream body, iridescent rim, two glints. Returns (rgb, alpha)."""
    dx, dy = (xx - cx) / r, (yy - cy) / r
    d2 = dx * dx + dy * dy
    cov = np.clip((1 - np.sqrt(d2)) * r * SS / 1.5, 0, 1)           # ~1.5 supersample px anti-aliased edge
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    n = np.dstack([dx, dy, nz])
    diff = np.clip(n @ LIGHT, 0, 1); spec = np.clip(n @ HALF, 0, 1) ** 60
    rim = np.clip((np.sqrt(d2) - 0.50) / 0.50, 0, 1) ** 1.3           # 0 in the middle, 1 at the edge
    ang = np.arctan2(dy, dx)
    iri = np.array([118, 182, 238.0]) * (0.5 + 0.5 * np.cos(ang - 0.6))[..., None] + \
          np.array([176, 150, 232.0]) * (0.5 - 0.5 * np.cos(ang - 0.6))[..., None]      # sky blue <-> lilac around the rim
    body = np.array([246, 250, 255.0]) * (0.86 + 0.14 * diff)[..., None]
    c = body * (1 - 0.85 * rim[..., None]) + iri * (0.85 * rim[..., None])
    c = c + (255 - c) * np.clip(spec * 1.2, 0, 1)[..., None]
    small = np.exp(-(((dx - 0.32) / 0.10) ** 2 + ((dy - 0.36) / 0.07) ** 2)) * 0.8   # second, smaller glint (lower right)
    c = c + (255 - c) * small[..., None]
    a = cov * (0.88 + 0.12 * rim)                                     # slightly see-through body, firm rim
    return np.clip(c, 0, 255), a


def foam():
    img = (np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32))
    # four bubbles, back to front; the cluster is centred on the canvas and stays inside the 80 px box
    for cx, cy, r in [(48, 50, 15.5), (79, 49, 14.0), (61, 77, 18.5), (85, 76, 11.5)]:
        img = over(img, bubble(cx - 1.0, cy - 0.5, r))
    return img


def sparkle():
    c0 = S / 2
    dx, dy = (xx - c0) / 40.0, (yy - c0) / 40.0                         # tips 40 px from the centre (inside the 24 px margin)
    # concave four-point star: |x|^p + |y|^p <= 1 with p < 1 (an astroid), slightly plumped
    p = 0.62
    f = np.abs(dx) ** p + np.abs(dy) ** p
    edge_px = (1 - f) * 40 / (p * np.maximum(np.hypot(dx, dy), 0.05) ** (p - 1) + 1e-3) * SS
    cov = np.clip(edge_px / 1.5, 0, 1)
    t = np.clip(1 - f, 0, 1)                                            # 1 at the centre, 0 at the edge
    h = t ** 0.5 * 30
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h) * 1.2]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip(n @ LIGHT, 0, 1); spec = np.clip(n @ HALF, 0, 1) ** 24
    butter, cream, gold = np.array([255, 216, 104.0]), np.array([255, 246, 214.0]), np.array([238, 184, 92.0])
    c = butter * (0.82 + 0.24 * diff)[..., None]
    c = c * (1 - 0.6 * np.exp(-((t - 0.10) / 0.08) ** 2)[..., None]) + cream * (0.6 * np.exp(-((t - 0.10) / 0.08) ** 2)[..., None])
    outline = np.clip(1 - t / 0.14, 0, 1) ** 0.7                        # soft-gold rim (wider than the anti-aliased edge) so it reads on white
    c = c * (1 - 0.7 * outline[..., None]) + gold * (0.7 * outline[..., None])
    core = np.exp(-((np.hypot(xx - c0, yy - c0)) / 8.0) ** 2)
    c = c + (255 - c) * np.clip(core * 0.95 + spec * 0.7, 0, 1)[..., None]
    star = (np.clip(c, 0, 255), cov)
    # two tiny round twinkles beside it (the "shine" feel), butter with white glints
    img = (np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32))
    for tx, ty, tr in [(94, 36, 5.5), (36, 92, 4.0)]:
        d = np.hypot(xx - tx, yy - ty)
        tc = np.broadcast_to(np.array([255, 236, 170.0]), (N, N, 3)) * 1.0
        tc = tc + (255 - tc) * np.exp(-((d - 0) / (tr * 0.5)) ** 2)[..., None]
        img = over(img, (tc, np.clip((tr - d) * SS / 1.5, 0, 1)))
    return over(img, star)


if __name__ == '__main__':
    out = sys.argv[1]
    finish(foam(), os.path.join(out, 'carwash_foam.png')); print('carwash_foam.png')
    finish(sparkle(), os.path.join(out, 'carwash_sparkle.png')); print('carwash_sparkle.png')
