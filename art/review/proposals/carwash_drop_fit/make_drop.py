#!/usr/bin/env python3
"""Original carwash_drop.png candidates for OOPSY Car Wash: a glossy, soft-toy-style water drop drawn entirely
from maths (teardrop curve, shading from the shape's own distance field, specular highlights). No generation
service, no samples or third-party material, no new dependencies (numpy, scipy and Pillow are already used here).
Deterministic: rerunning reproduces identical bytes.

Writes, at the exact 64x128 RGBA canvas from flagship_assets.csv:
  <spec_dir>/carwash_drop.png  the flagship rule: 24 px clear margin on every side (drop 16 px wide)
  <fit_dir>/carwash_drop.png   PROPOSAL ONLY: 4 px margin (the margin the bundled obj_* art uses), so the drop
                               fills the 1:2 node CarWashScene gives it; needs an owner spec change first.
Usage: python3 make_drop.py <spec_dir> <fit_dir>"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

W, H, SS = 64, 128, 8                     # canvas and supersampling factor


def teardrop_mask(margin, ss=SS):
    """Supersampled boolean mask of an upright teardrop inside the canvas minus `margin` on every side."""
    w, h = W * ss, H * ss
    m = margin * ss
    bw, bh = w - 2 * m, h - 2 * m                      # box the drop must fit in
    R = bw / 2                                         # round bottom fills the box width
    # the drop keeps a natural 1:2 width:height shape; centred vertically in its box
    dh = min(bh, 2 * bw)
    top = m + (bh - dh) / 2
    cy = top + dh - R                                  # centre of the round bottom
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    cx = w / 2
    # round part
    inside = (xx - cx) ** 2 + (yy - cy) ** 2 <= R ** 2
    # tapered part: from the tip (top) to the circle's tangent points, with a gently curved (not straight) flank
    tip = top
    t = np.clip((yy - tip) / (cy - tip), 0, 1)         # 0 at tip, 1 at the circle's centre line
    half = R * np.sin(np.pi / 2 * t) ** 0.9            # soft ogive flank
    inside |= (yy >= tip) & (yy <= cy) & (np.abs(xx - cx) <= half)
    return inside


def render(margin):
    mask = teardrop_mask(margin)
    h, w = mask.shape
    d_in = distance_transform_edt(mask)                # distance to the edge, inside
    depth = np.clip(d_in / (w * 0.30 / 2), 0, 1)       # 0 at the rim, 1 deep inside
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    # palette: the owner's soft light blue water, never dark
    deep = np.array([150, 205, 245.0])                 # rim / lower body
    light = np.array([214, 238, 255.0])                # body centre
    body = deep + (light - deep) * (depth ** 0.6)[..., None]
    body *= (1.0 - 0.10 * yy)[..., None]               # a touch deeper toward the bottom (light from above)
    # inner refraction glow near the bottom (bright crescent, like real water drops)
    gx, gy = xx - 0.5, yy - 0.78
    glow = np.exp(-((gx / 0.20) ** 2 + (gy / 0.07) ** 2))
    body += (255 - body) * (0.55 * glow)[..., None]
    # main specular highlight up-left, plus a small second one
    hx, hy = xx - 0.40, yy - 0.50
    spec = np.exp(-((hx / 0.07) ** 2 + (hy / 0.16) ** 2))
    s2x, s2y = xx - 0.60, yy - 0.86
    spec2 = np.exp(-((s2x / 0.05) ** 2 + (s2y / 0.025) ** 2))
    body += (255 - body) * np.clip(0.95 * spec + 0.7 * spec2, 0, 1)[..., None]
    # soft rim line: slightly deeper blue just inside the edge for definition on white/cream backgrounds
    rim = np.clip(1 - d_in / (SS * 1.6), 0, 1)
    body = body * (1 - 0.18 * rim)[..., None] + np.array([110, 170, 225.0]) * (0.18 * rim)[..., None]
    alpha = mask * (0.80 + 0.20 * rim + 0.0 * depth)   # glassy body, firm rim
    rgba = np.dstack([np.clip(body, 0, 255), np.clip(alpha * 255, 0, 255)])
    # premultiply, box-downsample, un-premultiply (clean anti-aliased edge, no dark fringe)
    pm = rgba.copy(); pm[..., :3] *= rgba[..., 3:4] / 255
    small = pm.reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
    a = small[..., 3:4]
    rgb = np.where(a > 0, small[..., :3] * 255 / np.maximum(a, 1e-6), 0)
    out = np.dstack([rgb, a]).round().clip(0, 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0                      # fully clear pixels carry no colour
    return Image.fromarray(out, 'RGBA')


if __name__ == '__main__':
    spec_dir, fit_dir = sys.argv[1], sys.argv[2]
    render(24).save(os.path.join(spec_dir, 'carwash_drop.png'), optimize=True)
    render(4).save(os.path.join(fit_dir, 'carwash_drop.png'), optimize=True)
    print('wrote', os.path.join(spec_dir, 'carwash_drop.png'), 'and', os.path.join(fit_dir, 'carwash_drop.png'))
