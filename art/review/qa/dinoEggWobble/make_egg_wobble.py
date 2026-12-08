#!/usr/bin/env python3
"""dino_egg_wobble_00..05 for each Dinosaur Nursery egg (spotty, stripy, dotty): review-only candidates.

Source: the three repaired candidate stills on chatgpt/dino-eggs-tier1 @ a225b62 (read with `git show`, never changed):
  art/review/flagships/dinoNursery/dino_egg_{spotty,stripy,dotty}.png   640x820 RGBA, bottom-centre, 24 px margin.
Each clip is 6 frames on the same 640x820 canvas. Frame 00 is the still's exact bytes; frames 01-05 are a
deterministic, bottom-anchored mesh warp of that still (nothing is redrawn). Gentle, toddler-safe anticipation and
wobble (0.5 s at 12 fps), ending close to rest so the loop / restore has no jump:
  00 rest -> 01 anticipation squash -> 02 rock right -> 03 rock left -> 04 small rock right -> 05 settle -> (00)
The rock is a sideways bend of the upper shell, weighted to zero at and below the egg's widest row (spotty and dotty
touch the 24 px side margins there). Its amplitude is computed per egg from the room each row has to the 24 px margins,
and the bend also fades to zero in any row with less than 2-6 px of room, so no frame can breach the margin; the squash
never widens the egg and never grows taller than the still.
Exact base (revision for chatgpt/dino-egg-wobble-exact-anchor-qa @ 20cafd3): frames 01-05 keep frame 00's bottom row,
contact span and contact pixels exactly. Columns are sampled at exact pixel centres (no horizontal resampling where the
shell does not bend, so the margin-touching rows stay exact and no inset is needed); the squash is about the bottom;
the lowest CONTACT rows are the still's own pixels, cross-faded into the warp over BLEND rows above them (the squash
moves those rows by under 1 px). The earlier 2 px inset (which lifted the base to row 793/794) is removed.
Maths: premultiplied float RGBA, cubic spline sampling at exact column centres and 2x vertical supersampling (box
downsample); translucent edge samples (alpha < 153) take their colour from linear sampling so cubic overshoot cannot
darken the rim; straight (un-premultiplied) RGB export, alpha <= 1 set fully clear. numpy/scipy/Pillow only; identical
bytes every run.

Output (distinct, labelled subfolders so the CSV's shared clip name cannot collide):
  <out>/<egg>/dino_egg_wobble_00..05.png
Usage: python3 make_egg_wobble.py <repo> <out>"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

SRC_COMMIT = 'a225b62'
EGGS = ['spotty', 'stripy', 'dotty']
W, H, M, SS = 640, 820, 24, 2
TARGET = 30.0                          # design rock at the crown, px (about 4 degrees); capped per egg by the margins
# per frame: y scale about the bottom (squash), rock as a fraction of the egg's amplitude (+ = right)
FRAMES = [(1.000, 0.0), (0.950, 0.0), (0.985, 1.0), (1.000, -1.0), (0.990, 0.5), (0.995, -0.2)]
CONTACT, BLEND = 10, 14                # bottom rows kept as the still's own pixels; cross-fade rows above them
EDGE_ALPHA = 153                       # samples below this alpha (edges) take linearly sampled colour
ROOM_FADE = (2.0, 6.0)                 # px of room to the margin over which the bend fades in (0 below 2 px)
NOISE_FLOOR = 1                        # alpha <= 1 (the cubic spline's faint ringing tail) is set fully clear in frames
                                       # 01-05, everywhere; invisible, far below the checker's 'clear' level (alpha <= 8)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def still_bytes(repo, egg):
    return subprocess.check_output(['git', '-C', repo, 'show', f'{SRC_COMMIT}:art/review/flagships/dinoNursery/dino_egg_{egg}.png'])


def plan(a):
    """Bottom row, height, widest row (as k) and the largest rock amplitude that keeps every row inside the margins."""
    al = a[..., 3] > 8
    ys, xs = np.nonzero(al); t, b = ys.min(), ys.max() + 1
    widths = al.sum(axis=1)
    widest = int(np.argmax(widths))                                     # first row of maximum width
    widest = int(np.nonzero(widths == widths.max())[0].min())
    Hc = b - t; kw = (b - widest) / Hc
    amax = np.inf
    for y in range(t, b):
        row = np.nonzero(al[y])[0]
        if not len(row): continue
        k = (b - y) / Hc
        w = smoothstep(kw, 1.0, k) ** 2
        if w <= 1e-6: continue
        room = min(row.min() - M, (W - 1 - M) - row.max())             # px to the 24 px margin on the tighter side
        amax = min(amax, room / w)
    return dict(t=t, b=b, Hc=Hc, kw=kw, amax=float(amax))


def build(repo, egg):
    data = still_bytes(repo, egg)
    src = Image.open(io.BytesIO(data)).convert('RGBA'); assert src.size == (W, H)
    s = np.asarray(src).astype(np.float64)
    P = plan(s)
    A = min(TARGET, 0.9 * P['amax'])
    al = s[..., 3] / 255
    pm = np.dstack([s[..., :3] * al[..., None], al * 255])
    b, Hc, kw = P['b'], P['Hc'], P['kw']
    vis = s[..., 3] > 8
    room = np.full(H, 1e9)
    for y in range(H):
        row = np.nonzero(vis[y])[0]
        if len(row): room[y] = min(row.min() - M, (W - 1 - M) - row.max())
    gate_rows = smoothstep(ROOM_FADE[0], ROOM_FADE[1], room)              # 0 where a row has < 2 px to the margin
    oy, ox = np.mgrid[0:H * SS, 0:W].astype(np.float64)
    oy = (oy + 0.5) / SS; ox = ox + 0.5                                  # exact column centres, 2x rows
    frames = [data]
    for sy, rock in FRAMES[1:]:
        yr = b - (b - oy) / sy                                         # squash toward the bottom (never taller)
        k = (b - yr) / Hc
        w = smoothstep(kw, 1.0, k) ** 2 * gate_rows[np.clip(np.floor(yr).astype(int), 0, H - 1)]
        xr = ox - rock * A * w                                         # bend the upper shell sideways
        ch = [map_coordinates(pm[..., c], [yr - 0.5, xr - 0.5], order=3, mode='constant', cval=0.0) for c in range(4)]
        a = np.clip(ch[3], 0, 255)
        rgb = np.dstack([np.clip(ch[c], 0, a) for c in range(3)])
        # translucent edge samples take their colour from linear sampling (no cubic overshoot -> no dark fringe)
        li = [map_coordinates(pm[..., c], [yr - 0.5, xr - 0.5], order=1, mode='constant', cval=0.0) for c in range(4)]
        lin_col = np.dstack([np.where(li[3] > 1e-6, li[c] / np.maximum(li[3], 1e-6), 0) for c in range(3)]).clip(0, 1)
        soft = ((a > 0) & (a < EDGE_ALPHA))[..., None]
        rgb = np.where(soft, lin_col * a[..., None], rgb)
        sm = np.dstack([rgb, a]).reshape(H, SS, W, 4).mean(axis=1)    # premultiplied, 0..255
        # exact base: the still's own lowest rows, cross-faded into the warp just above them
        yy = np.arange(H)[:, None]
        t = smoothstep(b - CONTACT - BLEND, b - CONTACT, yy + 0.5)[..., None]
        sm = sm * (1 - t) + pm * t
        alpha = sm[..., 3]
        out_rgb = np.where(alpha[..., None] > 1e-3, sm[..., :3] / np.maximum(alpha[..., None], 1e-3) * 255, 0)
        o = np.dstack([out_rgb, alpha]).round().clip(0, 255).astype(np.uint8)
        o[o[..., 3] <= NOISE_FLOOR] = 0                                # cubic ringing tail (alpha 1) -> fully clear, everywhere
        o[b - CONTACT:] = np.asarray(src)[b - CONTACT:]                # contact rows: the still's exact bytes
        buf = io.BytesIO(); Image.fromarray(o, 'RGBA').save(buf, format='PNG', optimize=True)
        frames.append(buf.getvalue())
    return frames, dict(P, amplitude=A)


if __name__ == '__main__':
    repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    for egg in EGGS:
        frames, info = build(repo, egg)
        d = os.path.join(out, egg); os.makedirs(d, exist_ok=True)
        for i, f in enumerate(frames):
            a = np.asarray(Image.open(io.BytesIO(f)).convert('RGBA'))[..., 3]
            assert not (a[:M].any() or a[-M:].any() or a[:, :M].any() or a[:, -M:].any()), f'{egg} frame {i}: margin'
            open(os.path.join(d, f'dino_egg_wobble_{i:02d}.png'), 'wb').write(f)
        print(f"{egg}: dino_egg_wobble_00..05 written; widest row at k={info['kw']:.3f}, margin-limited amplitude "
              f"{info['amax']:.1f} px, used {info['amplitude']:.1f} px")
