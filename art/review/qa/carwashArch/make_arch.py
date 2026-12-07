#!/usr/bin/env python3
"""Original carwash_arch.png candidate for OOPSY Car Wash: a cheerful foreground "rinse gantry" arch the car drives
through (review only).

It deliberately does NOT repeat what the approved carwash_bg backplate already paints (the purple door arch with its
star, cloud and bulbs, the teal/yellow rollers, the pipes and shelves). Instead it is the near, foreground wash frame:
two plump enamel pillars with mint-and-cream candy bands and ball caps, a rounded top beam with five sky-blue spray
nozzles, little water drops under them and a few bubbles on top. Colours: cream, mint/teal and butter yellow (which
echo the backplate) plus the owner's soft light blue; no red, nothing dark, no text.

The middle stays fully transparent: the opening is 70 % of the width and 72 % of the height, so the car is seen
through it. Bottom-centre layout: the pillar feet sit on the bottom margin line (soft edge ends at y = 1000), centred, so the arch can
stand on the car's ground line. Drawn entirely from maths (shapes rasterised at 2x, shaded from their own distance
fields with diffuse + glossy specular light from the top left). numpy + scipy + Pillow only (already used by the
repo); no image service, photos or third-party art. Deterministic: identical bytes every run.
Spec (art/handoff/flagship_assets.csv): PoopMachine/Art/Sprites/carwash_arch.png, 1536x1024, sRGB transparent PNG
(RGBA), trimmed with 24 px clear margin; "wash tunnel arch in front of the car".
Usage: python3 make_arch.py <out_dir>"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter

W, H, SS, MARGIN = 1536, 1024, 2, 24
N_W, N_H = W * SS, H * SS
LIGHT = np.array([-0.5, -0.6, 0.62]); LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0]); HALF /= np.linalg.norm(HALF)
yy, xx = np.mgrid[0:N_H, 0:N_W].astype(np.float32) / SS
FOOT = 997.0                                            # pillar feet stand here (soft edge ends at the 1000 px margin line)
CREAM, MINT, TEAL, SKY, BUTTER = (np.array(c, np.float32) for c in
                                   ([252, 247, 234], [176, 230, 206], [120, 206, 196], [150, 205, 245], [255, 220, 120]))


def mask(draw_fn):
    m = Image.new('L', (N_W, N_H), 0); draw_fn(ImageDraw.Draw(m), SS); return np.asarray(m) > 127


def enamel(m, base, bevel=26, gloss=0.75):
    """Plump glossy shading of one part from its own distance field."""
    d = distance_transform_edt(m) / SS
    t = np.clip(d / bevel, 0, 1)
    h = gaussian_filter(np.sqrt(1 - (1 - t) ** 2) * bevel, 2 * SS)
    gy, gx = np.gradient(h * SS)
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip(n @ LIGHT, 0, 1); spec = np.clip(n @ HALF, 0, 1) ** 40
    base = np.broadcast_to(base, (N_H, N_W, 3)) if base.ndim == 1 else base
    c = base * (0.74 + 0.34 * diff)[..., None]
    c = c + (255 - c) * np.clip(spec * gloss, 0, 1)[..., None]
    cov = gaussian_filter(m.astype(np.float32), 0.6 * SS)       # soft anti-aliased edge
    return np.clip(c, 0, 255), np.clip(cov * 1.02, 0, 1) * m.astype(np.float32) + np.clip(cov, 0, 1) * (~m)


def over(dst, src):
    (c0, a0), (c1, a1) = dst, src
    a = a1 + a0 * (1 - a1)
    pm = c1 * a1[..., None] + c0 * a0[..., None] * (1 - a1[..., None])
    return pm / np.maximum(a, 1e-6)[..., None], a


def build():
    img = (np.zeros((N_H, N_W, 3), np.float32), np.zeros((N_H, N_W), np.float32))
    PL, PR, PW = 132, 1404, 150                          # pillar centres and width
    top_beam, beam_h = 112, 150
    # --- pillars with candy bands --------------------------------------------------------------------------------
    for cx in (PL, PR):
        m = mask(lambda d, s, cx=cx: d.rounded_rectangle([(cx - PW / 2) * s, (top_beam + 60) * s, (cx + PW / 2) * s, FOOT * s], radius=40 * s, fill=255))
        bands = np.where(np.mod(((yy - 200) + (xx - cx) * 0.35) // 70, 2) == 0, 1, 0).astype(np.float32)[..., None]
        base = MINT * bands + CREAM * (1 - bands)
        img = over(img, enamel(m, base, bevel=40))
        # a wide rounded foot
        fm = mask(lambda d, s, cx=cx: d.rounded_rectangle([(cx - PW / 2 - 22) * s, (FOOT - 70) * s, (cx + PW / 2 + 22) * s, FOOT * s], radius=34 * s, fill=255))
        img = over(img, enamel(fm, TEAL, bevel=26))
    # --- rounded top beam (gently arched underside) ---------------------------------------------------------------
    def beam(d, s):
        d.rounded_rectangle([44 * s, top_beam * s, (W - 44) * s, (top_beam + beam_h) * s], radius=70 * s, fill=255)
    bm = mask(beam)
    img = over(img, enamel(bm, CREAM, bevel=50))
    # butter-yellow stripe along the beam
    sm = mask(lambda d, s: d.rounded_rectangle([90 * s, (top_beam + 52) * s, (W - 90) * s, (top_beam + 96) * s], radius=22 * s, fill=255))
    img = over(img, enamel(sm, BUTTER, bevel=14, gloss=0.9))
    # --- ball caps on the pillars -------------------------------------------------------------------------------------
    for cx in (PL, PR):
        cm = mask(lambda d, s, cx=cx: d.ellipse([(cx - 62) * s, (top_beam - 70) * s, (cx + 62) * s, (top_beam + 54) * s], fill=255))
        img = over(img, enamel(cm, SKY, bevel=62, gloss=0.95))
    # --- five spray nozzles under the beam, with drops ----------------------------------------------------------------
    for i in range(5):
        nx = 330 + i * (W - 660) / 4
        nm = mask(lambda d, s, nx=nx: d.rounded_rectangle([(nx - 34) * s, (top_beam + beam_h - 12) * s, (nx + 34) * s, (top_beam + beam_h + 54) * s], radius=26 * s, fill=255))
        img = over(img, enamel(nm, SKY, bevel=24, gloss=0.9))
        for j, (dy, r) in enumerate([(92, 13), (132, 10), (164, 7)]):
            dm = mask(lambda d, s, nx=nx, dy=dy, r=r, j=j: d.ellipse([(nx - r + (j - 1) * 6) * s, (top_beam + beam_h + dy - r * 1.4) * s,
                                                                   (nx + r + (j - 1) * 6) * s, (top_beam + beam_h + dy + r) * s], fill=255))
            c, a = enamel(dm, np.array([196, 230, 252.0]), bevel=r, gloss=1.0)
            img = over(img, (c, a * 0.9))
    # --- a few bubbles resting on top of the beam -----------------------------------------------------------------------
    for bx, by, r in [(560, 86, 30), (612, 70, 20), (930, 84, 26), (972, 66, 16), (760, 74, 22)]:
        bmk = mask(lambda d, s, bx=bx, by=by, r=r: d.ellipse([(bx - r) * s, (by - r) * s, (bx + r) * s, (by + r) * s], fill=255))
        c, a = enamel(bmk, np.array([236, 244, 255.0]), bevel=r, gloss=1.0)
        img = over(img, (c, a * 0.92))
    return img


def finish(img, path):
    c, a = img
    pm = np.dstack([c * a[..., None], a])
    small = pm.reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
    al = small[..., 3]
    rgb = np.where(al[..., None] > 1e-4, small[..., :3] / np.maximum(al[..., None], 1e-4), 0)
    out = np.dstack([rgb, al * 255]).round().clip(0, 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    m = MARGIN
    assert not (out[:m, :, 3].any() or out[-m:, :, 3].any() or out[:, :m, 3].any() or out[:, -m:, 3].any()), 'margin'
    Image.fromarray(out, 'RGBA').save(path, optimize=True)


if __name__ == '__main__':
    finish(build(), os.path.join(sys.argv[1], 'carwash_arch.png')); print('carwash_arch.png')
