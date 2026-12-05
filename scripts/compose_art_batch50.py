#!/usr/bin/env python3
"""Artwork batch 50, CANDIDATES: the twelve Little Bakery props, drawn to the briefs in art/handoff/pending_art.csv:
an empty mixing bowl and the SAME bowl with batter (one base, only the contents differ), a friendly toy oven with a
glowing amber door, a wooden spoon (handle to the top right), the four plain treats (biscuits on a plate, a loaf on a
board, a sponge cake on a stand, three un-iced cupcakes on a tray), a paper flour bag with a wheat picture (no words),
one swirl of pink icing, a sugar bowl with a scoop and a little dish of sprinkles. Kept apart from What Happens Next's
lavender oven and pink-iced cake (batch 49): the bakery oven is sky-turquoise and every treat is plain. Every picture
is one connected piece; approved palette, no green near the mint, no text. Writes art/review/batch50/<name>.png only.
Usage: python3 scripts/compose_art_batch50.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, new_mask, toy, shape, ell, rr, poly
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import cut
from compose_art_batch12 import GOLD
OUT = os.path.join(B.ROOT, 'art/review/batch50'); NO = lambda *a, **k: None
TEAL = mix(PAL['turquoise'], PAL['sky'], 0.45); BOWL = mix(PAL['lavender'], PAL['sky'], 0.35); WOOD = mix(PAL['wood'], PAL['cream'], 0.25)
BAKE = mix(PAL['golden'], PAL['amber'], 0.45); SPONGE = mix(PAL['golden'], PAL['cream'], 0.45); PINK = (246, 150, 170)

def bowl(batter):
    L = layer()
    shape(L, BOWL, lambda d: (d.chord(P(170, 300, 854, 860), 0, 180, fill=255), rr(d, 170, 560, 854, 600, 20)), depth=44, shade=0.25)   # wide, low bowl
    shape(L, PAL['cream'], lambda d: rr(d, 150, 540, 874, 610, 34), depth=14, shade=0.18, shade_colour=PAL['peach'])               # cream rim
    shape(L, mix(BOWL, PAL['purple'], 0.2), lambda d: ell(d, 512, 860, 200, 30), depth=8, shade=0.2)                                  # foot
    if batter:
        shape(L, mix(PAL['cream'], PAL['golden'], 0.25), lambda d: (ell(d, 512, 545, 330, 60), ell(d, 512, 500, 230, 70)), depth=24, light=0.5, shade=0.15, shade_colour=PAL['peach'])
        m, d = new_mask(1024, 1024); d.arc(P(380, 440, 644, 560), 200, 520, fill=255, width=22 * S); L.alpha_composite(toy(m, PAL['ivory'], depth=3, shade=0.05))   # swirl
    return L
def oven():
    L = layer(); shape(L, TEAL, lambda d: rr(d, 150, 200, 874, 880, 80), depth=44, shade=0.25)
    shape(L, mix(TEAL, PAL['ivory'], 0.5), lambda d: rr(d, 150, 200, 874, 330, 60), depth=10, shade=0.1)                              # control strip
    for x in (300, 420, 604, 724): shape(L, PAL['cream'], lambda d: ell(d, x, 265, 38, 38), depth=10, shade=0.2, shade_colour=PAL['peach'])
    shape(L, mix(PAL['amber'], PAL['golden'], 0.55), lambda d: rr(d, 230, 400, 794, 800, 110), depth=24, light=0.6, **GOLD)           # glowing glass door
    shape(L, mix(PAL['golden'], PAL['ivory'], 0.5), lambda d: rr(d, 300, 450, 470, 520, 30), depth=3, shade=0.0)                    # shine
    shape(L, PAL['cream'], lambda d: rr(d, 360, 360, 664, 395, 16), depth=8, shade=0.2, shade_colour=PAL['peach'])                    # handle
    return L
def spoon():
    L = layer(); m, d = new_mask(1024, 1024)
    d.line([P(380, 650), P(820, 210)], fill=255, width=70 * S); ell(d, 300, 730, 150, 110)
    L.alpha_composite(toy(m.rotate(0), WOOD, depth=30, shade=0.25)); return L
def spoon_bowl():
    L = layer(); m, d = new_mask(1024, 1024)
    d.line([P(420, 610), P(830, 200)], fill=255, width=80 * S)
    L.alpha_composite(toy(m, WOOD, depth=24, shade=0.22))
    h, d2 = new_mask(1024, 1024); d2.ellipse(P(160, 520, 480, 860), fill=255); L.alpha_composite(toy(h.rotate(45, center=(320 * S, 690 * S)), WOOD, depth=34, shade=0.25))
    clipped(L, mix(PAL['wood'], PAL['amber'], 0.3), lambda d: ell(d, 320, 690, 110, 80), h.rotate(45, center=(320 * S, 690 * S)), depth=8, shade=0.15)   # the dip of the spoon
    return L
def plate(L, y=760, rx=380):
    shape(L, PAL['ivory'], lambda d: ell(d, 512, y, rx, 110), depth=20, shade=0.25, shade_colour=PAL['lavender'])
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.55), lambda d: ell(d, 512, y, rx - 80, 70), depth=6, shade=0.1)
def biscuits():
    L = layer(); plate(L)
    for x, y in ((360, 640), (512, 620), (664, 640), (436, 520), (588, 520)):
        shape(L, SPONGE, lambda d: ell(d, x, y, 110, 110), depth=24, **GOLD)
        for dx, dy in ((-40, -20), (30, -40), (10, 35)): shape(L, BAKE, lambda d: ell(d, x + dx, y + dy, 11, 11), depth=2, shade=0.0)   # docking holes
    return L
def bread():
    L = layer(); shape(L, WOOD, lambda d: (rr(d, 150, 680, 874, 800, 40), rr(d, 820, 710, 940, 770, 30)), depth=20, shade=0.25)     # board with a handle
    shape(L, BAKE, lambda d: (rr(d, 240, 430, 784, 710, 140), ell(d, 512, 470, 260, 120)), depth=44, **GOLD)
    for x in (390, 512, 634):
        m, d = new_mask(1024, 1024); d.line([P(x - 40, 560), P(x + 40, 440)], fill=255, width=26 * S); L.alpha_composite(toy(m, mix(PAL['golden'], PAL['cream'], 0.5), depth=3, shade=0.0))   # scores
    return L
def cake():
    L = layer(); shape(L, PAL['ivory'], lambda d: (ell(d, 512, 660, 380, 80), rr(d, 470, 660, 554, 860, 20), ell(d, 512, 870, 170, 40)), depth=20, shade=0.25, shade_colour=PAL['lavender'])   # cake stand
    shape(L, SPONGE, lambda d: (rr(d, 220, 360, 804, 640, 30), ell(d, 512, 640, 292, 50)), depth=40, light=0.5, shade=0.25, shade_colour=PAL['amber'])
    shape(L, mix(SPONGE, PAL['ivory'], 0.35), lambda d: ell(d, 512, 360, 292, 60), depth=8, shade=0.08)                                # flat top
    shape(L, PAL['cream'], lambda d: rr(d, 220, 490, 804, 520, 10), depth=4, shade=0.05)                                              # cream layer
    return L
def cupcakes():
    L = layer(); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: rr(d, 120, 640, 904, 740, 30), depth=20, shade=0.25)   # tray
    for x in (250, 512, 774):
        shape(L, BAKE, lambda d: ell(d, x, 480, 115, 85), depth=30, **GOLD)                                                         # plain domed tops
        shape(L, PAL['sky'], lambda d: poly(d, [(x - 120, 500), (x + 120, 500), (x + 90, 660), (x - 90, 660)]), depth=20, shade=0.2)   # paper cases
        for k in (-60, 0, 60): shape(L, mix(PAL['sky'], PAL['ivory'], 0.5), lambda d: rr(d, x + k - 7, 515, x + k + 7, 650, 5), depth=2, shade=0.0)
    return L
def flour():
    L = layer(); shape(L, PAL['cream'], lambda d: (rr(d, 280, 300, 744, 860, 40), poly(d, [(280, 320), (744, 320), (700, 200), (324, 200)])), depth=40, shade=0.25, shade_colour=PAL['peach'])
    shape(L, mix(PAL['cream'], PAL['wood'], 0.25), lambda d: rr(d, 300, 185, 724, 235, 16), depth=10, shade=0.2)                      # folded top
    shape(L, PAL['ivory'], lambda d: ell(d, 512, 600, 150, 180), depth=6, shade=0.05)
    m, d = new_mask(1024, 1024); d.line([P(512, 760), P(512, 450)], fill=255, width=16 * S); L.alpha_composite(toy(m, PAL['amber'], depth=3, shade=0.0))   # wheat stalk
    for y in (470, 530, 590, 650):
        for s in (-1, 1): shape(L, PAL['golden'], lambda d: ell(d, 512 + s * 30, y, 26, 40), depth=4, **GOLD)                            # wheat grains
    return L
def icing():
    """A piped rosette of pink icing seen from the front: a low, wide, petalled swirl on a little lavender saucer
    (not a tall pointed swirl, which reads as something else in a toddler app)."""
    L = layer(); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: ell(d, 512, 740, 360, 90), depth=16, shade=0.22)
    petals = [(512 + 230 * math.cos(math.radians(a)), 620 + 70 * math.sin(math.radians(a))) for a in range(0, 360, 40)]
    shape(L, PINK, lambda d: ([ell(d, x, y, 120, 85) for x, y in petals], ell(d, 512, 600, 230, 110)), depth=34, light=0.45, shade=0.25, shade_colour=PAL['purple'])
    shape(L, mix(PINK, PAL['ivory'], 0.2), lambda d: [ell(d, 512 + 120 * math.cos(math.radians(a)), 560 + 40 * math.sin(math.radians(a)), 80, 60) for a in range(20, 380, 60)], depth=24, light=0.5, shade=0.2, shade_colour=PAL['purple'])
    shape(L, mix(PINK, PAL['ivory'], 0.4), lambda d: ell(d, 512, 520, 85, 55), depth=16, light=0.5, shade=0.15)
    return L
def sugar():
    L = layer(); shape(L, PAL['ivory'], lambda d: (d.chord(P(200, 380, 824, 880), 0, 180, fill=255), rr(d, 200, 600, 824, 640, 20), ell(d, 512, 870, 170, 30)), depth=40, shade=0.25, shade_colour=PAL['lavender'])
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: rr(d, 190, 590, 834, 650, 30), depth=10, shade=0.15)                         # sky rim
    shape(L, PAL['white'], lambda d: ell(d, 512, 590, 290, 70), depth=8, light=0.2, shade=0.12, shade_colour=PAL['lavender'])          # the sugar
    shape(L, PAL['golden'], lambda d: (rr(d, 580, 260, 640, 600, 24), ell(d, 560, 560, 90, 60)), depth=20, **GOLD)                    # the scoop
    return L
def sprinkles():
    L = layer(); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.25), lambda d: (ell(d, 512, 700, 330, 110), d.chord(P(182, 420, 842, 900), 0, 180, fill=255)), depth=30, shade=0.25)
    shape(L, PAL['cream'], lambda d: (ell(d, 512, 650, 300, 90), ell(d, 512, 560, 220, 120)), depth=24, shade=0.15, shade_colour=PAL['peach'])   # a little pile
    cols = [PINK, PAL['sky'], PAL['golden'], PAL['lavender'], PAL['amber'], PAL['turquoise']]
    for i, (x, y) in enumerate(((380, 600), (450, 520), (520, 470), (600, 540), (660, 620), (420, 680), (540, 640), (480, 590), (590, 690), (350, 690), (650, 700), (560, 560))):
        a = (i * 47) % 180; m, d = new_mask(1024, 1024); dx, dy = 30 * math.cos(math.radians(a)), 30 * math.sin(math.radians(a))
        d.line([P(x - dx, y - dy), P(x + dx, y + dy)], fill=255, width=20 * S); L.alpha_composite(toy(m, cols[i % 6], depth=3, shade=0.1))
    return L

THINGS = {'bakery_bowl': lambda: bowl(False), 'bakery_bowl_batter': lambda: bowl(True), 'bakery_oven': oven, 'bakery_spoon': spoon_bowl,
          'bakery_treat_biscuit': biscuits, 'bakery_treat_bread': bread, 'bakery_treat_cake': cake, 'bakery_treat_cupcake': cupcakes,
          'obj_flour': flour, 'obj_icing': icing, 'obj_sugar': sugar, 'obj_sprinkles': sprinkles}
FILES = {n: ('littleBakery', 'drawn entirely in the script') for n in THINGS}
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
