#!/usr/bin/env python3
"""Original count_bg.jpg candidate for OOPSY Counting Adventure: a soft preschool 3D meadow, drawn entirely from
maths (smooth height curves, signed-distance shapes with analytic anti-aliasing, light from the top left).
No image generation service, no photos, no third-party material, no new dependencies (numpy, scipy, Pillow: already used by the repo's tools).
Deterministic: same bytes every run.

Spec (art/handoff/flagship_assets.csv): 2048x3072, JPG q90, opaque, plain light centre 70%.
Layout: the centre box (15%..85% of width and height) stays a plain, light, low-detail gradient where the basket,
items and numbers sit. Sky and clouds live in the top 15%, rolling hills and flowers in the bottom 15%, and the
hills rise gently into the left/right 15% so an aspect-filled landscape crop still shows some meadow at its sides.
Palette: white/cream, soft light blue, soft light green, butter yellow, lavender; nothing dark, no red.
Usage: python3 make_count_bg.py <out.jpg>"""
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

W, H = 2048, 3072
rng = np.random.default_rng(20261207)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = X / W, Y / H                                    # 0..1, v = 0 at the top

C = lambda *c: np.array(c, np.float32)


def smooth(edge_dist, px=1.5):
    """Coverage from a signed distance (negative inside), anti-aliased over ~px pixels."""
    return np.clip(0.5 - edge_dist / px, 0, 1)


def over(img, colour, cov):
    cov = cov[..., None]
    return img * (1 - cov) + colour * cov


# --- base: sky blue at the top -> warm cream centre -> pale green near the ground ------------------------------
sky, cream, grass = C(206, 233, 251), C(253, 250, 241), C(228, 245, 222)
t1 = np.clip(v / 0.30, 0, 1) ** 0.8
img = sky * (1 - t1[..., None]) + cream * t1[..., None]
t2 = np.clip((v - 0.62) / 0.26, 0, 1) ** 1.5
img = img * (1 - t2[..., None]) + grass * t2[..., None]

# --- soft sun in the top-right corner (inside the top 15%) --------------------------------------------------
sx, sy, sr = W * 0.86, H * 0.065, W * 0.075
d = np.hypot(X - sx, Y - sy)
img = over(img, C(255, 246, 205), np.clip(1 - (d - sr) / (sr * 0.9), 0, 1) ** 2 * 0.35)   # glow
sun = C(255, 238, 170) * (1 - 0.10 * np.clip((Y - sy) / sr, -1, 1)[..., None]) + 0 * img
img = over(img, sun, smooth(d - sr))
img = over(img, C(255, 252, 232), smooth(np.hypot(X - (sx - sr * 0.35), Y - (sy - sr * 0.35)) - sr * 0.28) * 0.7)


# --- puffy 3D clouds (clusters of shaded spheres) in the top 15% -------------------------------------------------
def cloud(img, cx, cy, s):
    """One soft 3D cloud: the union of a few spheres as ONE height field, lit from the top left (no seams)."""
    balls = [(-1.0, 0.25, 0.55), (-0.45, -0.05, 0.75), (0.25, -0.2, 0.85), (0.95, 0.15, 0.6), (0.3, 0.35, 0.6), (-0.4, 0.4, 0.55)]
    x0, x1 = int(max(0, cx - 2.2 * s)), int(min(W, cx + 2.2 * s)); y0, y1 = int(max(0, cy - 1.6 * s)), int(min(H, cy + 1.6 * s))
    xs, ys = X[y0:y1, x0:x1], Y[y0:y1, x0:x1]
    hf = np.zeros(xs.shape, np.float32); sd = np.full(xs.shape, 1e9, np.float32)
    for bx, by, br in balls:
        dd = np.hypot(xs - (cx + bx * s), ys - (cy + by * s)); r = br * s
        hf = np.maximum(hf, np.sqrt(np.clip(r * r - dd * dd, 0, None)))
        sd = np.minimum(sd, dd - r)
    hf = gaussian_filter(hf, s * 0.06)                                    # melt the spheres together
    gy, gx = np.gradient(hf)
    n = np.dstack([-gx, -gy, np.ones_like(hf)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    light = np.clip(n @ np.array([-0.45, -0.6, 0.66], np.float32), 0, 1)
    light = np.clip(0.35 + 0.75 * light, 0, 1)[..., None]
    col = C(214, 230, 247) * (1 - light) + C(255, 255, 255) * light
    sub = img[y0:y1, x0:x1]
    shadow = np.clip(0.5 - (sd - s * 0.05) / (s * 0.25), 0, 1) * 0.18      # soft shadow just below
    sub = over(sub, C(188, 212, 236), np.roll(shadow, int(s * 0.12), axis=0))
    img[y0:y1, x0:x1] = over(sub, col, smooth(sd, 2.0))
    return img


for cx, cy, s in [(W * 0.18, H * 0.06, W * 0.075), (W * 0.52, H * 0.105, W * 0.055), (W * 0.36, H * 0.035, W * 0.04)]:
    img = cloud(img, cx, cy, s)


# --- rolling hills: height curves, rising a little into the side margins -------------------------------------------
def side_lift(x):
    e = np.clip((np.abs(x - 0.5) - 0.35) / 0.15, 0, 1)                       # 0 in the centre 70%, 1 at the edges
    return e * e


def hill_layer(img, base, amp, freq, phase, lift, top_col, low_col, rim_col):
    x = np.arange(W, dtype=np.float32) / W
    hy = (base - amp * np.sin(2 * np.pi * freq * x + phase) - lift * side_lift(x)) * H   # surface height per column
    hy2 = np.broadcast_to(hy, (H, W))
    depth = (Y - hy2)                                                         # pixels below the surface (>0 inside)
    slope = np.gradient(hy) / H * W                                           # light from the top left: lit when rising to the right
    shade = np.clip(0.5 - 0.9 * slope, 0, 1)[None, :]
    k = np.clip(depth / (H * 0.08), 0, 1) ** 0.8
    col = top_col * (1 - k[..., None]) + low_col * k[..., None]
    col = col * (0.92 + 0.10 * shade[..., None])
    rim = np.clip(1 - depth / 14, 0, 1) * (depth > 0)                         # soft bright rim along the crest
    col = col * (1 - 0.45 * rim[..., None]) + rim_col * (0.45 * rim[..., None])
    # gentle ambient-occlusion shadow on the layer behind, just above this crest
    ao = np.clip(1 - (-depth) / 18, 0, 1) * (depth <= 0)
    img = img * (1 - 0.05 * ao[..., None])
    return over(img, col, smooth(-depth, 1.5)), hy


img, _ = hill_layer(img, 0.895, 0.012, 1.3, 0.6, 0.07, C(188, 228, 182), C(170, 216, 166), C(226, 246, 222))
img, hy_front = hill_layer(img, 0.925, 0.010, 0.9, 2.2, 0.04, C(172, 222, 164), C(154, 210, 150), C(222, 245, 216))


# --- little 3D flowers and grass tufts on the front hill (bottom 15% / side margins only) --------------------------
def flower(img, fx, fy, r, petal, centre):
    for a in range(5):
        ang = a * 2 * np.pi / 5 - np.pi / 2
        px, py = fx + np.cos(ang) * r, fy + np.sin(ang) * r
        dd = np.hypot(X[int(fy - 3 * r):int(fy + 3 * r), int(fx - 3 * r):int(fx + 3 * r)] - px,
                      Y[int(fy - 3 * r):int(fy + 3 * r), int(fx - 3 * r):int(fx + 3 * r)] - py)
        sub = img[int(fy - 3 * r):int(fy + 3 * r), int(fx - 3 * r):int(fx + 3 * r)]
        lit = np.clip(1 - dd / (r * 0.9), 0, 1)[..., None]
        col = petal * (0.88 + 0.12 * lit) + 255 * 0.10 * lit
        sub[:] = over(sub, np.clip(col, 0, 255), smooth(dd - r * 0.75))
    sl = (slice(int(fy - 3 * r), int(fy + 3 * r)), slice(int(fx - 3 * r), int(fx + 3 * r)))
    dd = np.hypot(X[sl] - fx, Y[sl] - fy)
    lit = np.clip(1 - np.hypot(X[sl] - (fx - r * 0.2), Y[sl] - (fy - r * 0.2)) / (r * 0.6), 0, 1)[..., None]
    img[sl] = over(img[sl], np.clip(centre * (0.85 + 0.15 * lit) + 40 * lit, 0, 255), smooth(dd - r * 0.45))
    return img


petals = [C(255, 255, 255), C(250, 236, 170), C(214, 200, 246), C(196, 226, 250), C(255, 250, 236)]
placed = 0
while placed < 46:
    fx = rng.uniform(0.03, 0.97) * W
    near_side = abs(fx / W - 0.5) > 0.35
    top = hy_front[int(fx)] + 30
    fy = rng.uniform(top, H * 0.985) if not near_side else rng.uniform(max(top, H * 0.80), H * 0.985)
    if fy > H * 0.985 or fy < H * 0.86 and not near_side:
        continue
    r = rng.uniform(16, 26) * (0.8 + 0.4 * (fy / H - 0.85) / 0.15)
    img = flower(img, fx, fy, r, petals[placed % len(petals)], C(250, 214, 120))
    placed += 1

out = Image.fromarray(np.clip(img, 0, 255).round().astype(np.uint8), 'RGB')
out.save(sys.argv[1] if len(sys.argv) > 1 else 'count_bg.jpg', 'JPEG', quality=90, subsampling=0, optimize=True)
print('wrote', out.size)
