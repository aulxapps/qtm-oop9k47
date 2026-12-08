#!/usr/bin/env python3
"""Exact planted-foot contact for the baby_triceratops_eat_00..07 review sets (review-only post-process).

Reads the existing candidate frames (claude/dino-nursery-candidate-06 @ e0efe07; spec set in
art/review/flagships/dinoNursery, fit set in art/review/proposals/baby_triceratops_eat_fit) and writes repaired copies;
the originals and ../dinoTrikeEat/make_trike_eat.py are only read, never changed.
Method (identical to the verified triceratops happy repair ac487e3 / longneck 1ef6615 / T-rex 88e2513, applied here after the fact so the generator stays
untouched): let `bot` be one past frame 00's lowest visible row (alpha > 8). For every MOVING frame 01-07:
  * rows >= bot - CONTACT are frame 00's own bytes (the planted foot and everything below it);
  * rows in [bot - CONTACT - BLEND, bot - CONTACT) cross-fade from the frame to frame 00 (premultiplied, smoothstep);
  * rows < bot - CONTACT - BLEND (the "correction boundary") are byte-identical to the original frame.
Frame 00 is copied byte for byte. numpy/Pillow only; deterministic.
Usage: python3 repair_contact.py <in_dir> <out_dir>"""
import os
import sys

import numpy as np
from PIL import Image

CONTACT, BLEND = 10, 14


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def boundary(f0):
    bot = int(np.nonzero((f0[..., 3] > 8).any(axis=1))[0].max()) + 1
    return bot, bot - CONTACT - BLEND


def repair(frame, f0):
    bot, top = boundary(f0)
    H = f0.shape[0]
    pm = lambda u: np.dstack([u[..., :3].astype(np.float64) * u[..., 3:4] / 255, u[..., 3].astype(np.float64)])
    tt = smoothstep(top, bot - CONTACT, np.arange(H)[:, None, None] + 0.5)
    mix = pm(frame) * (1 - tt) + pm(f0) * tt
    a = mix[..., 3]
    rgb = np.where(a[..., None] > 1e-3, mix[..., :3] / np.maximum(a[..., None], 1e-3) * 255, 0)
    out = np.dstack([rgb, a]).round().clip(0, 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    out[:top] = frame[:top]                                    # above the correction boundary: original bytes
    out[bot - CONTACT:] = f0[bot - CONTACT:]                   # planted contact rows: frame 00's bytes
    return out


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    name = lambda i: f'baby_triceratops_eat_{i:02d}.png'
    b0 = open(os.path.join(src, name(0)), 'rb').read()
    open(os.path.join(out, name(0)), 'wb').write(b0)               # frame 00: byte copy
    f0 = np.asarray(Image.open(os.path.join(src, name(0))).convert('RGBA'))
    for i in range(1, 8):
        fr = np.asarray(Image.open(os.path.join(src, name(i))).convert('RGBA'))
        assert fr.shape == f0.shape
        Image.fromarray(repair(fr, f0), 'RGBA').save(os.path.join(out, name(i)), optimize=True)
    bot, top = boundary(f0)
    print(f'repaired {src} -> {out}: contact rows >= {bot - CONTACT}, blend {top}..{bot - CONTACT - 1}, rows < {top} untouched')
