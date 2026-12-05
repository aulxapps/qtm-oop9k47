#!/usr/bin/env python3
"""Visual-differentiation ALTERNATIVES, round 2 (owner review only: nothing here is bundled, swapped or approved).
The three interiors the look-alike review paired (Animal Spa / Colour Lab / Potty Adventure all had a lavender wall
over a wood floor) each get their own wall motif, floor and palette, and Bubble Universe and Writing Garden lose the
shared "sky over a plain green field" look:
 - spa_bg_v2: sky-blue and pearl spa, round bubble tiles up top, towel shelves at the edges, pale aqua tiled floor.
 - colourlab_bg_v2: a pale lilac-grey lab, test-tube rack and paint splashes up top, a soft golden floor.
 - potty_bg_v2: a peach bathroom, a growth chart and a step stool at the edges, a sky-blue bath-mat floor.
 - bubbles_bg_v2: an underwater-and-sky blend, turquoise water with bubble rings and a sandy floor; no grass.
 - garden_bg_v2: a walled flower courtyard, lavender raised beds at the sides, a cream stone path, a chalkboard
   fence at the top; no open field.
Every picture keeps its game's calm play zones (from the live checks) and enough tone for the white cards to read.
Approved palette, nothing dark, no strong red, no text. Writes art/review/optional/variants/ only.
Usage: python3 scripts/compose_art_variants2.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, cloud
OUT = os.path.join(B.ROOT, 'art/review/optional/variants'); W, H = 1024, 1536
AQUA = mix(PAL['turquoise'], PAL['sky'], 0.5); PINK = (246, 150, 170)
def band(img, y0, y1, colour):
    m, d = new_mask(W, H); d.rectangle(P(0, y0, W, y1), fill=255); img.alpha_composite(solid(m, colour))
def edge(img, y, colour):
    shape(img, colour, lambda d: rr(d, -10, y - 10, W + 10, y + 12, 8), depth=4, shade=0.15)

def spa_bg_v2():
    wall = mix(PAL['sky'], PAL['ivory'], 0.62); img = vgrad(W, H, [(0, mix(PAL['sky'], PAL['ivory'], 0.45)), (0.2, wall), (1, wall)])
    for row, y in enumerate((90, 170, 250)):                                                                    # round bubble tiles, top band only
        for x in range(40 + (40 if row % 2 else 0), W, 80): shape(img, mix(PAL['ivory'], PAL['sky'], 0.25), lambda d: ell(d, x, y, 30, 30), depth=3, light=0.4, shade=0.05)
    for x0, x1 in ((0, 90), (934, W)):                                                                            # towel shelves at the very edges
        for y in (420, 640):
            shape(img, mix(PAL['wood'], PAL['ivory'], 0.5), lambda d: rr(d, x0, y, x1, y + 12, 5), depth=3, shade=0.15)
            for k, c in enumerate((PINK, PAL['golden'])): shape(img, mix(c, PAL['ivory'], 0.35), lambda d: rr(d, x0 + 6, y - 60 + k * 28, x1 - 6, y - 34 + k * 28, 8), depth=3, shade=0.15)
    band(img, 1000, H, mix(AQUA, PAL['ivory'], 0.55)); edge(img, 1000, mix(PAL['sky'], PAL['ivory'], 0.2))      # pale aqua floor, plain
    B.finish(img, W, H, 'spa_bg_v2')
def colourlab_bg_v2():
    wall = mix(PAL['lavender'], PAL['sky'], 0.45); wall = mix(wall, PAL['ivory'], 0.6); img = vgrad(W, H, [(0, mix(PAL['lavender'], PAL['ivory'], 0.5)), (0.25, wall), (1, wall)])
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.45), lambda d: rr(d, 200, 360, 824, 384, 10), depth=4, shade=0.15)                      # a test-tube rack
    for k, c in enumerate((PINK, PAL['golden'], PAL['sky'], PAL['turquoise'], PAL['lavender'], PAL['amber'])):
        x = 250 + k * 104; shape(img, mix(PAL['ivory'], PAL['sky'], 0.15), lambda d: rr(d, x - 18, 230, x + 18, 370, 18), depth=4, light=0.5, shade=0.05)
        shape(img, mix(c, PAL['ivory'], 0.2), lambda d: rr(d, x - 14, 300, x + 14, 366, 14), depth=3, shade=0.1)
    for x, y, r, c in ((90, 140, 46, PAL['sky']), (930, 200, 40, PINK), (150, 470, 30, PAL['golden']), (880, 430, 34, PAL['turquoise'])):   # paint splashes, away from the middle
        shape(img, mix(c, PAL['ivory'], 0.3), lambda d: (ell(d, x, y, r, r * 0.8), ell(d, x + r * 0.9, y + r * 0.4, r * 0.3, r * 0.3), ell(d, x - r * 0.8, y + r * 0.6, r * 0.25, r * 0.25)), depth=3, shade=0.05)
    band(img, 950, H, mix(PAL['turquoise'], PAL['ivory'], 0.55)); edge(img, 950, mix(PAL['turquoise'], PAL['ivory'], 0.3))                  # cool turquoise lab floor
    B.finish(img, W, H, 'colourlab_bg_v2')
def potty_bg_v2():
    wall = mix(PAL['peach'], PAL['ivory'], 0.55); img = vgrad(W, H, [(0, mix(PAL['peach'], PAL['ivory'], 0.4)), (0.2, wall), (1, wall)])
    shape(img, PAL['ivory'], lambda d: rr(d, 940, 300, 1010, 900, 14), depth=6, shade=0.12, shade_colour=PAL['peach'])                    # growth chart on the right edge
    for k, y in enumerate(range(340, 880, 60)): shape(img, (PAL['sky'], PAL['golden'], PAL['lavender'], PAL['turquoise'])[k % 4], lambda d: rr(d, 950, y, 1000 if k % 2 else 985, y + 10, 4), depth=2, shade=0.05)
    shape(img, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: rr(d, 380, 70, 644, 280, 30), depth=8, light=0.4)                          # a small window up top
    cloud(img, 470, 150, 0.3)
    band(img, 1000, H, mix(PAL['sky'], PAL['ivory'], 0.5)); edge(img, 1000, mix(PAL['sky'], PAL['ivory'], 0.25))                          # sky-blue bath-mat floor
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: (rr(d, 20, 960, 100, 990, 8), rr(d, 28, 990, 44, 1040, 4), rr(d, 76, 990, 92, 1040, 4)), depth=4, shade=0.15)   # a step stool in the corner
    B.finish(img, W, H, 'potty_bg_v2')
def bubbles_bg_v2():
    img = vgrad(W, H, [(0, mix(PAL['sky'], PAL['ivory'], 0.35)), (0.2, mix(AQUA, PAL['ivory'], 0.45)), (0.66, mix(AQUA, PAL['ivory'], 0.5)), (1, mix(AQUA, PAL['ivory'], 0.5))])
    m, d = new_mask(W, H)                                                                                         # the water surface: a gentle wave line
    d.line([P(x, 300 + 10 * math.sin(x / 70)) for x in range(-20, W + 21, 10)], fill=255, width=10 * S); img.alpha_composite(solid(m, PAL['ivory'], 0.7))
    for x, y, r in ((90, 120, 30), (220, 200, 18), (870, 140, 34), (960, 240, 16), (40, 520, 20), (980, 600, 24), (60, 820, 16), (970, 900, 18)):   # bubble rings, edges only
        m, d = new_mask(W, H); d.ellipse(P(x - r, y - r, x + r, y + r), outline=255, width=7 * S); img.alpha_composite(solid(m, PAL['ivory'], 0.85))
    band(img, 1000, H, mix(PAL['cream'], PAL['peach'], 0.4)); edge(img, 1000, mix(PAL['cream'], PAL['amber'], 0.25))                      # sandy sea floor
    B.finish(img, W, H, 'bubbles_bg_v2')
def garden_bg_v2():
    img = vgrad(W, H, [(0, mix(PAL['sky'], PAL['ivory'], 0.5)), (0.12, mix(PAL['lavender'], PAL['ivory'], 0.55)), (1, mix(PAL['lavender'], PAL['ivory'], 0.45))])   # a lavender flower courtyard
    shape(img, mix(PAL['lavender'], PAL['purple'], 0.15), lambda d: rr(d, 140, 120, 884, 300, 20), depth=8, shade=0.15)                    # a chalkboard fence (soft lavender-slate, no black)
    shape(img, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: rr(d, 120, 100, 904, 130, 10), depth=4, shade=0.15)
    for x0, x1 in ((0, 140), (884, W)):                                                                           # raised flower beds on both sides
        shape(img, mix(PAL['wood'], PAL['ivory'], 0.45), lambda d: rr(d, x0, 360, x1, 1400, 16), depth=8, shade=0.15)
        shape(img, mix(PAL['golden'], PAL['ivory'], 0.45), lambda d: rr(d, x0 + 12, 372, x1 - 12, 1388, 12), depth=4, shade=0.1)
        for y in range(420, 1380, 90): shape(img, (PINK, PAL['golden'], PAL['sky'])[(y // 90) % 3], lambda d: ell(d, (x0 + x1) / 2, y, 22, 22), depth=3, shade=0.1)
    shape(img, mix(PAL['cream'], PAL['wood'], 0.25), lambda d: rr(d, 160, 1260, 864, 1500, 30), depth=6, shade=0.1)                       # the cream stone path below the tracing area
    B.finish(img, W, H, 'garden_bg_v2')

THINGS = [spa_bg_v2, colourlab_bg_v2, potty_bg_v2, bubbles_bg_v2, garden_bg_v2]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); B.OUT = OUT
    for f in THINGS: f()
