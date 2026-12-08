#!/usr/bin/env python3
"""Cracked stripy/dotty variants with exactly the spotty cracked treatment (review-only).

Runs the UNCHANGED spotty generator art/review/qa/dinoEggCracked/make_egg_cracked.py (a1c23b2) with only its
geometry constants mapped onto each egg's own silhouette: an affine map from the spotty egg's visible box
(x 24..615, y 29..795) to the target egg's box. Mapped: crack height, zigzag teeth (x and depth), hinge, opening
depth, hairline-crack paths and the cap's top margin (egg top - 1, as for spotty). Unchanged: tilt (-14 deg), colours,
stroke widths, layering, resampling, export. Mapping spotty onto itself reproduces the existing candidate byte for byte
(checked by verify_egg_cracked_variants.py), so all three share one treatment. Pillow + numpy only.
Usage: python3 make_egg_cracked_variants.py <repo> <egg: stripy|dotty|spotty> <out.png>"""
import os
import re
import sys

import numpy as np
from PIL import Image

repo, egg, out = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
D = os.path.join(repo, 'art/review/flagships/dinoNursery')
GEN = os.path.join(repo, 'art/review/qa/dinoEggCracked/make_egg_cracked.py')
SPOT_BOX = (24, 29, 615, 795)                                     # spotty visible box (inclusive), the reference

def box(path):
    a = np.asarray(Image.open(path).convert('RGBA'))[..., 3]; ys, xs = np.nonzero(a > 0)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())

def constants(b):
    """Spotty constants mapped onto box b (returns Python source for the generator's constant block)."""
    sx = (b[2] - b[0]) / (SPOT_BOX[2] - SPOT_BOX[0]); sy = (b[3] - b[1]) / (SPOT_BOX[3] - SPOT_BOX[1])
    X = lambda x: b[0] + (x - SPOT_BOX[0]) * sx
    ident = b == SPOT_BOX
    f = (lambda v: repr(v)) if not ident else (lambda v: repr(int(round(v))) if float(v).is_integer() else repr(v))
    y0 = 322 if ident else int(round(b[1] + (322 - SPOT_BOX[1]) * sy))
    teeth = [(0, 0), (58, -16), (118, 14), (180, -18), (246, 16), (312, -14), (376, 18), (440, -16), (504, 14), (566, -14), (640, 0)]
    if not ident: teeth = [(x if x in (0, 640) else round(X(x), 2), round(d * sy, 2)) for x, d in teeth]
    hinge = 586.0 if ident else round(X(586.0), 2)
    top = 28 if ident else b[1] - 1
    opn = 60 if ident else int(round(60 * sy))
    cracks = [[(118, 14), (112, 40), (120, 62)], [(246, 16), (254, 46), (247, 72)], [(504, 14), (497, 40)]]
    cr = '[' + ', '.join('[' + ', '.join(f'({x if ident else round(X(x), 2)}, Y0 + {d if ident else round(d * sy, 2)})' for x, d in c) + ']' for c in cracks) + ']'
    return dict(Y0=y0, TEETH=teeth, HINGE=hinge, TOP=top, OPEN=opn, CRACKS=cr, sx=sx, sy=sy)

src = os.path.join(D, f'dino_egg_{egg}.png'); b = box(src); c = constants(b)
code = open(GEN, encoding='utf-8').read()
subs = [(r'^Y0 = 322 ', f"Y0 = {c['Y0']} "),
        (r'^TEETH = \[.*\]$', f"TEETH = {c['TEETH']!r}"),
        (r'^THETA, HINGE, TOP = -14\.0, \(586\.0, Y0\), 28 ', f"THETA, HINGE, TOP = -14.0, ({c['HINGE']!r}, Y0), {c['TOP']} "),
        (r'^OPEN = 60 ', f"OPEN = {c['OPEN']} ")]
for pat, rep in subs:
    code, n = re.subn(pat, rep, code, count=1, flags=re.M); assert n == 1, pat
code, n = re.subn(r'^cracks = \[\[\(118, Y0 \+ 14\).*?\n          \[\(504, Y0 \+ 14\), \(497, Y0 \+ 40\)\]\]$', f"cracks = {c['CRACKS']}", code, count=1, flags=re.M | re.S); assert n == 1
sys.argv = [GEN, src, out]
print(f"{egg}: box {b}, scale x {c['sx']:.4f} y {c['sy']:.4f}, crack y {c['Y0']}, hinge x {c['HINGE']}, cap top {c['TOP']}, opening {c['OPEN']}")
exec(compile(code, f'make_egg_cracked.py[{egg}]', 'exec'), {'__name__': '__main__', '__file__': GEN})
