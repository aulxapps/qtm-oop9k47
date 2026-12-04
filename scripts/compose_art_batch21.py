#!/usr/bin/env python3
"""Artwork batch 21, CANDIDATES: the eight non-character pictures of Surprise Egg Kingdom (brief:
art/specs/surpriseEggKingdom-art.md; the three surprises eggs_toy0/1/2 are little characters and are NOT drawn) and
all twelve missing pictures of Healthy Habits (brief: art/specs/healthyHabits-art.md). Drawn here with Pillow/numpy
in the approved palette; the Healthy Habits cover also places the approved, already bundled cut-out obj_apple (read
only). No generation service, no downloads, no third-party art, no text. Hands and mouths that the briefs ask for
are simple soft shapes with no face around them. Button pictures are drawn at 1024×1024 (the pipeline needs 1024),
not 512. Things are single subjects on flat mint #8ED5A8 with no shadow. The three giant eggs stand in one nest.
Writes art/review/batch21/<name>.png only. Usage: python3 scripts/compose_art_batch21.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
import compose_art_batch12 as B12
import compose_art_batch15 as B15
import compose_art_batch16 as B16
import compose_art_batch18 as B18
import compose_art_batch19 as B19
from compose_art_batch1 import PAL, S, P, mix, blur, vgrad, new_mask, solid, toy, shape, ell, rr, poly, sparkle, cloud
from compose_art_batch2 import waves
from compose_art_batch8 import layer, clipped
from compose_art_batch10 import stamp, cut, MEADOW
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch21'); NO = lambda *a, **k: None; BLUE = (112, 184, 240); ROSE = (236, 120, 110); PALEBLUE = mix(BLUE, PAL['ivory'], 0.5); FLOOR = mix(PAL['lavender'], PAL['ivory'], 0.5)
WHITE = dict(shade=0.28, shade_colour=PAL['lavender']); SKIN = dict(shade=0.24, shade_colour=PAL['coral']); STRAW = mix(PAL['wood'], PAL['golden'], 0.35); MOUTH = (150, 70, 96); CARROT = (244, 150, 70)
COUNTER = mix(PAL['sky'], PAL['ivory'], 0.5); WARMWALL = mix(PAL['cream'], PAL['peach'], 0.22)
def rot(L, deg): return L.rotate(deg, resample=Image.BICUBIC, center=P(512, 512))
def smaller(f, size=900):
    """The same drawing a little smaller, so it keeps the 40 px margin."""
    def g(): L = layer(); stamp(L, f(), 512, 512, size, drop=False); return L
    return g
def spark(L, x, y, r, c=PAL['golden']): shape(L, c, lambda d: poly(d, [(x + (r if i % 2 == 0 else r * 0.36) * math.sin(i * math.pi / 4), y - (r if i % 2 == 0 else r * 0.36) * math.cos(i * math.pi / 4)) for i in range(8)]), depth=max(3, r * 0.12), **GOLD)

# ---------- Surprise Egg Kingdom ----------
def egg(colour, deco, shade_colour):
    L = layer(); E = B15.egg_mask(); L.alpha_composite(toy(E, colour, depth=60, shade=0.25, shade_colour=shade_colour)); deco(L, E); return L
def nested(E):
    """One giant egg standing in the little nest; the nest is the same in every picture."""
    L = layer(); shape(L, STRAW, lambda d: ell(d, 512, 800, 420, 130), depth=30, shade=0.28); stamp(L, E, 512, 420, 820, drop=False)
    front, d = new_mask(1024, 1024); d.pieslice(P(82, 640, 942, 950), 0, 180, fill=255); rr(d, 82, 760, 942, 810, 24); L.alpha_composite(toy(front, mix(STRAW, PAL['cream'], 0.2), depth=30, shade=0.28, shade_colour=PAL['wood']))
    for i in range(9): clipped(L, mix(STRAW, PAL['wood'], 0.5), lambda d: d.line([P(120 + i * 96, 790), P(170 + i * 96, 930)], fill=255, width=14 * S), front, depth=3, light=0.1, shade=0.1)   # woven twigs
    return L
def golden_E(): return egg(PAL['golden'], lambda L, E: shape(L, mix(PAL['golden'], PAL['ivory'], 0.6), lambda d: ell(d, 400, 330, 60, 110), depth=14, shade=0.0), PAL['amber'])
def spotted_E():
    def deco(L, E):
        for x, y, r in B15.SPOTS: clipped(L, ROSE, lambda d: ell(d, x, y, r, r * 0.9), E, depth=10, shade=0.2)
    return egg(PAL['cream'], deco, PAL['peach'])
def striped_E():
    def deco(L, E):
        for y in (250, 420, 590, 760): clipped(L, PAL['lavender'], lambda d: poly(d, [(x, y + 22 * math.sin(x / 70)) for x in range(100, 930, 10)] + [(x, y + 70 + 22 * math.sin(x / 70)) for x in range(920, 90, -10)]), E, depth=10, shade=0.2)
    return egg(PAL['turquoise'], deco, mix(PAL['turquoise'], B.SHADE, 0.4))
def crack_L():
    def deco(L, E):
        zig = [(130 + i * 70, 470 if i % 2 == 0 else 560) for i in range(12)]; clipped(L, mix(PAL['wood'], B.SHADE, 0.2), lambda d: d.line([P(*p) for p in zig], fill=255, width=26 * S, joint='curve'), E, depth=4, light=0.1, shade=0.1)
    L = egg(PAL['cream'], deco, PAL['peach']); spark(L, 760, 250, 150); return L
def knock_L():
    """A small fist as one soft shape, knocking, with two knock marks that touch it."""
    L = layer()
    for (x0, y0, x1, y1) in ((250, 250, 130, 170), (190, 400, 60, 380)): 
        m, d = new_mask(1024, 1024); d.line([P(x0 + 60, y0 + 40), P(x1, y1)], fill=255, width=50 * S); ell(d, x1, y1, 25, 25); L.alpha_composite(toy(m, PAL['golden'], depth=10, **GOLD))
    m, d = new_mask(1024, 1024); rr(d, 300, 330, 800, 800, 150); rr(d, 430, 760, 720, 960, 60)
    for i in range(4): rr(d, 280 + i * 2, 300 + i * 118, 480, 420 + i * 118, 58)                                         # four knuckles
    rr(d, 480, 250, 760, 400, 74); L.alpha_composite(toy(m, PAL['peach'], depth=40, **SKIN)); shape(L, mix(PAL['peach'], PAL['coral'], 0.35), lambda d: rr(d, 500, 420, 700, 460, 20), depth=6, light=0.0, shade=0.1); return L
def blanket_L():
    L = layer()
    for i, c in enumerate((mix(PAL['lavender'], B.SHADE, 0.15), PAL['lavender'], mix(PAL['lavender'], PAL['ivory'], 0.25))): shape(L, c, lambda d: rr(d, 110 + i * 14, 640 - i * 190, 914 - i * 14, 900 - i * 190, 80), depth=40)   # three soft folds
    for y in (330, 380): shape(L, PAL['ivory'], lambda d: rr(d, 150, y, 874, y + 26, 12), depth=4, **WHITE)
    shape(L, PAL['golden'], lambda d: poly(d, star_pts(512, 780, 70)), depth=10, **GOLD); return L
def castle(img, cx, base, k, c):
    shape(img, c, lambda d: (rr(d, cx - 44 * k, base - 70 * k, cx + 44 * k, base, 6), rr(d, cx - 60 * k, base - 110 * k, cx - 30 * k, base, 5), rr(d, cx + 30 * k, base - 110 * k, cx + 60 * k, base, 5)), depth=max(3, 6 * k), shade=0.18)
    for x in (cx - 45 * k, cx + 45 * k): shape(img, mix(ROSE, PAL['ivory'], 0.35), lambda d: poly(d, [(x - 24 * k, base - 106 * k), (x + 24 * k, base - 106 * k), (x, base - 156 * k)]), depth=max(2, 4 * k), shade=0.15)
def eggs_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.3)), (0.18, mix(PAL['sky'], PAL['ivory'], 0.75)), (1, PAL['ivory'])])
    waves(img, 240, 14, mix(MEADOW, PAL['ivory'], 0.35), 0.7, 0.8, depth=8); castle(img, 190, 250, 0.9, mix(PAL['lavender'], PAL['ivory'], 0.45)); castle(img, 820, 256, 1.0, mix(PAL['cream'], PAL['ivory'], 0.2)); castle(img, 520, 246, 0.6, mix(PAL['peach'], PAL['ivory'], 0.4))
    waves(img, 276, 8, MEADOW, 2.4, 1.0, depth=6, light=0.15); m, d = new_mask(w, h); d.rectangle(P(0, 296, w, h), fill=255); img.alpha_composite(solid(m, FLOOR))   # the open floor, plain
    edge, d = new_mask(w, h); d.rectangle(P(0, 292, w, 302), fill=255); img.alpha_composite(solid(blur(edge, 2), PAL['ivory'], 0.8))
    m, d = new_mask(w, h); d.rectangle(P(0, 1000, w, h), fill=255); img.alpha_composite(solid(m, MEADOW)); edge, d = new_mask(w, h); d.rectangle(P(0, 996, w, 1004), fill=255); img.alpha_composite(solid(blur(edge, 1.5), PAL['ivory'], 0.8))
    B12.bunting(img, -20, 50, 520, 60, 64, 7); B12.bunting(img, 504, 60, 1044, 50, 64, 7); B.finish(img, w, h, 'eggs_bg')
def cover_eggs():
    w = h = 1024; img = vgrad(w, h, [(0, mix(PAL['sky'], PAL['ivory'], 0.25)), (0.55, mix(PAL['sky'], PAL['ivory'], 0.8)), (1, PAL['ivory'])]); B.glow(img, 512, 400, 620, PAL['ivory'], 0.55)
    waves(img, 560, 14, mix(MEADOW, PAL['ivory'], 0.35), 0.7, 0.8, depth=8); castle(img, 130, 580, 1.3, mix(PAL['lavender'], PAL['ivory'], 0.45)); castle(img, 900, 586, 1.2, mix(PAL['cream'], PAL['ivory'], 0.2)); m, d = new_mask(w, h); d.rectangle(P(0, 620, w, h), fill=255); img.alpha_composite(solid(m, FLOOR))
    def deco(L, E):
        shape(L, mix(PAL['golden'], PAL['ivory'], 0.6), lambda d: ell(d, 400, 330, 60, 110), depth=14, shade=0.0); zig = [(250 + i * 60, 520 if i % 2 == 0 else 600) for i in range(7)]; clipped(L, PAL['ivory'], lambda d: d.line([P(*p) for p in zig], fill=255, width=30 * S, joint='curve'), E, depth=6, shade=0.1)
    stamp(img, nested(egg(PAL['golden'], deco, PAL['amber'])), 512, 600, 760)
    shape(img, ROSE, lambda d: poly(d, [(432, 330), (452, 240), (482, 300), (512, 230), (542, 300), (572, 240), (592, 330)]), shadow_at=(0, 5, 6, 0.18), depth=8); 
    for x in (452, 512, 572): shape(img, PAL['golden'], lambda d: ell(d, x, 236, 14, 14), depth=4, **GOLD)                                                           # a tiny crown
    for x, y, r in [(700, 480, 22), (330, 430, 16), (760, 300, 14), (250, 250, 13), (880, 180, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_surpriseEggKingdom')

# ---------- Healthy Habits ----------
def smile(L, cy=330, bite=None):
    """A mouth only: lips, clean rounded teeth, no face."""
    shape(L, ROSE, lambda d: d.pieslice(P(72, cy - 470, 952, cy + 470), 0, 180, fill=255), depth=44, shade=0.25); inner, d = new_mask(1024, 1024); d.pieslice(P(142, cy - 380, 882, cy + 380), 0, 180, fill=255)
    L.alpha_composite(toy(inner, MOUTH, depth=20, light=0.1, shade=0.2)); clipped(L, (240, 150, 160), lambda d: ell(d, 512, cy + 380, 220, 150), inner, depth=14, shade=0.15)                     # tongue
    for i in range(6): clipped(L, PAL['ivory'], lambda d: rr(d, 160 + i * 119, cy - 40, 268 + i * 119, cy + 110, 36), inner, depth=10, **WHITE)
    shape(L, ROSE, lambda d: rr(d, 60, cy - 50, 964, cy + 30, 40), depth=16, shade=0.2)
def teeth_L(): L = layer(); smile(L, 380); return L
def munch_L():
    L = layer(); smile(L, 300); shape(L, CARROT, lambda d: poly(d, [(430, 360), (594, 360), (560, 150), (464, 150)]), depth=20, shade=0.25, shade_colour=PAL['coral']); shape(L, B16.DARKLEAF, lambda d: (ell(d, 470, 120, 40, 70), ell(d, 554, 120, 40, 70), ell(d, 512, 100, 40, 76)), depth=10, light=0.1)   # a carrot stick, about to be bitten
    return L
def one_hand(L, cx, sx):
    m, d = new_mask(1024, 1024); ell(d, cx, 470, 150, 130)
    for i in range(4): rr(d, cx - 140 + i * 72, 250 - (20 if i in (1, 2) else 0), cx - 140 + i * 72 + 64, 470, 32)
    poly(d, [(cx + sx * 110, 430), (cx + sx * 230, 360), (cx + sx * 250, 430), (cx + sx * 130, 540)]); ell(d, cx + sx * 240, 395, 36, 36); L.alpha_composite(toy(m, PAL['peach'], depth=30, **SKIN))
def hands_L():
    L = layer(); shape(L, mix(BLUE, B.SHADE, 0.12), lambda d: rr(d, 372, 880, 652, 956, 30), depth=10); shape(L, BLUE, lambda d: d.pieslice(P(72, 180, 952, 930), 0, 180, fill=255), depth=50, light=0.4, shade=0.22)   # a basin
    shape(L, mix(BLUE, PAL['ivory'], 0.5), lambda d: ell(d, 512, 560, 440, 100), depth=14, shade=0.2); shape(L, mix(BLUE, PAL['ivory'], 0.72), lambda d: ell(d, 512, 566, 380, 70), depth=8, light=0.4, shade=0.1)
    one_hand(L, 330, -1); one_hand(L, 694, 1); return L                                                                                                               # two small hands held over it, palms up
def plate_L():
    L = layer(); shape(L, PAL['lavender'], lambda d: rr(d, 50, 360, 974, 900, 70), depth=24); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.4), lambda d: rr(d, 90, 400, 934, 860, 50), depth=8, shade=0.12)   # placemat
    shape(L, PAL['ivory'], lambda d: ell(d, 400, 640, 300, 200), depth=30, **WHITE); shape(L, mix(PAL['ivory'], PAL['lavender'], 0.18), lambda d: ell(d, 400, 640, 200, 124), depth=12, light=0.1, shade=0.25, shade_colour=PAL['lavender'])   # an empty plate
    shape(L, PAL['golden'], lambda d: rr(d, 700, 330, 900, 700, 50), depth=30, **GOLD); shape(L, mix(PAL['golden'], PAL['ivory'], 0.5), lambda d: ell(d, 800, 340, 100, 40), depth=8, shade=0.2, shade_colour=PAL['amber']); return L   # an empty cup
def toothbrush(L, paste=False):
    shape(L, BLUE, lambda d: rr(d, 452, 300, 572, 960, 60), depth=30, light=0.5, shade=0.22); shape(L, PAL['lavender'], lambda d: rr(d, 440, 600, 584, 800, 50), depth=16)
    shape(L, BLUE, lambda d: rr(d, 440, 70, 584, 340, 50), depth=24, light=0.5, shade=0.22); shape(L, PAL['ivory'], lambda d: rr(d, 340, 90, 470, 320, 30), depth=20, **WHITE)
    for y in (140, 205, 270): shape(L, mix(PAL['lavender'], PAL['ivory'], 0.4), lambda d: rr(d, 340, y, 462, y + 10, 4), depth=2, shade=0.0)                           # bristles
    if paste:
        for i, y in enumerate((110, 180, 250)): shape(L, (PAL['ivory'], PALEBLUE, PAL['ivory'])[i], lambda d: ell(d, 300, y + 30, 70, 52), depth=14, **WHITE)        # a swirl of paste
def toothbrush_L(): L = layer(); toothbrush(L); return rot(L, -28)
def brush_L(): L = layer(); toothbrush(L, True); L = rot(L, -28); spark(L, 250, 500, 110); spark(L, 300, 720, 70); return L
def toothpaste_L():
    L = layer(); shape(L, PAL['coral'], lambda d: rr(d, 432, 60, 592, 230, 40), depth=20); body, d = new_mask(1024, 1024); poly(d, [(380, 220), (644, 220), (720, 900), (304, 900)])
    L.alpha_composite(toy(body, PAL['ivory'], depth=40, **WHITE)); clipped(L, BLUE, lambda d: d.rectangle(P(200, 420, 824, 520), fill=255), body, depth=10, shade=0.2); clipped(L, ROSE, lambda d: d.rectangle(P(200, 540, 824, 600), fill=255), body, depth=8, shade=0.2)   # plain bands, no words
    shape(L, mix(PAL['lavender'], PAL['ivory'], 0.3), lambda d: rr(d, 280, 880, 744, 960, 20), depth=10, shade=0.2); return rot(L, 24)
def cup_L():
    L = layer(); body, d = new_mask(1024, 1024); poly(d, [(210, 240), (814, 240), (740, 940), (284, 940)]); L.alpha_composite(toy(body, PAL['lavender'], depth=50)); shape(L, mix(PAL['lavender'], PAL['ivory'], 0.45), lambda d: ell(d, 512, 240, 302, 96), depth=14, shade=0.2)
    shape(L, mix(BLUE, PAL['ivory'], 0.4), lambda d: ell(d, 512, 250, 250, 64), depth=8, light=0.4, shade=0.15, shade_colour=BLUE); shape(L, PAL['golden'], lambda d: poly(d, star_pts(512, 640, 110)), depth=12, **GOLD); return L
def carrot_L():
    L = layer(); body, d = new_mask(1024, 1024); poly(d, [(330, 330), (694, 330), (540, 960), (484, 960)]); ell(d, 512, 330, 182, 110); ell(d, 512, 950, 30, 30)
    shape(L, B16.DARKLEAF, lambda d: (ell(d, 400, 170, 70, 150), ell(d, 624, 170, 70, 150), ell(d, 512, 150, 76, 170)), depth=16, light=0.1); L.alpha_composite(toy(body, CARROT, depth=50, shade=0.25, shade_colour=PAL['coral']))
    for y, x0, x1 in ((450, 380, 500), (580, 520, 630), (700, 440, 530)): clipped(L, mix(CARROT, PAL['coral'], 0.6), lambda d: rr(d, x0, y, x1, y + 20, 10), body, depth=3, light=0.0, shade=0.1)
    return rot(L, -30)
def bubbles_L():
    L = layer()
    for x, y, r in ((400, 620, 280), (700, 430, 220), (360, 280, 170), (740, 760, 150), (560, 180, 110)): B19.bubble(L, x, y, r)                                     # soap bubbles, touching
    return L
def habits_bg():
    w, h = 1024, 1536; img = vgrad(w, h, [(0, mix(WARMWALL, PAL['ivory'], 0.25)), (0.2, WARMWALL), (1, WARMWALL)])
    shape(img, PAL['golden'], lambda d: ell(d, 250, 150, 120, 120), shadow_at=(0, 6, 8, 0.16), depth=12, **GOLD); shape(img, mix(BLUE, PAL['ivory'], 0.7), lambda d: ell(d, 250, 150, 92, 92), depth=10, light=0.5, shade=0.15, shade_colour=BLUE)   # a mirror
    shape(img, PAL['ivory'], lambda d: rr(d, 600, 50, 930, 260, 26), shadow_at=(0, 6, 8, 0.14), depth=10, **WHITE); m, d = new_mask(w, h); rr(d, 626, 76, 904, 234, 14); img.alpha_composite(solid(m, mix(PAL['sky'], PAL['ivory'], 0.5))); shape(img, PAL['ivory'], lambda d: rr(d, 756, 76, 774, 234, 6), depth=3, **WHITE)   # a window
    m, d = new_mask(w, h); d.rectangle(P(0, 300, w, 960), fill=255); img.alpha_composite(solid(m, COUNTER)); shape(img, mix(COUNTER, PAL['ivory'], 0.5), lambda d: rr(d, -20, 284, w + 20, 316, 14), depth=6, shade=0.12)   # the clean counter, plain
    shape(img, mix(PAL['sky'], PAL['lavender'], 0.4), lambda d: rr(d, -20, 940, w + 20, 990, 16), shadow_at=(0, 6, 8, 0.16), depth=8); B.wood_front(img, 990, h); B.finish(img, w, h, 'habits_bg')
def cover_habits(T):
    w = h = 1024; img = vgrad(w, h, [(0, mix(WARMWALL, PAL['ivory'], 0.3)), (0.6, WARMWALL), (1, WARMWALL)]); B.glow(img, 512, 380, 620, PAL['ivory'], 0.55)
    m, d = new_mask(w, h); d.rectangle(P(0, 700, w, h), fill=255); img.alpha_composite(solid(m, COUNTER)); shape(img, mix(COUNTER, PAL['ivory'], 0.5), lambda d: rr(d, -20, 684, w + 20, 716, 14), depth=6, shade=0.12)
    stamp(img, T['obj_toothbrush'], 250, 500, 520); stamp(img, B18.soap_L(), 540, 660, 330)
    ap = Image.open(B.ART('Objects/obj_apple.png')).convert('RGBA'); k = 300 * S / max(ap.size); ap = ap.resize((round(ap.size[0] * k), round(ap.size[1] * k)), Image.LANCZOS); full = Image.new('RGBA', img.size); full.alpha_composite(ap, (round(820 * S - ap.size[0] / 2), round(790 * S - ap.size[1])))
    B.shadow(img, full.getchannel('A'), 0, 6, 8, 0.2); img.alpha_composite(full)                                                                                    # the approved apple, read only
    for x, y, r in [(520, 250, 22), (760, 330, 16), (420, 130, 14), (880, 160, 13), (130, 180, 12)]: sparkle(img, x, y, r)
    B.finish(img, w, h, 'cover_healthyHabits')

D = 'drawn entirely in the script'; BIG = ' (1024×1024 source, not the 512 of the brief: the pipeline needs 1024)'
THINGS = {'eggs_golden': lambda: nested(golden_E()), 'eggs_spotted': lambda: nested(spotted_E()), 'eggs_striped': lambda: nested(striped_E()), 'eggs_knock': smaller(knock_L), 'eggs_crack': crack_L, 'obj_blanket': blanket_L,
          'habits_teeth': teeth_L, 'habits_hands': hands_L, 'habits_plate': plate_L, 'habits_brush': smaller(brush_L), 'habits_bubbles': bubbles_L, 'habits_munch': smaller(munch_L), 'obj_toothbrush': toothbrush_L, 'obj_toothpaste': smaller(toothpaste_L), 'obj_cup': cup_L, 'obj_carrot': smaller(carrot_L)}
EGGS = ('eggs_golden', 'eggs_spotted', 'eggs_striped', 'eggs_knock', 'eggs_crack', 'obj_blanket'); BUTTONS = ('eggs_knock', 'eggs_crack', 'habits_brush', 'habits_bubbles', 'habits_munch'); BODY = ('eggs_knock', 'habits_teeth', 'habits_hands', 'habits_munch')
FILES = {'cover_surpriseEggKingdom': ('surpriseEggKingdom', D + ' (giant golden egg with a crack in a nest, tiny crown, sparkles, far castles)'), 'eggs_bg': ('surpriseEggKingdom', D + ' (far castles on hills, bunting, plain floor, plain strip)'),
         'cover_healthyHabits': ('healthyHabits', 'drawn in the script (toothbrush, soap, counter, sparkles) plus the approved cut-out obj_apple'), 'habits_bg': ('healthyHabits', D + ' (mirror, window, plain counter, cupboard front)')}
FILES |= {n: ('surpriseEggKingdom' if n in EGGS else 'healthyHabits', D + (' (a soft shape with no face around it, as the brief asks)' if n in BODY else '') + (BIG if n in BUTTONS else '')) for n in THINGS}
def contact_sheet():
    names = list(FILES); cols = 7; cell = 300; sheet = Image.new('RGB', (cols * cell + 20, 40 + 3 * (cell + 170)), PAL['ivory']); d = ImageDraw.Draw(sheet)
    d.text((12, 12), 'Artwork batch 21 - CANDIDATES, not owner-approved - drawn locally by scripts/compose_art_batch21.py', fill=PAL['purple'])
    for i, n in enumerate(names):
        im = Image.open(os.path.join(OUT, n + '.png')); im.thumbnail((cell - 20, cell + 130)); x, y = 20 + (i % cols) * cell, 40 + (i // cols) * (cell + 170); sheet.paste(im, (x, y)); d.text((x, y + im.size[1] + 4), n, fill=PAL['purple'])
    sheet.save(os.path.join(OUT, 'contact_sheet.png')); print('wrote contact_sheet', sheet.size)
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
    eggs_bg(); cover_eggs(); habits_bg(); cover_habits(T); contact_sheet()
