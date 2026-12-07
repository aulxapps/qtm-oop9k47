#!/usr/bin/env python3
"""Original carwash_brush_roller.png + carwash_brush_spin_00..07.png candidates for OOPSY Car Wash.

A tall, plush car-wash roller brush in the glossy soft-toy / enamel style: a cylinder of soft cloth strips in the
owner's pastels (sky blue, mint, cream; no red, nothing dark), rounded enamel end caps and a short silver axle.
Drawn entirely from maths: a ray-cast cylinder with fluffy strip fringes, diffuse + glossy specular light from the
top left, supersampled 3x. No image service, no photos, no third-party material, no new dependencies
(numpy + Pillow, already used by the repo's tools). Deterministic: identical bytes every run.

Spec (art/handoff/flagship_assets.csv): PoopMachine/Art/Sprites/carwash_brush_roller.png, 512x768, sRGB transparent
PNG (RGBA), trimmed with 24 px clear margin, centre pivot; clip carwash_brush_spin_00..07 (8 f, loop).
The loop rotates the roller by exactly one colour-pattern period over 8 frames, so frame 08 would equal frame 00:
it plays seamlessly. The still is frame 00 (the roller at rest).
Usage: python3 make_roller.py <out_dir>"""
import os
import sys

import numpy as np
from PIL import Image

W, H, SS, MARGIN = 512, 768, 3, 24
N_STRIPS = 18                                   # cloth strips around the roller
COLOURS = np.array([[150, 205, 245], [168, 226, 196], [250, 246, 232]], np.float32)   # sky, mint, cream
PERIOD = 2 * np.pi * len(COLOURS) / N_STRIPS    # the colour pattern repeats after 3 strips
LIGHT = np.array([-0.55, -0.35, 0.76]); LIGHT /= np.linalg.norm(LIGHT)     # x right, y down, z toward the viewer
HALF = LIGHT + np.array([0, 0, 1.0]); HALF /= np.linalg.norm(HALF)


def render(phase):
    w, h = W * SS, H * SS
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / SS          # canvas pixels (float)
    cx = W / 2
    R = 186.0                                                      # cylinder radius
    top_y, bot_y = 120.0, 660.0                                    # bristle band (cap centres)
    cap_ry = 20.0                                                  # ellipse half-height of the end faces (slight top-down view)
    rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)

    def over(c, cov):
        nonlocal rgb, a
        cov = np.clip(cov, 0, 1)
        rgb = c * cov[..., None] + rgb * (1 - cov[..., None]); a = cov + a * (1 - cov)

    # --- axle (silver), behind everything -------------------------------------------------------------------------
    ax_w = 18.0
    axle = (np.abs(xx - cx) <= ax_w) & (yy >= top_y - 82) & (yy <= bot_y + 70)
    t = np.clip((xx - cx) / ax_w, -1, 1)
    silver = (np.array([214, 222, 232.0]) + 40 * (1 - np.abs(t + 0.35))[..., None].clip(0, 1) * np.array([1, 1, 1.0]))
    over(np.clip(silver, 0, 255), axle.astype(np.float32))
    for yc in (top_y - 82, bot_y + 70):                            # rounded axle tips
        d = np.hypot(xx - cx, (yy - yc) * 1.4)
        over(np.clip(silver, 0, 255), np.clip(ax_w - d + 0.5, 0, 1))

    # --- bristle cylinder (plush: barrel bulge, soft cloth strips with fibres, ruffled silhouette) --------------------
    tb = np.clip((yy - top_y) / (bot_y - top_y), 0, 1)
    Ry = R * (0.93 + 0.07 * np.sin(np.pi * tb))                    # gentle barrel bulge, fuller in the middle
    u = (xx - cx) / Ry
    uc = np.clip(u, -0.999, 0.999)
    theta = np.arcsin(uc) + phase                                  # angle on the surface under each pixel
    strip_f = theta / (2 * np.pi / N_STRIPS)
    k = np.floor(strip_f).astype(int)
    kc = np.mod(k, len(COLOURS))                                   # everything per strip depends on k mod 3 -> seamless loop
    frac = strip_f - k                                             # 0..1 across one strip
    col = COLOURS[kc]
    # each strip is a soft rounded cloth; a soft valley between strips
    valley = np.exp(-((np.minimum(frac, 1 - frac)) / 0.10) ** 2)
    col = col * (1 - 0.12 * valley[..., None])
    # fine fibres running along each strip (very subtle), and a few soft wrinkles across it
    fib = 0.035 * np.sin(2 * np.pi * (frac * 9 + 0.37 * kc)) + 0.025 * np.sin(2 * np.pi * (tb * 5 + 0.5 * kc + frac))
    col = col * (1 + fib[..., None])
    # ruffled silhouette: each strip's outer edge bulges a little at its middle
    edge_r = 0.985 + 0.05 * np.sin(np.pi * frac) ** 2
    # fluffy ends tucked under the caps: strip tips dip/peak a little
    wav = (5 + 4 * np.cos(2.1 * kc)) * np.sin(np.pi * frac)
    dome = 14 * np.sqrt(np.clip(1 - uc ** 2, 0, 1))
    y_top = top_y + 6 - wav - dome
    y_bot = bot_y - 6 + wav + dome
    # lighting: cylinder normal plus a per-strip bulge
    nz = np.sqrt(np.clip(1 - uc ** 2, 0, 1))
    n = np.dstack([uc + 0.35 * np.sin(np.pi * (frac - 0.5)), -0.12 * np.cos(np.pi * tb), nz + 0.25 * np.cos(np.pi * (frac - 0.5))])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip(n @ LIGHT, 0, 1); spec = np.clip(n @ HALF, 0, 1) ** 28
    c = col * (0.74 + 0.32 * diff)[..., None] * (1 - 0.06 * tb)[..., None]
    c = c + (255 - c) * np.clip(0.45 * spec, 0, 1)[..., None]
    cov_x = np.clip((edge_r - np.abs(u)) * Ry + 0.5, 0, 1)
    cov_y = np.clip(np.minimum(yy - y_top, y_bot - yy) + 0.5, 0, 1)
    over(np.clip(c, 0, 255), (cov_x * cov_y).astype(np.float32))

    # --- glossy enamel end caps: a short light-blue band with a cream face on the top one ------------------------------
    CR = R * 0.93 + 14                                             # cap radius (just wider than the bristle ends)
    for yc, top in ((top_y, True), (bot_y, False)):
        thick = 22.0
        y0, y1 = (yc - thick / 2, yc + thick / 2)
        ux = np.clip((xx - cx) / CR, -1, 1)
        e_top = ((xx - cx) / CR) ** 2 + ((yy - y0) / cap_ry) ** 2
        e_bot = ((xx - cx) / CR) ** 2 + ((yy - y1) / cap_ry) ** 2
        band = (np.abs(xx - cx) <= CR) & (yy >= y0) & (yy <= y1)
        cov = np.maximum.reduce([band * np.clip(CR - np.abs(xx - cx) + 0.5, 0, 1),
                                 np.clip((1 - e_top) * CR / 2 + 0.5, 0, 1), np.clip((1 - e_bot) * CR / 2 + 0.5, 0, 1)])
        lit = np.clip(0.80 + 0.28 * (-ux * 0.8 + np.sqrt(np.clip(1 - ux ** 2, 0, 1)) * 0.4), 0, 1.1)
        side_c = np.array([158, 206, 244.0]) * lit[..., None]
        gloss = np.exp(-((ux + 0.45) / 0.10) ** 2) * 0.55
        side_c = side_c + (255 - side_c) * gloss[..., None]
        over(np.clip(side_c, 0, 255), cov.astype(np.float32))
        if top:                                                    # we look slightly down: the top face shows
            fx, fy = (xx - cx) / CR, (yy - y0) / cap_ry
            r = np.sqrt(fx ** 2 + fy ** 2)
            face = np.clip((1 - e_top) * CR / 2 + 0.5, 0, 1)
            face_c = np.array([253, 250, 242.0]) * np.clip(0.92 + 0.10 * (-fx), 0, 1.05)[..., None]
            ring = np.exp(-((r - 0.74) / 0.07) ** 2)
            face_c = face_c * (1 - 0.5 * ring[..., None]) + np.array([150, 205, 245.0]) * (0.5 * ring[..., None])
            hub = np.clip((0.20 - r) * 50 + 0.5, 0, 1)
            face_c = face_c * (1 - hub[..., None]) + np.array([226, 232, 240.0]) * hub[..., None]
            face_c = face_c + (255 - face_c) * (np.exp(-(((fx + 0.4) / 0.25) ** 2 + ((fy + 0.2) / 0.4) ** 2)) * 0.5)[..., None]
            over(np.clip(face_c, 0, 255), face)

    # downsample (premultiplied), un-premultiply, clear fully transparent pixels.
    # over() already keeps rgb PREMULTIPLIED (colour x coverage over a black, clear canvas), so it is averaged as is.
    # (f41f5d0 multiplied by alpha a second time here and divided once, which left soft edges darkened by their own
    # alpha: a grey fringe. Opaque pixels and the alpha channel are unaffected by this fix.)
    pm = np.dstack([rgb, a])
    small = pm.reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
    al = small[..., 3]
    out_rgb = np.where(al[..., None] > 1e-4, small[..., :3] / np.maximum(al[..., None], 1e-4), 0)
    out = np.dstack([out_rgb, al * 255]).round().clip(0, 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    m = MARGIN
    assert not (out[:m, :, 3].any() or out[-m:, :, 3].any() or out[:, :m, 3].any() or out[:, -m:, 3].any()), 'margin'
    return Image.fromarray(out, 'RGBA')


if __name__ == '__main__':
    out = sys.argv[1]
    frames = [render(PERIOD * f / 8) for f in range(8)]
    frames[0].save(os.path.join(out, 'carwash_brush_roller.png'), optimize=True)
    for f, im in enumerate(frames):
        im.save(os.path.join(out, f'carwash_brush_spin_{f:02d}.png'), optimize=True)
    # loop proof: one full pattern period later the roller looks exactly like frame 00
    d = np.abs(np.asarray(render(PERIOD)).astype(int) - np.asarray(frames[0]).astype(int))
    assert d.max() <= 2, f'loop is not seamless (max diff {d.max()})'      # float rounding only
    print('wrote carwash_brush_roller.png + carwash_brush_spin_00..07.png (seamless loop)')
