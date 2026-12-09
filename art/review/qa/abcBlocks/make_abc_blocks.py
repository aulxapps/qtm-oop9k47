#!/usr/bin/env python3
"""Original abc_block_a..z.png + abc_block_bounce_00..05.png candidates for OOPSY Alphabet Village (review only).

Chunky glossy soft-toy / enamel 3D letter blocks, rendered from code by sphere-tracing a signed distance field:
a rounded toy cube seen from a gentle three-quarter view, with an inflated, embossed upper-case letter on its front
face. The letter outlines come from the locally installed Montserrat Black (SIL Open Font License 1.1; the OFL lets
rendered glyphs be used in artwork), the same typeface family as the approved Counting numerals. Lighting: wrapped
diffuse key + sky/ground fill + glossy specular + soft rim + SDF ambient occlusion, then a soft contact shadow.
No image generation service, no photos, no third-party artwork, no new dependencies (numpy, scipy, Pillow are
already used by the repo's tools). Deterministic: the same inputs give byte-identical PNGs.

Spec (art/handoff/flagship_assets.csv, alphabetVillage): PoopMachine/Art/Sprites/abc_block_a..z.png (26 files),
512x512, sRGB transparent PNG (RGBA), trimmed with 24 px clear margin, chunky 3D letter blocks, upper-case, one colour
family per vowel/consonant; clip abc_block_bounce_00..05 (6 f, any one letter; reused) on the same canvas.
Colour families: vowels A E I O U = soft green family, consonants = soft blue family (tones vary a little per letter
inside each family). The bounce clip uses the "A" block; frame 00 is byte-identical to abc_block_a.png.
Usage: python3 make_abc_blocks.py <out_dir>"""
import colorsys
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
S, SS = 512, 2                                   # canvas, supersampling
N = S * SS
VOWELS = set('AEIOU')
YAW, PITCH = np.radians(-24.0), np.radians(17.0)   # block turned to show its right side; camera a little above
HALF, CORNER = 1.0, 0.34                         # cube half size and corner radius (object units)
CAP, DEPTH, ROUND = 1.14, 0.12, 0.115           # letter cap height, emboss half-depth, emboss rounding
SCALE = 134.0                                    # px per object unit at 1x (fixes the block size for every frame)
GROUND_Y = 462.0                                 # 1x screen row of the block's lowest point when resting
LIGHT = np.array([-0.55, 0.70, 0.62]); LIGHT /= np.linalg.norm(LIGHT)   # view space: x right, y up, z to camera
VIEW = np.array([0.0, 0.0, 1.0]); H_KEY = LIGHT + VIEW; H_KEY /= np.linalg.norm(H_KEY)
BOUNCE = [  # (lift px, squash y, stretch x) per frame; frame 00 = rest = the still
    (0, 1.00, 1.00), (0, 0.86, 1.08), (34, 1.09, 0.955), (62, 1.00, 1.00), (30, 1.06, 0.97), (0, 0.93, 1.04)]


def rot():
    cy, sy, cp, sp = np.cos(YAW), np.sin(YAW), np.cos(PITCH), np.sin(PITCH)
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return rx @ ry                               # object -> view


R = rot(); RT = R.T


def letter_colours(ch):
    """(block body, letter) sRGB tuples: vowel = soft green family, consonant = soft blue family."""
    i = ord(ch) - 65
    if ch in VOWELS:
        k = sorted(VOWELS).index(ch); h = (138 + (k - 2) * 7) / 360.0
        body = colorsys.hls_to_rgb(h, 0.77, 0.62); ink = colorsys.hls_to_rgb(h, 0.45, 0.58)
    else:
        cons = [c for c in map(chr, range(65, 91)) if c not in VOWELS]; k = cons.index(ch)
        h = (210 + ((k * 7) % 21) - 10) / 360.0
        body = colorsys.hls_to_rgb(h, 0.78, 0.80); ink = colorsys.hls_to_rgb(h, 0.53, 0.75)
    return tuple(np.array(body) * 255), tuple(np.array(ink) * 255)


def glyph_sdf(ch):
    """2D signed distance (object units, negative inside) of the letter on the front face, as a grid + mapping."""
    G = 1024
    f = ImageFont.truetype(FONT, 700)
    try:
        f.set_variation_by_name('Black')
    except Exception:
        pass
    m = Image.new('L', (G, G), 0); ImageDraw.Draw(m).text((G // 2, G // 2), ch, font=f, fill=255, anchor='mm')
    a = np.asarray(m) > 127; ys, xs = np.nonzero(a)
    cap_px = ys.max() - ys.min() + 1; w_px = xs.max() - xs.min() + 1
    k = CAP / cap_px                             # object units per glyph pixel (same cap height for every letter)
    k = min(k, 1.40 / w_px)                      # very wide letters (M, W) shrink to stay inside the face
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    d = distance_transform_edt(~a) - distance_transform_edt(a)
    d = gaussian_filter(d, 2.5) * k              # a touch of rounding on sharp font corners
    return d, k, cx, cy


def sdf(p, g):
    """p: (n,3) object-space points -> (distance, is_letter)."""
    q = np.abs(p) - (HALF - CORNER)
    box = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - CORNER
    d2grid, k, cx, cy = g
    gx = p[:, 0] / k + cx; gy = -p[:, 1] / k + cy   # glyph image rows grow downwards
    near = (np.abs(p[:, 2] - HALF) < 0.35) & (np.abs(p[:, 0]) < 0.95) & (np.abs(p[:, 1]) < 0.95)
    d2 = np.full(len(p), 1.0)
    if near.any():
        d2[near] = map_coordinates(d2grid, [gy[near], gx[near]], order=1, mode='nearest')
    dz = np.abs(p[:, 2] - HALF) - DEPTH
    w = np.stack([np.maximum(d2 + ROUND, 0), np.maximum(dz + ROUND, 0)], 1)
    letter = np.linalg.norm(w, axis=1) + np.minimum(np.maximum(d2 + ROUND, dz + ROUND), 0) - ROUND
    letter = np.where(near, letter, 1.0)
    kk = 0.03; h = np.clip(0.5 + 0.5 * (letter - box) / kk, 0, 1)              # smooth union (soft fillet)
    d = letter * (1 - h) + box * h - kk * h * (1 - h)
    return d, letter < box


def render(ch, lift=0.0, sy=1.0, sx=1.0):
    g = glyph_sdf(ch)
    body, ink = (np.array(c) / 255.0 for c in letter_colours(ch))
    # screen -> view: orthographic camera; squash/stretch about the resting ground point (view x/y scaling)
    px = (np.arange(N) + 0.5) / SS
    X, Y = np.meshgrid(px, px)
    cx0 = S / 2.0
    # bottom of the cube in view space (lowest point of the rotated rounded cube), for grounding
    corners = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * (HALF - CORNER)
    low = (corners @ R.T)[:, 1].min() - CORNER
    vx = (X - cx0) / SCALE / sx
    vy = ((GROUND_Y - lift) - Y) / SCALE / sy + low       # view y; the lowest point sits on GROUND_Y - lift
    o = np.stack([vx.ravel(), vy.ravel(), np.full(vx.size, 4.0)], 1)
    dirv = np.array([0, 0, -1.0])
    t = np.zeros(len(o)); hit = np.zeros(len(o), bool); alive = np.ones(len(o), bool)
    # bounding: cube fits in radius sqrt(3)*HALF + emboss
    rad = np.sqrt(3) * HALF + 0.12
    alive &= (o[:, 0] ** 2 + o[:, 1] ** 2) < rad ** 2
    t[alive] = 4.0 - np.sqrt(np.maximum(rad ** 2 - o[alive, 0] ** 2 - o[alive, 1] ** 2, 0))
    smin = min(sx, sy)
    for _ in range(110):
        idx = np.nonzero(alive)[0]
        if not len(idx): break
        pv = o[idx] + t[idx, None] * dirv
        d, _ = sdf(pv @ R, g)                     # view -> object (R orthonormal: v @ R == R^T v)
        d *= smin
        done = d < 4e-4; t[idx] += d
        hit[idx[done]] = True; alive[idx[done]] = False
        gone = t[idx] > 8.0; alive[idx[gone]] = False
    idx = np.nonzero(hit)[0]
    pv = o[idx] + t[idx, None] * dirv; po = pv @ R
    e = 1.5e-3; n = np.zeros_like(po)
    for a_ in range(3):
        dv = np.zeros(3); dv[a_] = e
        n[:, a_] = sdf(po + dv, g)[0] - sdf(po - dv, g)[0]
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    nv = n @ R.T                                  # object normal -> view normal
    # squash/stretch: normals transform by inverse scale
    nv = nv * np.array([sx, sy, 1.0]); nv /= np.linalg.norm(nv, axis=1, keepdims=True)
    _, is_letter = sdf(po, g)
    base = np.where(is_letter[:, None], ink, body)
    # ambient occlusion from the SDF along the normal
    ao = np.ones(len(po))
    for i_, h_ in enumerate((0.03, 0.07, 0.13, 0.22)):
        dd = sdf(po + n * h_, g)[0]; ao -= (h_ - dd).clip(0) * (0.9 / (i_ + 1))
    ao = ao.clip(0.55, 1.0)
    ndl = nv @ LIGHT; wrap = ((ndl + 0.6) / 1.6).clip(0, 1)
    sky = 0.5 + 0.5 * nv[:, 1]
    fill = (np.array([0.93, 0.97, 1.0]) * sky[:, None] + np.array([1.0, 0.96, 0.90]) * (1 - sky)[:, None]) * 0.50
    col = base * (0.66 * wrap[:, None] + fill) * ao[:, None] + 0.05 * (1 - wrap)[:, None] * base  # soft bounce light keeps shade faces pastel
    spec = (nv @ H_KEY).clip(0, 1)
    col += (0.55 * spec ** 70 + 0.10 * spec ** 8)[:, None] * ao[:, None]
    fres = (1 - nv[:, 2].clip(0, 1)) ** 3
    col += 0.16 * fres[:, None] * np.array([0.92, 0.97, 1.0])
    col = 1 - np.exp(-1.35 * col)                  # gentle filmic shoulder: soft highlights, no clipping
    col /= 1 - np.exp(-1.35)
    rgb = np.zeros((N * N, 3)); rgb[idx] = col.clip(0, 1)
    a = np.zeros(N * N); a[idx] = 1.0
    rgb = rgb.reshape(N, N, 3); a = a.reshape(N, N)
    # soft contact shadow on the ground, smaller and fainter while the block is in the air
    sh = np.zeros((N, N)); lift_k = 1 - min(lift / 90.0, 0.6)
    gy0 = GROUND_Y * SS; ew, eh = 150 * SS * sx * lift_k, 15 * SS * lift_k
    yy, xx = np.mgrid[0:N, 0:N] + 0.5
    sh = np.clip(1 - (((xx - cx0 * SS) / ew) ** 2 + ((yy - gy0 + 2 * SS) / eh) ** 2), 0, 1) ** 1.6 * 0.30 * lift_k
    sh = gaussian_filter(sh, 6 * SS)
    shadow_rgb = np.array([0.52, 0.60, 0.72])
    out_a = a + sh * (1 - a)
    out_rgb = (rgb * a[..., None] + shadow_rgb * (sh * (1 - a))[..., None]) / np.maximum(out_a, 1e-6)[..., None]
    img = np.dstack([out_rgb * out_a[..., None], out_a])          # premultiplied for an exact box downsample
    img = img.reshape(S, SS, S, SS, 4).mean(axis=(1, 3))
    alpha = img[..., 3]; rgbs = img[..., :3] / np.maximum(alpha, 1e-6)[..., None]
    alpha8 = np.round(alpha * 255).astype(np.uint8)
    rgb8 = np.where(alpha8[..., None] > 0, np.round(rgbs.clip(0, 1) * 255), 0).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb8, alpha8]), 'RGBA')


def save(im, p):
    im.save(p, format='PNG', optimize=False, compress_level=9)


def main():
    if len(sys.argv) != 2:
        print(__doc__.splitlines()[-1]); return 2
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    only = os.environ.get('ABC_ONLY')            # development aid: render a subset
    letters = [c for c in map(chr, range(65, 91)) if not only or c in only]
    for ch in letters:
        save(render(ch), os.path.join(out, f'abc_block_{ch.lower()}.png')); print('abc_block_' + ch.lower(), flush=True)
    if not only or 'A' in only:
        for i, (lift, sy, sx) in enumerate(BOUNCE):
            p = os.path.join(out, f'abc_block_bounce_{i:02d}.png')
            if i == 0:
                open(p, 'wb').write(open(os.path.join(out, 'abc_block_a.png'), 'rb').read())   # byte copy of the still
            else:
                save(render('A', lift, sy, sx), p)
            print(f'abc_block_bounce_{i:02d}', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
