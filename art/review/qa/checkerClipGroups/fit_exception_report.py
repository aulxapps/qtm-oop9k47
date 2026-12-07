#!/usr/bin/env python3
"""Review-only report: exactly how the Dinosaur Nursery FIT proposal (baby_longneck_happy on the accepted still's own
764x900 / 4 px canvas) departs from the flagship rules. It does NOT change or relax the checker: the default checker
still fails these frames, and this script only explains the exception for the owner.

Per frame it prints (1) the default checker's own verdict (scripts/check_flagship_candidates.run, strict rules),
(2) the measured canvas, clear margins on each side and anchor, against both the CSV rule (760x900, 24 px) and the
accepted still obj_baby_longneck.png, and (3) whether frame 00 is byte-identical to that still.
Usage: python3 fit_exception_report.py <fit_dir> [<strict_dir>]"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import check_flagship_candidates as C  # noqa: E402

fit = sys.argv[1]; strict = sys.argv[2] if len(sys.argv) > 2 else None
still = os.path.join(ROOT, 'PoopMachine/Art/Objects/obj_baby_longneck.png')


def margins(p):
    im = Image.open(p); a = np.asarray(im.convert('RGBA'))[..., 3] > C.ALPHA_CLEAR
    ys, xs = np.nonzero(a); W, H = im.size
    return im.size, (int(xs.min()), int(ys.min()), int(W - 1 - xs.max()), int(H - 1 - ys.max()))


for label, d in (('strict (CSV canvas)', strict), ('fit proposal (still canvas)', fit)):
    if not d: continue
    r = C.run(d, 'dinoNursery')
    print(f"default checker on the {label}: {r['supplied']} supplied, {len(r['ok'])} pass, {len(r['fails'])} fail")
    for f in r['fails']: print('   FAIL', f)
print()
size, m = margins(still)
print(f'accepted still obj_baby_longneck.png: {size[0]}x{size[1]}, clear margin left/top/right/bottom {m}')
for k in range(8):
    p = os.path.join(fit, f'baby_longneck_happy_{k:02d}.png')
    size, m = margins(p)
    print(f'fit frame {k:02d}: {size[0]}x{size[1]} (CSV 760x900: {"same" if size == (760, 900) else "DIFFERENT"}; still: '
          f'{"same" if size == Image.open(still).size else "different"}); margin l/t/r/b {m} (CSV needs >= 24 on every side: '
          f'{"yes" if min(m) >= 24 else "NO"}); bottom-centre feet {m[3]} px above the edge (CSV {C.MARGIN}+-{C.ANCHOR_TOL})')
same0 = open(os.path.join(fit, 'baby_longneck_happy_00.png'), 'rb').read() == open(still, 'rb').read()
print(f'fit frame 00 byte-identical to the accepted still: {same0}')
print('Exception, stated plainly: the fit frames are on the still\'s 764x900 canvas with a 4 px margin, so the default checker '
      'rejects every one on size (and would on margin). They are a review-only alternative that removes the 6.3 % size jump; '
      'the checker, the 24 px rule, the CSV and the stills are unchanged.')
