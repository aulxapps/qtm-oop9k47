#!/usr/bin/env python3
"""Original village_door_open_00..05.png candidates for OOPSY Alphabet Village (review only; deterministic).

Built from the bundled production still PoopMachine/Art/Sprites/village_door.png @ 49326ac (718x855, sha256 below),
so the clip keeps exactly its canvas, hinge, ground line, scale and silhouette:
  * frame 00 is a byte copy of village_door.png (closed);
  * frames 01..05 swing the purple door leaf INWARD on its left hinge (12, 30, 50, 66, 78 degrees, ease-out): an exact
    perspective warp of the still's own leaf pixels (no repainting), slightly cooler as it turns from the key light,
    (its free edge faces into the room, so no edge face is visible); behind it the doorway shows the owner-approved
    room art PoopMachine/Art/Scenes/village_interior.jpg, aspect-filled with its floor on the threshold, gently blurred
    and lightened (a lit room, nothing dark);
  * every pixel outside the leaf/doorway mask (teal frame, hinges, feet, all transparent pixels and the whole alpha
    channel) is copied unchanged from the still in every frame.
Spec (art/handoff/flagship_assets.csv, alphabetVillage): PoopMachine/Art/Sprites/village_door_open_00..05.png,
718x855 (same as village_door), sRGB transparent PNG (RGBA), same canvas/anchor as village_door.png, 6 f, "doors swing
open". Names follow the production loader WonderKit.frames(): "<clip>_%02d" (village_door_open_00 .. _05).
No image service, photo or third-party artwork; numpy/scipy/Pillow only (existing dependencies).
Usage: python3 make_village_door_open.py <repo> <out_dir>"""
import hashlib
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_fill_holes, binary_opening, gaussian_filter, label, map_coordinates

BASE = '49326ac4a5487c8433b36b064008bad874e7e2ce'; STILL = 'PoopMachine/Art/Sprites/village_door.png'
ROOM = 'PoopMachine/Art/Scenes/village_interior.jpg'      # owner-approved (art/approved_baseline.json)
ANGLES = [0, 12, 30, 50, 66, 78]                  # degrees, frame 00..05 (00 = closed still)
FOCAL = 1500.0                                    # px: gentle perspective for a toy-scale door
EYE_Y = 470.0                                     # px: eye level for the vertical perspective


def hue_sat(rgb):
    mx = rgb.max(2); mn = rgb.min(2); d = mx - mn + 1e-9; r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, d / (mx + 1e-9)


def leaf_mask(im):
    """Opaque, non-teal region connected to the door centre, holes filled (window, knob, grain included)."""
    rgb = im[..., :3]; a = im[..., 3]; h, s = hue_sat(rgb)
    teal = (h > 150) & (h < 205) & (s > 0.28)
    cand = (a >= 0.999) & ~teal
    cand = binary_opening(cand, iterations=1)
    lab, _ = label(cand); m = lab == lab[500, 360]
    return binary_fill_holes(m) & (a >= 0.999)


def interior(m, room):
    """The owner-approved room art (village_interior.jpg) seen through the doorway: aspect-fill to the doorway's box
    with its floor on the threshold, a gentle depth-of-field blur, 22 % toward warm cream (lit room, nothing dark),
    and soft ambient shade near the jambs."""
    H, W = m.shape; ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    bw, bh = x1 - x0, y1 - y0; k = max(bw / room.width, bh / room.height)
    rs = room.resize((round(room.width * k), round(room.height * k)), Image.LANCZOS)
    left = (rs.width - bw) // 2; crop = rs.crop((left, rs.height - bh, left + bw, rs.height))   # floor kept at the bottom
    view = np.zeros((H, W, 3)); view[y0:y1, x0:x1] = np.asarray(crop.convert('RGB')).astype(float) / 255
    view = np.stack([gaussian_filter(view[..., c], 2.2) for c in range(3)], -1)
    view = view * 0.78 + np.array([1.0, 0.96, 0.90]) * 0.22
    edge = gaussian_filter(m.astype(float), 12)
    occl = (1 - edge).clip(0, 1)[..., None] * np.array([0.16, 0.17, 0.14])
    return (view - occl).clip(0, 1)


def swing(im, m, deg):
    H, W = m.shape; th = np.radians(deg); c, s = np.cos(th), np.sin(th)
    ys, xs = np.nonzero(m); xh = float(np.percentile(xs, 0.5)); xr = float(xs.max())
    prem = np.dstack([im[..., :3] * m[..., None], m.astype(float)])  # leaf only, premultiplied
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    u = xx - xh                                                     # output offset from the hinge
    den = FOCAL * c - u * s
    dsrc = np.where(den > 1, u * FOCAL / np.maximum(den, 1), 1e9)   # leaf-local x before the turn
    zk = (FOCAL + dsrc * s) / FOCAL                                 # depth factor of that leaf column
    sx = xh + dsrc; sy = EYE_Y + (yy - EYE_Y) * zk
    out = np.stack([map_coordinates(prem[..., k], [sy, sx], order=1, mode='constant', cval=0) for k in range(4)], -1)
    out[(dsrc < 0) | (dsrc > xr - xh + 2)] = 0
    shade = 1 - 0.20 * s                                            # turning away from the key light (stays pastel)
    tint = np.array([0.96, 0.95, 1.0])
    out[..., :3] *= shade * tint
    return out


RING = 4                                          # px: teal/purple anti-aliased boundary pixels just outside the leaf


def ring_unmix(im, m):
    """(ring mask, leaf share t) of the frame's anti-aliased boundary: each ring pixel ~ t*leaf purple + (1-t)*teal."""
    h, s_ = hue_sat(im[..., :3])
    teal_c = np.median(im[(h > 150) & (h < 205) & (s_ > 0.28) & (im[..., 3] >= 0.999)][:, :3], 0)
    leaf_c = np.median(im[m][:, :3], 0)
    ring = binary_dilation(m, iterations=RING) & ~m & (im[..., 3] >= 0.999)
    d = leaf_c - teal_c
    t = (((im[..., :3] - teal_c) @ d) / (d @ d)).clip(0, 1) * ring
    return ring, t, leaf_c


def build(repo, out):
    raw = subprocess.check_output(['git', '-C', repo, 'show', f'{BASE}:{STILL}'])
    os.makedirs(out, exist_ok=True)
    src = Image.open(__import__('io').BytesIO(raw)); assert src.mode == 'RGBA' and src.size == (718, 855)
    im = np.asarray(src).astype(float) / 255; m = leaf_mask(im)
    room_raw = subprocess.check_output(['git', '-C', repo, 'show', f'{BASE}:{ROOM}'])
    back = interior(m, Image.open(__import__('io').BytesIO(room_raw)))
    ring, tmix, leaf_c = ring_unmix(im, m)
    back_ring = interior(binary_dilation(m, iterations=RING + 2), Image.open(__import__('io').BytesIO(room_raw)))
    for i, deg in enumerate(ANGLES):
        p = os.path.join(out, f'village_door_open_{i:02d}.png')
        if i == 0:
            open(p, 'wb').write(raw); continue
        leaf = swing(im, m, deg)
        rgb = back * (1 - leaf[..., 3:4]) + leaf[..., :3]               # leaf (premultiplied) over the doorway
        res = np.asarray(src).copy()
        new = np.round(rgb.clip(0, 1) * 255).astype(np.uint8)
        res[m, :3] = new[m]                                             # the leaf/doorway pixels
        # boundary ring: replace only the leaf-purple share of each anti-aliased pixel by what is now behind it
        behind = back_ring * (1 - leaf[..., 3:4]) + leaf[..., :3]
        fixed = im[..., :3] + tmix[..., None] * (behind - leaf_c)
        rr = ring & (tmix > 0)
        res[rr, :3] = np.round(fixed[rr].clip(0, 1) * 255).astype(np.uint8)
        Image.fromarray(res, 'RGBA').save(p, format='PNG', optimize=False, compress_level=9)
    np.save(os.path.join(out, '.leaf_mask.npy'), m) if os.environ.get('DOOR_KEEP_MASK') else None
    return hashlib.sha256(raw).hexdigest(), int(m.sum())


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__.splitlines()[-1]); sys.exit(2)
    sh, n = build(*sys.argv[1:3]); print(f'village_door.png sha256 {sh}; leaf/doorway mask {n} px; frames 00..05 written')
