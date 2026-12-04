"""Process supplied artwork into app-ready assets, with verification.

usage: python3 art/tools/process_incoming.py <file-or-folder> [...]   (run from the repo root)

Recognised by file name (extension .png/.jpg/.jpeg/.webp; a "-preview"/"_preview" suffix is ignored):
  cover_<gameId>          1024x1024        -> PoopMachine/Art/Covers/cover_<id>.jpg (bytes kept if already JPEG)
  library_learn|fun       1024x1536        -> PoopMachine/Art/Home/library_<w>.jpg
  <name>_bg / *_interior  1024x1536 or 1536x1024 background -> PoopMachine/Art/Scenes/<name>.jpg
  obj_<word>[_blink|_open|_chew]  1024x1024 on flat mint #8ED5A8 -> PoopMachine/Art/Objects/obj_*.png (cut out, trimmed)
  vehicle_<n>             1536x1024 on flat mint, side view facing right ->
                          PoopMachine/Art/Vehicles/vehicle_<n>_body.png, _wheel.png, _paint.png, vehicle_<n>.json
Every input is verified (size, mode, alpha, SHA-256) and logged to art/incoming/LOG.md; the raw file is kept
unchanged in art/incoming/. Mismatched sizes are reported and NOT integrated.
"""
import sys, os, re, json, hashlib, shutil, datetime
import numpy as np, cv2
from PIL import Image

ROOT = os.getcwd()
ART = os.path.join(ROOT, 'PoopMachine', 'Art')
INCOMING = os.path.join(ROOT, 'art', 'incoming')
MINT = np.array([0x8E, 0xD5, 0xA8], np.float32)

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def log(line):
    os.makedirs(INCOMING, exist_ok=True)
    with open(os.path.join(INCOMING, 'LOG.md'), 'a') as f: f.write(line + '\n')
    print(line)

def lab(a): return cv2.cvtColor(a.astype(np.uint8)[None] if a.ndim == 1 else a.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)

def key_out(rgb, key=MINT, hard=10.0, soft=22.0):
    """Edge-connected background removal: only key-coloured pixels CONNECTED TO THE IMAGE BORDER are
    background, so subject colours close to the key (green leaves, a turquoise alligator) are never cut.
    Enclosed pockets are removed only when they are nearly exactly the key colour. Soft alpha only in the
    border band; green spill removed from edge pixels."""
    L = lab(rgb)
    border = np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]])
    K = np.median(border, axis=0)                     # actual backdrop colour (generators drift from the hex)
    d = np.linalg.norm(L - K, axis=2)
    h, w = d.shape
    cand = (d < soft).astype(np.uint8)
    n, lbl = cv2.connectedComponents(cand, connectivity=4)
    edge_ids = set(np.unique(np.concatenate([lbl[0], lbl[-1], lbl[:, 0], lbl[:, -1]]))) - {0}
    bg = np.isin(lbl, list(edge_ids))
    # enclosed pockets of (almost) exact backdrop colour, e.g. the gap between legs
    pockets = (d < hard * 0.8) & ~bg
    n2, l2, st2, _ = cv2.connectedComponentsWithStats(pockets.astype(np.uint8))
    for i in range(1, n2):
        if st2[i, 4] > 0.0008 * h * w: bg |= (l2 == i)
    a = np.ones_like(d, np.float32)
    a[bg] = np.clip((d[bg] - hard) / (soft - hard), 0, 1)
    # keep only the main subject (drop stray specks)
    hardm = (a > 0.5).astype(np.uint8)
    n3, l3, st3, _ = cv2.connectedComponentsWithStats(hardm)
    if n3 > 1:
        big = max(range(1, n3), key=lambda i: st3[i, 4])
        keep = np.isin(l3, [i for i in range(1, n3) if st3[i, 4] >= 0.02 * st3[big, 4]])
        a *= cv2.dilate(keep.astype(np.uint8), np.ones((5, 5), np.uint8))
    a = cv2.GaussianBlur(a, (3, 3), 0)
    bgc = cv2.cvtColor(K.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_LAB2RGB)[0, 0].astype(np.float32)
    al = a[..., None]
    fg = np.where(al > 0.02, (rgb.astype(np.float32) - (1 - al) * bgc) / np.maximum(al, 0.02), 0)
    return np.clip(fg, 0, 255).astype(np.uint8), a

def trim(rgba, pad=4):
    ys, xs = np.where(rgba[..., 3] > 8)
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(rgba.shape[0], ys.max() + 1 + pad), max(0, xs.min() - pad), min(rgba.shape[1], xs.max() + 1 + pad)
    return rgba[y0:y1, x0:x1], (x0, y0)

def save_png(rgba, path, max_side=900):
    im = Image.fromarray(rgba, 'RGBA')
    if max(im.size) > max_side:
        k = max_side / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path, optimize=True)
    return im.size

def expect(im, sizes, name):
    if im.size not in sizes:
        log(f'- ❌ `{name}` is {im.size[0]}×{im.size[1]}; expected ' + ' or '.join(f'{a}×{b}' for a, b in sizes) + ' — NOT integrated'); return False
    return True

def process_object(src, name, im):
    if not expect(im, [(1024, 1024)], name): return
    fg, a = key_out(np.asarray(im.convert('RGB')))
    rgba, _ = trim(np.dstack([fg, (a * 255).astype(np.uint8)]))
    size = save_png(rgba, os.path.join(ART, 'Objects', name + '.png'))
    cover = float((rgba[..., 3] > 128).mean())
    log(f'- ✅ `{name}` → Art/Objects/{name}.png {size[0]}×{size[1]} RGBA (subject fills {cover:.0%} of its trimmed box)')

def process_vehicle(src, name, im):
    if not expect(im, [(1536, 1024)], name): return
    rgb = np.asarray(im.convert('RGB'))
    fg, a = key_out(rgb)
    alpha = (a * 255).astype(np.uint8)
    H, W = alpha.shape
    ys, xs = np.where(alpha > 128); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    ground = int(y1)
    # wheels: Hough circles in the lower half of the car
    gray = cv2.cvtColor(fg, cv2.COLOR_RGB2GRAY); gray[alpha < 128] = 255
    band = gray[(y0 + y1) // 2: ground + 4]
    L = x1 - x0
    circles = cv2.HoughCircles(cv2.medianBlur(band, 5), cv2.HOUGH_GRADIENT, dp=1.2, minDist=L * 0.3,
                               param1=80, param2=30, minRadius=int(L * 0.06), maxRadius=int(L * 0.16))
    wheels = []
    if circles is not None:
        for cx, cy, r in sorted(circles[0], key=lambda c: -c[2])[:4]:
            cy += (y0 + y1) // 2
            if abs((cy + r) - ground) < r * 0.35: wheels.append((float(cx), float(cy), float(r)))
        wheels = sorted(wheels, key=lambda c: c[0])
    if len(wheels) != 2:   # fall back to the spec positions (28% / 74% of the car length, resting on the ground)
        r = L * 0.105
        wheels = [(x0 + L * 0.28, ground - r, r), (x0 + L * 0.74, ground - r, r)]
        log(f'- ⚠️ `{name}`: wheels not detected cleanly; used spec positions')
    rgba = np.dstack([fg, alpha])
    # wheel sprite from the front wheel (circular crop)
    cx, cy, r = wheels[1]; R = int(r * 1.04)
    wheel = rgba[int(cy) - R:int(cy) + R, int(cx) - R:int(cx) + R].copy()
    yy, xx = np.mgrid[:wheel.shape[0], :wheel.shape[1]]
    disc = (((xx - R) ** 2 + (yy - R) ** 2) <= R * R).astype(np.float32)
    wheel[..., 3] = (wheel[..., 3] * cv2.GaussianBlur(disc, (5, 5), 0)).astype(np.uint8)
    # body: wheel discs replaced by a soft dark wheel-well (the spinning wheel sprite sits on top)
    body = rgba.copy()
    for (wx, wy, wr) in wheels:
        cv2.circle(body, (int(wx), int(wy)), int(wr * 1.02), (92, 74, 106, 255), -1, lineType=cv2.LINE_AA)
    # paint layer: light, low-saturation body pixels (not windows/lights), as shading only
    hsv = cv2.cvtColor(fg, cv2.COLOR_RGB2HSV).astype(np.float32)
    paint = ((hsv[..., 1] < 0.16 * 255) & (hsv[..., 2] > 0.70 * 255) & (alpha > 200)).astype(np.uint8)
    for (wx, wy, wr) in wheels: cv2.circle(paint, (int(wx), int(wy)), int(wr * 1.1), 0, -1)
    paint = cv2.morphologyEx(paint, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    lum = cv2.cvtColor(fg, cv2.COLOR_RGB2GRAY).astype(np.float32)
    lum = np.clip(lum / max(1, np.percentile(lum[paint > 0], 98) if paint.any() else 255) * 255, 0, 255).astype(np.uint8)
    paint_rgba = np.dstack([lum, lum, lum, (cv2.GaussianBlur(paint.astype(np.float32), (3, 3), 0) * 255).astype(np.uint8)])
    # trim all body-space layers with the same box so they stay registered
    bx0, by0, bx1, by1 = max(0, x0 - 4), max(0, y0 - 4), min(W, x1 + 5), min(H, y1 + 5)
    body_t, paint_t = body[by0:by1, bx0:bx1], paint_rgba[by0:by1, bx0:bx1]
    out = os.path.join(ART, 'Vehicles'); os.makedirs(out, exist_ok=True)
    Image.fromarray(body_t, 'RGBA').save(os.path.join(out, name + '_body.png'), optimize=True)
    Image.fromarray(paint_t, 'RGBA').save(os.path.join(out, name + '_paint.png'), optimize=True)
    Image.fromarray(wheel, 'RGBA').save(os.path.join(out, name + '_wheel.png'), optimize=True)
    meta = {'size': [int(bx1 - bx0), int(by1 - by0)], 'ground_y': int(ground - by0),
            'wheels': [{'x': round(wx - bx0, 1), 'y': round(wy - by0, 1), 'r': round(wr, 1)} for wx, wy, wr in wheels],
            'paint_fraction': round(float(paint.mean()), 3)}
    json.dump(meta, open(os.path.join(out, name + '.json'), 'w'), indent=1)
    log(f'- ✅ `{name}` → Vehicles/{name}_body.png {meta["size"][0]}×{meta["size"][1]}, _wheel.png {wheel.shape[1]}×{wheel.shape[0]}, '
        f'_paint.png (paintable {meta["paint_fraction"]:.0%}), {name}.json wheels at ' + ', '.join(f'({w["x"]:.0f},{w["y"]:.0f}) r{w["r"]:.0f}' for w in meta['wheels']))

def process_jpg(src, name, im, folder, sizes):
    if not expect(im, sizes, name): return
    dst = os.path.join(ART, folder, name + '.jpg'); os.makedirs(os.path.dirname(dst), exist_ok=True)
    if im.format == 'JPEG': shutil.copy(src, dst)
    else: im.convert('RGB').save(dst, quality=90, optimize=True)
    log(f'- ✅ `{name}` → Art/{folder}/{name}.jpg {im.size[0]}×{im.size[1]}')

def handle(src):
    base = os.path.splitext(os.path.basename(src))[0]
    name = re.sub(r'[-_ ]preview$', '', base).replace('-', '_')
    im = Image.open(src); im.load()
    alpha = 'RGBA' in im.mode or 'A' in im.getbands()
    log(f'\n**{os.path.basename(src)}** ({datetime.date.today()}): {im.format} {im.size[0]}×{im.size[1]} {im.mode}'
        f'{" with alpha" if alpha else " no alpha"}, {os.path.getsize(src):,} bytes, sha256 `{sha(src)}`')
    os.makedirs(INCOMING, exist_ok=True)
    keep = os.path.join(INCOMING, os.path.basename(src))
    if os.path.abspath(keep) != os.path.abspath(src) and not os.path.exists(keep): shutil.copy(src, keep)
    if name.startswith('cover_'): process_jpg(src, name, im, 'Covers', [(1024, 1024)])
    elif name in ('library_learn', 'library_fun'): process_jpg(src, name, im, 'Home', [(1024, 1536)])
    elif name.startswith('obj_'): process_object(src, name, im)
    elif re.fullmatch(r'vehicle_\d+', name): process_vehicle(src, name, im)
    elif name.endswith('_bg') or 'interior' in name: process_jpg(src, name, im, 'Scenes', [(1024, 1536), (1536, 1024)])
    else: log(f'- ⚠️ `{name}`: unrecognised name, kept in art/incoming only')

if __name__ == '__main__':
    for arg in sys.argv[1:]:
        files = [os.path.join(arg, f) for f in sorted(os.listdir(arg))] if os.path.isdir(arg) else [arg]
        for f in files:
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')): handle(f)
