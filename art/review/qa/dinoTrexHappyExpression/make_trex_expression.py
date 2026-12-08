#!/usr/bin/env python3
"""Happy-expression proposal for the baby_trex_happy_00..07 review sets (review-only; nothing adopted).

Same design as the longneck proposal (claude/dino-longneck-happy-expression @ df24787): a gentle blink and a tiny smile
in the MOVING frames only, as separate, reversible face-only RGBA layers:
  proposal frame i = repaired frame i (claude/dino-trex-happy-exact-contact @ 88e2513) + expression layer i
Frame 00 is copied byte for byte; pixels a layer does not touch stay byte-identical; deleting the layer gives back the
repaired frame. Layers are authored in the accepted still's coordinates and warped with exactly the clip's own mapping
(constants and maths of ../dinoTrexHappy/make_trex_happy.py, including the exact-contact revision), so they move with
the head. The repaired frames and their generator are only read.
Layer content, all from the character itself (nothing imported):
  * eyelids over each eye (eye = its whites plus the dark iris/pupil/rim, convex hull, so highlights are covered):
    colour filled in smoothly from the orange fur around the eye (multi-scale normalised convolution; the blush and
    dark markings are excluded), plus the fine fur texture of the snout top (still x 270-350, y 150-195; asserted
    plain fur; high-pass, mirrored tiling), softly shaded toward the lid edge and with a soft socket shadow at its
    outer boundary; the upper lid descends and the lower lid
    rises to meet on a gentle closed-eye curve; the lid edge line uses the eye rim's own dark colour (sampled);
  * smile: tiny upturned curls at the two dimpled mouth corners (measured on the still: (143, 297) and (466, 286)) in
    the corners' own dark colour (sampled).
Schedule (12 fps): blink over frames 03-05 (0.55, 1.0, 0.45); smile builds over 01-04 and eases out by 07.
Maths: straight-alpha layer authoring, premultiplied 2x cubic warp with box downsample (as the clip), straight export,
standard 'over' composite. numpy/scipy/Pillow only; deterministic.
Layers go to <out_dir>_layers/expr_01..07.png (a sibling folder: the checker reads frame folders flat).
Usage: python3 make_trex_expression.py <repo> <spec|fit> <out_dir>"""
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
STILL = os.path.join(repo, 'PoopMachine/Art/Objects/obj_baby_trex.png')
SETS = {'spec': 'art/review/flagships/dinoNursery', 'fit': 'art/review/proposals/baby_trex_happy_fit'}
spec = importlib.util.spec_from_file_location('mt', os.path.join(repo, 'art/review/qa/dinoTrexHappy/make_trex_happy.py'))
MT = importlib.util.module_from_spec(spec); spec.loader.exec_module(MT)
BLINK = [0, 0, 0, 0.55, 1.0, 0.45, 0, 0]
SMILE = [0, 0.35, 0.7, 1.0, 1.0, 0.9, 0.6, 0.25]
EYE_BOXES = {'L': (85, 105, 215, 240), 'R': (385, 100, 500, 235)}
FUR_PATCH = (270, 150, 350, 195)
MOUTH_CORNERS = ((143.0, 297.0, -1), (466.0, 286.0, 1))   # (x, y, outward direction) measured on the still
CLOSE_AT = 0.62
SOCKET = 0.10                          # depth of the soft socket shadow at the lid's outer boundary

still = Image.open(STILL).convert('RGBA'); S = np.asarray(still).astype(np.float64)
r, g, b, a = (S[..., i] for i in range(4)); mx, mn = S[..., :3].max(-1), S[..., :3].min(-1)
SH, SW = a.shape
ss = lambda e0, e1, x: MT.smoothstep(e0, e1, x)
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float64)

def eye_mask(box):
    eye = (a > 200) & ((mn > 170) | (mx < 185))               # whites, or the dark iris / pupil / rim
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
for x_, y_, _ in MOUTH_CORNERS: corner_px |= (np.hypot(xx - x_, yy - y_) < 6) & (S[..., :3].sum(-1) < 400) & (a > 200)
MOUTH_RGB = S[..., :3][corner_px].mean(0)                                        # the dimples' own dark colour
orange = (a > 250) & (r > 200) & (g > 80) & (g < 175) & (b < 120) & ((r - g) > 60)   # plain orange fur (no blush/markings)
fx0, fy0, fx1, fy1 = FUR_PATCH
_pr = (slice(fy0, fy1), slice(fx0, fx1))      # plain fur: opaque, nothing dark, orange hue (pale fur tips included)
assert (a[_pr] == 255).all() and (S[_pr][..., :3].sum(-1) >= 320).all() and ((r > g) & (g > b) & (r - b >= 90))[_pr].all(), 'fur patch must be plain fur'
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
            D = nd.binary_dilation(em, iterations=4)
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
    """Output -> still coordinate maps for frame i, exactly as make_trex_happy.build (2x supersampled)."""
    ys, xs = np.nonzero(a > 8); l, t, rr, bb = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    scx = (l + rr) / 2
    if mode == 'spec':
        W, H, M = 760, 900, 24
        s0 = min((W - 2 * M - 4) / (rr - l), (H - 2 * M - 4) / (bb - t)); cx, feet = W / 2, H - M - 2
    else:
        W, H = SW, SH; s0, cx, feet = 1.0, scx, bb
    Hc = (bb - t) * s0
    tx, ty = cx + (MT.TAIL[0] - scx) * s0, feet - (bb - MT.TAIL[1]) * s0
    sgx, sgy = MT.TAIL[2] * s0, MT.TAIL[3] * s0
    oy, ox = np.mgrid[0:H * MT.SS, 0:W * MT.SS].astype(np.float64)
    oy = (oy + 0.5) / MT.SS; ox = (ox + 0.5) / MT.SS
    sy, B, Dd = MT.FRAMES[i]
    k = (feet - oy) / Hc
    head = MT.smoothstep(0.45, 0.62, k)
    yr = feet - (feet - oy) / sy - B * head
    tail = np.exp(-(((ox - tx) / sgx) ** 2 + ((yr - ty) / sgy) ** 2) / 2)
    if i:
        tail = tail * MT.smoothstep(0.0, MT.FEET_TAIL, k)
    xr = ox - Dd * tail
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
        name = f'baby_trex_happy_{i:02d}.png'; base_b = open(os.path.join(d, name), 'rb').read()
        if i == 0:
            open(os.path.join(out, name), 'wb').write(base_b); continue
        lay = warp(layer_still(BLINK[i], SMILE[i]), i)
        buf = io.BytesIO(); Image.fromarray(lay, 'RGBA').save(buf, format='PNG', optimize=True)
        open(os.path.join(lay_dir, f'expr_{i:02d}.png'), 'wb').write(buf.getvalue())
        lay = np.asarray(Image.open(io.BytesIO(buf.getvalue())).convert('RGBA'))
        base = np.asarray(Image.open(io.BytesIO(base_b)).convert('RGBA'))
        Image.fromarray(composite(base, lay), 'RGBA').save(os.path.join(out, name), optimize=True)
    print(f'wrote {mode} expression proposal to {out} (+ _layers) (blink {BLINK}, smile {SMILE}; lash rgb {LASH_RGB.round(1).tolist()}, smile rgb {MOUTH_RGB.round(1).tolist()})')
