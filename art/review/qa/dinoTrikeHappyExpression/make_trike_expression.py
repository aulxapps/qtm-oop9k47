#!/usr/bin/env python3
"""Happy-expression proposal for the repaired baby_triceratops_happy_00..07 review sets (review-only; nothing adopted).

Same design as the longneck (df24787) and T-rex (713b25c) proposals: a gentle blink and a tiny smile in the MOVING frames
only, as separate, reversible face-only RGBA layers:
  proposal frame i = repaired frame i (claude/dino-trike-happy-exact-contact @ ac487e3,
                     art/review/proposals/baby_triceratops_happy_exact_contact/<set>) + expression layer i
Frame 00 is copied byte for byte; pixels a layer does not touch stay byte-identical; deleting the layer gives back the
repaired frame. Layers are authored in the accepted still's coordinates and warped with exactly the clip's own mapping
(constants and maths of ../dinoTrikeHappy/make_trike_happy.py: bounce, nod, frill puff, tail wag), so they move with the
head. The repaired frames, the original frames and both generators are only read.
Face region (documented, tested): the eye hulls + 10 px and discs of radius 16 px at the two smile corners, all inside
the clip's own untouched face radius (235 px around still (380, 300)), never on the frill.
Layer content, all from the character itself (nothing imported):
  * eyelids over each eye (eye = its whites plus the dark iris/pupil/rim, convex hull + 7 px so the lid's soft edge sits on fur): colour
    filled in smoothly from the yellow fur around the eye (multi-scale normalised convolution; brows, blush, muzzle
    and horn excluded), plus the fine fur texture of the forehead (still x 380-450, y 170-230; asserted plain fur;
    high-pass, mirrored tiling), softly shaded toward the lid edge with a light socket shadow at its outer boundary;
    upper lid descends and lower lid rises to meet on a gentle closed-eye curve; lid line in the eye rim's own colour;
  * smile: tiny upturned curls at the two smile corners (measured on the still: (411, 454) and (519, 448)) in the
    smile line's own colour (sampled).
Schedule (12 fps): blink over frames 03-05 (0.55, 1.0, 0.45); smile builds over 01-04 and eases out by 07.
Maths: straight-alpha layer authoring, premultiplied 2x cubic warp with box downsample (as the clip), straight export,
standard 'over' composite. numpy/scipy/Pillow only; deterministic.
Layers go to <out_dir>_layers/expr_01..07.png (a sibling folder: the checker reads frame folders flat).
Usage: python3 make_trike_expression.py <repo> <spec|fit> <out_dir>"""
import importlib.util
import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.ndimage import map_coordinates
from scipy.spatial import ConvexHull

repo, mode, out = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3])
STILL = os.path.join(repo, 'PoopMachine/Art/Objects/obj_baby_triceratops.png')
SETS = {'spec': 'art/review/proposals/baby_triceratops_happy_exact_contact/spec', 'fit': 'art/review/proposals/baby_triceratops_happy_exact_contact/fit'}
spec = importlib.util.spec_from_file_location('mt', os.path.join(repo, 'art/review/qa/dinoTrikeHappy/make_trike_happy.py'))
MT = importlib.util.module_from_spec(spec); spec.loader.exec_module(MT)
BLINK = [0, 0, 0, 0.55, 1.0, 0.45, 0, 0]
SMILE = [0, 0.35, 0.7, 1.0, 1.0, 0.9, 0.6, 0.25]
EYE_BOXES = {'L': (255, 300, 390, 425), 'R': (500, 275, 600, 400)}
FUR_PATCH = (380, 170, 450, 230)
MOUTH_CORNERS = ((411.0, 454.0, -1), (519.0, 448.0, 1))   # (x, y, outward direction) measured on the still
CLOSE_AT = 0.62
SOCKET = 0.03                          # depth of the soft socket shadow at the lid's outer boundary (light: yellow fur)
LID_PAD = 7                            # px the lid reaches past the eye hull, so its soft edge falls on fur, not on the dark rim

still = Image.open(STILL).convert('RGBA'); S = np.asarray(still).astype(np.float64)
r, g, b, a = (S[..., i] for i in range(4)); mx, mn = S[..., :3].max(-1), S[..., :3].min(-1)
SH, SW = a.shape
ss = lambda e0, e1, x: MT.smoothstep(e0, e1, x)
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float64)

def eye_mask(box):
    eye = (a > 200) & (((mn > 185) & (b > 200)) | (mx < 185))   # whites (not the cream muzzle/horn), or the dark iris / pupil / rim
    m = np.zeros_like(eye); x0, y0, x1, y1 = box; m[y0:y1, x0:x1] = eye[y0:y1, x0:x1]
    lab, k = nd.label(m); sizes = nd.sum(m, lab, range(1, k + 1))
    m = nd.binary_opening(nd.binary_fill_holes(lab == (int(np.argmax(sizes)) + 1)), iterations=1)
    ys, xs = np.nonzero(m); pts = np.c_[xs, ys]; hull = pts[ConvexHull(pts).vertices]
    hm = Image.new('L', (SW, SH), 0); ImageDraw.Draw(hm).polygon([tuple(map(float, p)) for p in hull], fill=255)
    return np.asarray(hm) > 127

eyes = {k: eye_mask(v) for k, v in EYE_BOXES.items()}
rim = np.zeros_like(a, bool)
for em in eyes.values(): rim |= em & ~nd.binary_erosion(em, iterations=5)
LASH_RGB = S[..., :3][rim & (mx < 150) & (a > 200)].mean(0)                     # the eye rim's own dark colour
corner_px = np.zeros_like(a, bool)
for x_, y_, _ in MOUTH_CORNERS: corner_px |= (np.hypot(xx - x_, yy - y_) < 6) & (S[..., :3].sum(-1) < 420) & (a > 200)
MOUTH_RGB = S[..., :3][corner_px].mean(0)                                        # the smile line's own colour
orange = (a > 250) & (r > 200) & (g > 140) & (b < 130) & ((r - b) > 110) & (S[..., :3].sum(-1) > 380)   # plain yellow fur (no brows/blush/muzzle/horn)
fx0, fy0, fx1, fy1 = FUR_PATCH
_pr = (slice(fy0, fy1), slice(fx0, fx1))      # plain fur: opaque, nothing dark, yellow hue (pale fur tips included)
assert (a[_pr] == 255).all() and (S[_pr][..., :3].sum(-1) >= 380).all() and ((r > g) & (g > b) & (r - b >= 100))[_pr].all(), 'fur patch must be plain fur'
fur = S[fy0:fy1, fx0:fx1, :3]
fur_hp = fur - np.dstack([nd.gaussian_filter(fur[..., c], 3) for c in range(3)])
def mirror(v, n0, n):
    q = np.mod(v - n0, 2 * n); return np.where(q < n, q, 2 * n - 1 - q).astype(int)
FUR_TEX = fur_hp[mirror(yy, fy0, fy1 - fy0), mirror(xx, fx0, fx1 - fx0)]

def layer_still(e, m):
    """Expression layer in still coordinates, straight RGBA float (0..255)."""
    L = np.zeros((SH, SW, 4))
    if e > 0:
        for em in eyes.values():
            D = nd.binary_dilation(em, iterations=LID_PAD)
            known = orange & ~D
            field = None                                                       # multi-scale normalised convolution
            for sig in (48, 24, 12, 6):
                Kf = nd.gaussian_filter(known.astype(float), sig)
                f = np.dstack([nd.gaussian_filter(S[..., c] * known, sig) for c in range(3)]) / np.maximum(Kf, 1e-9)[..., None]
                wgt = np.clip(Kf / 0.25, 0, 1)[..., None]
                field = f if field is None else field * (1 - wgt) + f * wgt
            cols = np.nonzero(D.any(axis=0))[0]
            top = np.full(SW, np.nan); bot = np.full(SW, np.nan)
            for c in cols:
                ys = np.nonzero(D[:, c])[0]; top[c], bot[c] = ys.min(), ys.max() + 1
            line = top + CLOSE_AT * (bot - top)
            up = np.nan_to_num(top + e * (line - top), nan=-1); lo = np.nan_to_num(bot - e * (bot - line), nan=SH + 1)
            cov = np.clip(up[None, :] - yy + 0.5, 0, 1) + np.clip(yy - lo[None, :] + 0.5, 0, 1)
            cov = np.clip(cov, 0, 1) * np.clip(nd.gaussian_filter(D.astype(float), 1.2) * 1.6, 0, 1)
            dist = np.minimum(np.abs(yy - up[None, :]), np.abs(yy - lo[None, :]))
            edge_d = nd.distance_transform_edt(D)                             # px inside the lid's outer boundary
            sock = 1 - SOCKET * (1 - ss(0, 10, edge_d))                       # soft socket shadow at the outer boundary
            rgb = np.clip((field + FUR_TEX) * ((1 - 0.12 * (1 - ss(0, 7, dist))) * sock)[..., None], 0, 255)
            lash = np.clip(1.9 - np.abs(yy - up[None, :]), 0, 1) * (cov > 0.5) * ss(0.2, 0.7, e) * 0.85
            rgb = rgb * (1 - lash[..., None]) + LASH_RGB * lash[..., None]
            al = np.maximum(cov, lash) * 255
            sel = al > L[..., 3]; L[sel, :3] = rgb[sel]; L[sel, 3] = al[sel]
    if m > 0:
        for cx, cy, side in MOUTH_CORNERS:
            t = np.linspace(0, 1, 40)
            px = cx + side * (2 + 7 * t) * m; py = cy - (1.5 + 7 * t ** 1.4) * m       # tiny upturned curl
            wid = 3.4 - 1.8 * t
            cov = np.zeros((SH, SW))
            for x_, y_, w_ in zip(px, py, wid):
                cov = np.maximum(cov, np.clip(w_ / 2 - np.hypot(xx - x_, yy - y_) + 0.5, 0, 1))
            cov *= 0.9 * ss(0, 0.3, m)
            sel = cov * 255 > L[..., 3]; L[sel, :3] = MOUTH_RGB; L[sel, 3] = (cov * 255)[sel]
    return L

def maps(i):
    """Output -> still coordinate maps for frame i, exactly as make_trike_happy.build (2x supersampled)."""
    ys, xs = np.nonzero(a > 8); l, t, rr, bb = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    scx = (l + rr) / 2
    if mode == 'spec':
        W, H, M = 760, 900, 24
        s0 = min((W - 2 * M - 4) / (rr - l), (H - 2 * M - 4) / (bb - t)); cx, feet = W / 2, H - M - 2
    else:
        W, H = SW, SH; s0, cx, feet = 1.0, scx, bb
    Hc = (bb - t) * s0
    to_x = lambda x: cx + (x - scx) * s0
    to_y = lambda y: feet - (bb - y) * s0
    hx, hy = to_x(MT.HEAD[0]), to_y(MT.HEAD[1]); tx, ty = to_x(MT.TAIL[0]), to_y(MT.TAIL[1])
    oy, ox = np.mgrid[0:H * MT.SS, 0:W * MT.SS].astype(np.float64)
    oy = (oy + 0.5) / MT.SS; ox = (ox + 0.5) / MT.SS
    sy, B, F, T = MT.FRAMES[i]
    k = (feet - oy) / Hc
    head = MT.smoothstep(0.42, 0.58, k)
    yr = feet - (feet - oy) / sy - B * head
    xr = ox.copy()
    dx, dy = xr - hx, yr - hy
    d = np.hypot(dx, dy) + 1e-6
    fw = MT.smoothstep(MT.FACE_R * s0, MT.FRILL_R * s0, d) * MT.smoothstep(to_y(MT.FRILL_LOW[1]), to_y(MT.FRILL_LOW[0]), yr)
    xr = xr + F * fw * dx / d
    yr = yr + F * fw * dy / d
    tw = np.exp(-(((xr - tx) / (MT.TAIL[2] * s0)) ** 2 + ((yr - ty) / (MT.TAIL[3] * s0)) ** 2) / 2)
    yr = yr + T * tw
    return (yr - feet) / s0 + bb - 0.5, (xr - cx) / s0 + scx - 0.5, W, H

def warp(img_straight, i):
    sy_, sx_, W, H = maps(i)
    al = img_straight[..., 3] / 255
    pm = np.dstack([img_straight[..., :3] * al[..., None], al * 255])
    ch = [map_coordinates(pm[..., c], [sy_, sx_], order=3, mode='constant', cval=0.0) for c in range(4)]
    aa = np.clip(ch[3], 0, 255); rgb = np.dstack([np.clip(ch[c], 0, aa) for c in range(3)])
    sm = np.dstack([rgb, aa]).reshape(H, MT.SS, W, MT.SS, 4).mean(axis=(1, 3)); alpha = sm[..., 3]
    o = np.dstack([np.where(alpha[..., None] > 1e-3, sm[..., :3] / np.maximum(alpha[..., None], 1e-3) * 255, 0), alpha]).round().clip(0, 255).astype(np.uint8)
    o[o[..., 3] == 0, :3] = 0
    return o

def composite(base_u8, layer_u8):
    bf = base_u8.astype(np.float64); lf = layer_u8.astype(np.float64)
    la = lf[..., 3:4] / 255; ba = bf[..., 3:4] / 255
    oa = la + ba * (1 - la)
    orgb = (lf[..., :3] * la + bf[..., :3] * ba * (1 - la)) / np.maximum(oa, 1e-6)
    o = np.dstack([orgb, oa[..., 0] * 255]).round().clip(0, 255).astype(np.uint8)
    keep = layer_u8[..., 3] == 0; o[keep] = base_u8[keep]
    return o

if __name__ == '__main__':
    d = os.path.join(repo, SETS[mode]); lay_dir = out.rstrip('/') + '_layers'
    os.makedirs(out, exist_ok=True); os.makedirs(lay_dir, exist_ok=True)
    for i in range(8):
        name = f'baby_triceratops_happy_{i:02d}.png'; base_b = open(os.path.join(d, name), 'rb').read()
        if i == 0:
            open(os.path.join(out, name), 'wb').write(base_b); continue
        lay = warp(layer_still(BLINK[i], SMILE[i]), i)
        buf = io.BytesIO(); Image.fromarray(lay, 'RGBA').save(buf, format='PNG', optimize=True)
        open(os.path.join(lay_dir, f'expr_{i:02d}.png'), 'wb').write(buf.getvalue())
        lay = np.asarray(Image.open(io.BytesIO(buf.getvalue())).convert('RGBA'))
        base = np.asarray(Image.open(io.BytesIO(base_b)).convert('RGBA'))
        Image.fromarray(composite(base, lay), 'RGBA').save(os.path.join(out, name), optimize=True)
    print(f'wrote {mode} expression proposal to {out} (+ _layers) (blink {BLINK}, smile {SMILE}; lash rgb {LASH_RGB.round(1).tolist()}, smile rgb {MOUTH_RGB.round(1).tolist()})')
