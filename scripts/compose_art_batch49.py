#!/usr/bin/env python3
"""Artwork batch 49, CANDIDATES: the twenty-four non-character matching pairs of Opposites Adventure and What Happens
Next (characters are left to the owner's art contributor). Each pair is drawn from ONE base so "the same" thing really
is the same: closed/open gift box, cold lolly/hot soup, day/night hill, up/down balloon, empty/full glass, long/short
scarf; cake with candles/blown out, dough/bread, ice cube/water, snowman/melted, rain cloud/puddles, sunset/night.
Every picture is one connected piece (steam, smoke and rain touch what they come from). Approved palette, no green
near the mint, no text. Writes art/review/batch49/<name>.png only.
Usage: python3 scripts/compose_art_batch49.py"""
import os, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_art_batch1 as B
from compose_art_batch1 import PAL, S, P, mix, new_mask, toy, shape, ell, rr, poly
from compose_art_batch8 import layer, clipped, face
from compose_art_batch10 import cut
from compose_art_batch12 import GOLD, star_pts
OUT = os.path.join(B.ROOT, 'art/review/batch49'); NO = lambda *a, **k: None
BLUE = (112, 184, 240); PINK = (246, 150, 170); CORAL = mix(PAL['coral'], PAL['peach'], 0.3); NIGHT = mix(PAL['lavender'], PAL['purple'], 0.25)
HILL = (176, 184, 130); SKY = mix(PAL['sky'], PAL['ivory'], 0.25); ICE = mix(PAL['sky'], PAL['ivory'], 0.55); WOOD = mix(PAL['wood'], PAL['cream'], 0.3)

# ---- opposites ----
def box(open_):
    L = layer(); c = PAL['lavender']
    shape(L, c, lambda d: rr(d, 230, 430, 794, 880, 30), depth=44, shade=0.25)
    shape(L, PINK, lambda d: (rr(d, 482, 430, 542, 880, 10)), depth=8, shade=0.2)
    if open_:
        shape(L, mix(c, PAL['purple'], 0.3), lambda d: rr(d, 250, 430, 774, 480, 10), depth=4, light=0.1, shade=0.1)   # the open top
        shape(L, mix(c, PAL['ivory'], 0.3), lambda d: poly(d, [(780, 430), (920, 250), (960, 280), (830, 470)]), depth=20, shade=0.2)   # lid off, leaning
        for x, y, r in ((420, 360, 50), (610, 330, 40)): shape(L, PAL['golden'], lambda d: poly(d, star_pts(x, y, r)), depth=6, **GOLD)
        shape(L, PAL['golden'], lambda d: (rr(d, 410, 360, 430, 440, 8), rr(d, 600, 330, 620, 440, 8)), depth=3, **GOLD)   # sparkles rising out
    else:
        shape(L, mix(c, PAL['ivory'], 0.3), lambda d: rr(d, 200, 360, 824, 460, 26), depth=24, shade=0.2)            # lid on
        shape(L, PINK, lambda d: (ell(d, 440, 330, 80, 50), ell(d, 584, 330, 80, 50), ell(d, 512, 350, 34, 34), rr(d, 482, 360, 542, 460, 10)), depth=12, shade=0.2)
    return L
def lolly():
    L = layer(); shape(L, WOOD, lambda d: rr(d, 480, 700, 544, 930, 28), depth=12, shade=0.2)
    shape(L, PINK, lambda d: rr(d, 340, 150, 684, 760, 150), depth=50, light=0.5, shade=0.25)
    shape(L, ICE, lambda d: rr(d, 340, 150, 684, 330, 150), depth=20, light=0.6, shade=0.1)                              # frosty top
    for x, y, r in ((300, 260, 46), (720, 380, 40), (690, 200, 30)): shape(L, PAL['ivory'], lambda d: poly(d, star_pts(x, y, r)), depth=4, shade=0.1, shade_colour=PAL['lavender'])
    shape(L, PAL['ivory'], lambda d: (rr(d, 300, 255, 360, 270, 6), rr(d, 660, 375, 720, 388, 6), rr(d, 660, 200, 690, 212, 6)), depth=2, shade=0.0)   # sparkles touching
    return L
def soup():
    L = layer(); shape(L, CORAL, lambda d: (d.pieslice(P(160, 330, 864, 930), 0, 180, fill=255), rr(d, 140, 600, 884, 660, 30)), depth=44, shade=0.25)
    shape(L, PAL['golden'], lambda d: ell(d, 512, 630, 350, 50), depth=10, **GOLD)                                            # the soup
    for x in (380, 512, 644):                                                                                                  # steam rising from the soup
        m, d = new_mask(1024, 1024); d.line([P(x, 620), P(x - 30, 520), P(x + 30, 420), P(x - 20, 320), P(x + 10, 240)], fill=255, width=46 * S, joint='curve'); L.alpha_composite(toy(m, PAL['ivory'], depth=6, shade=0.15, shade_colour=PAL['lavender']))
    return L
def hill(night):
    L = layer(); sky = NIGHT if night else SKY
    win, d = new_mask(1024, 1024); rr(d, 110, 150, 914, 870, 80); L.alpha_composite(toy(win, sky, depth=20, light=0.3, shade=0.1))
    if night:
        clipped(L, PAL['ivory'], lambda d: (ell(d, 700, 330, 90, 90), ), win, depth=10, shade=0.1, shade_colour=PAL['lavender']); clipped(L, NIGHT, lambda d: ell(d, 740, 300, 80, 80), win, depth=2, shade=0.0)
        for x, y, r in ((260, 280, 30), (420, 220, 22), (560, 340, 18), (830, 470, 22)): clipped(L, PAL['golden'], lambda d: poly(d, star_pts(x, y, r)), win, depth=4, **GOLD)
    else:
        clipped(L, PAL['golden'], lambda d: ell(d, 700, 330, 100, 100), win, depth=14, **GOLD)
    clipped(L, mix(HILL, NIGHT, 0.45) if night else HILL, lambda d: ell(d, 512, 900, 560, 330), win, depth=24, shade=0.2)    # the same hill
    return L
def balloon(up):
    L = layer(); by = 300 if up else 640
    if not up: shape(L, HILL, lambda d: ell(d, 512, 860, 400, 80), depth=14, shade=0.2)                                     # resting on the grass
    else: shape(L, HILL, lambda d: ell(d, 512, 900, 160, 50), depth=10, shade=0.2)                                         # a tiny hill far below
    m, d = new_mask(1024, 1024); d.line([P(512, by + 200), P(530, by + 330), P(500, 880 if up else 860)], fill=255, width=12 * S, joint='curve'); L.alpha_composite(toy(m, PAL['lavender'], depth=2))   # string, reaching down
    shape(L, CORAL, lambda d: (ell(d, 512, by, 190, 220), poly(d, [(490, by + 210), (534, by + 210), (512, by + 250)])), depth=50, light=0.5, shade=0.25)
    shape(L, PAL['ivory'], lambda d: ell(d, 450, by - 80, 40, 60), depth=4, shade=0.0); return L
def glass(full):
    L = layer(); win, d = new_mask(1024, 1024); poly(d, [(320, 160), (704, 160), (660, 880), (364, 880)])
    L.alpha_composite(toy(win, mix(PAL['sky'], PAL['ivory'], 0.55), depth=20, light=0.6, shade=0.15))                      # the same glass
    if full: clipped(L, PAL['ivory'], lambda d: rr(d, 300, 260, 724, 900, 10), win, depth=10, shade=0.15, shade_colour=PAL['lavender'])   # milk to near the top
    shape(L, mix(PAL['sky'], PAL['ivory'], 0.3), lambda d: rr(d, 330, 860, 694, 900, 16), depth=8, shade=0.2); return L
def scarf(long_):
    L = layer(); x0, x1 = (90, 934) if long_ else (262, 762); t, u = (360, 640) if long_ else (300, 700)   # the short one is a stubby, chunkier scarf
    body, d = new_mask(1024, 1024); rr(d, x0, t, x1, u, 70); L.alpha_composite(toy(body, PINK, depth=30, shade=0.25))
    for x in range(x0 + 40, x1 - 20, 90): clipped(L, PAL['lavender'], lambda d: rr(d, x, t, x + 40, u, 4), body, depth=4, shade=0.1)   # the same stripes
    for x in (x0 + 30, x1 - 100):                                                                                           # chunky fringes joined under each end
        fr, d = new_mask(1024, 1024); rr(d, x, u - 40, x + 90, u + 100, 16); L.alpha_composite(toy(fr, PINK, depth=8, shade=0.15))
        for k in (x + 28, x + 56): clipped(L, mix(PINK, PAL['lavender'], 0.5), lambda d: rr(d, k, u + 10, k + 8, u + 100, 3), fr, depth=1, shade=0.0)
    return L
# ---- what happens next ----
def cake(lit):
    L = layer(); shape(L, PAL['lavender'], lambda d: ell(d, 512, 860, 360, 60), depth=14, shade=0.2)
    shape(L, PAL['cream'], lambda d: rr(d, 220, 560, 804, 860, 40), depth=40, shade=0.22, shade_colour=PAL['peach'])
    shape(L, PINK, lambda d: (rr(d, 220, 540, 804, 620, 40), [ell(d, x, 625, 34, 30) for x in range(260, 800, 90)]), depth=14, shade=0.2)   # icing drips
    for x in (390, 512, 634):
        shape(L, mix(BLUE, PAL['ivory'], 0.3), lambda d: rr(d, x - 18, 380, x + 18, 560, 10), depth=8, shade=0.2)
        if lit: shape(L, PAL['golden'], lambda d: (ell(d, x, 330, 34, 54), poly(d, [(x - 30, 330), (x + 30, 330), (x, 250)])), depth=8, **GOLD)
        else:
            m, d = new_mask(1024, 1024); d.line([P(x, 380), P(x - 20, 330), P(x + 20, 280), P(x, 230)], fill=255, width=22 * S, joint='curve'); L.alpha_composite(toy(m, mix(PAL['lavender'], PAL['ivory'], 0.5), depth=3, shade=0.1))   # little curls of smoke
    return L
def oven_tray(L):
    shape(L, PAL['lavender'], lambda d: rr(d, 120, 260, 904, 900, 50), depth=40, shade=0.25)                                 # the toy oven
    shape(L, mix(PAL['lavender'], PAL['purple'], 0.3), lambda d: rr(d, 190, 330, 834, 760, 30), depth=10, light=0.1, shade=0.1)   # its open inside
    shape(L, mix(PAL['wood'], PAL['ivory'], 0.4), lambda d: rr(d, 220, 660, 804, 700, 14), depth=8, shade=0.2)                # the tray
    for x in (300, 724): shape(L, PAL['golden'], lambda d: ell(d, x, 830, 40, 40), depth=8, **GOLD)                           # knobs
def dough():
    L = layer(); oven_tray(L); shape(L, PAL['cream'], lambda d: ell(d, 512, 590, 170, 90), depth=30, shade=0.25, shade_colour=PAL['peach']); return L
def bread():
    L = layer(); oven_tray(L); shape(L, mix(PAL['golden'], PAL['amber'], 0.45), lambda d: rr(d, 320, 470, 704, 670, 100), depth=40, **GOLD)
    for x in (420, 512, 604): shape(L, mix(PAL['golden'], PAL['cream'], 0.4), lambda d: rr(d, x - 12, 500, x + 12, 560, 10), depth=3, shade=0.0)
    return L
def panel(L, sky=None):
    """A rounded sky window: everything sits inside it, so sun, clouds and rain are part of one picture."""
    win, d = new_mask(1024, 1024); rr(d, 110, 150, 914, 870, 80); L.alpha_composite(toy(win, sky or mix(PAL['sky'], PAL['ivory'], 0.35), depth=20, light=0.3, shade=0.1)); return win
def sun_in(L, win, x=740, y=300, r=80):
    for a in range(0, 360, 45): clipped(L, mix(PAL['golden'], PAL['amber'], 0.3), lambda d: ell(d, x + (r + 34) * math.cos(math.radians(a)), y + (r + 34) * math.sin(math.radians(a)), 22, 22), win, depth=4, **GOLD)
    clipped(L, PAL['golden'], lambda d: ell(d, x, y, r, r), win, depth=14, **GOLD)
def plate(L, win):
    clipped(L, mix(PAL['peach'], PAL['cream'], 0.3), lambda d: rr(d, 110, 700, 914, 870, 10), win, depth=10, shade=0.15)    # a table top
    clipped(L, PAL['ivory'], lambda d: ell(d, 480, 730, 300, 80), win, depth=20, shade=0.25, shade_colour=PAL['lavender'])
def icecube():
    L = layer(); win = panel(L); sun_in(L, win); plate(L, win)
    clipped(L, ICE, lambda d: rr(d, 380, 520, 580, 720, 36), win, depth=36, light=0.6, shade=0.2, shade_colour=PAL['lavender'])
    clipped(L, PAL['ivory'], lambda d: rr(d, 405, 545, 455, 595, 12), win, depth=3, shade=0.0); return L
def water():
    L = layer(); win = panel(L); sun_in(L, win); plate(L, win)
    clipped(L, mix(PAL['sky'], PAL['ivory'], 0.25), lambda d: (ell(d, 480, 730, 160, 40), ell(d, 590, 745, 70, 24)), win, depth=8, light=0.6, shade=0.1); return L
def snowman(melted):
    L = layer(); win = panel(L); sun_in(L, win, 760, 280, 70)
    clipped(L, PAL['ivory'], lambda d: ell(d, 512, 930, 560, 200), win, depth=14, shade=0.15, shade_colour=PAL['lavender'])    # snowy ground
    if melted:
        clipped(L, ICE, lambda d: (ell(d, 440, 770, 230, 60), ell(d, 600, 790, 120, 36)), win, depth=8, light=0.6, shade=0.1)    # the puddle
        clipped(L, PAL['lavender'], lambda d: (rr(d, 330, 700, 460, 770, 14), rr(d, 360, 650, 430, 710, 10)), win, depth=12, shade=0.2)   # hat
        clipped(L, PINK, lambda d: rr(d, 470, 760, 680, 795, 16), win, depth=8, shade=0.2)                                            # scarf
        clipped(L, PAL['amber'], lambda d: poly(d, [(560, 720), (660, 735), (560, 750)]), win, depth=6, shade=0.2)                 # carrot
    else:
        clipped(L, PAL['ivory'], lambda d: (ell(d, 470, 690, 180, 160), ell(d, 470, 440, 125, 115)), win, depth=40, shade=0.25, shade_colour=PAL['lavender'])
        clipped(L, PAL['lavender'], lambda d: (rr(d, 385, 300, 555, 345, 12), rr(d, 420, 220, 520, 315, 12)), win, depth=14, shade=0.2)
        clipped(L, PINK, lambda d: rr(d, 360, 535, 580, 580, 18), win, depth=10, shade=0.2)
        clipped(L, PAL['amber'], lambda d: poly(d, [(470, 450), (560, 465), (470, 480)]), win, depth=6, shade=0.2)
        for x in (440, 510): clipped(L, mix(PAL['purple'], PAL['lavender'], 0.4), lambda d: ell(d, x, 410, 11, 11), win, depth=2)
    return L
def path(L, win):
    clipped(L, HILL, lambda d: rr(d, 110, 640, 914, 870, 10), win, depth=10, shade=0.15)
    clipped(L, mix(PAL['peach'], PAL['cream'], 0.3), lambda d: poly(d, [(250, 870), (774, 870), (590, 640), (434, 640)]), win, depth=12, shade=0.15)
def cloud_in(L, win, rain):
    c = mix(PAL['lavender'], PAL['ivory'], 0.2)
    clipped(L, c, lambda d: (ell(d, 420, 290, 140, 95), ell(d, 560, 250, 160, 115), ell(d, 680, 300, 120, 85), rr(d, 330, 290, 760, 370, 40)), win, depth=24, shade=0.22)
    if rain:
        for x in (430, 520, 610, 700):
            m, d = new_mask(1024, 1024); d.line([P(x, 380), P(x - 30, 600)], fill=255, width=14 * S); L.alpha_composite(toy(Image.composite(m, Image.new('L', m.size, 0), win), BLUE, depth=2, shade=0.1))
def raincloud():
    L = layer(); win = panel(L, mix(PAL['lavender'], PAL['ivory'], 0.55)); path(L, win); cloud_in(L, win, False); return L
def puddles():
    L = layer(); win = panel(L, mix(PAL['lavender'], PAL['ivory'], 0.55)); path(L, win); cloud_in(L, win, True)
    for x, y, rx in ((480, 800, 110), (560, 690, 60)): clipped(L, ICE, lambda d: ell(d, x, y, rx, rx * 0.3), win, depth=6, light=0.6, shade=0.1)
    return L
def sky_hill(night):
    """Evening by the sea: the sun half-sunk on the water, then the moon and stars over the same water."""
    L = layer(); sky = mix(PAL['lavender'], PAL['sky'], 0.5) if night else mix(PAL['peach'], PAL['golden'], 0.35)
    win = panel(L, sky)
    if night:
        clipped(L, PAL['ivory'], lambda d: ell(d, 640, 330, 85, 85), win, depth=14, shade=0.2, shade_colour=PAL['lavender'])
        clipped(L, sky, lambda d: ell(d, 680, 300, 75, 75), win, depth=0)          # crescent bite
        for x, y in ((300, 260), (420, 380), (820, 450), (250, 470)): clipped(L, PAL['golden'], lambda d: poly(d, star_pts(x, y, 34)), win, depth=4, **GOLD)
    else:
        clipped(L, mix(PAL['amber'], PAL['golden'], 0.4), lambda d: ell(d, 512, 600, 160, 160), win, depth=16, **GOLD)
    sea = mix(PAL['sky'], PAL['lavender'], 0.5) if night else mix(PAL['sky'], PAL['peach'], 0.3)
    clipped(L, sea, lambda d: rr(d, 110, 600, 914, 870, 10), win, depth=12, light=0.4, shade=0.15)
    for y, w in ((660, 220), (730, 160), (800, 110)): clipped(L, PAL['ivory'], lambda d: rr(d, 512 - w // 2, y, 512 + w // 2, y + 16, 8), win, depth=2, shade=0.0)
    return L
THINGS = {'opposites_closed': lambda: box(False), 'opposites_open': lambda: box(True), 'opposites_cold': lolly, 'opposites_hot': soup,
          'opposites_day': lambda: hill(False), 'opposites_night': lambda: hill(True), 'opposites_up': lambda: balloon(True), 'opposites_down': lambda: balloon(False),
          'opposites_empty': lambda: glass(False), 'opposites_full': lambda: glass(True), 'opposites_long': lambda: scarf(True), 'opposites_short': lambda: scarf(False),
          'next_candles': lambda: cake(True), 'next_blownout': lambda: cake(False), 'next_dough': dough, 'next_bread': bread, 'next_icecube': icecube, 'next_water': water,
          'next_snowman': lambda: snowman(False), 'next_melted': lambda: snowman(True), 'next_raincloud': raincloud, 'next_puddle': puddles,
          'next_sunset': lambda: sky_hill(False), 'next_night': lambda: sky_hill(True)}
FILES = {n: ('oppositesAdventure' if n.startswith('opposites') else 'whatHappensNext', 'drawn entirely in the script (one of a matching pair drawn from the same base)') for n in THINGS}
if __name__ == '__main__':
    B.OUT = OUT; real = B.shadow; B.shadow = NO; T = {n: f() for n, f in THINGS.items()}; B.shadow = real
    for n, L in T.items(): cut(L, n)
