"""Cut a character/prop reference sheet into individual transparent sprites.

usage: python3 cut_sheet.py <sheet.png> <sheet_x4.png> <out_dir> <prefix> [min_area_frac]

1. Finds each pose on the plain background (colour distance from the border colour,
   morphology, connected components, small marks like "zZ" merged into their nearest pose).
2. Segments every pose with SAM (box + centre prompts) on the 4x upscaled sheet.
3. Removes background colour fringe (pymatting) and trims.
Writes <prefix>_NN.png in reading order and <prefix>.json with boxes.
"""
import sys, json, os, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import samx

def fill_holes(m, max_frac):
    inv = (1 - m).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(inv)
    out = m.copy(); h, w = m.shape; area = max(1, m.sum())
    for i in range(1, k):
        x, y, ww, hh, ar = st[i]
        if x > 0 and y > 0 and x + ww < w and y + hh < h and ar <= max_frac * area:
            out[lab == i] = 1
    return out

src_path, big_path, out_dir, prefix = sys.argv[1:5]
min_frac = float(sys.argv[5]) if len(sys.argv) > 5 else 0.004
os.makedirs(out_dir, exist_ok=True)
small = np.asarray(Image.open(src_path).convert('RGB')).astype(np.int32)
big = Image.open(big_path).convert('RGB')
S = big.width / small.shape[1]
H, W = small.shape[:2]

border = np.concatenate([small[0], small[-1], small[:, 0], small[:, -1]])
bg = np.median(border, axis=0)
dist = np.sqrt(((small - bg) ** 2).sum(-1))
fg = (dist > 18).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
k, lab, st, cen = cv2.connectedComponentsWithStats(fg)
comps = [(i, st[i]) for i in range(1, k)]
big_comps = [c for c in comps if c[1][4] > min_frac * W * H * 2]
boxes = [[int(s[0]), int(s[1]), int(s[0] + s[2]), int(s[1] + s[3])] for _, s in big_comps]
# reading order: rows by centre y, then x
print('poses found:', len(boxes), boxes)
boxes.sort(key=lambda b: ((b[1] + b[3]) / 2) // (H / 3) * 10000 + b[0])
meta = []
for n, (x0, y0, x1, y1) in enumerate(boxes, 1):
    m = 6
    X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
    crop = big.crop((int(X0 * S), int(Y0 * S), int(X1 * S), int(Y1 * S)))
    cw, ch = crop.size
    sub = fg[y0:y1, x0:x1]
    ys, xs = np.where(sub > 0)
    pts = []
    for fy, fx in [(0.15, 0.5), (0.3, 0.5), (0.45, 0.5), (0.6, 0.5), (0.85, 0.5), (0.4, 0.3), (0.4, 0.7)]:
        # positive points on actual foreground pixels near those fractions
        ty, tx = y0 + (y1 - y0) * fy, x0 + (x1 - x0) * fx
        j = np.argmin((ys + y0 - ty) ** 2 + (xs + x0 - tx) ** 2)
        pts.append((float((xs[j] + x0 - X0) * S), float((ys[j] + y0 - Y0) * S), 1))
    a, iou = samx.segment(crop, (m * S * 0.5, m * S * 0.5, cw - m * S * 0.5, ch - m * S * 0.5), pts)
    # keep only pixels that the colour mask (dilated) also considers foreground: kills floor shadows
    cm = cv2.resize(fg[Y0:Y1, X0:X1].astype(np.float32), (cw, ch), interpolation=cv2.INTER_LINEAR)
    cm = cv2.dilate(cm, np.ones((int(3 * S), int(3 * S)), np.uint8))
    cmb = (cm > 0.5).astype(np.uint8)
    cmb = fill_holes(cmb, 1.0)                 # white fur ≈ cream background: never punch holes
    rows = np.linspace(0, 1, ch)[:, None]
    gate = np.where(rows > 0.82, cmb.astype(np.float32), 1.0)   # colour test only near the feet (floor shadow)
    a = a * gate
    hard = fill_holes((a > 0.5).astype(np.uint8), 0.08)
    a = np.maximum(a, hard.astype(np.float32) * (cv2.erode(hard, np.ones((5, 5), np.uint8)) > 0))
    rgb = np.asarray(crop).astype(np.float64) / 255
    # decontaminate edge colour cheaply: pull semi-transparent pixels toward nearby opaque colour
    solid = (a > 0.9).astype(np.uint8)
    near = cv2.inpaint((rgb * 255).astype(np.uint8), (1 - solid) * (a > 0.02).astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float64) / 255
    w = np.clip((0.9 - a) / 0.9, 0, 1)[..., None]
    fgc = rgb * (1 - w) + near * w
    ys2, xs2 = np.where(a > 0.02)
    ty0, ty1, tx0, tx1 = ys2.min(), ys2.max() + 1, xs2.min(), xs2.max() + 1
    out = np.dstack([np.clip(fgc, 0, 1) * 255, a * 255]).astype(np.uint8)[ty0:ty1, tx0:tx1]
    name = f'{prefix}_{n:02d}'
    Image.fromarray(out, 'RGBA').save(f'{out_dir}/{name}.png', optimize=True)
    meta.append({'name': name, 'box': [X0, Y0, X1, Y1], 'iou': round(iou, 3), 'size': [int(tx1 - tx0), int(ty1 - ty0)]})
    print(name, round(iou, 3), flush=True)
json.dump(meta, open(f'{out_dir}/{prefix}.json', 'w'), indent=1)
