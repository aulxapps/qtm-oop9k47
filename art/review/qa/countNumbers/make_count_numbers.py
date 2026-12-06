#!/usr/bin/env python3
"""Original count_number_0..10.png + count_number_pop_00..05.png candidates for OOPSY Counting Adventure.

Chunky glossy soft-toy / enamel 3D numerals, drawn from code: the digit outlines come from the locally installed
Montserrat Black (SIL Open Font License 1.1, /usr/share/fonts/truetype/google-fonts/ofl/montserrat; the OFL lets
rendered glyphs be used in artwork), then rounded, inflated into a height field, lit (diffuse + glossy specular +
rim), extruded, outlined and given a soft contact shadow. No image generation service, no photos, no third-party
artwork, no new dependencies (numpy, scipy, Pillow: already used by the repo's tools). Deterministic.

Spec (art/handoff/flagship_assets.csv): PoopMachine/Art/Sprites/count_number_0..10.png (11 files), 512x512,
sRGB transparent PNG (RGBA), trimmed with 24 px clear margin, chunky 3D numerals; clip count_number_pop_00..05
(6 f, reused) on the same canvas: a reusable sparkle "pop" played over whichever number appears.
Usage: python3 make_count_numbers.py <out_dir>"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter, binary_dilation

FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
S, SS, MARGIN = 512, 4, 24
N = S * SS                                     # supersampled canvas
LIGHT = np.array([-0.45, -0.62, 0.64]); LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0]); HALF /= np.linalg.norm(HALF)

# one clear pastel per digit (no red, nothing dark); 10 keeps the colours of its 1 and 0
PALETTE = {0: (135, 200, 245), 1: (122, 214, 164), 2: (250, 210, 92), 3: (182, 156, 236), 4: (250, 176, 104),
           5: (92, 206, 214), 6: (168, 216, 92), 7: (132, 152, 240), 8: (214, 160, 232), 9: (72, 178, 232)}


def font():
    f = ImageFont.truetype(FONT, 100 * SS)
    try:
        f.set_variation_by_name('Black')
    except Exception:
        pass
    return f


def glyph_masks(text, f, height_px):
    """One boolean mask per character, laid out on the canvas: same digit height for every tile, centred."""
    imgs = []
    for ch in text:
        m = Image.new('L', (N, N), 0)
        ImageDraw.Draw(m).text((N // 2, N // 2), ch, font=f, fill=255, anchor='mm')
        a = np.asarray(m) > 127
        ys, xs = np.nonzero(a); imgs.append(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    # scale every glyph to the same digit height; pairs are tightened a little so "10" reads as one number
    scaled = []
    for g in imgs:
        k = height_px / g.shape[0]
        im = Image.fromarray(g.astype(np.uint8) * 255).resize((max(1, round(g.shape[1] * k)), round(height_px)), Image.LANCZOS)
        scaled.append(np.asarray(im) > 127)
    gap = int(0.05 * height_px) if len(scaled) > 1 else 0          # "10": two clearly separate digits
    total = sum(g.shape[1] for g in scaled) + gap * (len(scaled) - 1)
    return scaled, total, gap


def place(scaled, total, gap, cx, cy):
    masks, x = [], cx - total // 2
    for g in scaled:
        m = np.zeros((N, N), bool); y = cy - g.shape[0] // 2
        m[y:y + g.shape[0], x:x + g.shape[1]] = g; masks.append(m); x += g.shape[1] + gap
    return masks


def soften(mask, r):
    """Round every corner: blur the shape and re-threshold (a soft-toy silhouette)."""
    return gaussian_filter(mask.astype(np.float32), r) > 0.5


def shade(mask, base, bevel):
    """Glossy enamel face: inflate the silhouette into a pillow height field and light it."""
    d = distance_transform_edt(mask)
    t = np.clip(d / bevel, 0, 1)
    h = np.sqrt(1 - (1 - t) ** 2) * bevel                       # rounded shoulder, flat-ish top
    h = gaussian_filter(h, bevel * 0.08)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip(n @ LIGHT, 0, 1)
    spec = np.clip(n @ HALF, 0, 1) ** 60
    base = np.array(base, np.float32)
    deep = base * 0.80 + np.array([40, 40, 70.0]) * 0.20         # a deeper tone of the same colour (never dark)
    col = deep + (base - deep) * (0.35 + 0.65 * diff)[..., None]
    col = col + (255 - col) * (0.18 * (1 - np.clip(d / (bevel * 3), 0, 1)) * diff)[..., None]   # soft rim light
    col = col + (255 - col) * np.clip(spec * 1.4, 0, 1)[..., None]
    # a broad satin highlight across the upper face (enamel sheen)
    yy, xx = np.mgrid[0:N, 0:N] / N
    sheen = np.exp(-(((yy - 0.36) / 0.10) ** 2)) * np.clip(t, 0, 1) * 0.22
    col = col + (255 - col) * sheen[..., None]
    return np.clip(col, 0, 255)


def compose(layers):
    """Back-to-front 'over' of (rgb float array, alpha float array) layers."""
    pm = np.zeros((N, N, 3), np.float32); a = np.zeros((N, N), np.float32)   # premultiplied colour
    for c, al in layers:
        pm = c * al[..., None] + pm * (1 - al[..., None]); a = al + a * (1 - al)
    return pm / np.maximum(a, 1e-6)[..., None], a                            # straight colour + alpha


def finish(rgb, a, path):
    pm = np.dstack([rgb * a[..., None], a])
    small = pm.reshape(S, SS, S, SS, 4).mean(axis=(1, 3))
    al = small[..., 3]
    col = np.where(al[..., None] > 1e-4, small[..., :3] / np.maximum(al[..., None], 1e-4), 0)
    out = np.dstack([col, al * 255]).round().clip(0, 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    m = MARGIN
    assert not out[:m, :, 3].any() and not out[-m:, :, 3].any() and not out[:, :m, 3].any() and not out[:, -m:, 3].any(), path
    Image.fromarray(out, 'RGBA').save(path, optimize=True)


def number_tile(n, f, out_dir):
    text = str(n)
    digit_h = 300 * SS                                             # same numeral height on every tile
    scaled, total, gap = glyph_masks(text, f, digit_h)
    max_w = (S - 2 * MARGIN - 110) * SS                            # room for outline, extrusion and shadow
    if total > max_w:                                              # "10": shrink the pair to fit the width
        k = max_w / total
        scaled, total, gap = glyph_masks(text, f, digit_h * k)
        digit_h *= k
    cx, cy = N // 2 - 6 * SS, N // 2 - 14 * SS
    faces = [soften(m, 6 * SS) for m in place(scaled, total, gap, cx, cy)]
    faces = [binary_dilation(m, iterations=1 * SS) for m in faces]  # a touch chunkier, counters stay open
    union = np.any(faces, axis=0)
    ext = 16 * SS                                                  # extrusion depth (down and slightly right)
    side = np.zeros_like(union)
    for k in range(1, ext + 1):
        side |= np.roll(np.roll(union, k, axis=0), k // 3, axis=1)
    body = union | side
    outline = soften(binary_dilation(body, iterations=9 * SS), 3 * SS)
    shadow = gaussian_filter(np.roll(outline, 14 * SS, axis=0).astype(np.float32), 9 * SS) * 0.28
    layers = [(np.broadcast_to(np.array([150, 170, 200.0]), (N, N, 3)), shadow)]
    # white-cream outline with its own soft shading (sticker edge that reads on every background)
    oc = np.broadcast_to(np.array([255, 252, 244.0]), (N, N, 3)).copy()
    oc *= (0.94 + 0.06 * np.clip(distance_transform_edt(outline) / (9 * SS), 0, 1))[..., None]
    layers.append((oc, outline.astype(np.float32)))
    for i, face in enumerate(faces):                              # per digit: its own colour
        base = PALETTE[int(text[i])]
        sd = np.zeros_like(face)
        for k in range(1, ext + 1):
            sd |= np.roll(np.roll(face, k, axis=0), k // 3, axis=1)
        sd &= ~face
        sidec = np.array(base, np.float32) * 0.74 + np.array([60, 70, 110.0]) * 0.26
        grad = np.clip((np.mgrid[0:N, 0:N][0] - cy) / (digit_h * 0.6), 0, 1)[..., None]
        layers.append((np.clip(sidec * (1 - 0.08 * grad), 0, 255), sd.astype(np.float32)))
        layers.append((shade(face, base, 26 * SS), face.astype(np.float32)))
    rgb, a = compose(layers)
    finish(rgb, a, os.path.join(out_dir, f'count_number_{n}.png'))


def star_mask(cx, cy, r, yy, xx, points=5, inner=0.55):
    ang = np.arctan2(yy - cy, xx - cx) + np.pi / 2
    rad = np.hypot(yy - cy, xx - cx)
    k = (np.cos(points * ang) + 1) / 2                             # 1 at the tips, 0 between
    edge = r * (inner + (1 - inner) * k ** 1.5)
    return rad, edge


def pop_clip(out_dir):
    """Six frames of a soft sparkle pop around the canvas centre: flash -> ring of pastel stars -> fade."""
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    c = N / 2
    star_cols = [(255, 236, 140), (196, 226, 250), (214, 196, 246), (196, 236, 206), (255, 250, 236), (250, 210, 160)]
    R_max = (S / 2 - MARGIN - 34) * SS
    for fr in range(6):
        p = fr / 5
        layers = []
        # gentle central flash, strongest on frame 00
        flash = np.exp(-(np.hypot(yy - c, xx - c) / (R_max * (0.25 + 0.35 * p))) ** 2) * 0.55 * (1 - p) ** 1.5
        layers.append((np.broadcast_to(np.array([255, 250, 228.0]), (N, N, 3)), flash))
        # thin soft ring expanding outwards
        rr = R_max * (0.30 + 0.62 * p)
        ring = np.exp(-((np.hypot(yy - c, xx - c) - rr) / (6 * SS)) ** 2) * 0.55 * (1 - p) ** 0.8
        layers.append((np.broadcast_to(np.array([235, 245, 255.0]), (N, N, 3)), ring))
        # eight glossy stars flying out, shrinking at the end
        for i in range(8):
            ang = i * np.pi / 4 + 0.2
            d = R_max * (0.22 + 0.66 * (1 - (1 - p) ** 1.7))
            sr = 22 * SS * (0.65 + 0.55 * np.sin(np.pi * min(1, p * 1.15 + 0.1))) * (1 - 0.35 * p)
            sx, sy = c + np.cos(ang) * d, c + np.sin(ang) * d
            sl = (slice(int(max(0, sy - 2 * sr)), int(min(N, sy + 2 * sr))), slice(int(max(0, sx - 2 * sr)), int(min(N, sx + 2 * sr))))
            rad, edge = star_mask(sx, sy, sr, yy[sl], xx[sl])
            cov = np.clip((edge - rad) / (1.5 * SS) + 0.5, 0, 1) * (1 - 0.65 * p ** 2)
            base = np.array(star_cols[i % len(star_cols)], np.float32)
            lit = np.clip(1 - np.hypot(yy[sl] - (sy - sr * 0.3), xx[sl] - (sx - sr * 0.3)) / (sr * 0.9), 0, 1)
            col = base * (0.86 + 0.14 * lit[..., None]) + (255 - base) * (0.55 * lit ** 3)[..., None]
            full_c = np.zeros((N, N, 3), np.float32); full_a = np.zeros((N, N), np.float32)
            full_c[sl] = col; full_a[sl] = cov
            layers.append((full_c, full_a))
        rgb, a = compose(layers)
        finish(rgb, a, os.path.join(out_dir, f'count_number_pop_{fr:02d}.png'))


if __name__ == '__main__':
    out = sys.argv[1]
    f = font()
    for n in range(11):
        number_tile(n, f, out); print('count_number_%d.png' % n)
    pop_clip(out); print('count_number_pop_00..05.png')
