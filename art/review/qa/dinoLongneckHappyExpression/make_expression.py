#!/usr/bin/env python3
"""Happy-expression proposal for the baby_longneck_happy_00..07 review sets (review-only; nothing adopted).

Adds a gentle blink and a tiny smile to the MOVING frames only, as separate, reversible RGBA layers:
  proposal frame i = repaired frame i (claude/dino-longneck-happy-exact-contact @ 1ef6615) + expression layer i
Frame 00 is copied byte for byte; every pixel a layer does not touch stays byte-identical; deleting the layer gives back
the repaired frame. Each layer is authored in the coordinates of the accepted still and then warped with exactly the
clip's own mapping (constants and maths of ../dinoLongneckHappy/make_happy.py), so it moves with the head.
Layer content, all taken from the character itself (nothing imported):
  * eyelids: colour filled in smoothly from the fur ring around each eye (normalised convolution, so the lid takes
    the local shading), plus the fine fur texture of the forehead (still x 520-610, y 30-110; high-pass, mirrored
    tiling, no seams), softly shaded toward the lid edge; upper lid descends and lower lid rises to meet on a gentle closed-eye curve;
    lash line in the brows' own colour (sampled);
  * smile: two tiny upturned curls at the mouth corners in the mouth line's own colour (sampled).
Schedule (12 fps): blink over frames 03-05 (0.55, 1.0, 0.45); smile builds 01-04 and eases out by 07.
Maths: straight-alpha layer authoring, premultiplied 2x cubic warp with box downsample (as make_happy), straight
export, standard 'over' composite. numpy/scipy/Pillow only; deterministic.
Layers go to <out_dir>_layers/expr_01..07.png (a sibling folder).
Usage: python3 make_expression.py <repo> <spec|fit> <out_dir>"""
import importlib.util
import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull
from scipy import ndimage as nd
from scipy.ndimage import map_coordinates

repo, mode, out = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3])
STILL = os.path.join(repo, 'PoopMachine/Art/Objects/obj_baby_longneck.png')
SETS = {'spec': 'art/review/flagships/dinoNursery', 'fit': 'art/review/proposals/baby_longneck_happy_fit'}
spec = importlib.util.spec_from_file_location('mh', os.path.join(repo, 'art/review/qa/dinoLongneckHappy/make_happy.py'))
MH = importlib.util.module_from_spec(spec); spec.loader.exec_module(MH)
BLINK = [0, 0, 0, 0.55, 1.0, 0.45, 0, 0]
SMILE = [0, 0.35, 0.7, 1.0, 1.0, 0.9, 0.6, 0.25]
EYE_BOXES = {'L': (430, 130, 550, 245), 'R': (630, 90, 720, 195)}
FUR_PATCH = (520, 30, 610, 110)        # plain forehead fur, clear of both brows (asserted below)
CLOSE_AT = 0.62                        # closed-eye line at this fraction of the eye height

still = Image.open(STILL).convert('RGBA'); S = np.asarray(still).astype(np.float64)
r, g, b, a = (S[..., i] for i in range(4))
SH, SW = a.shape
ss = lambda e0, e1, x: MH.smoothstep(e0, e1, x)

def eye_mask(box):
    pink = (r - g > 40) & (b > 150)
    eye = (a > 200) & ((r >= b + 8) | ((r + g + b) < 200)) & ~pink
    m = np.zeros_like(eye); x0, y0, x1, y1 = box; m[y0:y1, x0:x1] = eye[y0:y1, x0:x1]
    lab, k = nd.label(m); sizes = nd.sum(m, lab, range(1, k + 1))
    m = nd.binary_opening(nd.binary_fill_holes(lab == (int(np.argmax(sizes)) + 1)), iterations=1)
    ys, xs = np.nonzero(m); pts = np.c_[xs, ys]
    hull = pts[ConvexHull(pts).vertices]                                     # convex hull: highlights and rim included
    hm = Image.new('L', (SW, SH), 0); ImageDraw.Draw(hm).polygon([tuple(map(float, p)) for p in hull], fill=255)
    return np.asarray(hm) > 127

eyes = {k: eye_mask(v) for k, v in EYE_BOXES.items()}
mb = np.zeros_like(a, bool); mb[225:290, 540:700] = True
dark = mb & (r + g + b < 260) & (a > 200); lab, k = nd.label(dark)
mouth = lab == (int(np.argmax(nd.sum(dark, lab, range(1, k + 1)))) + 1)
MOUTH_RGB = S[..., :3][mouth].mean(0)
brow = np.zeros_like(a, bool); brow[85:125, 440:500] = True; brow &= (r + g + b < 330) & (a > 200)
LASH_RGB = S[..., :3][brow].mean(0)
fx0, fy0, fx1, fy1 = FUR_PATCH; fur = S[fy0:fy1, fx0:fx1, :3]
fur_hp = fur - np.dstack([nd.gaussian_filter(fur[..., c], 3) for c in range(3)])       # fine fur texture only
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float64)
def mirror(v, n0, n):
    q = np.mod(v - n0, 2 * n); return np.where(q < n, q, 2 * n - 1 - q).astype(int)
assert (((b > r + 4) & (a > 250) & ((r + g + b) > 330))[fy0:fy1, fx0:fx1]).mean() > 0.995, 'fur patch must be plain fur'
FUR_TEX = fur_hp[mirror(yy, fy0, fy1 - fy0), mirror(xx, fx0, fx1 - fx0)]
furry = (a > 200) & (b > r + 4) & ~((r - g > 40) & (b > 150)) & ((r + g + b) > 330)             # plain lavender fur

def layer_still(e, m):
    """Expression layer in still coordinates, straight RGBA float (0..255)."""
    L = np.zeros((SH, SW, 4))
    if e > 0:
        for key, em in eyes.items():
            D = nd.binary_dilation(em, iterations=4)
            known = furry & ~D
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
            up = top + e * (line - top); lo = bot - e * (bot - line)          # lid edges (meet at `line` when e = 1)
            up = np.nan_to_num(up, nan=-1); lo = np.nan_to_num(lo, nan=SH + 1)
            cov = np.clip(up[None, :] - yy + 0.5, 0, 1) + np.clip(yy - lo[None, :] + 0.5, 0, 1)
            cov = np.clip(cov, 0, 1) * np.clip(nd.gaussian_filter(D.astype(float), 1.2) * 1.6, 0, 1)
            tex = field + FUR_TEX
            dist = np.minimum(np.abs(yy - up[None, :]), np.abs(yy - lo[None, :]))
            shade = 1 - 0.12 * (1 - ss(0, 7, dist))                           # soft shading toward the lid edges
            rgb = np.clip(tex * shade[..., None], 0, 255)
            lash = np.clip(1.9 - np.abs(yy - up[None, :]), 0, 1) * (cov > 0.5) * ss(0.2, 0.7, e) * 0.85
            rgb = rgb * (1 - lash[..., None]) + LASH_RGB * lash[..., None]
            al = np.maximum(cov, lash) * 255
            sel = al > L[..., 3]
            L[sel, :3] = rgb[sel]; L[sel, 3] = al[sel]
    if m > 0:
        ys, xs = np.nonzero(mouth)
        for side in (-1, 1):
            cx = xs.min() if side < 0 else xs.max(); cy = ys[xs == cx].mean()
            t = np.linspace(0, 1, 40)
            px = cx + side * (2 + 7 * t) * m; py = cy - (1.5 + 7 * t ** 1.4) * m       # tiny upturned curl
            wid = 3.4 - 1.8 * t
            cov = np.zeros((SH, SW))
            for x_, y_, w_ in zip(px, py, wid):
                d = np.hypot(xx - x_, yy - y_); cov = np.maximum(cov, np.clip(w_ / 2 - d + 0.5, 0, 1))
            cov *= 0.9 * ss(0, 0.3, m)
            sel = cov * 255 > L[..., 3]
            L[sel, :3] = MOUTH_RGB; L[sel, 3] = (cov * 255)[sel]
    return L

def maps(i):
    """Output -> still coordinate maps for frame i, exactly as make_happy.build (2x supersampled)."""
    ys, xs = np.nonzero(a > 8); l, t, rr, bb = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    scx = (l + rr) / 2
    if mode == 'spec':
        W, H, M = 760, 900, 24
        s0 = min((W - 2 * M - 4) / (rr - l), (H - 2 * M - 4) / (bb - t)); cx, feet = W / 2, H - M - 2
    else:
        W, H = SW, SH; s0, cx, feet = 1.0, scx, bb
    Hc = (bb - t) * s0
    oy, ox = np.mgrid[0:H * MH.SS, 0:W * MH.SS].astype(np.float64)
    oy = (oy + 0.5) / MH.SS; ox = (ox + 0.5) / MH.SS
    sx, sy, A, B = MH.FRAMES[i]
    k = (feet - oy) / Hc; w = MH.smoothstep(0.45, 1.0, k) ** 2
    yr = feet - (feet - oy) / sy - B * w
    sx_k = 1 + (sx - 1) * MH.smoothstep(0.0, MH.FEET_X, k) if i else sx
    xr = cx + (ox - cx - A * w) / sx_k
    return (yr - feet) / s0 + bb - 0.5, (xr - cx) / s0 + scx - 0.5, W, H

def warp(img_straight, i):
    """Warp a straight RGBA float image (still coordinates) into frame i -> straight uint8, as make_happy does."""
    sy_, sx_, W, H = maps(i)
    al = img_straight[..., 3] / 255
    pm = np.dstack([img_straight[..., :3] * al[..., None], al * 255])
    ch = [map_coordinates(pm[..., c], [sy_, sx_], order=3, mode='constant', cval=0.0) for c in range(4)]
    aa = np.clip(ch[3], 0, 255); rgb = np.dstack([np.clip(ch[c], 0, aa) for c in range(3)])
    sm = np.dstack([rgb, aa]).reshape(H, MH.SS, W, MH.SS, 4).mean(axis=(1, 3)); alpha = sm[..., 3]
    o = np.dstack([np.where(alpha[..., None] > 1e-3, sm[..., :3] / np.maximum(alpha[..., None], 1e-3) * 255, 0), alpha]).round().clip(0, 255).astype(np.uint8)
    o[o[..., 3] == 0, :3] = 0
    return o

def composite(base_u8, layer_u8):
    """layer over base (straight uint8 in, straight uint8 out); untouched pixels keep the base bytes."""
    bf = base_u8.astype(np.float64); lf = layer_u8.astype(np.float64)
    la = lf[..., 3:4] / 255; ba = bf[..., 3:4] / 255
    oa = la + ba * (1 - la)
    orgb = (lf[..., :3] * la + bf[..., :3] * ba * (1 - la)) / np.maximum(oa, 1e-6)
    o = np.dstack([orgb, oa[..., 0] * 255]).round().clip(0, 255).astype(np.uint8)
    keep = layer_u8[..., 3] == 0; o[keep] = base_u8[keep]
    return o

if __name__ == '__main__':
    d = os.path.join(repo, SETS[mode]); lay_dir = out.rstrip('/') + '_layers'                # sibling folder (the checker reads frame folders flat)
    os.makedirs(out, exist_ok=True); os.makedirs(lay_dir, exist_ok=True)
    for i in range(8):
        name = f'baby_longneck_happy_{i:02d}.png'; base_b = open(os.path.join(d, name), 'rb').read()
        if i == 0:
            open(os.path.join(out, name), 'wb').write(base_b); continue             # frame 00: byte copy
        lay = warp(layer_still(BLINK[i], SMILE[i]), i)
        buf = io.BytesIO(); Image.fromarray(lay, 'RGBA').save(buf, format='PNG', optimize=True)
        open(os.path.join(lay_dir, f'expr_{i:02d}.png'), 'wb').write(buf.getvalue())
        lay = np.asarray(Image.open(io.BytesIO(buf.getvalue())).convert('RGBA'))      # composite from the saved layer
        base = np.asarray(Image.open(io.BytesIO(base_b)).convert('RGBA'))
        Image.fromarray(composite(base, lay), 'RGBA').save(os.path.join(out, name), optimize=True)
    print(f'wrote {mode} expression proposal to {out} (blink {BLINK}, smile {SMILE})')
