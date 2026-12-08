#!/usr/bin/env python3
"""Deterministic premium cracked-egg candidate for Dinosaur Nursery (review-only).

Builds obj_egg_cracked.png (640x820, sRGB RGBA, 24 px clear margin, bottom-centre anchor: the flagship sheet's row for
the Dinosaur Nursery eggs) from the verified premium counterpart dino_egg_spotty.png (chatgpt/dino-eggs-tier1 @ a225b62):
the same egg on the same base, its top lifted and tipped along a zigzag crack, showing a soft cream inside.
  * the lower shell keeps the counterpart's own pixels (identical outside the crack band and the hairline cracks);
  * the lifted cap is the counterpart's own top, rotated with premultiplied 2x cubic resampling;
  * new elements (inside of the shell, rims, hairline cracks, soft shadow) are drawn here in the approved light
    palette (cream, peach, soft lilac): no black, dark blue, dark grey, dark brown or red; no text; nothing imported.
Only Pillow + numpy. Usage: python3 make_egg_cracked.py <dino_egg_spotty.png> <out.png>"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
W, H, SS = 640, 820, 4                                   # canvas, mask supersampling
Y0 = 322                                                 # crack height on the 640x820 canvas (top of egg at y 29)
TEETH = [(0, 0), (58, -16), (118, 14), (180, -18), (246, 16), (312, -14), (376, 18), (440, -16), (504, 14), (566, -14), (640, 0)]
THETA, HINGE, TOP = -14.0, (586.0, Y0), 28            # cap tip (PIL degrees: negative = clockwise, left side up), hinge, cap top margin (px)
OPEN = 60                                                # depth of the back rim seen through the opening (px)

src = Image.open(SRC).convert('RGBA'); assert src.size == (W, H)
S = np.asarray(src).astype(np.float64) / 255.0           # straight alpha
P = S.copy(); P[..., :3] *= P[..., 3:4]                  # premultiplied

def mask(poly, blur=0.0):
    """Antialiased coverage (0..1) of a polygon given in canvas px."""
    m = Image.new('L', (W * SS, H * SS), 0)
    ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in poly], fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    if blur: m = m.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(m).astype(np.float64) / 255.0

front = [(x, Y0 + dy) for x, dy in TEETH]                 # zigzag crack across the front of the shell
below = mask(front + [(W, H), (0, H)])                    # lower shell
above = mask(front + [(W, 0), (0, 0)])                    # cap

def over(dst, src_p):                                     # premultiplied source-over
    return src_p + dst * (1 - src_p[..., 3:4])

def layer(rgb, cov):                                      # flat colour (0..255) x coverage -> premultiplied layer
    L = np.zeros((H, W, 4)); L[..., 3] = cov; L[..., :3] = np.array(rgb, float)[None, None, :] / 255.0 * cov[..., None]
    return L

# silhouette half-widths of the source egg (for the opening and the hinge)
A = S[..., 3]
def span(y):
    xs = np.nonzero(A[int(round(y))] > 0.5)[0]; return float(xs.min()), float(xs.max())
xl, xr = span(Y0)

# 1. lower shell: the counterpart's own pixels below the crack
base = P * below[..., None]

# 2. inside of the shell seen through the opening: between the front zigzag and a back rim arc
t = np.linspace(0, np.pi, 64)
back = [((xl + xr) / 2 - (xr - xl) / 2 * np.cos(a), Y0 - OPEN * np.sin(a) + 6 * np.sin(9 * a) * np.sin(a)) for a in t]
inside_cov = np.clip(mask(back + front[::-1]) - 0, 0, 1) * np.clip(mask([(0, 0), (W, 0), (W, H), (0, H)]), 0, 1)
inside_cov *= mask(back + [(W, H), (0, H)])                # nothing above the back rim
yy = np.arange(H)[:, None] * np.ones((1, W))
g = np.clip((yy - (Y0 - OPEN)) / (OPEN + 20), 0, 1)[..., None]
inner = (np.array([255, 243, 220]) * (1 - g) + np.array([244, 208, 176]) * g) / 255.0      # cream -> soft peach
inside = np.zeros((H, W, 4)); inside[..., 3] = inside_cov; inside[..., :3] = inner * inside_cov[..., None]
shade = mask([(x, y + 4) for x, y in back] + [(x, y + 26) for x, y in back[::-1]], blur=6) * inside_cov
inside = over(inside, layer((206, 186, 232), shade * 0.45))                                  # soft lilac inner shadow
img = inside.copy()

# 3. shell thickness: cream rim along the front zigzag (on the lower shell) and along the back rim
def band(pts, w):
    m = Image.new('L', (W * SS, H * SS), 0)
    ImageDraw.Draw(m).line([(x * SS, y * SS) for x, y in pts], fill=255, width=int(w * SS), joint='curve')
    return np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float64) / 255.0
rim_front = layer((255, 238, 204), band([(x, y + 1.5) for x, y in front], 3) * below * (A > 0.02))
img = over(img, layer((255, 238, 204), band(back, 3) * inside_cov.clip(0, 1).astype(bool)))

# 4. hairline cracks running down from three valleys of the zigzag (soft mauve, with a light edge)
cracks = [[(118, Y0 + 14), (112, Y0 + 40), (120, Y0 + 62)], [(246, Y0 + 16), (254, Y0 + 46), (247, Y0 + 72)],
          [(504, Y0 + 14), (497, Y0 + 40)]]
def taper(pts, w0, w1):
    """Soft tapered stroke (wide at the crack edge, fine at the tip) as coverage."""
    m = Image.new('L', (W * SS, H * SS), 0); d = ImageDraw.Draw(m); n = 24
    seg = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in seg); run = 0.0
    for a, b in seg:
        L = np.hypot(b[0] - a[0], b[1] - a[1])
        for j in range(n):
            u0, u1 = j / n, (j + 1) / n; w = w0 + (w1 - w0) * (run + L * u0) / tot
            p0 = (a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0); p1 = (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)
            d.line([(p0[0] * SS, p0[1] * SS), (p1[0] * SS, p1[1] * SS)], fill=255, width=max(1, int(w * SS)))
            d.ellipse([(p1[0] - w / 2) * SS, (p1[1] - w / 2) * SS, (p1[0] + w / 2) * SS, (p1[1] + w / 2) * SS], fill=255)
        run += L
    return np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float64) / 255.0
cracks_layer = np.zeros((H, W, 4))
for c in cracks:
    cracks_layer = over(cracks_layer, layer((255, 248, 232), taper([(x + 2.5, y) for x, y in c], 3.0, 1.0) * below * (A > 0.5) * 0.5))
    cracks_layer = over(cracks_layer, layer((190, 160, 214), taper(c, 4.5, 1.2) * below * (A > 0.5) * 0.5))

# 5. the cap: the counterpart's own top, with a cream rim along its broken edge, tipped open about the hinge
capP = over(P * above[..., None], layer((255, 238, 204), band([(x, y - 1.5) for x, y in front], 3) * above * (A > 0.02)))
up = Image.fromarray((np.clip(capP, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').resize((W * 2, H * 2), Image.BICUBIC)
hx, hy = HINGE
big = Image.new('RGBA', (W * 2, H * 2 + 800), (0, 0, 0, 0)); big.paste(up, (0, 800))          # headroom above for the tip
rot = big.rotate(THETA, resample=Image.BICUBIC, center=(hx * 2, hy * 2 + 800))
ra = np.asarray(rot)[..., 3]; top2 = int(np.nonzero(ra.max(axis=1) > 2)[0].min())
dy2 = (TOP * 2) - (top2 - 800)                                # move the tipped cap down so its top keeps the margin
rot = rot.crop((0, 800 - dy2, W * 2, 800 - dy2 + H * 2))       # integer shift in the 2x grid
SHIFT_PX = dy2 / 2.0
cap = np.asarray(rot.resize((W, H), Image.BICUBIC)).astype(np.float64) / 255.0
cap[..., 3] = np.clip(cap[..., 3], 0, 1); cap[..., :3] = np.minimum(cap[..., :3], cap[..., 3:4])
# soft contact shadow of the cap on the shell/inside (light lilac, offset down)
sh = Image.fromarray((cap[..., 3] * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(7))
sh = np.roll(np.asarray(sh).astype(np.float64) / 255.0, 8, axis=0)
img = over(img, layer((190, 170, 222), sh * 0.30 * (inside_cov > 0)))
img = over(img, cap)
behind = img.copy()                                       # everything that sits behind the front shell
front_shell = over(over(base, rim_front), cracks_layer)
img = over(img, front_shell)

# 6. export straight alpha; clear the near-transparent noise floor
a = img[..., 3:4]
rgb = np.where(a > 1e-6, img[..., :3] / np.maximum(a, 1e-6), 0)
out = np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 1)], -1)
o8 = (out * 255 + 0.5).astype(np.uint8); o8[o8[..., 3] <= 1] = 0
# keep the counterpart's own pixels byte-for-byte wherever only the lower shell is present (no new layer touches them)
touched = (behind[..., 3] > 0.5 / 255) | (rim_front[..., 3] > 0.5 / 255) | (cracks_layer[..., 3] > 0.5 / 255)
untouched = (below >= 1.0) & ~touched
o8[untouched] = np.asarray(src)[untouched]
Image.fromarray(o8, 'RGBA').save(OUT, optimize=True)
ys, xs = np.nonzero(o8[..., 3] > 0)
print(f'{OUT}: theta {THETA} cap moved down {SHIFT_PX} px; {W}x{H} bbox x {xs.min()}..{xs.max()} y {ys.min()}..{ys.max()} margins L {xs.min()} T {ys.min()} R {W - 1 - xs.max()} B {H - 1 - ys.max()}')
