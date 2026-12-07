#!/usr/bin/env python3
"""Original carwash_mud_0.png, carwash_mud_1.png, carwash_mud_2.png candidates for OOPSY Car Wash.

Three soft, glossy, toy-like mud splats for progressive washing, drawn entirely from maths: a metaball height field
(sum of soft blobs) thresholded into a rounded, puffy splat, lit with diffuse + glossy specular light from the top
left, supersampled 4x. Colours stay in a light caramel range close to the scene's own mud tint (0.62, 0.46, 0.33):
friendly "chocolate-pudding" mud, never dark or scary. No image service, no photos, no third-party art, no new
dependencies (numpy, scipy, Pillow: already used by the repo's tools). Deterministic: identical bytes every run.

  carwash_mud_0  heavy:  one big puffy splat with lobes, two short drips and a few flung drops
  carwash_mud_1  medium: a smaller, flatter splat with fewer lobes and a few drops
  carwash_mud_2  light:  a thin smudge of small dots, nearly washed off

All three share the same 512x512 canvas, the same centre (the art is centred on the canvas, so a decal placed at a
point stays at that point as it changes state) and the same light direction, so they swap in place.
Spec (art/handoff/flagship_assets.csv): PoopMachine/Art/Sprites/carwash_mud_0..2.png, 512x512, sRGB transparent PNG
(RGBA), trimmed with 24 px clear margin, soft brown splats; purpose: dirt the child scrubs off.
Usage: python3 make_mud.py <out_dir>"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

S, SS, MARGIN = 512, 4, 24
N = S * SS
LIGHT = np.array([-0.5, -0.55, 0.67]); LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0]); HALF /= np.linalg.norm(HALF)
MUD_HI, MUD_MID, MUD_LO = np.array([232, 196, 156.0]), np.array([186, 140, 100.0]), np.array([152, 112, 80.0])


def field(blobs):
    """Sum of soft round blobs (cx, cy, r in canvas px)."""
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / SS
    f = np.zeros((N, N), np.float32)
    for cx, cy, r in blobs:
        f += np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)))
    return f


def splat(blobs, thickness, gloss, opacity=0.96):
    f = field(blobs)
    level = 0.5
    ys, xs = np.nonzero(f > level)                              # centre the splat on the canvas (same pivot for all states)
    f = np.roll(f, (N // 2 - (ys.min() + ys.max()) // 2, N // 2 - (xs.min() + xs.max()) // 2), axis=(0, 1))
    cov = np.clip((f - level) / 0.03, 0, 1)                    # soft anti-aliased edge at the iso-line
    inside = f > level
    h = np.clip(f - level, 0, None)
    h = gaussian_filter(h, 3.5 * SS) * thickness * SS           # puffy, smooth height (no creases)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip(n @ LIGHT, 0, 1); spec = np.clip(n @ HALF, 0, 1) ** 45
    t = np.clip(diff, 0, 1)[..., None]
    col = MUD_LO + (MUD_MID - MUD_LO) * np.clip(t * 1.6, 0, 1) + (MUD_HI - MUD_MID) * np.clip(t * 1.6 - 1, 0, 1)
    col = col + (255 - col) * np.clip(spec * gloss, 0, 1)[..., None]
    # a little rim darkening right at the edge so the splat reads as a raised blob on any paint colour
    edge = np.clip(1 - h / (0.6 * thickness * SS + 1e-3), 0, 1) * inside
    col = col * (1 - 0.10 * edge[..., None])
    alpha = cov * opacity
    return col, alpha


def finish(col, alpha, path):
    pm = np.dstack([col * alpha[..., None], alpha])
    small = pm.reshape(S, SS, S, SS, 4).mean(axis=(1, 3))
    al = small[..., 3]
    rgb = np.where(al[..., None] > 1e-4, small[..., :3] / np.maximum(al[..., None], 1e-4), 0)
    out = np.dstack([rgb, al * 255]).round().clip(0, 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    m = MARGIN
    assert not (out[:m, :, 3].any() or out[-m:, :, 3].any() or out[:, :m, 3].any() or out[:, -m:, 3].any()), path
    Image.fromarray(out, 'RGBA').save(path, optimize=True)


def lobes(rng, cx, cy, R, k, spread, size):
    out = []
    for i in range(k):
        a = 2 * np.pi * i / k + rng.uniform(-0.25, 0.25)
        d = R * rng.uniform(*spread)
        out.append((cx + np.cos(a) * d, cy + np.sin(a) * d, R * rng.uniform(*size)))
    return out


def heavy():
    rng = np.random.default_rng(101)
    c = S / 2
    b = [(c, c, 112), (c - 40, c + 20, 90), (c + 45, c - 15, 88)]
    b += lobes(rng, c, c, 120, 9, (0.85, 1.25), (0.22, 0.34))
    b += [(c - 62, c + 118, 30), (c - 62, c + 150, 24), (c - 62, c + 178, 20), (c + 34, c + 122, 26), (c + 34, c + 152, 19)]   # two drips
    b += [(c + 170, c - 120, 16), (c - 172, c - 96, 13), (c + 150, c + 140, 11), (c - 140, c - 160, 10)]   # flung drops
    return splat(b, thickness=30, gloss=0.85)


def medium():
    rng = np.random.default_rng(202)
    c = S / 2
    b = [(c, c + 8, 82), (c + 34, c - 6, 62)]
    b += lobes(rng, c, c + 4, 92, 6, (0.80, 1.15), (0.20, 0.30))
    b += [(c + 140, c - 100, 12), (c - 135, c + 90, 11), (c - 20, c + 128, 16)]
    return splat(b, thickness=20, gloss=0.65)


def light():
    rng = np.random.default_rng(303)
    c = S / 2
    b = []
    for _ in range(16):                                         # a loose smudge of small dots around the centre
        a = rng.uniform(0, 2 * np.pi); d = min(150, abs(rng.normal(0, 70)))
        b.append((c + np.cos(a) * d, c + np.sin(a) * d * 0.8, rng.uniform(10, 20)))
    return splat(b, thickness=8, gloss=0.40, opacity=0.82)


if __name__ == '__main__':
    out = sys.argv[1]
    for i, fn in enumerate((heavy, medium, light)):
        col, a = fn(); finish(col, a, os.path.join(out, f'carwash_mud_{i}.png')); print(f'carwash_mud_{i}.png')
