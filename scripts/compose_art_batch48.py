#!/usr/bin/env python3
"""Artwork batch 48, CANDIDATES: the twenty First 500 Words shape cards (obj_circle … obj_dot): flat shapes and simple
solids, one bold shape per card in the approved palette (never green, so nothing melts into the mint backdrop),
chunky enough to read at toddler size. Drawn with Pillow/numpy; no generation service, no downloads, no text.
Writes art/review/batch48/<name>.png only.
Usage: python3 scripts/compose_art_batch48.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, new_mask, toy, shape, ell, rr, poly
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import cut
from compose_art_batch12 import GOLD, star_pts
from compose_art_batch26 import heart_pts
OUT = os.path.join(B.ROOT, 'art/review/batch48'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); PINK = (246, 150, 170); CORAL = mix(PAL['coral'], PAL['peach'], 0.3)
K = dict(depth=50, shade=0.28)
def flat(colour, draw):
    def f(): L = layer(); shape(L, colour, draw, **K); return L
    return f
def reg(n, r=360, rot=-90, cx=512, cy=520): return [(cx + r * math.cos(math.radians(rot + i * 360 / n)), cy + r * math.sin(math.radians(rot + i * 360 / n))) for i in range(n)]
def crescent():
    L = layer(); m, d = new_mask(1024, 1024); ell(d, 512, 512, 360, 360); ell(d, 700, 440, 250, 250, fill=0); L.alpha_composite(toy(m, PAL['golden'], depth=40, **{k: v for k, v in GOLD.items()})); return L
def arrow(): return flat(BLUE, lambda d: poly(d, [(120, 420), (560, 420), (560, 240), (900, 512), (560, 784), (560, 604), (120, 604)]))()
def cross(): return flat(CORAL, lambda d: (rr(d, 412, 140, 612, 884, 40), rr(d, 140, 412, 884, 612, 40)))()
def spiral():
    L = layer(); m, d = new_mask(1024, 1024)
    pts = [(512 + (40 + 34 * t) * math.cos(t), 512 + (40 + 34 * t) * math.sin(t)) for t in [i * 0.08 for i in range(110)]]
    d.line([P(*p) for p in pts], fill=255, width=160 * S, joint='curve'); ell(d, 512, 512, 90, 90); ell(d, *pts[-1], 60, 60); L.alpha_composite(toy(m, PAL['lavender'], depth=30, shade=0.25)); return L
def zigzag():
    L = layer(); m, d = new_mask(1024, 1024); d.line([P(130, 640), P(320, 380), P(512, 640), P(704, 380), P(894, 640)], fill=255, width=150 * S, joint='curve')
    for x, y in ((130, 640), (894, 640)): ell(d, x, y, 75, 75)
    L.alpha_composite(toy(m, PAL['peach'], depth=30, shade=0.25, shade_colour=PAL['coral'])); return L
def cube():
    L = layer(); shape(L, BLUE, lambda d: poly(d, [(512, 200), (820, 340), (512, 480), (204, 340)]), depth=10, light=0.5, shade=0.05)    # top
    shape(L, mix(BLUE, PAL['purple'], 0.15), lambda d: poly(d, [(204, 340), (512, 480), (512, 860), (204, 720)]), depth=10, shade=0.1)   # left face
    shape(L, mix(BLUE, PAL['ivory'], 0.25), lambda d: poly(d, [(512, 480), (820, 340), (820, 720), (512, 860)]), depth=10, shade=0.1); return L
def cone():
    L = layer(); shape(L, PAL['peach'], lambda d: (poly(d, [(512, 140), (800, 760), (224, 760)]), ell(d, 512, 760, 288, 90)), depth=50, shade=0.3, shade_colour=PAL['coral']); return L
def sphere():
    L = layer(); shape(L, PINK, lambda d: ell(d, 512, 512, 360, 360), depth=120, light=0.6, shade=0.4, shade_colour=PAL['coral']); return L
def cylinder():
    L = layer(); shape(L, PAL['lavender'], lambda d: (rr(d, 262, 230, 762, 790, 8), ell(d, 512, 790, 250, 80)), depth=50, shade=0.3)
    shape(L, mix(PAL['lavender'], PAL['ivory'], 0.4), lambda d: ell(d, 512, 230, 250, 80), depth=10, light=0.5, shade=0.1); return L
def pyramid():
    L = layer(); shape(L, PAL['golden'], lambda d: poly(d, [(512, 140), (200, 780), (512, 880)]), depth=10, **GOLD)
    shape(L, mix(PAL['golden'], PAL['amber'], 0.4), lambda d: poly(d, [(512, 140), (512, 880), (840, 760)]), depth=10, **GOLD); return L
THINGS = {'obj_circle': flat(PINK, lambda d: ell(d, 512, 512, 380, 380)), 'obj_square': flat(BLUE, lambda d: rr(d, 162, 162, 862, 862, 40)),
          'obj_triangle': flat(PAL['golden'], lambda d: poly(d, [(512, 130), (900, 840), (124, 840)])), 'obj_rectangle': flat(PAL['lavender'], lambda d: rr(d, 100, 290, 924, 734, 40)),
          'obj_oval': flat(PAL['peach'], lambda d: ell(d, 512, 512, 400, 260)), 'obj_heart': flat(PINK, lambda d: poly(d, heart_pts(512, 520, 380))),
          'obj_diamond': flat(PAL['turquoise'], lambda d: poly(d, [(512, 100), (850, 512), (512, 924), (174, 512)])), 'obj_crescent': crescent,
          'obj_cross': cross, 'obj_arrow': arrow, 'obj_hexagon': flat(PAL['golden'], lambda d: poly(d, reg(6, 390, 0))), 'obj_pentagon': flat(CORAL, lambda d: poly(d, reg(5, 400))),
          'obj_cube': cube, 'obj_cone': cone, 'obj_sphere': sphere, 'obj_cylinder': cylinder, 'obj_pyramid': pyramid,
          'obj_spiral': spiral, 'obj_zigzag': zigzag, 'obj_dot': flat(PAL['purple'] if False else mix(PAL['purple'], PAL['lavender'], 0.5), lambda d: ell(d, 512, 512, 300, 300))}
FILES = {n: ('first500Words', 'drawn entirely in the script (one bold shape)') for n in THINGS}
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
